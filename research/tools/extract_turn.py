"""Copy a sub-agent's final reply out of its Claude Code output transcript (JSONL) into a file, verbatim.

Usage: extract_turn.py <agent-output.jsonl> <turn-file>
Writes the text of the last assistant message and prints its word count. Nothing else is printed,
so the orchestrator's context stays small.
"""
import json
import sys


def last_assistant_text(lines) -> str:
    text = ""
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        message = event.get("message") or {}
        if event.get("type") != "assistant" or message.get("role") != "assistant":
            continue
        content = message.get("content")
        if isinstance(content, str):
            parts = [content]
        else:
            parts = []
            for c in content or []:
                if not isinstance(c, dict):
                    continue
                if c.get("type") == "text":
                    parts.append(c.get("text", ""))
                elif c.get("type") == "tool_use" and c.get("name") == "SubagentHandback":
                    parts.append((c.get("input") or {}).get("message", ""))
        joined = "".join(parts).strip()
        if joined:
            text = joined
    return text


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        text = last_assistant_text(f)
    if not text:
        print("no assistant text found", file=sys.stderr)
        return 1
    with open(argv[2], "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(len(text.split()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
