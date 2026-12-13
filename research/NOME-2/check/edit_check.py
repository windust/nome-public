"""Apply a model's edit batch to the NOME-2 booking fixture and score it against the golden result.

Four edit formats, all JSON arrays:
  L  line edits against the base snapshot: replace/insert/delete with an `expect` guard.
  S  whole declarations by symbol: replace/delete with a hash guard.
  P  node paths with Nome-text payloads: insert into variants/params/body/args/arms, delete.
  T  the same node paths with typed JSON node payloads, rendered to Nome text here.

Usage: edit_check.py score --format F --fixture DIR --golden DIR SAMPLE.md...
Prints one JSON line per sample: file, status (pass|apply_error|fail), and the problems found.
"""
import argparse
import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

DECL_START = re.compile(r"^(module|record|type|fn)\s+(\w+)")


class ApplyError(Exception):
    """The batch cannot be applied: malformed, stale, wrong target or conflicting."""


# ---------- declarations ----------

def declarations(text: str) -> list[tuple[str, int, int]]:
    """(name, first line, last line) of each top-level declaration, 0-based and inclusive."""
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = DECL_START.match(lines[i])
        if not m:
            i += 1
            continue
        end = i
        if lines[i].rstrip().endswith("{"):
            depth = 0
            for j in range(i, len(lines)):
                depth += lines[j].count("{") - lines[j].count("}")
                if depth == 0:
                    end = j
                    break
        out.append((m.group(2), i, end))
        i = end + 1
    return out


def decl_text(text: str, name: str) -> str:
    lines = text.split("\n")
    for n, a, b in declarations(text):
        if n == name:
            return "\n".join(lines[a:b + 1])
    raise ApplyError(f"no declaration {name}")


def decl_hash(text: str) -> str:
    return hashlib.sha1(text.encode()).hexdigest()[:6]


def symbol_table(files: dict[str, str]) -> dict[str, str]:
    """symbol name -> file name, for every declaration except modules."""
    table = {}
    for fname, text in files.items():
        for name, a, _ in declarations(text):
            if not text.split("\n")[a].startswith("module"):
                table[name] = fname
    return table


def replace_decl(files: dict[str, str], name: str, new_text: str | None) -> None:
    fname = symbol_table(files)[name]
    lines = files[fname].split("\n")
    for n, a, b in declarations(files[fname]):
        if n == name:
            if new_text is None:
                if b + 1 < len(lines) and lines[b + 1].strip() == "":
                    b += 1
                files[fname] = "\n".join(lines[:a] + lines[b + 1:])
            else:
                files[fname] = "\n".join(lines[:a] + new_text.rstrip("\n").split("\n") + lines[b + 1:])
            return


# ---------- guards shared by S, P, T ----------

def check_balanced(name: str, text: str) -> None:
    """A tool parses every payload; this stands in for that parse until Nome has sum types."""
    depth = 0
    for ch in TOKEN.findall(text):
        depth += {"{": 1, "}": -1, "(": 1, ")": -1}.get(ch, 0)
        if depth < 0:
            break
    if depth != 0:
        raise ApplyError(f"malformed payload for {name}: unbalanced braces")


def _target(files, base_hashes, name, given_hash):
    table = symbol_table(files)
    if name not in table:
        raise ApplyError(f"unknown symbol {name}")
    if given_hash != base_hashes.get(name):
        raise ApplyError(f"stale or wrong hash for {name}: {given_hash}")
    return table[name]


# ---------- L ----------

def apply_lines(files: dict[str, str], ops: list) -> dict[str, str]:
    by_file: dict[str, list] = {}
    for op in ops:
        if not isinstance(op, dict) or op.get("file") not in files:
            raise ApplyError(f"bad op or unknown file: {op}")
        by_file.setdefault(op["file"], []).append(op)
    out = dict(files)
    for fname, fops in by_file.items():
        base = files[fname].split("\n")
        edits = []
        for op in fops:
            kind = op.get("op")
            if kind == "insert":
                after = int(op["after"])
                if not 0 <= after <= len(base):
                    raise ApplyError(f"insert line out of range: {after}")
                edits.append((after + 1, after, op["text"].split("\n")))
                continue
            a, b = int(op["from"]), int(op["to"])
            if not 1 <= a <= b <= len(base):
                raise ApplyError(f"range out of bounds: {a}-{b}")
            if norm_block(op.get("expect", "")) != norm_block("\n".join(base[a - 1:b])):
                raise ApplyError(f"expect mismatch at {fname}:{a}-{b}")
            if kind == "replace":
                edits.append((a, b, op["text"].split("\n")))
            elif kind == "delete":
                edits.append((a, b, []))
            else:
                raise ApplyError(f"unknown op {kind}")
        edits.sort(key=lambda e: (e[0], e[1]))
        for (a1, b1, _), (a2, _, _) in zip(edits, edits[1:]):
            if a2 <= b1:
                raise ApplyError(f"overlapping edits at line {a2}")
        lines = base
        for a, b, new in reversed(edits):
            lines = lines[:a - 1] + new + lines[b:]
        out[fname] = "\n".join(lines)
    return out


# ---------- S ----------

def apply_symbols(files: dict[str, str], ops: list) -> dict[str, str]:
    base_hashes = {n: decl_hash(decl_text(files[f], n)) for n, f in symbol_table(files).items()}
    out, touched = dict(files), set()
    for op in ops:
        if not isinstance(op, dict):
            raise ApplyError(f"bad op: {op}")
        name = op.get("symbol")
        _target(out, base_hashes, name, op.get("hash"))
        if name in touched:
            raise ApplyError(f"conflicting edits to {name}")
        touched.add(name)
        if op.get("op") == "replace":
            check_balanced(name, op["text"])
            replace_decl(out, name, op["text"])
        elif op.get("op") == "delete":
            replace_decl(out, name, None)
        else:
            raise ApplyError(f"unknown op {op.get('op')}")
    return out


# ---------- P and T ----------

def apply_paths(files: dict[str, str], ops: list, typed: bool) -> dict[str, str]:
    base_hashes = {n: decl_hash(decl_text(files[f], n)) for n, f in symbol_table(files).items()}
    out = dict(files)
    for op in ops:
        if not isinstance(op, dict) or not isinstance(op.get("path"), str):
            raise ApplyError(f"bad op: {op}")
        name, _, rest = op["path"].partition("/")
        _target(out, base_hashes, name, op.get("hash"))
        if op.get("op") == "delete" and not rest:
            replace_decl(out, name, None)
            continue
        if op.get("op") != "insert":
            raise ApplyError(f"unknown op {op.get('op')} at {op['path']}")
        payload = render(op.get("node"), rest) if typed else op.get("text")
        if not isinstance(payload, str) or not payload.strip():
            raise ApplyError(f"missing payload at {op['path']}")
        check_balanced(op["path"], payload)
        replace_decl(out, name, insert_at(decl_text(out[symbol_table(out)[name]], name), rest, payload, op))
    return out


SINGLE_NODE = {"params": re.compile(r"\w+\s*:\s*[\w<>, ]+"), "variants": re.compile(r"\w+(\(.*\))?"),
               "args": re.compile(r"[^,].*")}


def insert_at(decl: str, where: str, payload: str, op: dict) -> str:
    lines = decl.split("\n")
    kind = where.rsplit("/", 1)[-1]
    if kind in SINGLE_NODE and not SINGLE_NODE[kind].fullmatch(payload.strip()):
        raise ApplyError(f"malformed payload at {op['path']}: not a single {kind} node")
    if where == "variants":
        return decl.rstrip() + " | " + payload.strip()
    if where == "params":
        head = lines[0]
        close = head.rindex(")")
        lines[0] = head[:close] + ", " + payload.strip() + head[close:]
        return "\n".join(lines)
    if where == "arms":
        close = max(i for i, l in enumerate(lines) if l.strip() == "}" and i < len(lines) - 1)
        return "\n".join(lines[:close] + ["    " + payload.strip()] + lines[close:])
    if where == "body":
        stmts = body_statements(lines)
        after = op.get("after")
        if not isinstance(after, int) or not 0 <= after <= len(stmts):
            raise ApplyError(f"bad statement index {after}")
        at = 1 if after == 0 else stmts[after - 1][1] + 1
        return "\n".join(lines[:at] + reindent(payload) + lines[at:])
    m = re.fullmatch(r"call:(\w+)/args", where)
    if m:
        hits = [i for i, l in enumerate(lines) if re.search(rf"\b{m.group(1)}\(", l)]
        if len(hits) != 1:
            raise ApplyError(f"call {m.group(1)} not found once")
        line = lines[hits[0]]
        start = re.search(rf"\b{m.group(1)}\(", line).end()
        depth, j = 1, start
        while depth:
            depth += {"(": 1, ")": -1}.get(line[j], 0)
            j += 1
        lines[hits[0]] = line[:j - 1] + ", " + payload.strip() + line[j - 1:]
        return "\n".join(lines)
    raise ApplyError(f"unknown path /{where}")


def reindent(payload: str) -> list[str]:
    out, depth = [], 1
    for raw in payload.strip().split("\n"):
        s = raw.strip()
        if s.startswith("}"):
            depth -= 1
        out.append("  " * depth + s)
        depth += s.count("{") - s.count("}") + (1 if s.startswith("}") else 0)
    return out


def body_statements(lines: list[str]) -> list[tuple[int, int]]:
    """(first, last) line of each top-level statement in a function body."""
    out, i = [], 1
    while i < len(lines) - 1:
        if not lines[i].strip():
            i += 1
            continue
        depth, j = 0, i
        while True:
            depth += lines[j].count("{") - lines[j].count("}")
            if depth <= 0:
                break
            j += 1
        out.append((i, j))
        i = j + 1
    return out


# ---------- T renderer ----------

def render(node, where: str = "") -> str:
    if not isinstance(node, dict) or "kind" not in node:
        raise ApplyError(f"malformed node: {node}")
    try:
        return _RENDER[node["kind"]](node)
    except KeyError as e:
        raise ApplyError(f"unknown node kind or field {e} in {node.get('kind')}")
    except (TypeError, AttributeError) as e:
        raise ApplyError(f"malformed {node.get('kind')} node: {e}")


def _args(items):
    return ", ".join(f"{a['name']} = {render(a['value'])}" if isinstance(a, dict) and "name" in a and "value" in a
                     and "kind" not in a else render(a) for a in items)


_RENDER = {
    "Variant": lambda n: n["name"] + ("(" + ", ".join(f"{f['name']}: {f['type']}" for f in n["fields"]) + ")"
                                      if n.get("fields") else ""),
    "Param": lambda n: f"{n['name']}: {n['type']}",
    "If": lambda n: "if (" + render(n["cond"]) + ") {\n" + "\n".join(render(s) for s in n["then"]) + "\n}",
    "Return": lambda n: "return " + render(n["value"]),
    "Path": lambda n: ".".join(n["parts"]),
    "Ref": lambda n: n["name"],
    "Binary": lambda n: f"{render(n['left'])} {n['op']} {render(n['right'])}",
    "Ctor": lambda n: n["name"] + ("(" + _args(n["args"]) + ")" if n.get("args") else ""),
    "Call": lambda n: n["fn"] + "(" + ", ".join(render(a) for a in n["args"]) + ")",
    "Str": lambda n: json.dumps(n["value"]),
    "Int": lambda n: str(int(n["value"])),
    "Arm": lambda n: "case " + render(n["pattern"]) + " -> " + render(n["body"]) + ";",
    "CtorPattern": lambda n: n["name"] + ("(" + ", ".join(n["binds"]) + ")" if n.get("binds") else ""),
}


# ---------- scoring ----------

TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|\w+|\S')


def norm_line(line: str) -> str:
    return " ".join(TOKEN.findall(line))


def norm_block(text: str) -> str:
    return "\n".join(norm_line(l) for l in text.split("\n") if l.strip())


ARM = re.compile(r"case (\w+) \( ([\w ,]+) \) - > (.*)")


def canonical_arm(line: str) -> str:
    """Rename an arm's binders to _0, _1, ... so `case X(open)` and `case X(x)` compare equal.
    Lines are already token-normalized (space-separated), so binders are replaced as whole tokens."""
    m = ARM.fullmatch(line)
    if not m:
        return line
    binders = {b: f"_{i}" for i, b in enumerate(m.group(2).split(" , "))}
    body = " ".join(binders.get(t, t) for t in m.group(3).split(" "))
    return f"case {m.group(1)} ( {' , '.join(binders.values())} ) - > {body}"


def canonical(text: str) -> list[str]:
    """Normalized non-blank lines, with switch arms sorted so arm order does not matter."""
    lines = [norm_line(l) for l in text.split("\n") if l.strip()]
    out, arms = [], []
    for l in lines:
        if l.startswith("case "):
            arms.append(canonical_arm(l))
            continue
        out.extend(sorted(arms))
        arms = []
        out.append(l)
    return out + sorted(arms)


def score(original: dict[str, str], golden: dict[str, str], result: dict[str, str]) -> list[str]:
    problems = []
    for fname in golden:
        want = {n: canonical(decl_text(golden[fname], n)) for n, _, _ in declarations(golden[fname])}
        had = {n: canonical(decl_text(original[fname], n)) for n, _, _ in declarations(original[fname])}
        got = {n: canonical(decl_text(result[fname], n)) for n, _, _ in declarations(result[fname])}
        for name in sorted(set(want) | set(got) | set(had)):
            if name not in want and name in got:
                problems.append(f"incomplete: {name} not deleted")
            elif name in want and name not in got:
                problems.append(f"regression: {name} missing")
            elif name in want and " ".join(want[name]) != " ".join(got[name]):
                old = set(had.get(name, []))
                diff = list(difflib.ndiff(want[name], got[name]))
                lost = [d[2:] for d in diff if d.startswith("- ")]
                extra = [d[2:] for d in diff if d.startswith("+ ")]
                kinds = ({"regression" if l in old else "incomplete" for l in lost}
                         | {"incomplete" if l in old else "regression" for l in extra})
                for kind in sorted(kinds):
                    problems.append(f"{kind}: {name}")
    return problems


def extract_ops(sample: str) -> list:
    fenced = re.findall(r"```(?:json)?\s*\n(.*?)```", sample, re.S)
    for chunk in fenced + [sample]:
        start, end = chunk.find("["), chunk.rfind("]")
        if start != -1 and end > start:
            try:
                ops = json.loads(chunk[start:end + 1])
                if isinstance(ops, list):
                    return ops
            except json.JSONDecodeError:
                continue
    raise ApplyError("no JSON array in reply")


APPLY = {"L": apply_lines, "S": apply_symbols,
         "P": lambda f, o: apply_paths(f, o, typed=False), "T": lambda f, o: apply_paths(f, o, typed=True)}


def check_sample(fmt: str, original: dict[str, str], golden: dict[str, str], sample: str) -> dict:
    try:
        result = APPLY[fmt](original, extract_ops(sample))
    except ApplyError as e:
        return {"status": "apply_error", "problems": [str(e)]}
    except (KeyError, ValueError, TypeError) as e:
        return {"status": "apply_error", "problems": [f"malformed op: {e!r}"]}
    problems = score(original, golden, result)
    return {"status": "fail" if problems else "pass", "problems": problems}


def load_dir(d: Path) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(d.glob("*.nome"))}


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["score", "hashes"])
    p.add_argument("--format", choices=list(APPLY))
    p.add_argument("--fixture", type=Path, required=True)
    p.add_argument("--golden", type=Path)
    p.add_argument("samples", nargs="*", type=Path)
    a = p.parse_intermixed_args(argv[1:])
    original = load_dir(a.fixture)
    if a.command == "hashes":
        for name, f in symbol_table(original).items():
            print(f"{name} {f} {decl_hash(decl_text(original[f], name))}")
        return 0
    golden = load_dir(a.golden)
    for s in a.samples:
        r = check_sample(a.format, original, golden, s.read_text(encoding="utf-8"))
        print(json.dumps({"file": s.name, **r}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
