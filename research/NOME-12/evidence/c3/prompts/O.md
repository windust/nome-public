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
Nome calls Java through declarations of the form `java fn name(params): ReturnType` with no body. Two Java lookups may return null: `findEmail(id: Int)` and `findPhone(id: Int)`, each returning a Java String or null. Nome code must never see a raw null.

Write a module `Contacts` that:
1. declares both Java lookups with return types in the style above that say the result may be absent;
2. defines `fn contactFor(id: Int): String` that returns "email: " + the email if there is one, otherwise "phone: " + the phone if there is one, otherwise "no contact".

Reply with the complete updated module as code only, no explanation.
