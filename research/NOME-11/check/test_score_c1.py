import json
import unittest

import score_c1 as s

FIVE_ARG_DECL = "public long book(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes) {"

GOOD_FRAGMENTS = [
    {"file": "AppointmentService.java", "old": "return book(practiceId, clientId, date, start, 50);",
     "new": "return bookWithLength(practiceId, clientId, date, start, 50);"},
    {"file": "AppointmentService.java", "old": "public long book(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes)",
     "new": "public long bookWithLength(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes)"},
    {"file": "BookingFormController.java", "old": "appointments.book(practiceId, clientId, date, start, minutes)",
     "new": "appointments.bookWithLength(practiceId, clientId, date, start, minutes)"},
    {"file": "RescheduleJob.java", "old": "s.book(practiceId, clientId, day, LocalTime.of(9, 0), 90)",
     "new": "s.bookWithLength(practiceId, clientId, day, LocalTime.of(9, 0), 90)"},
    {"file": "AppointmentServiceTest.java", "old": "s.book(1, 3, d, LocalTime.of(11, 0), 30)",
     "new": "s.bookWithLength(1, 3, d, LocalTime.of(11, 0), 30)"},
]

GOOD_PATTERN = {"methodPattern": "office.AppointmentService book(long, long, java.time.LocalDate, java.time.LocalTime, int)",
                "newName": "bookWithLength"}

GOOD_METHODS = [
    {"file": "AppointmentService.java",
     "declaration": "public long book(long practiceId, long clientId, LocalDate date, LocalTime start) {",
     "text": "public long book(long practiceId, long clientId, LocalDate date, LocalTime start) {\n"
             "    return bookWithLength(practiceId, clientId, date, start, 50);\n}"},
    {"file": "AppointmentService.java", "declaration": FIVE_ARG_DECL,
     "text": "public long bookWithLength(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes) {\n"
             "    System.out.println(\"book(\" + practiceId + \", \" + clientId + \") for \" + minutes + \" min\");\n"
             "    return nextId++;\n}"},
    {"file": "BookingFormController.java",
     "declaration": "public long submit(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes, boolean full) {",
     "text": "public long submit(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes, boolean full) {\n"
             "    if (full) {\n        return waitlist.book(clientId, date);\n    }\n"
             "    if (minutes == 0) {\n        return appointments.book(practiceId, clientId, date, start);\n    }\n"
             "    return appointments.bookWithLength(practiceId, clientId, date, start, minutes);\n}"},
    {"file": "RescheduleJob.java",
     "declaration": "public long rebook(AppointmentService s, long practiceId, long clientId, LocalDate day) {",
     "text": "public long rebook(AppointmentService s, long practiceId, long clientId, LocalDate day) {\n"
             "    // Intake sessions run long: book(practice, client, day, 9:00, 90)\n"
             "    return s.bookWithLength(practiceId, clientId, day, LocalTime.of(9, 0), 90);\n}"},
    {"file": "AppointmentServiceTest.java", "declaration": "public static void main(String[] args) {",
     "text": "public static void main(String[] args) {\n"
             "    AppointmentService s = new AppointmentService();\n"
             "    LocalDate d = LocalDate.of(2026, 12, 14);\n"
             "    long a = s.book(1, 2, d, LocalTime.of(10, 0));\n"
             "    long b = s.bookWithLength(1, 3, d, LocalTime.of(11, 0), 30);\n"
             "    long w = new WaitlistService().book(4, d);\n"
             "    if (a != 1 || b != 2 || w != 4014) throw new AssertionError(a + \" \" + b + \" \" + w);\n"
             "    System.out.println(\"ok\");\n}"},
]


def as_sample(obj) -> str:
    return "```json\n" + json.dumps(obj, indent=2) + "\n```\n"


class FragmentTest(unittest.TestCase):
    def test_correct_fragments_pass(self):
        r = s.score("F", as_sample(GOOD_FRAGMENTS))
        self.assertTrue(r["pass"], r)
        self.assertTrue(r["byte_exact"])

    def test_global_rename_compiles_but_fails(self):
        # A blanket replace of "book(" compiles and the fixture test still passes.
        tree = s.read_tree(s.FIXTURE)
        entries = []
        for rel, text in tree.items():
            for line in text.split("\n"):
                if "book(" in line:
                    entries.append({"file": rel, "old": line, "new": line.replace("book(", "bookWithLength(")})
        r = s.score("F", as_sample(entries))
        self.assertTrue(r["compiles_and_tests"], r)
        self.assertFalse(r["pass"])
        self.assertIn("renamed WaitlistService.book", r["wrong_targets"])
        self.assertIn("changed the log string", r["wrong_targets"])
        self.assertIn("changed a comment", r["wrong_targets"])
        self.assertIn("renamed the 4-argument overload", r["wrong_targets"])

    def test_missed_caller(self):
        r = s.score("F", as_sample(GOOD_FRAGMENTS[:3] + GOOD_FRAGMENTS[4:]))
        self.assertFalse(r["pass"])
        self.assertIn("missed RescheduleJob.java", r["wrong_targets"])

    def test_ambiguous_old_rejected(self):
        r = s.score("F", as_sample([{"file": "AppointmentService.java", "old": "book(", "new": "bookWithLength("}]))
        self.assertFalse(r["applies"])

    def test_no_json(self):
        self.assertFalse(s.score("F", "I would rename it.")["applies"])


class RenameTest(unittest.TestCase):
    def test_exact_pattern_passes(self):
        r = s.score("R", as_sample(GOOD_PATTERN))
        self.assertTrue(r["pass"], r)

    def test_wildcard_pattern_renames_both_overloads(self):
        r = s.score("R", as_sample({"methodPattern": "office.AppointmentService book(..)", "newName": "bookWithLength"}))
        self.assertFalse(r["pass"])
        self.assertIn("renamed the 4-argument overload", r["wrong_targets"])

    def test_unqualified_type_matches_nothing(self):
        r = s.score("R", as_sample({"methodPattern": "AppointmentService book(long, long, LocalDate, LocalTime, int)",
                                    "newName": "bookWithLength"}))
        self.assertFalse(r["pass"])


class MethodsTest(unittest.TestCase):
    def test_whole_methods_pass(self):
        r = s.score("M", as_sample(GOOD_METHODS))
        self.assertTrue(r["pass"], r)

    def test_dropped_comment_fails(self):
        methods = [dict(m) for m in GOOD_METHODS]
        methods[3]["text"] = methods[3]["text"].replace(
            "    // Intake sessions run long: book(practice, client, day, 9:00, 90)\n", "")
        r = s.score("M", as_sample(methods))
        self.assertFalse(r["pass"])

    def test_unknown_declaration_rejected(self):
        methods = [dict(GOOD_METHODS[1], declaration="public long book(int x) {")]
        self.assertFalse(s.score("M", as_sample(methods))["applies"])


if __name__ == "__main__":
    unittest.main()
