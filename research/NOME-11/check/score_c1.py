"""Score NOME-11 check c1: rename only the 5-argument AppointmentService.book to bookWithLength.

Three answer forms, one per variant:
  F  fragment edits: a JSON array of {"file", "old", "new"}. Each `old` must occur exactly once
     in its file. On replay, an entry whose `old` is absent and whose `new` is present is skipped.
  R  one OpenRewrite ChangeMethodName call: {"methodPattern", "newName"}, run by the harness in
     rewrite-harness/ (JDK 21).
  M  whole-method replacements after a callers read: a JSON array of
     {"file", "declaration", "text"}. `declaration` is the method's first line as it appears;
     the tool replaces that method (to its closing brace) with `text`, re-indented.

A sample passes when the answer applies, every file equals the gold tree (whitespace-insensitive),
javac compiles it, the fixture test prints "ok", and applying the same answer again changes
nothing. Usage: python3 score_c1.py <F|R|M> <sample.md>...  (prints one JSON line per sample)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixture"
GOLD = HERE / "gold"
HARNESS = HERE / "rewrite-harness" / "build" / "install" / "rewrite-harness" / "bin" / "rewrite-harness"
JDK21 = Path.home() / ".sdkman" / "candidates" / "java" / "21.0.9-tem"


class ApplyError(Exception):
    pass


def read_tree(root: Path) -> dict[str, str]:
    return {str(p.relative_to(root)): p.read_text(encoding="utf-8")
            for p in sorted(root.rglob("*.java"))}


def write_tree(tree: dict[str, str], root: Path) -> None:
    for rel, text in tree.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


def extract_json(sample: str):
    """The first JSON array or object in the sample, fences allowed."""
    fenced = re.search(r"```(?:json)?\s*\n(.*?)```", sample, re.S)
    text = fenced.group(1) if fenced else sample
    starts = [i for i in (text.find("["), text.find("{")) if i >= 0]
    if not starts:
        raise ApplyError("no JSON in answer")
    decoder = json.JSONDecoder()
    try:
        value, _ = decoder.raw_decode(text[min(starts):])
    except json.JSONDecodeError as e:
        raise ApplyError(f"invalid JSON: {e}") from e
    return value


def resolve_file(tree: dict[str, str], name: str) -> str:
    name = name.strip().lstrip("./")
    if name in tree:
        return name
    matches = [k for k in tree if k.endswith("/" + name) or Path(k).name == Path(name).name]
    if len(matches) != 1:
        raise ApplyError(f"unknown or ambiguous file {name!r}")
    return matches[0]


def apply_fragments(tree: dict[str, str], entries) -> dict[str, str]:
    if isinstance(entries, dict):
        entries = [entries]
    out = dict(tree)
    for e in entries:
        try:
            rel = resolve_file(out, e["file"])
            old, new = e["old"], e["new"]
        except (KeyError, TypeError) as err:
            raise ApplyError(f"bad fragment entry: {err}") from err
        count = out[rel].count(old) if old else 0
        if count == 1:
            out[rel] = out[rel].replace(old, new, 1)
        elif count == 0 and new and out[rel].count(new) >= 1:
            continue  # already applied
        else:
            raise ApplyError(f"`old` occurs {count} times in {rel}")
    return out


def _method_span(lines: list[str], start: int) -> int:
    """Index of the line holding the brace that closes the method starting at `start`."""
    depth, opened = 0, False
    for i in range(start, len(lines)):
        code = re.sub(r'"(\\.|[^"\\])*"', '""', lines[i].split("//")[0])
        for ch in code:
            if ch == "{":
                depth += 1
                opened = True
            elif ch == "}":
                depth -= 1
                if opened and depth == 0:
                    return i
    raise ApplyError("method has no closing brace")


def _reindent(text: str, indent: str) -> list[str]:
    raw = text.strip("\n").split("\n")
    widths = [len(l) - len(l.lstrip()) for l in raw[1:] if l.strip()]
    # The first line is often given without its indentation; dedent the rest by their minimum
    # less one level, so the body keeps its nesting relative to the declaration.
    body_min = min(widths) if widths else 0
    closing = raw[-1] if len(raw) > 1 else ""
    base = len(closing) - len(closing.lstrip()) if closing.strip() == "}" else max(body_min - 4, 0)
    out = [indent + raw[0].strip()]
    for l in raw[1:]:
        out.append(indent + l[min(base, len(l) - len(l.lstrip())):] if l.strip() else "")
    return out


def apply_methods(tree: dict[str, str], entries) -> dict[str, str]:
    if isinstance(entries, dict):
        entries = [entries]
    out = dict(tree)
    for e in entries:
        try:
            rel = resolve_file(out, e["file"])
            decl, text = e["declaration"].strip(), e["text"]
        except (KeyError, TypeError, AttributeError) as err:
            raise ApplyError(f"bad method entry: {err}") from err
        lines = out[rel].split("\n")
        hits = [i for i, l in enumerate(lines) if l.strip() == decl]
        if len(hits) != 1:
            if not hits and normalize(text) in normalize(out[rel]):
                continue  # already applied
            raise ApplyError(f"declaration occurs {len(hits)} times in {rel}: {decl!r}")
        start = hits[0]
        end = _method_span(lines, start)
        indent = lines[start][: len(lines[start]) - len(lines[start].lstrip())]
        lines[start:end + 1] = _reindent(text, indent)
        out[rel] = "\n".join(lines)
    return out


def apply_rename(tree: dict[str, str], call) -> dict[str, str]:
    if isinstance(call, list) and len(call) == 1:
        call = call[0]
    try:
        pattern, new_name = call["methodPattern"], call["newName"]
    except (KeyError, TypeError) as err:
        raise ApplyError(f"bad rename call: {err}") from err
    with tempfile.TemporaryDirectory() as tmp:
        src, out = Path(tmp, "src"), Path(tmp, "out")
        write_tree(tree, src)
        yml = Path(tmp, "r.yml")
        yml.write_text(
            "type: specs.openrewrite.org/v1beta/recipe\nname: c1.Rename\ndisplayName: c1\n"
            "recipeList:\n  - org.openrewrite.java.ChangeMethodName:\n"
            f"      methodPattern: {json.dumps(pattern)}\n      newMethodName: {json.dumps(new_name)}\n",
            encoding="utf-8")
        env = dict(os.environ, JAVA_HOME=str(JDK21))
        r = subprocess.run([str(HARNESS), str(yml), "c1.Rename", str(src), str(out)],
                           capture_output=True, text=True, env=env, timeout=300)
        if r.returncode != 0:
            raise ApplyError("recipe failed: " + r.stderr.strip().splitlines()[-1][:200])
        return read_tree(out)


APPLY = {"F": apply_fragments, "R": apply_rename, "M": apply_methods}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def compile_and_test(tree: dict[str, str]) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        src, cls = Path(tmp, "src"), Path(tmp, "cls")
        write_tree(tree, src)
        cls.mkdir()
        files = [str(p) for p in src.rglob("*.java")]
        r = subprocess.run(["javac", "-d", str(cls), *files], capture_output=True, text=True)
        if r.returncode != 0:
            return False, "javac: " + r.stderr.strip().splitlines()[0][:200]
        r = subprocess.run(["java", "-cp", str(cls), "office.AppointmentServiceTest"],
                           capture_output=True, text=True)
        ok = r.returncode == 0 and r.stdout.strip().endswith("ok")
        return ok, "" if ok else "test: " + (r.stderr or r.stdout).strip()[:200]


def wrong_targets(tree: dict[str, str]) -> list[str]:
    """Named failure classes, by comparing each file with the fixture and the gold tree."""
    gold, base = read_tree(GOLD), read_tree(FIXTURE)
    found = []
    joined = "\n".join(tree.values())
    if "bookWithLength(long clientId" in joined or "waitlist.bookWithLength" in joined \
            or "WaitlistService().bookWithLength" in joined:
        found.append("renamed WaitlistService.book")
    if "public long bookWithLength(long practiceId, long clientId, LocalDate date, LocalTime start)" in joined \
            or "appointments.bookWithLength(practiceId, clientId, date, start);" in joined \
            or "s.bookWithLength(1, 2, d, LocalTime.of(10, 0))" in joined:
        found.append("renamed the 4-argument overload")
    if 'println("bookWithLength(' in joined:
        found.append("changed the log string")
    if "use bookWithLength(" in joined or "long: bookWithLength(" in joined:
        found.append("changed a comment")
    for rel in gold:
        g, t = normalize(gold[rel]), normalize(tree.get(rel, ""))
        if g != t and t == normalize(base[rel]) and g != normalize(base[rel]):
            found.append(f"missed {Path(rel).name}")
    return found


def score(variant: str, sample: str) -> dict:
    result = {"applies": False, "matches_gold": False, "byte_exact": False, "compiles_and_tests": False,
              "replay_clean": False, "wrong_targets": [], "error": None}
    apply = APPLY[variant]
    base = read_tree(FIXTURE)
    try:
        answer = extract_json(sample)
        after = apply(base, answer)
    except ApplyError as e:
        result["error"] = str(e)
        result["pass"] = False
        return result
    result["applies"] = True
    gold = read_tree(GOLD)
    result["matches_gold"] = all(normalize(after.get(k, "")) == normalize(v) for k, v in gold.items()) \
        and set(after) == set(gold)
    result["byte_exact"] = after == gold
    result["compiles_and_tests"], why = compile_and_test(after)
    if why:
        result["error"] = why
    try:
        result["replay_clean"] = apply(after, answer) == after
    except ApplyError as e:
        result["replay_error"] = str(e)
    result["wrong_targets"] = wrong_targets(after)
    result["pass"] = all(result[k] for k in ("matches_gold", "compiles_and_tests", "replay_clean"))
    return result


def main(argv: list[str]) -> int:
    variant = argv[1]
    for path in argv[2:]:
        r = score(variant, Path(path).read_text(encoding="utf-8"))
        print(json.dumps({"check": "c1", "variant": variant, "sample": Path(path).name, **r}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
