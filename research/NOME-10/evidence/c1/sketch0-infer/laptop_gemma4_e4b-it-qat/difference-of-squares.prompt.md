# Nome sketch 0 (inferred locals) — language reference

Sketch 0 is a small, Java-like placeholder syntax for Nome. A file is one module of functions and
records.

```
module Hamming                       // exactly one per file, first line

record Point(x: Int, y: Int)         // immutable record; build with Point(1, 2), read with p.x

fn distance(a: String, b: String): Int {
  if (len(a) != len(b)) { fail("strands must be of equal length") }
  var count = 0                      // var = mutable local, let = immutable local
  let n = len(a)                     // local types are inferred from the value
  var i = 0
  while (i < n) {
    if (a[i] != b[i]) { count = count + 1 }
    i = i + 1
  }
  return count
}
```

**Types:** `Int` (64-bit), `Bool`, `String`, `List<T>`, and record names.

**Statements:** one per line, with no semicolons:
- `let` / `var` declarations; the type may be omitted (`let n = len(a)`) or written (`let n: Int = len(a)`). Function parameters and return types are always written
- assignment to a `var`
- `if (…) { … } else if (…) { … } else { … }`
- `while (…) { … }`
- `return expr`
- a call on its own line, such as `fail("…")`

There is no `for` loop, `break`, `continue`, or `null`. Every function returns a value.

**Expressions:**
- integer literals, `true` and `false`, `"strings"` (escapes: `\"`, `\\`, `\n`), and list literals `[1, 2, 3]`
- the operators `+ - * / %`, `== != < <= > >=`, `&& || !`, with Java precedence
- `+` joins two Strings; for String + Int, write `"n = " + str(n)`
- calls `f(x)`, record construction `Point(1, 2)`, field access `p.x`, and parentheses
- indexing `xs[i]`; on a String, `s[i]` gives a one-character String
- `==` on Strings and records compares values

**Built-ins (the only ones):**
- `len(s)` returns the length of a String or List, as an Int
- `str(n)` turns an Int into a String
- `fail("message")` stops with an error carrying that exact message

Nothing else is available: no standard library, no imports, and no Java calls.

---

Exercise:

# Instructions

Find the difference between the square of the sum and the sum of the squares of the first N natural numbers.

The square of the sum of the first ten natural numbers is
(1 + 2 + ... + 10)² = 55² = 3025.

The sum of the squares of the first ten natural numbers is
1² + 2² + ... + 10² = 385.

Hence the difference between the square of the sum of the first ten natural numbers and the sum of the squares of the first ten natural numbers is 3025 - 385 = 2640.

You are not expected to discover an efficient solution to this yourself from first principles; research is allowed, indeed, encouraged.
Finding the best algorithm for the problem is a key skill in software engineering.

---

Write the solution as one Nome sketch 0 file with exactly this module and these functions:

module DifferenceOfSquares
fn squareOfSum(number: Int): Int
fn sumOfSquares(number: Int): Int
fn differenceOfSquares(number: Int): Int

Reply with only the Nome code.
