import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from extract_turn import last_assistant_text  # noqa: E402


def line(kind, content):
    return json.dumps({"type": kind, "message": {"role": kind, "content": content}})


class ExtractTurnTest(unittest.TestCase):
    def test_takes_last_assistant_text(self):
        lines = [line("assistant", [{"type": "text", "text": "thinking aloud"}]),
                 line("user", "tool result"),
                 line("assistant", [{"type": "tool_use", "name": "Read"}]),
                 line("assistant", [{"type": "text", "text": "## Round 2 · X · claude/opus\nfinal"}])]
        self.assertEqual(last_assistant_text(lines), "## Round 2 · X · claude/opus\nfinal")

    def test_ignores_bad_lines_and_tool_only_messages(self):
        lines = ["not json", line("assistant", [{"type": "text", "text": "turn"}]),
                 line("assistant", [{"type": "tool_use", "name": "Grep"}])]
        self.assertEqual(last_assistant_text(lines), "turn")

    def test_reads_subagent_handback_message(self):
        lines = [line("assistant", [{"type": "text", "text": "draft"}]),
                 line("assistant", [{"type": "tool_use", "name": "SubagentHandback",
                                     "input": {"message": "## Round 2 · Minimalist · claude/sonnet\nB"}}])]
        self.assertEqual(last_assistant_text(lines), "## Round 2 · Minimalist · claude/sonnet\nB")

    def test_empty_when_no_text(self):
        self.assertEqual(last_assistant_text([line("user", "x")]), "")


if __name__ == "__main__":
    unittest.main()
