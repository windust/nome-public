import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from check_turn import check_turn  # noqa: E402
from perplexity_turn import format_turn  # noqa: E402

RAW = ("F# supports nested copy-and-update [1]. JEP 468 proposes withers [2][3].\n\n"
       "### Gaps\nNo measured study found.\n\n"
       "Citations:\n[1] https://learn.microsoft.com/fsharp\n[2] https://openjdk.org/jeps/468\n"
       "[3] https://nipafx.dev/x\n")
HEADER = "## Round 1 · Researcher · perplexity/deep-research"


class PerplexityTurnTest(unittest.TestCase):
    def test_citations_become_evidence_tags(self):
        turn = format_turn(RAW, HEADER)
        self.assertIn("nested copy-and-update [Evidence: https://learn.microsoft.com/fsharp].", turn)
        self.assertIn("withers [Evidence: https://openjdk.org/jeps/468] [Evidence: https://nipafx.dev/x].", turn)

    def test_agent_api_web_citations_become_evidence_tags(self):
        turn = format_turn("Claim.[web:2][web:1]\n\nCitations:\n[1] https://a.b\n[2] https://c.d\n", HEADER)
        self.assertIn("Claim.[Evidence: https://c.d] [Evidence: https://a.b]", turn)

    def test_header_first_and_sources_listed(self):
        turn = format_turn(RAW, HEADER)
        self.assertTrue(turn.startswith(HEADER + "\n"))
        self.assertIn("### Sources\n1. https://learn.microsoft.com/fsharp\n", turn)
        self.assertNotIn("Citations:", turn)

    def test_unknown_citation_number_is_left_visible(self):
        turn = format_turn("Claim [9].\n\nCitations:\n[1] https://a.b\n", HEADER)
        self.assertIn("[9: no matching source]", turn)

    def test_formatted_turn_passes_researcher_check(self):
        self.assertEqual(check_turn(format_turn(RAW, HEADER), "researcher"), [])

    def test_only_first_citation_block_is_used(self):
        raw = ("Claim [2].\n\nCitations:\n[1] https://a\n[2] https://right\n\n"
               "Citations:\n[1] https://a\n[2] https://wrong\n[3] https://extra\n")
        turn = format_turn(raw, "## Round 1 · Researcher · perplexity/ask-fallback")
        self.assertIn("Claim [Evidence: https://right]", turn)
        self.assertNotIn("wrong", turn)

    def test_accepts_json_wrapped_response(self):
        turn = format_turn('{"response": "A [1].\\n\\nCitations:\\n[1] https://a.b\\n"}', HEADER)
        self.assertIn("A [Evidence: https://a.b].", turn)


if __name__ == "__main__":
    unittest.main()
