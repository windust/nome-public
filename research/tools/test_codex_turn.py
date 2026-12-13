import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).parent))

from codex_turn import run_codex  # noqa: E402

TURN = "## Round 1 · Independent reviewer · codex/default\n[Opinion] x"


def fake(stdout, code, stderr="", out_file=None, text=TURN):
    def run(args, **kwargs):
        if code == 0 and out_file is not None:
            out_file.write_text(text)
        return subprocess.CompletedProcess(args, code, stdout=stdout, stderr=stderr)
    return Mock(side_effect=run)


class CodexTurnTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.wd = Path(self._tmp.name)
        self.out = self.wd / "out.md"

    def tearDown(self):
        self._tmp.cleanup()

    def test_new_session_builds_read_only_command(self):
        runner = fake("", 0, out_file=self.out)
        run_codex("p", self.wd, None, self.out, runner=runner)
        self.assertEqual(runner.call_args.args[0][:4], ["codex", "exec", "--sandbox", "read-only"])
        self.assertEqual(runner.call_args.kwargs["input"], "p")

    def test_resume_builds_resume_command(self):
        runner = fake("", 0, out_file=self.out)
        run_codex("p", self.wd, "abc-123", self.out, runner=runner)
        self.assertEqual(runner.call_args.args[0][:4], ["codex", "exec", "resume", "abc-123"])

    def test_parses_session_id_and_tokens(self):
        stdout = ('{"type":"thread.started","thread_id":"t-1"}\n'
                  '{"type":"turn.completed","usage":{"input_tokens":100,"output_tokens":20}}\n')
        r = run_codex("p", self.wd, None, self.out, runner=fake(stdout, 0, out_file=self.out))
        self.assertEqual((r.ok, r.session_id, r.tokens, r.text), (True, "t-1", 120, TURN))

    def test_codex_nonzero_exit_returns_failure(self):
        r = run_codex("p", self.wd, None, self.out, runner=fake("", 1, stderr="boom"))
        self.assertEqual((r.ok, r.error), (False, "exit code 1: boom"))

    def test_resume_failure_is_reported(self):
        r = run_codex("p", self.wd, "stale-id", self.out, runner=fake("", 1, stderr="session not found"))
        self.assertFalse(r.ok)
        self.assertIn("session not found", r.error)

    def test_timeout_is_reported(self):
        runner = Mock(side_effect=subprocess.TimeoutExpired("codex", 600))
        r = run_codex("p", self.wd, None, self.out, runner=runner)
        self.assertEqual((r.ok, r.error), (False, "timeout after 600s"))


if __name__ == "__main__":
    unittest.main()
