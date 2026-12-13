You write code in Nome, a small Java-like language (revision 1). Rules you must follow:
- A file is `module Name`, then records, closed types and functions. One statement per line, no semicolons.
- `record Client(id: Int, name: String)`; build by field name `Client(id = 1, name = "a")`; read `c.name`; copy with `c.with(name = "b")`.
- Closed types: `type Status = Active | Cancelled(reason: String)`. Build `Active` or `Cancelled(reason = "x")`.
- `match (v) { Active => ... Cancelled(r) => ... }` lists every variant exactly once, one arm per line, no `_` catch-all. It is an expression.
- `fn f(x: Int): String { ... }`; locals `let x: Int = 1` (type always written); `if (...) { ... } else { ... }`; `return expr`.
- `+` joins Strings; `==` compares Strings by value. Built-ins: `len`, `str`, `fail`. No methods except `with`, no standard library.

## How absence is written: Option
Nome has a built-in closed type `Option<T> = None | Some(value: T)`. Build `None` or `Some(value = "x")`. The only way to use one is `match`; there are no methods on it and no unwrap.

```
record Client(id: Int, firstName: String, phone: Option<String>)
fn phoneLine(c: Client): String {
  return match (c.phone) {
    None => "no phone"
    Some(p) => "phone: " + p
  }
}
```

## Task
This module is correct today. `email` now becomes optional: a client may have no email. Change the `email` field to an absent-able type in the style above, add a variant `MissingEmail` to `EmailCheck`, and update `checkEmail` so that:
- a client with no email gives `MissingEmail`;
- a client whose email is exactly "x@y" gives `Matches`;
- a client with any other email, including the empty string "", gives `Differs`.

```
module Clients

record Client(id: Int, email: String)

type EmailCheck = Matches | Differs

fn checkEmail(c: Client): EmailCheck {
  if (c.email == "x@y") {
    return Matches
  }
  return Differs
}
```

Reply with the complete updated module as code only, no explanation.
