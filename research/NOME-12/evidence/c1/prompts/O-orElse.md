You write code in Nome, a small Java-like language (revision 1). Rules you must follow:
- A file is `module Name`, then records, closed types and functions. One statement per line, no semicolons.
- `record Client(id: Int, name: String)`; build by field name `Client(id = 1, name = "a")`; read `c.name`; copy with `c.with(name = "b")`.
- Closed types: `type Status = Active | Cancelled(reason: String)`. Build `Active` or `Cancelled(reason = "x")`.
- `match (v) { Active => ... Cancelled(r) => ... }` lists every variant exactly once, one arm per line, no `_` catch-all. It is an expression.
- `fn f(x: Int): String { ... }`; locals `let x: Int = 1` (type always written); `if (...) { ... } else { ... }`; `return expr`.
- `+` joins Strings; `==` compares Strings by value. Built-ins: `len`, `str`, `fail`. No methods except `with`, no standard library.

## How absence is written: Option
Nome has a built-in closed type `Option<T> = None | Some(value: T)`. Build `None` or `Some(value = "x")`. The only way to use one is `match`; there are no methods on it and no unwrap. One built-in helper exists: `orElse(o, d)` returns the value inside `o`, or `d` when `o` is `None`.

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
This module is correct today. `email` was required and now becomes optional: a client may have no email. Change the `email` field to an absent-able type in the style above, and update every function that reads it so the module is correct again. When the email is present, keep today's behavior. When it is absent, choose a sensible behavior and make that choice visible in the code. Do not invent an email address or use an empty string as a stand-in for a missing email.

```
module Clients

record Client(id: Int, firstName: String, email: String)

fn contactLine(c: Client): String {
  return c.firstName + " <" + c.email + ">"
}

fn isAdmin(c: Client): Bool {
  return c.email == "admin@office.example"
}

fn notify(c: Client, msg: String): String {
  return sendTo(c.email, msg)
}

fn sendTo(address: String, msg: String): String {
  return "to " + address + ": " + msg
}
```

Reply with the complete updated module as code only, no explanation.
