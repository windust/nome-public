"""Score NOME-1 localization samples: the declarations a model says it must change.

A sample's answer is the set of names after its `TARGETS:` line. It is compared with the true
site set (exact match, recall, missed live sites, extra names, dead duplicates listed). An
unqualified name such as `validate` matches `Booking.validate`. `Booking.fn validate` is read as
`Booking.validate` (a gemma habit). Naming the requirement itself is reported in its own column and
does not count as an extra name: the discussion's criteria are about live sites and the dead copy.

Usage: score.py <evidence-dir> <checks.json>   (writes scores.json and scores.md beside it)
"""
import json
import re
import sys
from pathlib import Path

NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*")
MARKER = re.compile(r"TARGETS\s*:", re.IGNORECASE)
NOISE = {"fn", "TARGETS"}
REQUIREMENT = "requirement:booking.duration"
REQ_FORMS = re.compile(r"^(?:[A-Za-z_]+\.)?(?:requirement(?:[ .]+booking\.duration)?|booking\.duration|duration)$",
                       re.IGNORECASE)
KEYWORD = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\.fn[ .]+([A-Za-z_][A-Za-z0-9_]*)$")


def _normalize(entry: str) -> str | None:
    """Map one answer entry to a qualified name, the requirement token, or None."""
    entry = entry.strip()
    if REQ_FORMS.match(entry):
        return REQUIREMENT
    m = KEYWORD.match(entry)
    if m:
        return f"{m.group(1)}.{m.group(2)}"
    found = NAME.search(entry)
    while found and found.group(0) in NOISE:
        found = NAME.search(entry, found.end())
    return found.group(0) if found else None


def parse_targets(reply: str) -> set[str]:
    m = MARKER.search(reply)
    body = reply[m.end():] if m else reply
    names = set()
    for line in body.splitlines():
        line = line.strip().strip("`*").strip()
        if line.startswith("```"):
            continue
        line = re.sub(r"^(?:[-*+]|\d+[.)])\s+", "", line)
        for part in line.split(","):
            name = _normalize(part.replace("`", "").replace("*", ""))
            if name:
                names.add(name)
    return names


def _resolve(name: str, universe: set[str]) -> str:
    if name in universe:
        return name
    matches = [u for u in universe if u.split(".")[-1] == name.split(".")[-1]]
    return matches[0] if len(matches) == 1 else name


def score(answer: set[str], true_set: set[str], dead: set[str]) -> dict:
    universe = true_set | dead
    requirement = REQUIREMENT in answer
    got = {_resolve(n, universe) for n in answer if n != REQUIREMENT}
    hits = got & true_set
    return {
        "exact": got == true_set,
        "recall": len(hits) / len(true_set) if true_set else 1.0,
        "missed": sorted(true_set - got),
        "dead": sorted(got & dead),
        "extra": sorted(got - true_set - dead),
        "requirement": requirement,
        "answer": sorted(got),
    }


def main(evidence: Path, checks_file: Path) -> None:
    checks = json.loads(checks_file.read_text())
    results, lines = {}, ["| Check | Variant | Exact | Mean recall | Missed a live site | Listed dead copy | Extra names | Listed the requirement |",
                          "|---|---|---|---|---|---|---|---|"]
    for check_id, variants in checks.items():
        for variant, spec in variants.items():
            rows = []
            for f in sorted((evidence / check_id).glob(f"*/{variant}-*.md")):
                s = score(parse_targets(f.read_text()), set(spec["true"]), set(spec.get("dead", [])))
                s["file"] = str(f.relative_to(evidence.parent))
                rows.append(s)
            results[f"{check_id}/{variant}"] = rows
            n = len(rows)
            if n:
                lines.append(f"| {check_id} | {variant} | {sum(r['exact'] for r in rows)}/{n} | "
                             f"{sum(r['recall'] for r in rows) / n:.2f} | {sum(bool(r['missed']) for r in rows)}/{n} | "
                             f"{sum(bool(r['dead']) for r in rows)}/{n} | {sum(bool(r['extra']) for r in rows)}/{n} | "
                             f"{sum(r['requirement'] for r in rows)}/{n} |")
    (evidence / "scores.json").write_text(json.dumps(results, indent=2))
    (evidence / "scores.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
