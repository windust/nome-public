# Nome revision 1 — language reference

Nome is a small, Java-like language. A file is one module of records, closed types and functions.

```
module Bookings                      // exactly one per file, first line

record Slot(start: Int, end: Int)    // immutable record
record Booking(id: Int, slot: Slot, status: Status)

type Status = Active | Cancelled     // closed type: exactly these variants
type Reason = InvalidSlot | Conflict(booking: Int)

fn book(id: Int, start: Int, end: Int): Booking {
  // records and variants are built by field name, in any order
  return Booking(id = id, slot = Slot(start = start, end = end), status = Active)
}

fn cancel(b: Booking): Booking {
  return b.with(status = Cancelled)  // a copy with one field changed; b is unchanged
}

fn httpStatus(r: Reason): Int {
  return match (r) {                 // one arm per variant, no catch-all
    InvalidSlot => 400
    Conflict(id) => 409              // binds the variant's fields by position
  }
}

fn count(xs: List<Int>, limit: Int): Int {
  var total: Int = 0                 // var = mutable local, let = immutable local
  var i: Int = 0                     // the type is always written
  while (i < len(xs)) {
    if (xs[i] <= limit) { total = total + 1 }
    i = i + 1
  }
  return total
}
```

**Types:** `Int` (64-bit), `Bool`, `String`, `List<T>`, record names and closed type names.

**Records:** `record Point(x: Int, y: Int)`. Build one by field name, `Point(x = 1, y = 2)`; the
positional form `Point(1, 2)` is an error. A record with no fields is built with `Empty()`. Read a
field with `p.x`. Change a field by copying: `p.with(x = 5)`. There is no assignment to fields.

**Closed types:** `type Status = Active | Cancelled`. A variant may have fields:
`Conflict(booking: Int)`. Build a variant without fields by its name, `Active`, and one with
fields by field name, `Conflict(booking = 7)`.

**match:** `match (value) { Variant => expr ... }`, one arm per line. It is an expression with a
value. It must list every variant of the closed type exactly once; `_` and other catch-alls are
errors. `Conflict(id) => ...` binds the fields by position (`_` skips one), and `Conflict => ...`
ignores them. An arm may be `fail("...")`.

**Statements:** one per line, with no semicolons:
- `let` / `var` declarations, with the type always written
- assignment to a `var`
- `if (…) { … } else if (…) { … } else { … }`
- `while (…) { … }`
- `return expr`
- a call on its own line, such as `fail("…")`

There is no `for` loop, `break`, `continue`, or `null`. Every function returns a value.

**Expressions:**
- integer literals, `true` and `false`, `"strings"` (escapes: `\"`, `\\`, `\n`), and list literals `[1, 2, 3]`
- the operators `+ - * / %`, `== != < <= > >=`, `&& || !`, with Java precedence
- comparisons do not chain: write `a < b && b < c`, not `a < b < c`
- `+` joins two Strings; for String + Int, write `"n = " + str(n)`
- calls `f(x)` (functions take arguments by position), field access `p.x`, `p.with(…)`, `match`, and parentheses
- indexing `xs[i]`; on a String, `s[i]` gives a one-character String
- `==` on Strings, records and closed types compares values

**Built-ins (the only ones):**
- `len(s)` returns the length of a String or List, as an Int
- `str(n)` turns an Int into a String
- `fail("message")` stops with an error carrying that exact message

Nothing else is available: no standard library, no imports, no methods except `with`, and no Java
calls.
