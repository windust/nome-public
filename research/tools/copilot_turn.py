"""Run one GitHub Copilot CLI turn, read-only, with a chosen model.

Usage: copilot_turn.py --workdir DIR --model MODEL --out FILE < prompt
Prints the result as JSON: ok, text, error. Copilot bills premium requests rather than
reporting tokens, so no token count is returned. The CLI may read files in DIR but cannot
write files or run shell commands (both tools are denied).
"""
import argparse
import dataclasses
import json
import subprocess
import sys
from pathlib import Path

TIMEOUT_SECONDS = 600


@dataclasses.dataclass(frozen=True)
class CopilotResult:
    ok: bool
    text: str
    error: str | None


def _command(prompt: str, model: str) -> list[str]:
    return ["copilot", "-p", prompt, "-s", "--no-ask-user", "--no-color", "--model", model,
            "--deny-tool", "write", "--deny-tool", "shell"]


def run_copilot(prompt: str, workdir: Path, model: str, out_file: Path, runner=subprocess.run) -> CopilotResult:
    try:
        proc = runner(_command(prompt, model), capture_output=True, text=True,
                      timeout=TIMEOUT_SECONDS, cwd=str(workdir))
    except subprocess.TimeoutExpired:
        return CopilotResult(False, "", f"timeout after {TIMEOUT_SECONDS}s")
    if proc.returncode != 0:
        return CopilotResult(False, "", f"exit code {proc.returncode}: {proc.stderr.strip()}")
    if not proc.stdout.strip():
        return CopilotResult(False, "", "copilot returned no reply")
    out_file.write_text(proc.stdout, encoding="utf-8")
    return CopilotResult(True, proc.stdout, None)


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Run one read-only Copilot CLI turn.")
    p.add_argument("--workdir", type=Path, required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv[1:])
    result = run_copilot(sys.stdin.read(), a.workdir, a.model, a.out)
    print(json.dumps(dataclasses.asdict(result)))
    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
