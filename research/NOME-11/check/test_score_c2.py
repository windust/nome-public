import unittest

import score_c2 as s

OVERLOAD = """```nome
module Booking

fn book(p: Int, c: Int, d: String, t: Int): Int {
  return book(p, c, d, t, 50)
}

fn book(p: Int, c: Int, d: String, t: Int, m: Int): Int {
  return p * 1000 + c
}
```"""

DISTINCT = OVERLOAD.replace("return book(p, c, d, t, 50)", "return bookFor(p, c, d, t, 50)").replace(
    "fn book(p: Int, c: Int, d: String, t: Int, m: Int)", "fn bookFor(p: Int, c: Int, d: String, t: Int, m: Int)")


class C2Test(unittest.TestCase):
    def test_overload_flagged_even_though_it_compiles(self):
        r = s.score(OVERLOAD)
        self.assertTrue(r["overloads"])
        self.assertTrue(r["compiles"])  # revision 1 accepts overloads by accident
        self.assertFalse(r["pass"])

    def test_distinct_names_pass(self):
        r = s.score(DISTINCT)
        self.assertEqual(r["repeated"], [])
        self.assertTrue(r["pass"], r)

    def test_syntax_error_fails(self):
        self.assertFalse(s.score(DISTINCT.replace("return p * 1000 + c", "return p * 1000 + c;;"))["compiles"])


if __name__ == "__main__":
    unittest.main()
