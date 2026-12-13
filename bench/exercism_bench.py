"""Exercism bench: local models write Nome (sketch 0) solutions; the nome CLI grades them.

Usage:
  python3 bench/exercism_bench.py --models laptop/gemma4:e4b-it-qat[,endpoint/model...]
      [--exercises hello-world,reverse-string,leap,raindrops,difference-of-squares,hamming]
      [--n 3] [--out bench/runs/<timestamp>]

Each sample gets the sketch 0 reference, the exercise instructions, the required signatures, and
the exact error messages the tests expect. Results: <out>/<model-slug>/<exercise>-<i>.nome and
.json, plus summary.json and summary.md (model x exercise pass counts and status breakdown).
Prerequisite: `cd toolchain && ./gradlew installDist`.
"""
import argparse
import collections
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "research" / "tools"))

from subject_check import generate_samples, load_endpoints, model_slug, resolve  # noqa: E402

TOOLCHAIN = REPO / "toolchain"
NOME = TOOLCHAIN / "build" / "install" / "nome" / "bin" / "nome"
REFERENCE = TOOLCHAIN / "docs" / "sketch0-reference.md"
REFERENCES = {"sketch0": REFERENCE, "sketch0-infer": TOOLCHAIN / "docs" / "sketch0-infer-reference.md",
              "rev1": TOOLCHAIN / "docs" / "rev1-reference.md"}
SPECS = TOOLCHAIN / "vendor" / "problem-specifications" / "exercises"
BINDINGS = TOOLCHAIN / "src" / "main" / "resources" / "exercism" / "bindings"
STARTERS = ["hello-world", "reverse-string", "leap", "raindrops", "difference-of-squares", "hamming"]
FENCE = re.compile(r"```[a-zA-Z0-9_-]*\n(.*?)```", re.DOTALL)


def signature_lines(binding: dict) -> list[str]:
    lines = [f"module {binding['module']}"]
    for name, fn in binding["functions"].items():
        params = ", ".join(f"{p['name']}: {p['type']}" for p in fn["params"])
        lines.append(f"fn {name}({params}): {fn['returns']}")
    return lines


def build_prompt(reference: str, description: str, binding: dict, errors: list[str]) -> str:
    parts = [reference.strip(), "---", "Exercise:", description.strip(), "---",
             "Write the solution as one Nome sketch 0 file with exactly this module and these functions:",
             "\n".join(signature_lines(binding))]
    if errors:
        parts.append("Invalid inputs must stop with fail(...) using exactly these messages:\n"
                     + "\n".join(f'fail("{e}")' for e in errors))
    parts.append("Reply with only the Nome code.")
    return "\n\n".join(parts) + "\n"


def build_repair_prompt(prompt: str, code: str, diagnostics: list[dict]) -> str:
    errors = "\n".join(f"{d.get('line')}:{d.get('column')}: {d.get('message')}" for d in diagnostics)
    return (f"{prompt}\n---\n\nYour previous solution:\n\n```\n{code}```\n\n"
            f"The Nome compiler reported:\n\n{errors}\n\nReply with only the corrected Nome code.\n")


def extract_code(reply: str) -> str:
    match = FENCE.search(reply)
    code = match.group(1) if match else reply
    return code.strip("\n") + "\n"


def _flat_cases(node) -> list[dict]:
    cases = []
    for case in node.get("cases", []):
        cases.extend(_flat_cases(case) if "cases" in case else [case])
    return cases


def error_messages(canonical: dict) -> list[str]:
    """Distinct expected error messages, ignoring cases that a later case reimplements."""
    cases = _flat_cases(canonical)
    replaced = {c["reimplements"] for c in cases if "reimplements" in c}
    found = []
    for case in cases:
        expected = case.get("expected")
        if case.get("uuid") in replaced or not isinstance(expected, dict):
            continue
        if isinstance(expected.get("error"), str) and expected["error"] not in found:
            found.append(expected["error"])
    return found


def load_inputs(exercise: str) -> tuple[str, dict, list[str]]:
    folder = SPECS / exercise
    description_file = next((folder / f for f in ("instructions.md", "description.md") if (folder / f).exists()))
    canonical = json.loads((folder / "canonical-data.json").read_text(encoding="utf-8"))
    binding = json.loads((BINDINGS / f"{exercise}.json").read_text(encoding="utf-8"))
    return description_file.read_text(encoding="utf-8"), binding, error_messages(canonical)


def grade(nome: Path, exercise: str, solution: Path, grammar: str = "sketch0", runner=subprocess.run) -> dict:
    proc = runner([str(nome), "exercism", "run", exercise, str(solution), "--specs", str(SPECS),
                   f"--grammar={grammar}"],
                  capture_output=True, text=True, timeout=300)
    try:
        return json.loads(proc.stdout)
    except (json.JSONDecodeError, TypeError):
        return {"status": "harness_error", "cases": [], "diagnostics": [],
                "error": f"exit {proc.returncode}: {proc.stderr.strip()[:500]}"}


def run_bench(models: list[str], exercises: list[str], n: int, out: Path,
              generate, grader, load_inputs=load_inputs, repair: bool = False,
              reference_file: Path = REFERENCE) -> dict:
    """Generate n samples per exercise and grade them. With repair, each parse or compile failure
    gets one more attempt with the compiler's diagnostics; its result is counted under 'final:'."""
    reference = reference_file.read_text(encoding="utf-8") if reference_file.exists() else ""
    summary: dict = {}
    for model_ref in models:
        summary[model_ref] = {}
        model_dir = out / model_slug(model_ref)
        model_dir.mkdir(parents=True, exist_ok=True)
        for exercise in exercises:
            description, binding, errors = load_inputs(exercise)
            prompt = build_prompt(reference, description, binding, errors)
            (model_dir / f"{exercise}.prompt.md").write_text(prompt, encoding="utf-8")
            counts = collections.Counter()
            for i, sample in enumerate(generate(model_ref, prompt, n), start=1):
                if not sample.ok:
                    counts["generation_failed"] += 1
                    (model_dir / f"{exercise}-{i}.json").write_text(json.dumps({"status": "generation_failed", "error": sample.error}))
                    continue
                solution = model_dir / f"{exercise}-{i}.nome"
                solution.write_text(extract_code(sample.text), encoding="utf-8")
                result = grader(exercise, solution)
                counts[result["status"]] += 1
                (model_dir / f"{exercise}-{i}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
                if repair:
                    final = result
                    if result["status"] in ("parse_error", "compile_error"):
                        final = _repair(model_ref, prompt, solution, result, generate, grader, exercise)
                    counts["final:" + final["status"]] += 1
            summary[model_ref][exercise] = dict(counts)
    write_summary(summary, n, out, repair)
    return summary


def _repair(model_ref, prompt, solution, result, generate, grader, exercise) -> dict:
    repair_prompt = build_repair_prompt(prompt, solution.read_text(encoding="utf-8"), result.get("diagnostics", []))
    sample = generate(model_ref, repair_prompt, 1)[0]
    stem = solution.with_suffix("")
    if not sample.ok:
        final = {"status": "generation_failed", "error": sample.error}
    else:
        repaired = stem.with_name(stem.name + ".repair.nome")
        repaired.write_text(extract_code(sample.text), encoding="utf-8")
        final = grader(exercise, repaired)
    stem.with_name(stem.name + ".repair.json").write_text(json.dumps(final, indent=2), encoding="utf-8")
    return final


def write_summary(summary: dict, n: int, out: Path, repair: bool = False) -> None:
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    extra = " After repair |" if repair else ""
    rows = [f"| Model | Exercise | Passed |{extra} Status breakdown |", "|---|---|---|" + ("---|" if repair else "") + "---|"]
    for model_ref, by_exercise in summary.items():
        for exercise, counts in by_exercise.items():
            first = {k: v for k, v in counts.items() if not k.startswith("final:")}
            breakdown = ", ".join(f"{k} {v}" for k, v in sorted(first.items()))
            after = f" {counts.get('final:passed', 0)}/{n} |" if repair else ""
            rows.append(f"| {model_ref} | {exercise} | {counts.get('passed', 0)}/{n} |{after} {breakdown} |")
    (out / "summary.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Grade local-model Nome solutions with the nome CLI.")
    p.add_argument("--models", required=True)
    p.add_argument("--exercises", default=",".join(STARTERS))
    p.add_argument("--n", type=int, default=3)
    p.add_argument("--out", type=Path)
    p.add_argument("--grammar", default="sketch0", choices=sorted(REFERENCES), help="grammar variant (default: sketch0, the NOME-10 baseline)")
    p.add_argument("--repair", action="store_true", help="one repair round for parse/compile failures")
    p.add_argument("--endpoints", type=Path, default=REPO / "research" / "endpoints.json")
    a = p.parse_args(argv[1:])
    if not NOME.exists():
        raise SystemExit(f"{NOME} not found; run: cd toolchain && ./gradlew installDist")
    out = a.out or REPO / "bench" / "runs" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    endpoints = load_endpoints(a.endpoints)

    def generate(model_ref, prompt, n):
        endpoint, model = resolve(model_ref, endpoints)
        return generate_samples(endpoint, model, prompt, n)

    summary = run_bench([m.strip() for m in a.models.split(",") if m.strip()],
                        [e.strip() for e in a.exercises.split(",") if e.strip()], a.n, out,
                        generate=generate, grader=lambda ex, sol: grade(NOME, ex, sol, grammar=a.grammar),
                        repair=a.repair, reference_file=REFERENCES[a.grammar])
    print((out / "summary.md").read_text(encoding="utf-8"))
    print(f"results: {out}")
    return 0 if summary else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
