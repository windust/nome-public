import unittest

from score import score, tokenize, uses_path


def fn(name, body, params="a: Appointment, b: Appointment"):
    return f"module M\n\nfn {name}({params}): Appointment {{\n{body}\n}}\n"


class C1Test(unittest.TestCase):
    def c1(self, variant, body):
        return score("c1", variant, fn("moveToMatch", body))

    def test_copy_with_per_level_passes(self):
        r = self.c1("U-W", "  return a.with(schedule = a.schedule.with(slot = a.schedule.slot.with("
                           "start = b.schedule.slot.start)), status = Rescheduled)")
        self.assertTrue(r["ok"], r)

    def test_path_update_passes(self):
        r = self.c1("U-P", "  return a.with(schedule.slot.start = b.schedule.slot.start, status = Rescheduled)")
        self.assertTrue(r["ok"], r)
        self.assertTrue(r["path"])

    def test_lets_and_multiline_pass(self):
        r = self.c1("U-W", "  let s: Slot = a.schedule.slot.with(start = b.schedule.slot.start)\n"
                           "  let sc: Schedule = a.schedule.with(slot = s)\n"
                           "  return a.with(\n    schedule = sc,\n    status = Rescheduled\n  )")
        self.assertTrue(r["ok"], r)

    def test_stale_receiver_fails(self):
        r = self.c1("U-W", "  return a.with(schedule = b.schedule.with(slot = a.schedule.slot.with("
                           "start = b.schedule.slot.start)), status = Rescheduled)")
        self.assertFalse(r["ok"])
        self.assertIn("room", r["reason"])

    def test_path_on_wrong_receiver_fails(self):
        r = self.c1("U-P", "  return b.with(schedule.slot.start = b.schedule.slot.start, status = Rescheduled)")
        self.assertFalse(r["ok"])

    def test_missing_status_fails(self):
        r = self.c1("U-P", "  return a.with(schedule.slot.start = b.schedule.slot.start)")
        self.assertFalse(r["ok"])
        self.assertIn("status", r["reason"])

    def test_path_in_copy_with_variant_left_variant(self):
        r = self.c1("U-W", "  return a.with(schedule.slot.start = b.schedule.slot.start, status = Rescheduled)")
        self.assertFalse(r["ok"])
        self.assertIn("left the variant", r["reason"])

    def test_field_assignment_fails(self):
        r = self.c1("U-P", "  a.schedule.slot.start = b.schedule.slot.start\n  return a")
        self.assertFalse(r["ok"])

    def test_overlapping_paths_fail(self):
        r = self.c1("U-P", "  return a.with(schedule.slot = b.schedule.slot, schedule.slot.start = 1, "
                           "status = Rescheduled)")
        self.assertFalse(r["ok"])
        self.assertIn("overlapping", r["reason"])

    def test_reconstruction_dropping_a_field_fails(self):
        r = self.c1("U-W", "  return Appointment(id = a.id, client = a.client, schedule = b.schedule, "
                           "status = Rescheduled)")
        self.assertFalse(r["ok"])

    def test_fenced_sample(self):
        sample = "```nome\n" + fn("moveToMatch", "  return a.with(schedule.slot.start = "
                                  "b.schedule.slot.start, status = Rescheduled)") + "```\n"
        self.assertTrue(score("c1", "U-P", sample)["ok"])


class C3Test(unittest.TestCase):
    def c3(self, variant, body):
        return score("c3", variant, fn("moveTo", body, "a: Appointment, t: Int"))

    def test_path_reads_original(self):
        r = self.c3("U-P", "  return a.with(slot.start = t, slot.end = t + a.slot.end - a.slot.start, "
                           "status = Rescheduled)")
        self.assertTrue(r["ok"], r)

    def test_path_adding_old_start_fails(self):
        r = self.c3("U-P", "  return a.with(slot.start = t, slot.end = a.slot.start + 50, status = Rescheduled)")
        self.assertFalse(r["ok"])

    def test_builder_reads_draft_in_order(self):
        good = "  return a.edit {\n    slot.end = t + slot.end - slot.start\n    slot.start = t\n" \
               "    status = Rescheduled\n  }"
        self.assertTrue(self.c3("U-B", good)["ok"])
        bad = "  return a.edit {\n    slot.start = t\n    slot.end = t + slot.end - slot.start\n" \
              "    status = Rescheduled\n  }"
        r = self.c3("U-B", bad)
        self.assertFalse(r["ok"])
        self.assertIn("slot.end", r["reason"])

    def test_builder_reading_original_passes(self):
        r = self.c3("U-B", "  return a.edit { slot.start = t; slot.end = t + a.slot.end - a.slot.start; "
                           "status = Rescheduled }")
        self.assertTrue(r["ok"], r)

    def test_copy_with(self):
        r = self.c3("U-W", "  let len: Int = a.slot.end - a.slot.start\n"
                           "  return a.with(slot = a.slot.with(start = t, end = t + len), status = Rescheduled)")
        self.assertTrue(r["ok"], r)


C2_P = """module M
fn bookFromForm(f: BookingForm): Appointment {
  return book(f.practice, f.client, f.location, f.minutes, f.start)
}
fn bookFollowUp(prev: Appointment, nextStart: Int): Appointment {
  return book(prev.practice, prev.client, prev.location, prev.minutes, nextStart)
}
fn bookIntake(practiceId: Int, clientId: Int, locationId: Int): Appointment {
  return book(practiceId, clientId, locationId, 50, 540)
}
"""


class C2Test(unittest.TestCase):
    def test_positional_correct(self):
        r = score("c2", "P", C2_P)
        self.assertTrue(r["ok"], r)

    def test_positional_old_order_is_silent_swap(self):
        r = score("c2", "P", C2_P.replace("locationId, 50, 540", "locationId, 540, 50"))
        self.assertFalse(r["ok"])
        self.assertEqual(r["silent_swaps"], 1)

    def test_typed_swap_is_caught(self):
        src = C2_P.replace("50, 540", "StartTime(value = 540), Minutes(value = 50)")
        r = score("c2", "T", src)
        self.assertFalse(r["ok"])
        self.assertEqual(r["caught_swaps"], 1)
        self.assertEqual(r["silent_swaps"], 0)

    def test_named_any_order(self):
        src = C2_P.replace("book(practiceId, clientId, locationId, 50, 540)",
                           "book(start = 540, practice = practiceId, client = clientId,\n"
                           "    minutes = 50, location = locationId)")
        src = src.replace("book(f.practice, f.client, f.location, f.minutes, f.start)",
                          "book(practice = f.practice, client = f.client, location = f.location, "
                          "start = f.start, minutes = f.minutes)")
        src = src.replace("book(prev.practice, prev.client, prev.location, prev.minutes, nextStart)",
                          "book(practice = prev.practice, client = prev.client, "
                          "location = prev.location, start = nextStart, minutes = prev.minutes)")
        r = score("c2", "N", src)
        self.assertTrue(r["ok"], r)

    def test_positional_in_named_variant_fails(self):
        r = score("c2", "N", C2_P)
        self.assertFalse(r["ok"])

    def test_missing_location_fails(self):
        r = score("c2", "P", C2_P.replace("f.location, ", ""))
        self.assertFalse(r["ok"])


class HelpersTest(unittest.TestCase):
    def test_uses_path(self):
        self.assertTrue(uses_path("a.with(slot.start = t)"))
        self.assertFalse(uses_path("a.with(slot = a.slot.with(start = t))"))

    def test_tokenize_equality(self):
        self.assertIn(("op", "="), tokenize("a = b"))


if __name__ == "__main__":
    unittest.main()
