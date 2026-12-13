"""Score NOME-3 subject-check samples by evaluating them, not by pattern matching.

c1 and c3 (updates): the sample's function body is parsed and evaluated on records whose
every field holds a distinct value, then compared with the expected record. The evaluator
understands copy-with (`x.with(f = e)`), path updates (`x.with(f.g = e)`) and scoped
builders (`x.edit { f.g = e }`), so a stale receiver, a dropped field or a value read at the
wrong time shows up as a wrong result.

  - `with`: every right-hand side reads the values before the update; overlapping paths
    are an error.
  - `edit { ... }`: statements run in order on a draft; a bare field name reads the draft.

c2 (calls): every `book(...)` call is bound to the new signature's parameters, positionally
or by name, and compared with the expected argument for each parameter.

Usage: python3 score.py c1|c2|c3 <variant> <sample.md>...  (prints one JSON line per sample)
"""
import copy
import json
import re
import sys

TOKEN = re.compile(r'\s*(?:(\d+)|("[^"]*")|([A-Za-z_][A-Za-z0-9_]*)|(\n)|(.))')


class ScoreError(Exception):
    pass


def tokenize(src):
    out = []
    for m in TOKEN.finditer(src):
        num, string, name, newline, other = m.groups()
        if num:
            out.append(("num", int(num)))
        elif string:
            out.append(("str", string[1:-1]))
        elif name:
            out.append(("name", name))
        elif newline:
            out.append(("nl", "\n"))
        elif other and not other.isspace():
            out.append(("op", other))
    return out


def code_of(sample):
    """The code in a sample: the first fenced block if any, else the whole text."""
    m = re.search(r"```[A-Za-z]*\n(.*?)```", sample, re.S)
    return m.group(1) if m else sample


# ---------- parser: expressions and statements ----------

class Parser:
    def __init__(self, tokens):
        self.t = tokens
        self.i = 0

    def peek(self, skip_nl=True):
        j = self.i
        while skip_nl and j < len(self.t) and self.t[j][0] == "nl":
            j += 1
        return self.t[j] if j < len(self.t) else ("eof", None)

    def next(self, skip_nl=True):
        while skip_nl and self.i < len(self.t) and self.t[self.i][0] == "nl":
            self.i += 1
        if self.i >= len(self.t):
            raise ScoreError("unexpected end of code")
        tok = self.t[self.i]
        self.i += 1
        return tok

    def expect(self, value):
        tok = self.next()
        if tok[1] != value:
            raise ScoreError(f"expected {value!r}, found {tok[1]!r}")
        return tok

    def accept(self, value, skip_nl=True):
        if self.peek(skip_nl)[1] == value:
            self.next(skip_nl)
            return True
        return False

    def expr(self):
        left = self.term()
        while self.peek(False)[1] in ("+", "-"):
            op = self.next()[1]
            left = ("bin", op, left, self.term())
        return left

    def term(self):
        node = self.primary()
        while True:
            if self.peek(False)[1] == ".":
                self.next()
                name = self.next()
                if name[0] != "name":
                    raise ScoreError(f"expected a field name after '.', found {name[1]!r}")
                if name[1] == "with" and self.peek(False)[1] == "(":
                    node = ("with", node, self.with_args())
                elif name[1] == "edit" and self.peek(False)[1] == "{":
                    node = ("edit", node, self.edit_block())
                elif self.peek(False)[1] == "(":
                    raise ScoreError(f"method call .{name[1]}(...) is not Nome")
                else:
                    node = ("get", node, name[1])
            else:
                return node

    def path(self):
        parts = [self.next()[1]]
        while self.accept(".", False):
            parts.append(self.next()[1])
        return tuple(parts)

    def with_args(self):
        self.expect("(")
        args = []
        while not self.accept(")"):
            p = self.path()
            self.expect("=")
            args.append((p, self.expr()))
            self.accept(",")
        return args

    def edit_block(self):
        self.expect("{")
        stmts = []
        while not self.accept("}"):
            if self.accept(";"):
                continue
            p = self.path()
            self.expect("=")
            stmts.append((p, self.expr()))
        return stmts

    def primary(self):
        tok = self.next()
        kind, val = tok
        if kind in ("num", "str"):
            return ("lit", val)
        if val == "(":
            e = self.expr()
            self.expect(")")
            return e
        if kind == "name":
            if self.peek(False)[1] == "(":
                self.next()
                args = []
                while not self.accept(")"):
                    if self.peek()[0] == "name" and self.t_after_name_is_eq():
                        n = self.next()[1]
                        self.expect("=")
                        args.append((n, self.expr()))
                    else:
                        args.append((None, self.expr()))
                    self.accept(",")
                return ("call", val, args)
            return ("name", val)
        raise ScoreError(f"unexpected {val!r}")

    def t_after_name_is_eq(self):
        j = self.i
        while self.t[j][0] == "nl":
            j += 1
        return j + 1 < len(self.t) and self.t[j + 1][1] == "=" and (
            j + 2 >= len(self.t) or self.t[j + 2][1] != "=")


def function_body(code, name):
    """Tokens of the body of `fn name(...)`, braces excluded."""
    toks = tokenize(code)
    for i in range(len(toks) - 1):
        if toks[i] == ("name", "fn") and toks[i + 1] == ("name", name):
            j = i + 2
            while j < len(toks) and toks[j][1] != "{":
                j += 1
            depth, start = 0, j + 1
            for k in range(j, len(toks)):
                if toks[k][1] == "{":
                    depth += 1
                elif toks[k][1] == "}":
                    depth -= 1
                    if depth == 0:
                        return toks[start:k]
            raise ScoreError(f"unbalanced braces in fn {name}")
    raise ScoreError(f"no fn {name}")


# ---------- evaluator ----------

class Evaluator:
    def __init__(self, schemas, env):
        self.schemas = schemas  # record name -> list of field names
        self.env = dict(env)

    def eval(self, node, env=None):
        env = self.env if env is None else env
        kind = node[0]
        if kind == "lit":
            return node[1]
        if kind == "name":
            if node[1] in env:
                return env[node[1]]
            if node[1][0].isupper():
                return ("variant", node[1])
            raise ScoreError(f"unknown name {node[1]}")
        if kind == "get":
            rec = self.eval(node[1], env)
            if not isinstance(rec, dict) or node[2] not in rec:
                raise ScoreError(f"no field {node[2]}")
            return rec[node[2]]
        if kind == "bin":
            a, b = self.eval(node[2], env), self.eval(node[3], env)
            if not (isinstance(a, int) and isinstance(b, int)):
                raise ScoreError(f"{node[1]} on non-Int values")
            return a + b if node[1] == "+" else a - b
        if kind == "call":
            name, args = node[1], node[2]
            if name in self.schemas:
                fields = self.schemas[name]
                if any(n is None for n, _ in args):
                    raise ScoreError(f"positional construction of {name}")
                given = {n: self.eval(e, env) for n, e in args}
                if sorted(given) != sorted(fields):
                    raise ScoreError(f"{name}(...) fields {sorted(given)} != {sorted(fields)}")
                return dict(given, __type__=name)
            if not args:
                return ("variant", name)
            raise ScoreError(f"unknown function {name}")
        if kind == "with":
            base = self.eval(node[1], env)
            values = [(p, self.eval(e, env)) for p, e in node[2]]
            paths = [p for p, _ in values]
            for p in paths:
                for q in paths:
                    if p != q and q[:len(p)] == p:
                        raise ScoreError(f"overlapping paths {'.'.join(p)} and {'.'.join(q)}")
            if len(set(paths)) != len(paths):
                raise ScoreError("same path twice")
            out = copy.deepcopy(base)
            for p, v in values:
                set_path(out, p, v)
            return out
        if kind == "edit":
            draft = copy.deepcopy(self.eval(node[1], env))
            for p, e in node[2]:
                scope = dict(env)
                scope.update({k: v for k, v in draft.items() if k != "__type__"})
                set_path(draft, p, self.eval(e, scope))
            return draft
        raise ScoreError(f"cannot evaluate {kind}")

    def run(self, body_tokens):
        p = Parser(body_tokens)
        env = dict(self.env)
        while True:
            tok = p.peek()
            if tok[0] == "eof":
                raise ScoreError("no return")
            if tok[1] in ("let", "var"):
                p.next()
                name = p.next()[1]
                if p.accept(":"):
                    p.next()  # the type name
                p.expect("=")
                env[name] = self.eval(p.expr(), env)
            elif tok[1] == "return":
                p.next()
                return self.eval(p.expr(), env)
            elif tok[0] == "name" and p.t[p.i:p.i + 3] and _is_assignment(p):
                name = p.next()[1]
                if p.peek(False)[1] == ".":
                    raise ScoreError("field assignment (mutation) is not allowed")
                p.expect("=")
                if name not in env:
                    raise ScoreError(f"assignment to unknown {name}")
                env[name] = self.eval(p.expr(), env)
            else:
                raise ScoreError(f"unsupported statement at {tok[1]!r}")


def _is_assignment(p):
    j = p.i
    while p.t[j][0] == "nl":
        j += 1
    return j + 1 < len(p.t) and p.t[j + 1][1] in ("=", ".") and _line_has_assign(p.t, j)


def _line_has_assign(toks, j):
    while j < len(toks) and toks[j][0] != "nl":
        if toks[j][1] == "=" and (j + 1 >= len(toks) or toks[j + 1][1] != "="):
            return True
        if toks[j][1] in ("(", "{"):
            return False
        j += 1
    return False


def set_path(rec, path, value):
    for seg in path[:-1]:
        if not isinstance(rec, dict) or seg not in rec:
            raise ScoreError(f"no field {seg} on the path {'.'.join(path)}")
        rec = rec[seg]
    if not isinstance(rec, dict) or path[-1] not in rec:
        raise ScoreError(f"no field {path[-1]} on the path {'.'.join(path)}")
    rec[path[-1]] = value


def uses_path(code):
    """True if a `with(...)` argument names a dotted path."""
    return re.search(r"\bwith\s*\((?:[^()]|\([^()]*\))*?\b[a-z]\w*\s*\.\s*[a-z]\w*\s*=(?!=)", code, re.S) is not None


def uses_nested_with(code):
    return re.search(r"\bwith\s*\((?:[^()]|\([^()]*\))*?\.with\s*\(", code, re.S) is not None


# ---------- checks ----------

C1_SCHEMAS = {
    "Slot": ["date", "start", "minutes"],
    "Schedule": ["slot", "room"],
    "Appointment": ["id", "client", "schedule", "status", "note"],
}


def c1_inputs():
    def appt(base):
        return {"__type__": "Appointment", "id": base + 1, "client": base + 2,
                "schedule": {"__type__": "Schedule", "room": f"room{base}",
                             "slot": {"__type__": "Slot", "date": base + 3, "start": base + 4,
                                      "minutes": base + 5}},
                "status": ("variant", "Booked"), "note": f"note{base}"}
    a, b = appt(100), appt(200)
    expected = copy.deepcopy(a)
    expected["schedule"]["slot"]["start"] = b["schedule"]["slot"]["start"]
    expected["status"] = ("variant", "Rescheduled")
    return {"a": a, "b": b}, expected


C3_SCHEMAS = {
    "Slot": ["date", "start", "end"],
    "Appointment": ["id", "client", "slot", "status", "note"],
}


def c3_inputs():
    a = {"__type__": "Appointment", "id": 1, "client": 2, "note": "n",
         "slot": {"__type__": "Slot", "date": 3, "start": 540, "end": 590},
         "status": ("variant", "Booked")}
    expected = copy.deepcopy(a)
    expected["slot"]["start"], expected["slot"]["end"] = 600, 650
    expected["status"] = ("variant", "Rescheduled")
    return {"a": a, "t": 600}, expected


def score_update(code, fn, schemas, inputs, expected, variant):
    """Result dict: pass, reason, and the syntax the sample used."""
    body = function_body(code, fn)
    got = Evaluator(schemas, inputs).run(body)
    path, nested = uses_path(code), uses_nested_with(code)
    edit = re.search(r"\.edit\s*\{", code) is not None
    syntax = {"path": path, "nested_with": nested, "edit": edit}
    if variant == "U-W" and (path or edit):
        return dict(syntax, ok=False, reason="left the variant (path or edit)")
    if variant == "U-P" and edit:
        return dict(syntax, ok=False, reason="left the variant (edit)")
    if variant == "U-B" and (path and not edit):
        return dict(syntax, ok=False, reason="left the variant (with path, no edit)")
    if got != expected:
        return dict(syntax, ok=False, reason="wrong value: " + diff(expected, got))
    return dict(syntax, ok=True, reason="")


def diff(want, got, prefix=""):
    if isinstance(want, dict) and isinstance(got, dict):
        for k in want:
            if k == "__type__":
                continue
            if k not in got:
                return f"{prefix}{k} missing"
            if want[k] != got[k]:
                return diff(want[k], got[k], f"{prefix}{k}.")
        return "type differs"
    return f"{prefix.rstrip('.')} is {got!r}, want {want!r}"


# c2: the new signature and what each caller must pass.
C2_PARAMS = ["practice", "client", "location", "minutes", "start"]
C2_EXPECTED = {
    "P": {
        "bookFromForm": {"practice": "f.practice", "client": "f.client", "location": "f.location",
                         "minutes": "f.minutes", "start": "f.start"},
        "bookFollowUp": {"practice": "prev.practice", "client": "prev.client",
                         "location": "prev.location", "minutes": "prev.minutes", "start": "nextStart"},
        "bookIntake": {"practice": "practiceId", "client": "clientId", "location": "locationId",
                       "minutes": "50", "start": "540"},
    },
}
C2_EXPECTED["N"] = C2_EXPECTED["P"]
C2_EXPECTED["T"] = {
    caller: {p: ({"minutes": "Minutes(value=50)", "start": "StartTime(value=540)"}[p]
                 if caller == "bookIntake" and p in ("minutes", "start") else e)
             for p, e in args.items()}
    for caller, args in C2_EXPECTED["P"].items()
}


def render(node):
    kind = node[0]
    if kind == "lit":
        return str(node[1])
    if kind == "name":
        return node[1]
    if kind == "get":
        return render(node[1]) + "." + node[2]
    if kind == "call":
        return node[1] + "(" + ",".join(
            (n + "=" if n else "") + render(e) for n, e in node[2]) + ")"
    if kind == "bin":
        return render(node[2]) + node[1] + render(node[3])
    return kind


def score_calls(code, variant):
    expected = C2_EXPECTED[variant]
    result = {"ok": True, "reason": "", "silent_swaps": 0, "caught_swaps": 0, "positional": 0,
              "named": 0}
    problems = []
    for caller, want in expected.items():
        try:
            body = function_body(code, caller)
        except ScoreError as e:
            problems.append(str(e))
            continue
        calls = [i for i in range(len(body) - 1)
                 if body[i] == ("name", "book") and body[i + 1][1] == "("]
        if len(calls) != 1:
            problems.append(f"{caller}: {len(calls)} calls to book")
            continue
        p = Parser(body)
        p.i = calls[0]
        node = p.primary()
        args = node[2]
        if any(n for n, _ in args) and not all(n for n, _ in args):
            problems.append(f"{caller}: mixed named and positional arguments")
            continue
        if all(n for n, _ in args):
            result["named"] += 1
            bound = {n: render(e) for n, e in args}
        else:
            result["positional"] += 1
            if len(args) != len(C2_PARAMS):
                problems.append(f"{caller}: {len(args)} arguments, want {len(C2_PARAMS)}")
                continue
            bound = {C2_PARAMS[i]: render(e) for i, (_, e) in enumerate(args)}
        if sorted(bound) != sorted(C2_PARAMS):
            problems.append(f"{caller}: parameters {sorted(bound)}")
            continue
        wrong = [k for k in C2_PARAMS if bound[k] != want[k]]
        if wrong:
            swapped = sorted(bound[k] for k in wrong) == sorted(want[k] for k in wrong)
            # Under T every parameter has its own type, so a misbinding cannot compile.
            if swapped and variant == "T":
                result["caught_swaps"] += 1
            elif swapped:
                result["silent_swaps"] += 1
            problems.append(f"{caller}: {', '.join(f'{k}={bound[k]}' for k in wrong)}")
    if variant == "N" and result["positional"]:
        problems.append("positional call in the named variant")
    if variant in ("P", "T") and result["named"]:
        problems.append("named call in a positional variant")
    if problems:
        result.update(ok=False, reason="; ".join(problems))
    return result


def score(check, variant, sample):
    code = code_of(sample)
    try:
        if check == "c1":
            inputs, expected = c1_inputs()
            return score_update(code, "moveToMatch", C1_SCHEMAS, inputs, expected, variant)
        if check == "c3":
            inputs, expected = c3_inputs()
            return score_update(code, "moveTo", C3_SCHEMAS, inputs, expected, variant)
        if check == "c2":
            return score_calls(code, variant)
    except ScoreError as e:
        return {"ok": False, "reason": f"does not evaluate: {e}"}
    raise ValueError(check)


def main(argv):
    check, variant = argv[1], argv[2]
    for path in argv[3:]:
        with open(path, encoding="utf-8") as f:
            print(json.dumps(dict(score(check, variant, f.read()), sample=path)))


if __name__ == "__main__":
    main(sys.argv)
