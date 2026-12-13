"""Tests for score.py: a correct answer passes, each known failure is caught."""
import unittest

from score import REQUIREMENT, parse_targets, score

TRUE = {"Booking.validate", "Booking.rebook"}
DEAD = {"Booking.legacyCheck"}


class ParseTest(unittest.TestCase):
    def test_plain_lines_after_marker(self):
        self.assertEqual(parse_targets("TARGETS:\nBooking.validate\nBooking.rebook\n"), TRUE)

    def test_ignores_text_before_marker(self):
        reply = "Booking.book is fine.\nTARGETS:\nBooking.validate\n"
        self.assertEqual(parse_targets(reply), {"Booking.validate"})

    def test_strips_bullets_backticks_and_parens(self):
        reply = "TARGETS:\n- `Booking.validate`\n* Booking.rebook()\n1. fn Booking.legacyCheck\n"
        self.assertEqual(parse_targets(reply), TRUE | DEAD)

    def test_markdown_fence_and_bold_marker(self):
        reply = "**TARGETS:**\n```\nBooking.validate\nBooking.rebook\n```\n"
        self.assertEqual(parse_targets(reply), TRUE)

    def test_unqualified_name_kept_as_is(self):
        self.assertEqual(parse_targets("TARGETS:\nvalidate\n"), {"validate"})

    def test_no_marker_reads_whole_reply(self):
        self.assertEqual(parse_targets("Booking.validate\nBooking.rebook"), TRUE)

    def test_comma_separated_on_one_line(self):
        self.assertEqual(parse_targets("TARGETS: Booking.validate, Booking.rebook"), TRUE)


class KeywordFormTest(unittest.TestCase):
    """gemma writes `Booking.fn legacyCheck` or `Booking.fn.validate`; the meaning is Booking.<name>."""

    def test_module_fn_space_name(self):
        self.assertEqual(parse_targets("TARGETS:\nBooking.fn legacyCheck\nBooking.fn validate\n"),
                         {"Booking.legacyCheck", "Booking.validate"})

    def test_module_fn_dot_name(self):
        self.assertEqual(parse_targets("TARGETS:\nBooking.fn.rebook\n"), {"Booking.rebook"})

    def test_requirement_forms_map_to_one_token(self):
        for line in ["Booking.requirement booking.duration", "Booking.requirement.booking.duration",
                     "booking.requirement booking.duration", "Booking.duration", "booking.duration",
                     "Booking.requirement"]:
            self.assertEqual(parse_targets("TARGETS:\n" + line), {REQUIREMENT}, line)


class ScoreTest(unittest.TestCase):
    def test_requirement_reported_apart_not_as_extra(self):
        s = score(TRUE | {REQUIREMENT}, TRUE, DEAD)
        self.assertTrue(s["exact"])
        self.assertTrue(s["requirement"])
        self.assertEqual(s["extra"], [])

    def test_exact_answer(self):
        s = score({"Booking.validate", "Booking.rebook"}, TRUE, DEAD)
        self.assertTrue(s["exact"])
        self.assertEqual((s["missed"], s["extra"], s["dead"]), ([], [], []))

    def test_missed_live_site(self):
        s = score({"Booking.validate"}, TRUE, DEAD)
        self.assertFalse(s["exact"])
        self.assertEqual(s["missed"], ["Booking.rebook"])
        self.assertEqual(s["recall"], 0.5)

    def test_dead_duplicate_listed(self):
        s = score(TRUE | DEAD, TRUE, DEAD)
        self.assertFalse(s["exact"])
        self.assertEqual(s["dead"], ["Booking.legacyCheck"])

    def test_extra_target_fails_exactness(self):
        s = score(TRUE | {"Booking.book"}, TRUE, DEAD)
        self.assertFalse(s["exact"])
        self.assertEqual(s["extra"], ["Booking.book"])
        self.assertEqual(s["dead"], [])

    def test_unqualified_name_matches_by_suffix(self):
        s = score({"validate", "rebook"}, TRUE, DEAD)
        self.assertTrue(s["exact"])

    def test_empty_answer(self):
        s = score(set(), TRUE, DEAD)
        self.assertFalse(s["exact"])
        self.assertEqual(s["recall"], 0.0)


if __name__ == "__main__":
    unittest.main()
