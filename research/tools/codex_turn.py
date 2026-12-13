"""Run one Codex turn, read-only, in a new or resumed session.

Usage: codex_turn.py --workdir DIR --out FILE [--resume SESSION_ID] < prompt
Prints the result as JSON: ok, session_id, text, tokens, error.
"""
import argparse
import dataclasses
import json
import subprocess
import sys
from pathlib import Path

TIMEOUT_SECONDS = 600


@dataclasses.dataclass(frozen=True)
class CodexResult:
    ok: bool
    session_id: str | None
    text: str
    tokens: int
    error: str | None


def _command(workdir: Path, session_id: str | None, out_file: Path) -> list[str]:
    if session_id:
        return ["codex", "exec", "resume", session_id, "--json", "-o", str(out_file), "-"]
    return ["codex", "exec", "--sandbox", "read-only", "--json", "-C", str(workdir), "-o", str(out_file), "-"]


def _parse_events(stdout: str) -> tuple[str | None, int]:
    session_id, tokens = None, 0
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "thread.started":
            session_id = event.get("thread_id")
        elif event.get("type") == "turn.completed":
            usage = event.get("usage") or {}
            tokens += usage.get("input_tokens", 0) + usage.get("output_tokens", 0)
    return session_id, tokens


def run_codex(prompt: str, workdir: Path, session_id: str | None, out_file: Path,
              runner=subprocess.run) -> CodexResult:
    try:
        proc = runner(_command(workdir, session_id, out_file), input=prompt, capture_output=True,
                      text=True, timeout=TIMEOUT_SECONDS, cwd=str(workdir))
    except subprocess.TimeoutExpired:
        return CodexResult(False, session_id, "", 0, f"timeout after {TIMEOUT_SECONDS}s")
    if proc.returncode != 0:
        return CodexResult(False, session_id, "", 0, f"exit code {proc.returncode}: {proc.stderr.strip()}")
    parsed_id, tokens = _parse_events(proc.stdout)
    text = out_file.read_text(encoding="utf-8") if out_file.exists() else ""
    if not text.strip():
        return CodexResult(False, parsed_id or session_id, "", tokens, "codex returned no final message")
    return CodexResult(True, parsed_id or session_id, text, tokens, None)


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Run one read-only Codex turn.")
    p.add_argument("--workdir", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--resume")
    a = p.parse_args(argv[1:])
    result = run_codex(sys.stdin.read(), a.workdir, a.resume, a.out)
    print(json.dumps(dataclasses.asdict(result)))
    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
