"""Score every NOME-2 round 4 sample and write evidence/scores.json plus a Markdown table.

Usage: score_all.py   (run from anywhere; paths are relative to this file)
"""
import json
from collections import Counter
from pathlib import Path

from edit_check import check_sample, load_dir

HERE = Path(__file__).parent
EVIDENCE = HERE.parent / "evidence"
MODEL = "laptop_gemma4_e4b-it-qat"

# check id -> (fixture dir, golden dir, {variant: edit format})
CHECKS = {
    "c1": ("fixture", "golden", {"L": "L", "S": "S", "P": "P", "T": "T"}),
    "c2": ("fixture-stale", "golden-stale", {"S-FRESH": "S", "S-BARE": "S", "P-BARE": "P"}),
    "c3": ("fixture-long", "golden-long", {"S": "S", "P": "P"}),
}


def failure_class(result: dict) -> str:
    if result["status"] == "pass":
        return "pass"
    if result["status"] == "apply_error":
        return "rejected: " + result["problems"][0].split(":")[0].split(" for ")[0].split(" at ")[0]
    kinds = {p.split(":")[0] for p in result["problems"]}
    return "regression" if "regression" in kinds else "incomplete"


def main() -> None:
    scores, rows = {}, []
    for check, (fixture, golden, variants) in CHECKS.items():
        original, want = load_dir(HERE / fixture), load_dir(HERE / golden)
        for variant, fmt in variants.items():
            files = sorted((EVIDENCE / check / MODEL).glob(f"{variant}-*.md"),
                           key=lambda p: int(p.stem.rsplit("-", 1)[1]))
            results = {f.name: check_sample(fmt, original, want, f.read_text(encoding="utf-8")) for f in files}
            scores[f"{check}/{variant}"] = results
            classes = Counter(failure_class(r) for r in results.values())
            passed = classes.pop("pass", 0)
            detail = ", ".join(f"{c} {n}" for c, n in classes.most_common())
            rows.append(f"| {check} | {variant} | {passed}/{len(files)} | {detail or '-'} |")
    (EVIDENCE / "scores.json").write_text(json.dumps(scores, indent=1) + "\n", encoding="utf-8")
    table = "| Check | Variant | Pass | Failures |\n|---|---|---|---|\n" + "\n".join(rows) + "\n"
    (EVIDENCE / "scores.md").write_text(table, encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
