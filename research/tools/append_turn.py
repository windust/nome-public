"""The single writer for a spike discussion: appends a turn to discussion.md and logs it in sessions.json.

Usage:
  append_turn.py <spike_dir> <turn_file> --round N --persona P --runner R --model M
                 --tokens T --seconds S [--attempt A] [--violations "a;b"] [--note TEXT]
  append_turn.py --total <spike_dir>
"""
import argparse
import json
import sys
from pathlib import Path


def _load_sessions(spike_dir: Path) -> dict:
    path = spike_dir / "sessions.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"turns": []}


def append_turn(spike_dir: Path, turn_text: str, record: dict, note: str | None = None) -> None:
    spike_dir.mkdir(parents=True, exist_ok=True)
    block = f"\n> {note}\n\n{turn_text.strip()}\n" if note else f"\n{turn_text.strip()}\n"
    with open(spike_dir / "discussion.md", "a", encoding="utf-8") as f:
        f.write(block)
    sessions = _load_sessions(spike_dir)
    sessions["turns"].append(record)
    (spike_dir / "sessions.json").write_text(json.dumps(sessions, indent=2) + "\n", encoding="utf-8")


def total_tokens(spike_dir: Path) -> int:
    return sum(t.get("tokens", 0) for t in _load_sessions(spike_dir)["turns"])


def failure_turn(round_no: int, persona: str, runner_model: str, reason: str) -> str:
    return f"## Round {round_no} · {persona} · {runner_model}\n\n**Turn failed:** {reason} [Evidence: orchestrator log]\n"


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] == "--total":
        print(total_tokens(Path(argv[2])))
        return 0
    p = argparse.ArgumentParser(description="Append one turn to a spike discussion.")
    p.add_argument("spike_dir", type=Path)
    p.add_argument("turn_file", type=Path)
    p.add_argument("--round", type=int, required=True)
    p.add_argument("--persona", required=True)
    p.add_argument("--runner", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--tokens", type=int, required=True)
    p.add_argument("--seconds", type=float, required=True)
    p.add_argument("--attempt", type=int, default=1)
    p.add_argument("--violations", default="")
    p.add_argument("--note")
    a = p.parse_args(argv[1:])
    record = {"round": a.round, "persona": a.persona, "runner": a.runner, "model": a.model,
              "tokens": a.tokens, "seconds": a.seconds, "attempt": a.attempt,
              "violations": [v for v in a.violations.split(";") if v]}
    append_turn(a.spike_dir, a.turn_file.read_text(encoding="utf-8"), record, a.note)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
