import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).parent))

from exercism_bench import build_prompt, build_repair_prompt, error_messages, extract_code, grade, run_bench, signature_lines  # noqa: E402

BINDING = {"module": "Hamming", "functions": {"distance": {
    "params": [{"name": "strand1", "type": "String"}, {"name": "strand2", "type": "String"}], "returns": "Int"}}}


class ExercismBenchTest(unittest.TestCase):
    def test_signature_lines(self):
        self.assertEqual(signature_lines(BINDING), ["module Hamming", "fn distance(strand1: String, strand2: String): Int"])

    def test_extract_code_prefers_fenced_block(self):
        self.assertEqual(extract_code("Here:\n```nome\nmodule A\n```\nthanks"), "module A\n")
        self.assertEqual(extract_code("module A\nfn f(): Int {\n  return 1\n}"), "module A\nfn f(): Int {\n  return 1\n}\n")

    def test_prompt_contains_reference_signature_errors_and_description(self):
        p = build_prompt("REF", "Count differences.", BINDING, ["strands must be of equal length"])
        for part in ["REF", "Count differences.", "fn distance(strand1: String, strand2: String): Int",
                     'fail("strands must be of equal length")', "only the Nome code"]:
            self.assertIn(part, p)

    def test_error_messages_skip_reimplemented_cases(self):
        canonical = {"cases": [
            {"uuid": "old", "expected": {"error": "left and right strands must be of equal length"}},
            {"uuid": "new", "reimplements": "old", "expected": {"error": "strands must be of equal length"}},
            {"description": "group", "cases": [{"uuid": "g1", "expected": {"error": "strands must be of equal length"}}]},
            {"uuid": "ok", "expected": 3}]}
        self.assertEqual(error_messages(canonical), ["strands must be of equal length"])

    def test_real_hamming_errors(self):
        from exercism_bench import load_inputs
        self.assertEqual(load_inputs("hamming")[2], ["strands must be of equal length"])

    def test_grade_reads_cli_json(self):
        runner = Mock(return_value=Mock(returncode=0, stdout='{"status":"passed","cases":[{"outcome":"passed"}]}', stderr=""))
        self.assertEqual(grade(Path("nome"), "hamming", Path("s.nome"), runner=runner)["status"], "passed")

    def test_grade_passes_grammar(self):
        runner = Mock(return_value=Mock(returncode=0, stdout='{"status":"passed","cases":[]}', stderr=""))
        grade(Path("nome"), "leap", Path("s.nome"), grammar="sketch0-infer", runner=runner)
        self.assertIn("--grammar=sketch0-infer", runner.call_args.args[0])

    def test_repair_prompt_carries_code_and_diagnostics(self):
        p = build_repair_prompt("ORIGINAL", "let n = 1\n", [{"line": 3, "column": 3, "message": "let n needs a type"}])
        for part in ["ORIGINAL", "let n = 1", "3:3: let n needs a type", "only the corrected Nome code"]:
            self.assertIn(part, p)

    def test_repair_round_regrades_only_compile_and_parse_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            ok = Mock(ok=True, text="module Hamming\n", error=None)
            generate = Mock(side_effect=[[ok, ok, ok], [ok]])
            grader = Mock(side_effect=[{"status": "parse_error", "cases": [], "diagnostics": [{"line": 1, "column": 1, "message": "m"}]},
                                       {"status": "passed", "cases": []},
                                       {"status": "failed", "cases": []},
                                       {"status": "passed", "cases": []}])
            summary = run_bench(["laptop/m"], ["hamming"], 3, out, generate=generate, grader=grader,
                                load_inputs=lambda ex: ("d", BINDING, []), repair=True)
            self.assertEqual(summary["laptop/m"]["hamming"],
                             {"parse_error": 1, "passed": 1, "failed": 1, "final:passed": 2, "final:failed": 1})
            self.assertEqual(generate.call_count, 2)
            self.assertTrue((out / "laptop_m" / "hamming-1.repair.nome").exists())
            self.assertIn("| laptop/m | hamming | 1/3 | 2/3 |", (out / "summary.md").read_text())

    def test_grade_reports_cli_crash(self):
        runner = Mock(return_value=Mock(returncode=2, stdout="", stderr="boom"))
        self.assertEqual(grade(Path("nome"), "hamming", Path("s.nome"), runner=runner),
                         {"status": "harness_error", "cases": [], "diagnostics": [], "error": "exit 2: boom"})

    def test_run_bench_writes_samples_and_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            sample = Mock(ok=True, text="```\nmodule Hamming\n```", error=None)
            generate = Mock(return_value=[sample, sample])
            grader = Mock(side_effect=[{"status": "passed", "cases": [{"outcome": "passed"}]},
                                       {"status": "parse_error", "cases": [], "diagnostics": [{"line": 1}]}])
            summary = run_bench(["laptop/m"], ["hamming"], 2, out, generate=generate, grader=grader,
                                load_inputs=lambda ex: ("desc", BINDING, []))
            self.assertEqual(summary["laptop/m"]["hamming"], {"passed": 1, "parse_error": 1})
            self.assertTrue((out / "laptop_m" / "hamming-1.nome").exists())
            self.assertIn("| laptop/m | hamming | 1/2 |", (out / "summary.md").read_text())
            self.assertEqual(json.loads((out / "summary.json").read_text())["laptop/m"]["hamming"]["passed"], 1)

    def test_failed_generation_is_counted_not_graded(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Mock(ok=False, text="", error="URLError: down")
            grader = Mock()
            summary = run_bench(["laptop/m"], ["hamming"], 1, Path(tmp), generate=Mock(return_value=[bad]),
                                grader=grader, load_inputs=lambda ex: ("d", BINDING, []))
            self.assertEqual(summary["laptop/m"]["hamming"], {"generation_failed": 1})
            grader.assert_not_called()


if __name__ == "__main__":
    unittest.main()
