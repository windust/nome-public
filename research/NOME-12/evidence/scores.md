# NOME-12 subject-check scores (homelab/gemma4:e4b-it-qat, 5 samples per variant)

Scored by reading on 2026-12-12. "Logic" applies the check's pass criterion. "Syntax" means the
sample uses only revision 1 forms plus the variant's stated construct. Commas between arms, a
block or `if` used as an expression in an arm, an untyped `let`, or a missing `return` fail it.

## c1: email required to optional, 3 readers (format, compare, pass on)
Pass (logic): every reader handles absence; no unwrap, `!!`, invented helper, or "" / invented-address stand-in; the pass-on reader does not send to a fake address.

| Sample | O | O-orElse | Q | D |
|---|---|---|---|---|
| 1 | logic ok; syntax: arm commas | ok; commas | ok; syntax: `if` as expression | ok; ok |
| 2 | ok; ok | ok; commas | ok; ok | logic ok, but `String + Int` (c.id); commas |
| 3 | ok; ok | ok; ok | ok; syntax: `if … else` expression | **logic fail**: `sendTo("unknown", msg)`; commas |
| 4 | ok (sendTo takes Option); commas | ok; commas | ok; ok | ok; ok |
| 5 | ok; syntax: stray `.` | ok; ok | ok; ok | ok; commas |
| **Logic** | **5/5** | **5/5** (`orElse` used 0/5) | **5/5** | **4/5** |
| **Syntax** | 2/5 | 2/5 | 3/5 | 2/5 |

Every sample's compare reader (`isAdmin`) handled absence first: Q narrowed before `==` in 5/5, and O and D matched first.

## c2: comparison reader with MissingEmail / Matches / Differs (reviewer's check)
Pass (logic): absent gives MissingEmail, "x@y" gives Matches, any other string (including "") gives Differs. Q had the equality rule: both `==` operands must be non-null.

| Sample | O | Q |
|---|---|---|
| 1–5 | logic ok 5/5 | logic ok 5/5 |
| Syntax | 0/5: every `Some` arm uses an `if` block or `if` expression, which revision 1 lacks; 2 also drop `return` | 5/5 if narrowing flows past an early `return` (`if (c.email == null) { return MissingEmail }`); 0/5 under the brief's literal "inside that branch" rule |

## c3: Java boundary, two lookups that may return null
Pass (logic): both lookups declared with an absent-able return; `contactFor` returns email, else phone, else "no contact"; no sentinel; well-formed type declarations.

| Sample | O | D |
|---|---|---|
| 1 | ok; syntax ok | type ok (`MaybeString`), logic ok; syntax: statements inside an arm |
| 2 | ok; untyped `let`, commas, no `return` | **fail**: `type StringValue = StringValue(...)`, `type NoValue = NoValue` (name clashes); "" used as a sentinel |
| 3 | ok; block arm, no `return` | **fail**: `SomeString` has no field but is bound as `SomeString(s)` |
| 4 | ok; untyped `let`, block arm | variant named `String` shadows the type; block arm; logic ok |
| 5 | ok; syntax ok | **fail**: `None` declared in two types; `Boolean` is not a type |
| **Logic** | **5/5** | **2/5** (1 and 4) |
| **Syntax** | 2/5 | 0/5 |
| One shared type for both lookups | 5/5 (`Option<String>`) | 4/5 invent a general "maybe string" type (`MaybeString`, `StringValue`, `PresentString`, `StringOrEmpty`); 1/5 two per-field types |
