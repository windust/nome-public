# NOME-12 brief: null-free core and explicit absence

Source: [NOME-12](NOME-12), *S12, Null-free core and
explicit absence*. Context: *Introduction to Nome* (Confluence MN/7766017). Reference app: the
CounselorOffice client records (`<private path>`, baseline commit
`91f47d5`). Related spikes: NOME-3, NOME-7, NOME-8, NOME-10.

## Question

Should Nome keep implicit `null` out of its core and represent absence explicitly, and if so,
how? Compare a null-free core with a library `Option<T>` against checked nullable types (`T?`).
Then fix the rules at the boundaries: Java calls that may return null, and JSON or persistence
fields that may be omitted, explicitly null, or set.

The spike keeps this an open design decision. It produces hypotheses and experiments, not a
final decision.

## Where Nome stands today (revision 1)

- Revision 1 has **no `null` token and no way to write absence**. Every field and local holds a
  value. NOME-10 item P-8 (`Option<T>` in place of null) was deferred to this spike.
- Revision 1 has **closed sum types and an exhaustive `match`** (P-2, P-3), so a hand-written
  `type MaybeEmail = NoEmail | Email(value: String)` already works.
- Revision 1 has **no user-defined generics**. `List<T>` is the only type with a parameter, and
  it is built in. A library `Option<T>` needs either a second built-in generic or user generics.
- The translator infers types only partly (`toolchain/src/main/java/nome/translate/ModuleTranslator.java`),
  so flow-sensitive narrowing for `T?` would be new work.
- There is no Java interop, JSON or persistence boundary yet (NOME-8, NOME-7, NOME-5).

## Variants to compare

Semantics, tooling and the CRUD tasks stay the same across variants. Only how absence is written
and consumed changes.

- **O: `Option<T>`.** A built-in closed type `Option<T> = None | Some(value: T)`, consumed with
  the existing exhaustive `match`, plus a small helper set (to be argued: `orElse`, `map`, ...).
- **Q: checked nullable `T?`.** A `null` literal is allowed only in `T?`. Reading a `T?` as a `T`
  is a compile error until a check (`if (x != null)`) narrows it. Operators such as `?.` or `?:`
  are to be argued.
- **D: domain sum types only (control).** No new construct. Each optional field gets its own
  closed type, as revision 1 already allows. This isolates what a general construct adds.

Debaters may propose a variant, for example O with a `T?` spelling that lowers to `Option`, as
long as it is fully specified.

## What this discussion must produce

From NOME-12's completion criteria:
1. A **recommendation for core semantics**: which variant, with its operations, how it is
   consumed, and what it lowers to in Java.
2. **Boundary conversion rules**: Java returns that may be null or are unspecified, required
   fields, and JSON or persistence fields in three states (omitted, explicit null, value).
3. **Diagnostics**: the Nome-worded errors for misuse, each with a fix the agent can paste, in
   the style revision 1 already uses (for example, `add Conflict(booking) => ...`).
4. A **small conformance suite**: programs that must compile, programs that must be rejected
   with a given diagnostic, and boundary cases with expected values.
5. The **experiments** that would confirm or overturn the recommendation, runnable on the
   `nome` CLI (NOME-14) and the bench.

## Rubric dimensions

- Hidden-test pass rate on CRUD tasks that read, write and change optional fields.
- Missed cases: absent values the code never handles.
- Unsafe escapes: forced unwraps, `!!`, `.get()` without a check, or defaults that hide an absent
  value. Say whether each variant allows them.
- Agent editability, scored twice: **text edits** and **tool edits**, especially turning a
  required field into an optional one and the edits that ripple from it.
- Diagnostics: is the misuse caught at compile time, and does one repair round fix it?
- Boundary fidelity: are the three PATCH states kept apart end to end? Does a Java null reach
  Nome code silently?
- Small-model reliability: whether gemma4-class local models write each variant correctly.
- Human reviewability of the diffs, scored separately from agent correctness.
- Consistency with revision 1 (one way to do a thing; NOME-10 saw drift when two forms coexisted)
  and implementation cost in the toolchain, including generics.

## Shared example: optional client fields

In CounselorOffice at `91f47d5`, `Client` (`client/Client.java`) has 2 required name fields and
8 fields marked `@Nullable`: `dateOfBirth`, `email`, `phone`, `middleName`, `suffix`,
`preferredName`, `isMinor` (a nullable `Boolean`, which is three-valued) and `status`.
`ClientService.getProfileView` (lines 80 to 106) shows the usual handling:

- the full name uses `preferredName` only if it is present and not blank;
- the age line is `"N/A"` without a `dateOfBirth`, else the date and the age;
- the designation is `"Minor"` if the age is under 18 or `isMinor` is `TRUE`, else `"Adult"`.

`updateClient` replaces nullable fields wholesale, so a caller cannot say "leave
`preferredName` as it is": the three PATCH states do not exist in the app today.

A Nome version of the record, written in each variant, is the shared fixture:

```
record Client(id: ClientId, firstName: String, lastName: String,
              preferredName: <absent-able String>, email: <absent-able String>,
              dateOfBirth: <absent-able Date>, isMinor: <absent-able Bool>)
```

Tasks, in plain words (no symbol names):
1. **Display name.** Write the profile's full name and designation as `getProfileView` does.
2. **Required to optional.** `email` was required and becomes optional. Update every function
   that reads it. A seeded fixture has 3 readers: one formats it, one compares it, one passes it on.
3. **PATCH.** `PATCH /clients/{id}` takes `preferredName` omitted (leave it), `null` (clear it) or
   a string (set it). Write the decoding and the update so all three states survive.
4. **Java boundary.** A Java lookup `findEmail(id)` that may return null (for example a JPA
   repository or a `Map.get`). Wrap it so Nome code cannot see a raw null.

## Tool operations

For each variant, how does an agent address absence and what do these look like as tool calls
(read, insert, replace, delete, rename on an AST path)?
- Change a field's type from `T` to absent-able `T` (and back), and find every reader and every
  construction site that the change breaks (`readersOf(Client.email)`, `callers`).
- Add the missing branch the compiler asks for, as one insert at a match or check site.
- Add or remove a boundary wrapper at one Java call.
- What the compiler or tool reports for an unhandled absent value, an unsafe escape, and a
  boundary value that does not match its declared state.

NOME-2's provisional edit interface (T-6: whole-declaration edits by qualified name, hash guard,
explicit delete, atomic publish) and NOME-1's discovery tools (T-8 `callers`, T-10 `matchesOn`)
are the baseline these operations build on.

## Constraints (Nome's goals)

- Favor reliable LLM generation and editing over runtime performance.
- Keep source and diffs readable for humans; measure reviewability separately from agent
  correctness.
- Make behavior visible: immutable values, explicit effects, typed drafts, deliberate Java
  boundaries.
- Nome runs on the JVM. Errors are worded in Nome terms; raw javac text never reaches the agent.
- Measure each idea. One way to do a thing: two coexisting forms caused drift in NOME-10.

## Evidence already available

- **NOME-10 outcome** (`research/NOME-10/outcome.md`): P-8, `Option` with no `null` token, was
  "adopt provisionally" on opinion only. In check c2, gemma invented foreign library names
  (`.some`), and the outcome proposed "did you mean" diagnostics (T-4). Nome-worded diagnostics
  plus one repair round fixed every compile-class failure (c1).
- **Revision 1** (`spec/NOME-LANGUAGE.md`, commit `af72c0b`): sum types, exhaustive `match`, named
  construction and `with`. The missing-arm diagnostic carries a stub to paste.
- **CounselorOffice** (`91f47d5`): 163 `Optional<`, `== null` or `!= null` sites under
  `app/src/main`. Repositories return `Optional`, while entities use JSpecify `@Nullable`
  fields: both styles in one codebase.

## Subject checks available

The laptop gemma (`laptop/gemma4:e4b-it-qat`) can be given each variant's short description, one
example, and a task above, and asked for code. The `nome` CLI parses and compiles revision 1
only, so variant samples are scored by reading or by a small script under `$S/check/` (for
example: does every reader of `email` handle absence; is there an unsafe escape). Five samples
per variant per check.
