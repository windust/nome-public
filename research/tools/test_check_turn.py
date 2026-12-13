import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from check_turn import check_turn  # noqa: E402

VALID = ("## Round 1 · Minimalist · claude/sonnet\n\n"
         "Braces are familiar [Opinion]. Go uses them [Evidence: https://go.dev/ref/spec].\n\n"
         "**Strongest objection to my position:** indentation saves tokens.")


class CheckTurnTest(unittest.TestCase):
    def test_valid_debater_turn(self):
        self.assertEqual(check_turn(VALID, "debater"), [])

    def test_missing_header(self):
        self.assertIn("missing header", check_turn(VALID.split("\n", 2)[2], "debater"))

    def test_header_only_first_line(self):
        text = "Intro line\n## Round 1 · X · claude/opus\n[Opinion]\n**Strongest objection to my position:** y"
        self.assertIn("missing header", check_turn(text, "debater"))

    def test_missing_claim_tags(self):
        text = VALID.replace("[Opinion]", "").replace("[Evidence: https://go.dev/ref/spec]", "")
        self.assertIn("missing claim tags", check_turn(text, "debater"))

    def test_over_word_limit_debater(self):
        text = VALID + " w" * (650 - len(VALID.split()))
        self.assertIn("over word limit (650 > 600)", check_turn(text, "debater"))

    def test_researcher_limit_is_1500_and_no_objection_needed(self):
        text = "## Round 1 · Researcher · claude/sonnet\n[Evidence: https://a.b] " + "w " * 1400 + "\n### Gaps\nnone"
        self.assertEqual(check_turn(text, "researcher"), [])

    def test_researcher_verdict_heading_is_a_violation(self):
        text = "## Round 1 · Researcher · p/d\n\n## Recommendation\n\nUse O [Evidence: https://a.b]\n\n### Gaps\nnone"
        self.assertEqual(check_turn(text, "researcher"), ["researcher gives a verdict: ## Recommendation"])

    def test_researcher_judgment_heading_is_a_violation(self):
        text = "## Round 1 · Researcher · p/d\n[Evidence: https://a.b]\n### Judgment\nO wins\n### Gaps\nnone"
        self.assertIn("researcher gives a verdict: ### Judgment", check_turn(text, "researcher"))

    def test_researcher_needs_a_gaps_section(self):
        text = "## Round 1 · Researcher · p/d\n[Evidence: https://a.b] facts"
        self.assertEqual(check_turn(text, "researcher"), ["researcher report has no Gaps section"])

    def test_missing_objection_line_reviewer(self):
        self.assertIn("missing objection line", check_turn(VALID.rsplit("\n\n", 1)[0], "reviewer"))


if __name__ == "__main__":
    unittest.main()
