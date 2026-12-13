"""Write the round 4 prompts for NOME-2.

c1: the booking change in four edit formats (L, S, P, T). Every format gets the same files,
    declaration table, caller and consumer inventory, and exact texts; only the format differs.
c2: stale repair. The model's first batch (given) was rejected because `book` changed after the
    read. FRESH gets the new hash and the current text; BARE gets the new hash only; P-BARE is
    the node-path format with the new hash only.
c3: drift on a long declaration. Add one arm to a 12-arm `describe`, as S or as P.

Usage: make_prompts.py OUT_DIR
"""
import json
import sys
from pathlib import Path

from edit_check import decl_hash, decl_text, declarations, load_dir, symbol_table

HERE = Path(__file__).parent

FORMATS = {
    "L": """Edits are line-based. Line numbers refer to the files exactly as shown above, even after
other edits in the same batch. Operations:
- {"op": "replace", "file": F, "from": A, "to": B, "expect": OLD, "text": NEW}: replace lines A..B
  (inclusive). OLD must be the exact current text of those lines, joined with newlines.
- {"op": "insert", "file": F, "after": N, "text": NEW}: insert NEW after line N (0 = top of file).
- {"op": "delete", "file": F, "from": A, "to": B, "expect": OLD}: delete lines A..B.
Ranges must not overlap. Write NEW with the indentation it should have in the file.""",
    "S": """Edits address whole top-level declarations by name. Operations:
- {"op": "replace", "symbol": NAME, "hash": H, "text": NEW}: replace the whole declaration NAME
  (from its first line to its closing brace) with NEW, which must be the complete new declaration.
- {"op": "delete", "symbol": NAME, "hash": H}: delete the declaration.
H is the declaration's hash from the table. Edit each declaration at most once.""",
    "P": """Edits insert Nome source at a node path. Paths:
- "<Type>/variants": append a variant to a sum type.
- "<fn>/params": append a parameter to a function.
- "<fn>/body" with "after": K: insert statements after top-level statement K of the body
  (0 = at the start of the body). The statements of each body are numbered in the table below.
- "<fn>/call:<callee>/args": append an argument to the call of <callee> inside <fn>.
- "<fn>/arms": add an arm to the switch inside <fn>.
Operations:
- {"op": "insert", "path": P, "hash": H, "text": NOME_SOURCE} (plus "after" for a body path).
- {"op": "delete", "path": NAME, "hash": H}: delete the declaration NAME.
H is the hash of the declaration named first in the path.""",
}
FORMATS["T"] = FORMATS["P"].replace("Edits insert Nome source at a node path.",
                                    "Edits insert typed syntax nodes at a node path.").replace(
    '"text": NOME_SOURCE', '"node": NODE') + """
NODE is JSON with a "kind" field. Kinds:
- {"kind": "Variant", "name": N, "fields": [{"name": F, "type": T}]}
- {"kind": "Param", "name": N, "type": T}
- {"kind": "If", "cond": EXPR, "then": [STATEMENT, ...]}
- {"kind": "Return", "value": EXPR}
- {"kind": "Arm", "pattern": {"kind": "CtorPattern", "name": N, "binds": [NAME, ...]}, "body": EXPR}
- EXPR is one of: {"kind": "Ref", "name": N}; {"kind": "Path", "parts": [A, B, ...]} for a.b;
  {"kind": "Binary", "op": OP, "left": EXPR, "right": EXPR}; {"kind": "Str", "value": S};
  {"kind": "Int", "value": I}; {"kind": "Call", "fn": F, "args": [EXPR, ...]};
  {"kind": "Ctor", "name": N, "args": [{"name": FIELD, "value": EXPR}, ...]} for N(field = value)."""

EXAMPLE_TASK = """Example change: add the variant `Holiday` to `Day`; give `label` the arm
`case Holiday -> "holiday";`; delete `oldLabel`."""

EXAMPLES = {
    "L": [{"op": "replace", "file": "clinic.nome", "from": 3, "to": 3, "expect": "type Day = Weekday | Weekend",
           "text": "type Day = Weekday | Weekend | Holiday"},
          {"op": "insert", "file": "clinic.nome", "after": 8, "text": '    case Holiday -> "holiday";'},
          {"op": "delete", "file": "clinic.nome", "from": 12, "to": 15,
           "expect": 'fn oldLabel(d: Day): String {\n  return "day"\n}\n'}],
    "S": [{"op": "replace", "symbol": "Day", "hash": "2d751f", "text": "type Day = Weekday | Weekend | Holiday"},
          {"op": "replace", "symbol": "label", "hash": "5e2884",
           "text": 'fn label(d: Day): String {\n  return switch (d) {\n    case Weekday -> "weekday";\n'
                   '    case Weekend -> "weekend";\n    case Holiday -> "holiday";\n  }\n}'},
          {"op": "delete", "symbol": "oldLabel", "hash": "dd8b63"}],
    "P": [{"op": "insert", "path": "Day/variants", "hash": "2d751f", "text": "Holiday"},
          {"op": "insert", "path": "label/arms", "hash": "5e2884", "text": 'case Holiday -> "holiday";'},
          {"op": "delete", "path": "oldLabel", "hash": "dd8b63"}],
    "T": [{"op": "insert", "path": "Day/variants", "hash": "2d751f",
           "node": {"kind": "Variant", "name": "Holiday", "fields": []}},
          {"op": "insert", "path": "label/arms", "hash": "5e2884",
           "node": {"kind": "Arm", "pattern": {"kind": "CtorPattern", "name": "Holiday", "binds": []},
                    "body": {"kind": "Str", "value": "holiday"}}},
          {"op": "delete", "path": "oldLabel", "hash": "dd8b63"}],
}

BOOKING_TASK = """Task: make this change as one batch of edits.
1. Add the variant `OutsideHours(open: Time)` at the end of `type Reason`.
2. `book` gets a new last parameter `opensAt: Time`. Immediately after its first `if` block (the
   InvalidSlot check, booking.nome lines 12-14), add this check:
     if (request.slot.start < opensAt) {
       return Rejected(reason = OutsideHours(open = opensAt))
     }
   The callers of `book` are `schedule` and `rebook`. Each passes `clinic.opensAt` as the new
   last argument.
3. The consumers of `Reason` are `describe`, `httpStatus` and `auditLine`. Add one arm to each switch:
     describe:   case OutsideHours(open) -> "outside opening hours, opens at " + str(open);
     httpStatus: case OutsideHours(open) -> 422;
     auditLine:  case OutsideHours(open) -> "REJECT_HOURS";
   Do not add a default arm.
4. Delete the unused function `legacyCheck`.
Change nothing else."""

INTRO = "You are editing code in Nome, a statically typed JVM language with records and sum types."


def numbered(files: dict[str, str]) -> str:
    out = []
    for name, text in files.items():
        body = "\n".join(f"{i:>3}| {l}" for i, l in enumerate(text.rstrip("\n").split("\n"), 1))
        out.append(f"File {name}:\n```\n{body}\n```")
    return "\n\n".join(out)


def table(files: dict[str, str], statements: bool) -> str:
    rows = ["Declarations (name, file, hash):"]
    for name, f in symbol_table(files).items():
        rows.append(f"- {name}  {f}  {decl_hash(decl_text(files[f], name))}")
        if statements and decl_text(files[f], name).startswith("fn"):
            from edit_check import body_statements
            lines = decl_text(files[f], name).split("\n")
            for k, (a, b) in enumerate(body_statements(lines), 1):
                rows.append(f"    statement {k}: {lines[a].strip()}{' ...' if b > a else ''}")
    return "\n".join(rows)


def prompt(fmt: str, files: dict[str, str], task: str, tail: str = "") -> str:
    example = load_dir(HERE / "example")
    paths = fmt in "PT"
    return "\n\n".join([
        INTRO,
        "Edit format:\n" + FORMATS[fmt],
        "Example file:\n" + numbered(example)[len("File clinic.nome:\n"):] + "\n" + table(example, paths),
        EXAMPLE_TASK + "\nExample reply:\n```json\n" + json.dumps(EXAMPLES[fmt], indent=1) + "\n```",
        "Now the real files.\n\n" + numbered(files),
        table(files, paths),
        task,
        tail or "Reply with only the JSON array of edits for this change, in the format above.",
    ])


def stale_files() -> dict[str, str]:
    files = load_dir(HERE / "fixture")
    files["booking.nome"] = files["booking.nome"].replace(
        '  log("booking " + str(id)', '  audit(id, request.patient)\n  log("booking " + str(id)')
    return files


def stale_prompt(fmt: str, fresh: bool) -> str:
    original = load_dir(HERE / "fixture")
    current = stale_files()
    from test_edit_check import paths_batch, symbols_batch
    first = symbols_batch() if fmt == "S" else paths_batch(False)
    new_hash = decl_hash(decl_text(current["booking.nome"], "book"))
    rejection = (f"REJECTED, nothing was written. STALE book: your hash 37b116 is out of date; "
                 f"another edit changed book after you read it. Current hash: {new_hash}.")
    if fresh:
        rejection += "\nCurrent text of book:\n```\n" + decl_text(current["booking.nome"], "book") + "\n```"
    tail = ("You sent this batch:\n```json\n" + json.dumps(first, indent=1) + "\n```\nThe tool replied:\n"
            + rejection + "\n\nReply with only the corrected JSON array of edits for the whole change.")
    return prompt(fmt, original, BOOKING_TASK, tail)


LONG_REASONS = ["InvalidSlot", "Conflict(booking: BookingId)", "TooLong(minutes: Int)", "Closed",
                "NoRoom", "NoStaff(role: Role)", "Duplicate(booking: BookingId)", "PatientBlocked",
                "Holiday(name: String)", "TooSoon(hours: Int)", "TooLate(days: Int)", "Maintenance"]


def long_files() -> tuple[dict[str, str], dict[str, str]]:
    arms = []
    for v in LONG_REASONS:
        name, _, fields = v.partition("(")
        bind = "(x)" if fields else ""
        text = f'"{name[0].lower() + name[1:]}" + " " + str(x)' if fields else f'"{name.lower()}"'
        arms.append(f"    case {name}{bind} -> {text};")
    original = ("module Reasons\n\ntype Reason = " + " | ".join(LONG_REASONS) + "\n\n"
                "fn describe(r: Reason): String {\n  return switch (r) {\n" + "\n".join(arms) + "\n  }\n}\n")
    golden = original.replace(" | Maintenance\n", " | Maintenance | OutsideHours(open: Time)\n").replace(
        "  }\n}\n", '    case OutsideHours(open) -> "outside opening hours, opens at " + str(open);\n  }\n}\n')
    return {"reasons.nome": original}, {"reasons.nome": golden}


LONG_TASK = """Task: make this change as one batch of edits.
1. Add the variant `OutsideHours(open: Time)` at the end of `type Reason`.
2. Add one arm to the switch in `describe`:
     case OutsideHours(open) -> "outside opening hours, opens at " + str(open);
   Do not add a default arm.
Change nothing else."""


def main(out: Path) -> None:
    booking = load_dir(HERE / "fixture")
    for fmt in "LSPT":
        write(out / "c1" / f"{fmt}.md", prompt(fmt, booking, BOOKING_TASK))
    write(out / "c2" / "S-FRESH.md", stale_prompt("S", True))
    write(out / "c2" / "S-BARE.md", stale_prompt("S", False))
    write(out / "c2" / "P-BARE.md", stale_prompt("P", False))
    long_original, long_golden = long_files()
    for name, files in [("fixture-long", long_original), ("golden-long", long_golden),
                        ("golden-stale", None)]:
        d = HERE / name
        d.mkdir(exist_ok=True)
        if files is None:
            stale_golden = load_dir(HERE / "golden")
            stale_golden["booking.nome"] = stale_golden["booking.nome"].replace(
                '  log("booking " + str(id)', '  audit(id, request.patient)\n  log("booking " + str(id)')
            files = stale_golden
        for f, text in files.items():
            (d / f).write_text(text, encoding="utf-8")
    stale = HERE / "fixture-stale"
    stale.mkdir(exist_ok=True)
    for f, text in stale_files().items():
        (stale / f).write_text(text, encoding="utf-8")
    for fmt in "SP":
        write(out / "c3" / f"{fmt}.md", prompt(fmt, long_original, LONG_TASK))


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
