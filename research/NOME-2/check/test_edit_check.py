import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from edit_check import check_sample, load_dir  # noqa: E402

ORIGINAL = load_dir(HERE / "fixture")
GOLDEN = load_dir(HERE / "golden")
GUARD = "if (request.slot.start < opensAt) {\n  return Rejected(reason = OutsideHours(open = opensAt))\n}"
ARMS = {"describe": ('case OutsideHours(open) -> "outside opening hours, opens at " + str(open);', "53fe52"),
        "httpStatus": ("case OutsideHours(open) -> 422;", "2b94c8"),
        "auditLine": ('case OutsideHours(open) -> "REJECT_HOURS";', "a3f17b")}


def sample(ops) -> str:
    return "Here is the batch:\n```json\n" + json.dumps(ops, indent=2) + "\n```\n"


def lines_batch():
    b = ORIGINAL["booking.nome"].split("\n")
    r = ORIGINAL["reasons.nome"].split("\n")
    return [
        {"op": "replace", "file": "reasons.nome", "from": 3, "to": 3, "expect": r[2],
         "text": r[2] + " | OutsideHours(open: Time)"},
        {"op": "insert", "file": "reasons.nome", "after": 8, "text": "    " + ARMS["describe"][0]},
        {"op": "insert", "file": "reasons.nome", "after": 15, "text": "    " + ARMS["httpStatus"][0]},
        {"op": "insert", "file": "reasons.nome", "after": 22, "text": "    " + ARMS["auditLine"][0]},
        {"op": "delete", "file": "booking.nome", "from": 7, "to": 10, "expect": "\n".join(b[6:10])},
        {"op": "replace", "file": "booking.nome", "from": 11, "to": 11, "expect": b[10],
         "text": b[10].replace("id: BookingId)", "id: BookingId, opensAt: Time)")},
        {"op": "insert", "file": "booking.nome", "after": 14, "text": "  " + GUARD.replace("\n", "\n  ")},
        {"op": "replace", "file": "booking.nome", "from": 31, "to": 31, "expect": b[30],
         "text": "  return book(request, existing, id, clinic.opensAt)"},
        {"op": "replace", "file": "booking.nome", "from": 37, "to": 37, "expect": b[36],
         "text": "  return book(request, others, old.id, clinic.opensAt)"},
    ]


def decl(files, fname, name):
    from edit_check import decl_text
    return decl_text(files[fname], name)


def symbols_batch():
    hashes = {"Reason": "3a4f34", "book": "37b116", "schedule": "bcd2a2", "rebook": "7cfc5f"}
    ops = [{"op": "replace", "symbol": n, "hash": hashes[n], "text": decl(GOLDEN, f, n)}
           for n, f in [("Reason", "reasons.nome"), ("book", "booking.nome"),
                        ("schedule", "booking.nome"), ("rebook", "booking.nome")]]
    ops += [{"op": "replace", "symbol": n, "hash": h, "text": decl(GOLDEN, "reasons.nome", n)}
            for n, (_, h) in ARMS.items()]
    return ops + [{"op": "delete", "symbol": "legacyCheck", "hash": "2966d2"}]


def paths_batch(typed: bool):
    def payload(text, node):
        return {"node": node} if typed else {"text": text}
    s = lambda v: {"kind": "Str", "value": v}
    arm_nodes = {
        "describe": {"kind": "Binary", "op": "+", "left": s("outside opening hours, opens at "),
                     "right": {"kind": "Call", "fn": "str", "args": [{"kind": "Ref", "name": "open"}]}},
        "httpStatus": {"kind": "Int", "value": 422},
        "auditLine": s("REJECT_HOURS")}
    guard = {"kind": "If",
             "cond": {"kind": "Binary", "op": "<", "left": {"kind": "Path", "parts": ["request", "slot", "start"]},
                      "right": {"kind": "Ref", "name": "opensAt"}},
             "then": [{"kind": "Return", "value": {"kind": "Ctor", "name": "Rejected", "args": [
                 {"name": "reason", "value": {"kind": "Ctor", "name": "OutsideHours", "args": [
                     {"name": "open", "value": {"kind": "Ref", "name": "opensAt"}}]}}]}}]}
    opens = {"kind": "Path", "parts": ["clinic", "opensAt"]}
    ops = [
        {"op": "insert", "path": "Reason/variants", "hash": "3a4f34",
         **payload("OutsideHours(open: Time)",
                   {"kind": "Variant", "name": "OutsideHours", "fields": [{"name": "open", "type": "Time"}]})},
        {"op": "insert", "path": "book/params", "hash": "37b116",
         **payload("opensAt: Time", {"kind": "Param", "name": "opensAt", "type": "Time"})},
        {"op": "insert", "path": "book/body", "hash": "37b116", "after": 1, **payload(GUARD, guard)},
        {"op": "insert", "path": "schedule/call:book/args", "hash": "bcd2a2", **payload("clinic.opensAt", opens)},
        {"op": "insert", "path": "rebook/call:book/args", "hash": "7cfc5f", **payload("clinic.opensAt", opens)},
    ]
    for name, (text, h) in ARMS.items():
        node = {"kind": "Arm", "pattern": {"kind": "CtorPattern", "name": "OutsideHours", "binds": ["open"]},
                "body": arm_nodes[name]}
        ops.append({"op": "insert", "path": f"{name}/arms", "hash": h, **payload(text, node)})
    return ops + [{"op": "delete", "path": "legacyCheck", "hash": "2966d2"}]


class EditCheckTest(unittest.TestCase):
    def check(self, fmt, ops):
        return check_sample(fmt, ORIGINAL, GOLDEN, sample(ops))

    def test_correct_batch_passes_in_every_format(self):
        for fmt, ops in [("L", lines_batch()), ("S", symbols_batch()),
                         ("P", paths_batch(False)), ("T", paths_batch(True))]:
            with self.subTest(fmt):
                self.assertEqual(self.check(fmt, ops), {"status": "pass", "problems": []})

    def test_unchanged_source_reports_every_step(self):
        r = check_sample("S", ORIGINAL, GOLDEN, "[]")
        self.assertEqual(r["status"], "fail")
        self.assertIn("incomplete: legacyCheck not deleted", r["problems"])
        self.assertIn("incomplete: describe", r["problems"])

    def test_dropped_line_in_whole_declaration_is_a_regression(self):
        ops = symbols_batch()
        book = next(o for o in ops if o["symbol"] == "book")
        book["text"] = "\n".join(l for l in book["text"].split("\n") if "log(" not in l)
        self.assertEqual(self.check("S", ops)["problems"], ["regression: book"])

    def test_stale_hash_and_expect_mismatch_are_rejected(self):
        ops = symbols_batch()
        ops[0]["hash"] = "000000"
        self.assertEqual(self.check("S", ops)["status"], "apply_error")
        lops = lines_batch()
        lops[0]["from"] = lops[0]["to"] = 4
        self.assertIn("expect mismatch", self.check("L", lops)["problems"][0])

    def test_catch_all_arm_fails(self):
        ops = paths_batch(False)
        ops[-2]["text"] = 'default -> "REJECT_HOURS";'
        self.assertIn("incomplete: auditLine", self.check("P", ops)["problems"])

    def test_invented_node_kind_is_an_apply_error(self):
        ops = paths_batch(True)
        ops[2]["node"] = {"kind": "IfStatement", "condition": "x"}
        r = self.check("T", ops)
        self.assertEqual(r["status"], "apply_error")

    def test_guard_after_conflict_loop_fails(self):
        ops = paths_batch(False)
        ops[2]["after"] = 4
        self.assertEqual(self.check("P", ops)["problems"], ["incomplete: book", "regression: book"])

    def test_guard_written_on_one_line_still_passes(self):
        ops = paths_batch(False)
        ops[2]["text"] = GUARD.replace("\n", " ")
        self.assertEqual(self.check("P", ops)["status"], "pass")

    def test_declaration_missing_its_closing_brace_is_rejected(self):
        ops = symbols_batch()
        book = next(o for o in ops if o["symbol"] == "book")
        book["text"] = book["text"].rstrip().rstrip("}")
        r = self.check("S", ops)
        self.assertEqual(r, {"status": "apply_error", "problems": ["malformed payload for book: unbalanced braces"]})

    def test_parameter_with_leading_comma_is_rejected(self):
        ops = paths_batch(False)
        ops[1]["text"] = ", opensAt: Time"
        self.assertEqual(self.check("P", ops)["problems"],
                         ["malformed payload at book/params: not a single params node"])

    def test_missing_caller_edit_is_incomplete_not_regression(self):
        ops = [o for o in paths_batch(False) if not o["path"].startswith("schedule")]
        self.assertEqual(self.check("P", ops)["problems"], ["incomplete: schedule"])

    def test_renamed_arm_binder_is_equivalent(self):
        ops = paths_batch(False)
        ops[-4]["text"] = 'case OutsideHours(x) -> "outside opening hours, opens at " + str(x);'
        self.assertEqual(self.check("P", ops)["status"], "pass")

    def test_reply_without_json_is_an_apply_error(self):
        self.assertEqual(check_sample("L", ORIGINAL, GOLDEN, "no edits here")["status"], "apply_error")


if __name__ == "__main__":
    unittest.main()
