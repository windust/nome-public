# Nome language specification

This file describes the Nome language as the toolchain implements it today, plus the decisions
from research that are not built yet. Its revision history is `spec/REVISIONS.md`.

**Revision in force: 1** (the `rev1` grammar variant: `toolchain/src/main/antlr/nome/grammar/sketch0/Sketch0.g4`
plus the revision 1 checks in `Sketch0Grammar`). Revision 0 stays available as `--grammar sketch0`.

## How to read this file

Every item carries one status tag:

- **Implemented**: the parser accepts it, the translator handles it, and a test covers it. Sections
  1 to 3 contain only implemented items. The tag is therefore not repeated there.
- **Accepted, not built**: the maintainer accepted it; it waits for implementation in section 4. It moves
  to sections 1 to 3 when built, which cuts a revision.
- **Proposed (adopt provisionally)**: a research judgment, not yet accepted by the maintainer and not in the
  toolchain. Section 4 lists these with their spike.
- **Rejected** or **Deferred**: a research decision against the item, or a decision to wait. Listed
  with its spike so the trail stays visible.
- **Open**: nobody has decided. Section 5.

Authority: the `.g4` grammar is what the parser runs. Section 2 is its readable copy. When the two
disagree, the `.g4` file wins and this file gets fixed. The examples in `spec/examples/` are
compiled by `toolchain/src/test/java/nome/SpecExamplesTest.java`, so they are the executable part
of this spec.

## 1. Language in revision 1

### 1.1 Lexical structure

- Comments run from `//` to the end of the line.
- Statements need no separators. Write one per line.
- Integer literals are digits only, `[0-9]+`. Negative numbers come from the unary `-` operator.
- String literals use double quotes and may contain only the escapes `\\`, `\"` and `\n`. A literal
  cannot span lines.
- Names start with a letter or `_`, then letters, digits or `_`.
- Reserved words: `module`, `record`, `type`, `fn`, `let`, `var`, `if`, `else`, `while`, `match`,
  `return`, `true`, `false`, and `List`. The grammar gives each keyword its own token, so none can be
  used as a name. `with` is not reserved (P-14 is deferred).

### 1.2 Program structure

- A file is one module. Its first line is `module NAME`, and there is exactly one per file.
- After the module line, records, closed types and functions follow in any order.
- Records, closed types, variants and the module need different names: all become nested Java
  types.
- A file has no imports and no package clause.

### 1.3 Types

- `Int` is a 64-bit integer. `Bool` and `String` are the other scalar types.
- `List<T>` is a list of `T`. Lists nest: `List<List<Int>>`.
- A record name is a type. A closed type's name is a type; its variants are not.
- Every function parameter and return type is written. Every `let` and `var` type is written too.
  Omitting it (item P-1 in section 4) was tried and rejected for now.

### 1.4 Records and functions

```
record Point(x: Int, y: Int)

fn distance(a: Point, b: Point): Int {
  ...
}
```

- A record is immutable. Build it by field name, `Point(x = 1, y = 2)`, in any order; every field
  is given exactly once. The positional form `Point(1, 2)` is an error (P-5). Fields are evaluated
  in declaration order, not in the order written. A record may have no fields: `record Empty()`,
  built with `Empty()`.
- Read a field with `p.x`. Change one with a copy, `p.with(x = 5)`, which gives a new record with
  the named fields replaced and the others copied (P-7). `with` is the only form after a dot that
  takes arguments; there is no assignment to fields.
- A function body is a block, `{ ... }`. Every function returns a value through `return expr`.
  Blocks are mandatory: there is no single-statement or expression-only body.

### 1.5 Closed types and match

```
type Status = Active | Cancelled
type Reason = InvalidSlot | Conflict(booking: BookingId)

fn httpStatus(r: Reason): Int {
  return match (r) {
    InvalidSlot => 400
    Conflict(id) => 409
  }
}
```

- `type T = A | B(f: Int)` declares a closed type with exactly the listed variants (P-2). A variant
  may have fields. It lowers to a sealed Java interface with one record per variant.
- Build a variant without fields by its name, `Active` (or `Active()`), and one with fields by field
  name, `Conflict(booking = id)`. Values of closed types compare by value with `==`.
- `match (e) { arms }` is an expression. Its subject must be a closed type, and it needs exactly
  one arm per variant (P-3, keyword per P-4). A `_` arm, a missing variant, a repeated variant, or
  a variant of another type is an error. The missing-variant error lists the arms to add.
- An arm is `Variant => expr`, one per line. `Conflict(id) => ...` binds the fields by position;
  the number of names must match the fields, and `_` skips one. `Conflict => ...` ignores the
  fields. An arm may be `fail("...")`.
- The arms' value is the match's value. The type of the first arm that has one is the match's
  type, and javac checks the rest.

### 1.6 Statements

| Form | Meaning |
|---|---|
| `let x: T = expr` | Immutable local. The type is required. |
| `var x: T = expr` | Mutable local. The type is required. |
| `x = expr` | Assignment. Only a `var` can be assigned. |
| `if (cond) { ... } else if (cond) { ... } else { ... }` | Conditional. The condition is parenthesized. |
| `while (cond) { ... }` | Loop. |
| `return expr` | Return from the function. |
| `f(args)` | A call used as a statement, usually `fail(...)`. |

There is no `for` loop, `break`, `continue`, `switch`, or `null`. `match` is an expression (1.5).

### 1.7 Expressions

Binary operators group left to right, except relational operators, which do not chain:
`a < b < c` is an error (P-16); write `a < b && b < c`. Precedence from tightest to loosest:

| Level | Operators |
|---|---|
| postfix | field access `e.name`, copy-with `e.with(...)`, index `e[i]` |
| unary | `!e`, `-e` |
| multiplicative | `*`, `/`, `%` |
| additive | `+`, `-` |
| relational | `<`, `<=`, `>`, `>=` |
| equality | `==`, `!=` |
| and | `&&` |
| or | `||` |

Primary expressions:

- integer, `true`, `false` and string literals
- list literal `[a, b, c]`, or `[]`
- a name, `x`
- a call `f(a, b)`: functions and built-ins take arguments by position
- a construction `Point(x = 1, y = 2)` of a record or variant, by field name
- a `match` expression (1.5)
- a parenthesized expression `(e)`

Calls name a function or a built-in directly. There are no method calls apart from `with`, so
`s.length()` is an error.

Semantics:

- `+` joins two Strings. For a String and an Int, convert the Int with `str`: `"n = " + str(n)`.
- `s[i]` on a String is a one-character String. `xs[i]` on a List is the element.
- `==` and `!=` on Strings, records and closed types compare values, not identity.

### 1.8 Built-ins

These three are the only functions available. There is no standard library, no imports, and no
Java calls.

- `len(s)`: the length of a String or a List, as an `Int`.
- `str(n)`: an `Int` as a `String`.
- `fail("message")`: stops with an error whose message is exactly the given text.

## 2. Grammar in revision 1 (EBNF)

Readable copy of `Sketch0.g4`. The `.g4` file parses revision 0 and revision 1 together; the
checks listed after the grammar make it revision 1. Terminals are in quotes; `NAME`, `INT` and `STRING` are the lexer
tokens described in 1.1.

```ebnf
file         = "module" NAME { recordDecl | typeDecl | functionDecl } EOF ;
recordDecl   = "record" NAME "(" [ params ] ")" ;
typeDecl     = "type" NAME "=" variant { "|" variant } ;
variant      = NAME [ "(" [ params ] ")" ] ;
functionDecl = "fn" NAME "(" [ params ] ")" ":" type block ;
params       = param { "," param } ;
param        = NAME ":" type ;

type         = "List" "<" type ">" | NAME ;
block        = "{" { stmt } "}" ;

stmt         = ( "let" | "var" ) NAME [ ":" type ] "=" expr
             | NAME "=" expr
             | ifStmt
             | "while" "(" expr ")" block
             | "return" expr
             | expr ;
ifStmt       = "if" "(" expr ")" block [ "else" ( ifStmt | block ) ] ;

expr         = expr "." NAME "(" [ namedArgs ] ")" (* copy-with; only "with" is valid *)
             | expr "." NAME                       (* field *)
             | expr "[" expr "]"                   (* index *)
             | ( "!" | "-" ) expr                  (* unary *)
             | expr ( "*" | "/" | "%" ) expr
             | expr ( "+" | "-" ) expr
             | expr ( "<" | "<=" | ">" | ">=" ) expr
             | expr ( "==" | "!=" ) expr
             | expr "&&" expr
             | expr "||" expr
             | "match" "(" expr ")" "{" { arm } "}"
             | NAME "(" namedArgs ")"              (* construction by field name *)
             | NAME "(" [ args ] ")"               (* call; Empty() for a record without fields *)
             | NAME
             | INT
             | "true" | "false"
             | STRING
             | "[" [ args ] "]"
             | "(" expr ")" ;
args         = expr { "," expr } ;
namedArgs    = namedArg { "," namedArg } ;
namedArg     = NAME "=" expr ;
arm          = NAME [ "(" [ binders ] ")" ] "=>" expr ;
binders      = NAME { "," NAME } ;
```

The grammar lists the binary alternatives in precedence order, so ANTLR gives them the precedence
shown in 1.7.

The grammar text alone does not show these rules. They are checked after parsing:

- In `Sketch0Grammar` (revision 1 variant): a missing local type (`let n needs a type: write let n:
  <Type> = ...`); positional construction of a record or variant (`build Slot by field name:
  Slot(start = ..., end = ...)`); a chained comparison (`comparisons do not chain: ...`).
- In the translator: `match` exhaustiveness and arms, field names in constructions and `with`,
  methods other than `with`, and duplicate type names.

## 3. Examples

Both files compile under revision 1 today (`SpecExamplesTest`).

- `spec/examples/tour.nome`: one function per construct in sections 1.4 to 1.8.
- `spec/examples/hamming.nome`: a complete small program, the Hamming distance.

Rejected programs, with the diagnostics the toolchain prints:

```
fn f(): Int {
  let n = 1          // error: let n needs a type: write let n: <Type> = ...
  return n
}

fn g(): Point {
  return Point(1, 2) // error: build Point by field name: Point(x = ..., y = ...)
}

fn h(r: Reason): Int {
  return match (r) { // error: match on Reason misses Conflict: add Conflict(booking) => ...
    InvalidSlot => 400
  }
}
```

## 4. Decided in research, not in the toolchain

Nothing in this section is in revision 1. Items built in revision 1 (P-2, P-3, P-4, P-5, P-7,
P-16) moved to sections 1 and 2; `spec/REVISIONS.md` keeps their trail. Each item needs the maintainer's acceptance before anyone
implements it. The judge's tag is a recommendation, not an acceptance. A revision is cut only when
an item is implemented (see `spec/REVISIONS.md`).

### 4.1 Language

| ID | Item | Status | Spike | Changes revision 1? |
|---|---|---|---|---|
| P-1 | Local types may be omitted (`let n = 1`), the `sketch0-infer` variant | Rejected for now | NOME-10 (c1: no gain, a new failure class) | No |
| P-6 | For-each loop: `for (x in xs) { ... }` | Deferred (2026-12-10) until H11 runs a `while` control; the Minimalist dissents | NOME-10 | Adds syntax |
| P-8 | `Option<T> = None \| Some(value: T)` as a built-in generic, consumed only by exhaustive `match`; lowers to a sealed interface with `None`/`Some` records | Adopt with experiment (NOME-12 experiments 1, 2, 4); O versus Q stays open | NOME-10, NOME-12 (logic 15/15, syntax 6/15) | Adds a built-in generic |
| P-20 | No implicit `null` in core values and no `null` token in the core | Adopt (unanimous; revision 1 already has none) | NOME-12 | No |
| P-21 | Checked nullable `T?`: no `!!`, `?.` or `?:`; `==` needs non-null operands; narrowing that flows past an early `return` | Deferred, live alternative to P-8, decided by NOME-12 experiments 1 and 2 | NOME-12 (c2 syntax 5/5 with early-return narrowing, 0/5 without) | Would add syntax and flow narrowing |
| P-22 | Per-field domain sum types (D) as the only way to write general absence | Rejected | NOME-12 (c3: D 2/5, O 5/5; models rebuilt `Option` by hand) | No |
| P-23 | Three-state PATCH input as a per-field closed sum (`Keep \| Clear \| Set(value)`), decoded at the JSON boundary; a built-in `Patch<T>` is deferred to a second endpoint, user generics, or experiment 3 | Adopt with experiment (NOME-12 experiment 3; Task 3 never checked; variant-name collisions open) | NOME-12 | No (revision 1 can write it) |
| P-24 | Helpers on `Option`: `orElse`, `get`, `!!` | Rejected for now; `orElse` reopens on NOME-12 experiment 6 | NOME-12 (`orElse` used 0/5) | No |
| P-25 | Java boundary: no raw null reaches Nome; nullable or unannotated reference returns enter as `Option<T>` through an explicit wrapper. Trusting `@NullMarked` code with a generated `requireNonNull` is open | Adopt with experiment (NOME-12 experiment 5); part of P-15 | NOME-12 | Adds a boundary rule |
| P-26 | An `if … else` expression, or block-bodied `match` arms | Adopt with experiment (NOME-12 experiment 1); ties into P-10 | NOME-12 (c2: every O syntax failure) | Adds syntax |
| P-27 | `==` on `Option` values | Open (gap the NOME-12 judge raised) | NOME-12 | Open |
| P-28 | `java.util.Optional` in exported Java signatures | Deferred to NOME-8 | NOME-12 | No |
| P-9 | Two body forms side by side (`= expr` and a block) | Rejected | NOME-10 (M drifted 3/5) | No |
| P-10 | Which single body form: block with `return`, or last expression with early `return` | Deferred | NOME-10 | Open (see section 5) |
| P-11 | Comprehension syntax | Rejected | NOME-10 (unanimous) | No |
| P-12 | `->` for both match arms and lambdas | Rejected | NOME-10 | No |
| P-13 | Path updates inside `with`, `a.with(schedule.slot.start = t)` | Deferred, gated on NOME-3 experiment X1 (4 to 1; the type-safety designer dissents for conditional adoption). If adopted: paths walk immutable record fields only, never a closed type or a list index; overlapping paths are an error naming both; every right-hand side reads the original receiver; it lowers to nested `with` | NOME-10, TEST-0, NOME-3 (c1 depth 3: compile-and-test 4/5 vs `with` per level 2/5, value 5/5 vs 4/5; path uptake 1/5 at depth 2) | Would add syntax |
| P-29 | Named arguments required on every call with two or more arguments; unary calls stay positional. Calls and constructions then bind the same way (P-5) | Adopt with experiment (NOME-3 X3: names against distinct types without wrappers, multi-file) | NOME-3 (c2: named 5/5, positional 0/5 with 5 silent swaps) | Adds syntax |
| P-30 | Names required only when a signature repeats a parameter type | Rejected (a signature change would flip the syntax at every call site) | NOME-3 | No |
| P-31 | Discarding a non-Unit result is an error: "result of `book` (`Booked`) is unused". A partial check; `callers(book)` audits obligations it cannot see | Adopt with experiment (NOME-3 X5) | NOME-3 | Adds an error |
| P-32 | Positional results (tuples, R-P) and labeled results (R-L) | R-P rejected for now; R-L deferred, reopens for private helpers only on NOME-3 X5. Named records (P-5) stay the one result form | NOME-3 (untested) | No |
| P-33 | Mutable record fields (U-M) | Rejected (unanimous; snapshots alias by construction, untested) | NOME-3 | No |
| P-34 | Scoped builders, `a.edit { slot.start = t }` (U-B) | Rejected for now; reopens on NOME-3 X7 (dependent changes). The edit-protocol engineer dissents for deferral | NOME-3 (c3: 3/5, 2 lost to assignment drift) | No |
| P-35 | Nominal ID types (`PracticeId`, `ClientId`, role-distinct IDs) as a library convention that complements named arguments | Adopt (library convention, not syntax) | NOME-3 (c2 T arm: 0 swaps, confounded by wrappers that name the type) | No |
| P-36 | Deterministic, total binding: every reference in a valid program resolves to exactly one declaration, and an unresolved reference is a compile error | Adopt (judge's tag; all five debaters) | NOME-11 | No (states what the compiler must already do) |
| P-37 | No overloading of Nome functions: one declaration per name per module, with a "declared twice" diagnostic. Revision 1 accepts overloads today by accident (the spec is silent) | Adopt with experiment (NOME-11 X3 unsteered generation, X4 signature spelling); split 3 to 3 on opinion | NOME-11 (c2: 0/10 overloads, steered prompt; c1 R: 5/5 signatures spelled right) | Adds an error |
| P-38 | Comments as grammar nodes, with a dangling comment a parse error | Rejected (nobody held it by round 5); reopens on NOME-11 X7 | NOME-11 | No |
| P-39 | Canonical format (T-5) as a validity rule | Deferred (NOME-11 X8, format churn); the Minimalist dissents for adoption | NOME-11 | No |
| P-14 | Making `with` an illegal identifier | Deferred (untested) | NOME-10 | No |
| P-15 | Syntax for effects, typed drafts, and the Java boundary | Not discussed (a gap) | brief constraints | Open |
| P-17 | Requirement links: a `requirement` declaration plus `enforces <req>` on each enforcing declaration, resolved by the compiler (NOME-1 TR-5) | Deferred (no measured gain with the code in view; experiments E2, E3, E6) | NOME-1 | Would add syntax |
| P-18 | Central `requirement` block with `entries:`, `enforcedBy:`, `reports:` and a reachability check (TR-6) | Rejected (withdrawn by its author) | NOME-1 | No |
| P-19 | `// REQ <name>` comments as a supported convention (TR-8) | Rejected (two-form drift, rot); kept as a bench arm | NOME-1 | No |

### 4.2 Tooling (not language)

| ID | Item | Status | Spike |
|---|---|---|---|
| T-1 | Nome-worded diagnostics, with no raw javac text | Proposed (adopt provisionally) | NOME-10 (c1: one javac leak) |
| T-2 | One fed-back repair round in the agent loop | Proposed (adopt provisionally) | NOME-10 (c1: repair 2/2) |
| T-3 | Reject catch-alls over a closed type | Built in revision 1, as an error (P-3 forbids the `_` arm) | NOME-10 |
| T-4 | "Did you mean" suggestions for foreign library names (`.some` → `any`) | Proposed (adopt provisionally) | NOME-10 (c2) |
| T-5 | Canonical formatter in CI | Proposed (adopt provisionally; no measured effect) | NOME-10 |
| T-6 | Edit interface: whole-declaration edits by qualified name, with a per-declaration hash guard, explicit delete and atomic publish | Proposed (provisional; experiments E1–E12 open) | NOME-2 |
| T-7 | Node-path edits (P format) | Deferred; L and T rejected as agent formats | NOME-2 |
| T-8 | `callers(sym)` read tool, each result flagged reachable from an entry point, test-only, or uncalled (TR-1) | Proposed (provisional) | NOME-1 |
| T-9 | Dead-declaration warning, "no callers from any entry point", in Nome terms; a warning, not a gate (TR-2) | Proposed, pending experiment E1 | NOME-1 |
| T-10 | `matchesOn(type)` variant-consumer query, kept as an inventory separate from enforcement sites (TR-3) | Proposed (provisional) | NOME-1 |
| T-11 | `trace(id)` / `whoEnforces(sym)` output that separates declared links from derived candidates (TR-4) | Deferred (needs P-17 or T-12) | NOME-1 |
| T-12 | Checked sidecar requirement map (TR-7) | Deferred (bench arm only) | NOME-1 |
| T-13 | Variant-coverage warning, "reports InvalidSlot but no requirement names it" (TR-9) | Rejected for now (prediction failed; misses checks routed through `None`) | NOME-1 |
| T-14 | Test-derived boundary-trace report (TR-10) | Deferred (experiment E5) | NOME-1 |
| T-15 | Smart-constructor idiom (`ValidSlot.of`) in library guidance, not syntax (TR-11) | Deferred (experiment E7) | NOME-1 |
| T-16 | Nome-worded diagnostics, each with a pasteable fix, for commas between `match` arms, untyped `let`, and a missing `return` | Adopt (judge's tag) | NOME-12 (arm commas in 14 of 40 samples, all variants) |
| T-17 | Type-mismatch diagnostic for absence: `c.email is Option<String>, not String: match (c.email) { None => ... Some(email) => ... }` | Adopt with experiment (NOME-12 experiment 2, repair column) | NOME-12 |
| T-18 | Absence conformance suite seed (must compile, must be rejected, boundary cases, and the hidden-test-only `None => Differs` case) | Proposed (provisional) | NOME-12 |
| T-19 | Tool-only path-update operation: a hash-guarded batch of resolved record-field paths and values, overlap rejection, emitted as ordinary nested `with` through T-6 | Adopt with experiment (NOME-3 X1, against U-P text) | NOME-3 |
| T-20 | Untyped-`let` diagnostic that offers the inferred typed rewrite, `let w: Time = ...` (extends T-16) | Adopt; confirm with NOME-3 X2 | NOME-3 (5 of 8 failed samples in c1 and c3) |
| T-21 | Lint for a constructor that copies every field from `a`: "use `a.with(...)`". An editability aid; P-5 already rejects a rebuild missing a new field | Adopt with experiment | NOME-3 (c3: 3/5 rebuilt a record) |
| T-22 | `rename(sym, to)` over binding-attributed references, with a status in Nome terms (T-1), a preview diff and atomic apply on T-6. Needs cross-module calls first | Adopt with experiment (NOME-11 X1 discovery confound, X5 coverage) | NOME-11 (c1 on Java via OpenRewrite: one rename call 5/5, fragments 0/5, whole methods after `callers` 0/5) |
| T-23 | `changeSignature(sym, insert param at i, caller value)` | Adopt with experiment (never run; task 2 on the Java harness first) | NOME-11 |
| T-24 | Coverage rule: no empty success. An op with missing inputs or unresolved candidate spans returns FATAL with them, and incomplete coverage is told apart from a verified no-op | Adopt | NOME-11 (c3 run 2: OpenRewrite changed 0 files and reported nothing when the declaring file was missing) |
| T-25 | Gate the result, not the input: a broken caller is repaired in the same staged batch, and publish checks that every old-binding site is accounted for and the result builds | Adopt with experiment (NOME-11 X2) | NOME-11 (reviewer's malformed-caller counterexample) |
| T-26 | Repair lane: guarded span batches against batched T-6 declarations. Whole-declaration T-6 is rejected as a multi-site mechanical path and kept for single-declaration edits | Adopt with experiment (NOME-11 X2) | NOME-11 (c1 M arm 0/5, all retyping errors) |
| T-27 | Typed declarative rules (pattern to template, binding guards, type-checked before any site changes). Agent-written visitors (B-I) are rejected | Deferred (trigger: NOME-11 X2, or a third pattern-shaped migration such as P-29) | NOME-11 |
| T-28 | Comments and whitespace kept by the lexer as trivia; ops patch bound spans; comments inside replaced spans need explicit placement. Prerequisite for any AST rewrite (the lexer skips comments today) | Adopt | NOME-11 |
| T-29 | `rename` and `changeSignature` return a WARNING listing comments and strings that mention the old name | Adopt with experiment (NOME-11 X6) | NOME-11 (c3 run 1 left a stale comment; run 3 renamed a log string and still passed) |
| T-30 | Replay check (a second run changes nothing) and before/after tests for every op and rule; T-5 applied to new or changed syntax on publish | Adopt | NOME-11 |
| T-31 | Signature addressing for Java `extern` symbols, selected from displayed signatures rather than retyped; symbol lookup starts as a per-snapshot compiler binding scan, not a persistent index | Adopt with experiment (NOME-11 X4) | NOME-11 |

T-6 and T-7 are how an agent edits a program. They sit in tooling, not in the language, and their
experiments belong to NOME-15 (see `research/NOME-2/outcome.md`). Nothing in them changes what a
valid program is.

T-8 to T-15 come from NOME-1 (spec-to-code distance). T-8 to T-10 are read-only discovery for NOME-15,
on the T-6 addressing scheme. NOME-1's experiments E1 to E9 (`research/NOME-1/outcome.md`) decide
whether P-17 reopens.

## 5. Open questions

Each one is also listed in the judge's outcome for its spike.

- Which body form (P-10). The guard-clause form, the expression-only form, and the hybrid are all
  untested.
- Whether `with` stays a legal identifier (P-14).
- Effects, typed drafts and the Java boundary (P-15). The brief requires them; no discussion covered
  them.
- Equality on Lists. Section 1.7 covers Strings, records and closed types only.
- Division by zero and `Int` overflow. Revision 1 does not specify either.
- Parser error recovery. Not discussed.
- Does an authored requirement link beat a derived `callers` index when the agent cannot see the
  whole program (P-17, T-8)? NOME-1 measured only a fixture that fit in the prompt.
- Is listing a dead duplicate an error, or an artifact of the task's wording (T-9, experiment E1)?
- O against Q for the core spelling of absence (P-8, P-21). NOME-12's checks tie on logic; each
  needs a feature revision 1 lacks (an `if` expression, or early-return narrowing).
- Must variant names be unique across closed types? If so, per-field `Keep | Clear | Set` collides
  at the second PATCH field, and a built-in `None`/`Some` reserves those names (P-23).
- Nested absence (`Option<Option<T>>`, `List<Option<T>>`) and how a second built-in generic
- Named arguments against distinct ID types (P-29, P-35). NOME-3's c2 typed arm wrapped literals in their type, so it did not separate the two; a wrong value under the right label (`transfer(from = destination, to = source)`) defeats names but not distinct types.
- Cross-module calls. Revision 1 compiles each module alone and has no `Module.fn` calls, so no Nome refactoring (T-22 to T-26) can be built or measured until they exist (NOME-11).
- Does a `callers` list plus one repair round close the gap between fragment edits and `rename` (NOME-11 X1, H2)? NOME-11's fragment arm never got the callers list.
- Positional record construction after a field reorder (NOME-10 H12) is still unrun; P-5 rests on argument and on the call result in NOME-3 c2 (experiment X4).
- Human reviewability of update and call forms. No claim is allowed until NOME-3's review lane (X8) runs.
  interacts with `List`.

## Source reports

- `research/NOME-10/outcome.md`: language design, syntax and grammar (sketch A, leading)
- `research/NOME-2/outcome.md`: edit representation (S, leading)
- `research/NOME-1/outcome.md`: spec-to-code distance (no link construct yet; discovery tools first)
- `research/NOME-12/outcome.md`: null-free core and explicit absence (O provisional; O against Q open)
- `research/NOME-3/outcome.md`: value and result forms (named records and `with` stand; named arguments for multi-argument calls; P-13 gated on X1)
- `research/NOME-11/outcome.md`: lessons from refactoring tools (fixed `rename` first, coverage rule, comments as trivia; overloading ban gated on X3 and X4)
- `toolchain/docs/rev1-reference.md`: the LLM-facing reference for revision 1. It copies section 1
  and must be kept in step with it until we decide whether to merge the two.
- `toolchain/docs/sketch0-reference.md`: the LLM-facing reference for revision 0, frozen with the
  `sketch0` variant.
