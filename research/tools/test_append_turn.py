import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from append_turn import append_turn, failure_turn, total_tokens  # noqa: E402
from check_turn import check_turn  # noqa: E402


def rec(tokens=0):
    return {"round": 1, "persona": "A", "runner": "claude", "model": "opus",
            "tokens": tokens, "seconds": 1.0, "attempt": 1, "violations": []}


class AppendTurnTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.d = Path(self._tmp.name) / "NOME-X"

    def tearDown(self):
        self._tmp.cleanup()

    def test_first_append_creates_files(self):
        append_turn(self.d, "## Round 1 · A · claude/opus\nx", rec(tokens=10))
        self.assertTrue((self.d / "discussion.md").exists())
        turns = json.loads((self.d / "sessions.json").read_text())["turns"]
        self.assertEqual(turns[0]["tokens"], 10)

    def test_appends_never_rewrite(self):
        append_turn(self.d, "first", rec())
        append_turn(self.d, "second", rec())
        text = (self.d / "discussion.md").read_text()
        self.assertLess(text.index("first"), text.index("second"))

    def test_note_precedes_turn(self):
        append_turn(self.d, "turn", rec(), note="re-prompted: missing claim tags")
        self.assertIn("> re-prompted: missing claim tags\n\nturn", (self.d / "discussion.md").read_text())

    def test_total_tokens(self):
        append_turn(self.d, "a", rec(tokens=1_500_000))
        append_turn(self.d, "b", rec(tokens=600_000))
        self.assertEqual(total_tokens(self.d), 2_100_000)

    def test_append_failure_turn(self):
        t = failure_turn(2, "Independent reviewer", "codex/default", "exit code 1")
        self.assertEqual(check_turn(t, "researcher"), [])
        self.assertIn("**Turn failed:** exit code 1 [Evidence: orchestrator log]", t)


if __name__ == "__main__":
    unittest.main()
