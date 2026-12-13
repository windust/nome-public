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

Your task is to convert a number into its corresponding raindrop sounds.

If a given number:

- is divisible by 3, add "Pling" to the result.
- is divisible by 5, add "Plang" to the result.
- is divisible by 7, add "Plong" to the result.
- **is not** divisible by 3, 5, or 7, the result should be the number as a string.

## Examples

- 28 is divisible by 7, but not 3 or 5, so the result would be `"Plong"`.
- 30 is divisible by 3 and 5, but not 7, so the result would be `"PlingPlang"`.
- 34 is not divisible by 3, 5, or 7, so the result would be `"34"`.

~~~~exercism/note
A common way to test if one number is evenly divisible by another is to compare the [remainder][remainder] or [modulus][modulo] to zero.
Most languages provide operators or functions for one (or both) of these.

[remainder]: https://exercism.org/docs/programming/operators/remainder
[modulo]: https://en.wikipedia.org/wiki/Modulo_operation
~~~~

---

Write the solution as one Nome sketch 0 file with exactly this module and these functions:

module Raindrops
fn convert(number: Int): String

Reply with only the Nome code.
