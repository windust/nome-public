You write code in Nome, a small Java-like language (revision 1). Rules you must follow:
- A file is `module Name`, then records, closed types and functions. One statement per line, no semicolons.
- `record Client(id: Int, name: String)`; build by field name `Client(id = 1, name = "a")`; read `c.name`; copy with `c.with(name = "b")`.
- Closed types: `type Status = Active | Cancelled(reason: String)`. Build `Active` or `Cancelled(reason = "x")`.
- `match (v) { Active => ... Cancelled(r) => ... }` lists every variant exactly once, one arm per line, no `_` catch-all. It is an expression.
- `fn f(x: Int): String { ... }`; locals `let x: Int = 1` (type always written); `if (...) { ... } else { ... }`; `return expr`.
- `+` joins Strings; `==` compares Strings by value. Built-ins: `len`, `str`, `fail`. No methods except `with`, no standard library.

## How absence is written: nullable types
A type ending in `?` may hold `null`: `String?`. Only `T?` types may hold `null`. Using a `String?` where a `String` is needed is a compile error until an `if (x != null)` check narrows it inside that branch. There is no `!!`, no `?.` and no `?:`.

```
record Client(id: Int, firstName: String, phone: String?)
fn phoneLine(c: Client): String {
  if (c.phone != null) {
    return "phone: " + c.phone
  }
  return "no phone"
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
