import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).parent))

from copilot_turn import run_copilot  # noqa: E402


class CopilotTurnTest(unittest.TestCase):
    def test_runs_read_only_with_model_and_writes_reply(self):
        runner = Mock(return_value=Mock(returncode=0, stdout="## Round 2 · X · copilot/m\n\nbody\n", stderr=""))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "turn.md"
            result = run_copilot("PROMPT", Path(tmp), "gemini-4-neon", out, runner=runner)
            self.assertTrue(result.ok)
            self.assertEqual(out.read_text(), "## Round 2 · X · copilot/m\n\nbody\n")
        cmd = runner.call_args.args[0]
        self.assertEqual(cmd[:3], ["copilot", "-p", "PROMPT"])
        for flag in ["-s", "--no-ask-user", "--no-color"]:
            self.assertIn(flag, cmd)
        self.assertEqual(cmd[cmd.index("--model") + 1], "gemini-4-neon")
        denied = [cmd[i + 1] for i, a in enumerate(cmd) if a == "--deny-tool"]
        self.assertEqual(denied, ["write", "shell"])

    def test_failure_and_empty_reply_and_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "t.md"
            bad = run_copilot("P", Path(tmp), "m", out, runner=Mock(return_value=Mock(returncode=1, stdout="", stderr="auth")))
            self.assertEqual((bad.ok, bad.error), (False, "exit code 1: auth"))
            empty = run_copilot("P", Path(tmp), "m", out, runner=Mock(return_value=Mock(returncode=0, stdout="  \n", stderr="")))
            self.assertEqual((empty.ok, empty.error), (False, "copilot returned no reply"))
            slow = run_copilot("P", Path(tmp), "m", out, runner=Mock(side_effect=subprocess.TimeoutExpired("copilot", 600)))
            self.assertEqual((slow.ok, slow.error), (False, "timeout after 600s"))


if __name__ == "__main__":
    unittest.main()
