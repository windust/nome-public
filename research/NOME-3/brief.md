# NOME-3 brief: value and result forms for agent-led API evolution

Source: [NOME-3](NOME-3), *S03, Language features for
agents*. Context: *Introduction to Nome* (Confluence MN/7766017). Reference app: CounselorOffice
appointment booking (`<private path>`, baseline commit `91f47d5`, the
same baseline as NOME-12). Related: NOME-10 (P-5, P-7, P-13, H12), TEST-0 (path updates),
NOME-12 (absence), NOME-7 (schema evolution), NOME-8 (Java boundary).

## Question

Which value and result forms make agent-led API evolution safer? Two parts:

1. **Results and records.** When a function returns several values, or a record's shape
   changes, which form lets an agent update every caller without missing one or swapping
   values: named records, positional results, or labeled results?
2. **Updates.** When an agent changes part of a value, which form avoids dropped fields, stale
   copies and aliasing bugs: mutable updates, immutable reconstruction, path updates, or scoped
   builders? Java deep copy at a mutable boundary is tested separately.

The spike produces hypotheses and experiments, not a final decision.

## Where Nome stands today (revision 1)

- **Records are immutable and built by field name only** (P-5): `Point(x = 1, y = 2)`. The
  positional form is a compile error. NOME-10's H12 (positional construction swaps values after
  a field reorder) was never tested, so P-5 rests on opinion.
- **One-field changes use copy-with** (P-7): `b.with(status = Cancelled)`. A nested change
  repeats the receiver: `b.with(slot = b.slot.with(end = e))`. There is no field assignment.
- **Path updates** (`b with { slot.end = e }`, P-13) are deferred until depth-3 checks. TEST-0
  found the decisive question is depth 3 or more, and ran only 2 samples per variant.
- **No tuples, no multiple return values, no user generics.** A function that returns two
  things declares a record or a closed type.
- **Function calls take arguments by position** (`f(a, b)`), unlike constructions. This is a
  live swap risk that P-5 does not cover.
- `var` locals exist; records have no mutable fields. There is no Java interop yet (NOME-8).

## Variants to compare

Semantics, tooling and tasks stay the same across variants. Debaters may propose a variant if
they specify it fully.

**Results** (what a function returns, and how callers read it):
- **R-N: named record** (revision 1). `record Booked(id: AppointmentId, warnings: List<String>)`,
  read as `r.id`.
- **R-P: positional result.** A tuple type `(AppointmentId, List<String>)`, read by
  destructuring: `let (id, warnings) = book(...)`.
- **R-L: labeled result.** An undeclared labeled tuple `(id: AppointmentId, warnings: List<String>)`,
  read as `r.id` or destructured by label.

**Updates** (changing part of a value):
- **U-M: mutable fields.** `a.slot.end = e`, with records that allow assignment. Aliasing is
  possible.
- **U-W: immutable copy-with per level** (revision 1). `a.with(slot = a.slot.with(end = e))`.
- **U-P: path update.** `a.with(slot.end = e, status = Rescheduled)`: one expression names the
  path once.
- **U-B: scoped builder.** `a.edit { slot.end = e; status = Rescheduled }`: assignments inside a
  scope build a new immutable value; the original is unchanged.

**Calls** (the positional-argument gap): whether function calls should also take named
arguments, or whether distinct nominal ID types (`PracticeId`, `ClientId`, `LocationId`) make
positional calls safe.

## What this discussion must produce

From NOME-3's completion criteria:
1. A comparison of **missed callers, swapped values, aliasing, dropped fields and edit cost**
   for each variant, with what is measured and what is opinion.
2. A recommendation, to be tested, for result forms and for update forms, and whether P-5,
   P-7 and P-13 stand.
3. A **human review lane**: how a human reviewer will be measured before anyone claims a
   human-versus-agent tradeoff. No such claim without it.
4. **Diagnostics** in Nome terms for each failure class the compiler can catch.
5. The **experiments** that would confirm or overturn it, runnable on the `nome` CLI and bench.

## Rubric dimensions

- **Missed callers:** after a result or record changes, callers left un-updated (and whether
  they still compile).
- **Swapped values:** same-typed values exchanged at construction, call or destructuring, and
  whether anything catches it.
- **Dropped fields:** a field lost or reset in an update, or a new field never filled.
- **Aliasing and snapshots:** a value kept as a "before" snapshot changing when the "after" is
  edited.
- **Agent editability, scored twice: text edits and tool edits**, including edit cost (lines
  and declarations touched, tokens).
- **Diagnostics:** caught at compile time, and fixed in one repair round?
- **Small-model reliability:** does gemma4-class output stay in the variant's syntax (TEST-0 and
  NOME-10 saw drift to foreign forms)?
- **Human reviewability** of the diff, scored separately from agent correctness.
- **Consistency with revision 1** (one way to do a thing) and toolchain cost of each form.

## Shared example: appointment booking

At `91f47d5`, `appointment/Appointment.java` takes 8 positional constructor arguments, three of
them `Long` IDs (`practiceId`, `clientId`, `locationId`), plus `date`, `startTime`,
`durationMinutes`, `procedureCode`. `AppointmentService.book` (lines 44 to 57; it builds the `Appointment` at line 48) has the same 8
positional parameters plus `clinicianName`, returns `void`, and is called once, from
`BookingFormController` (line 77). `AppointmentBlock` is a record with three `String` fields
(`time`, `clientName`, `hour`). Swapping two of these compiles in Java.

A Nome version is the fixture:

```
record Slot(date: Date, start: Time, minutes: Int)
record Appointment(id: AppointmentId, practice: PracticeId, client: ClientId,
                   slot: Slot, procedure: String, location: LocationId, status: Status)
type Status = Booked | Rescheduled | Cancelled
```

Tasks, in plain words (no symbol names):
1. **Result grows.** `book` returned the new appointment's id. It now also returns a list of
   warnings (for example, outside office hours). Update the function and its 3 seeded callers:
   one shows the id, one logs the warnings, one passes the id on.
2. **Record grows and reorders.** `Appointment` gains a required `clinician` id, inserted
   between `practice` and `client`. Update the 3 construction sites (one in a test).
3. **Nested update.** Reschedule: change the slot's start time and set the status to
   `Rescheduled`, at depth 2 (`slot.start`) and at depth 3 (with `slot` moved under a
   `schedule` record). Every other field must survive.
4. **Snapshot.** Keep the appointment as it was before a reschedule, for an audit line that
   prints before and after. The "before" must not change.
5. **Java boundary (separate).** A Java service hands back a mutable `java.util.List` and a
   mutable Java object. Nome keeps them; the Java side later mutates its copy. What must Nome
   copy, and when?

## Tool operations

For each variant, how does an agent address the construct, and what are these as tool calls
(read, insert, replace, delete, rename on an AST path)?
- Add a field to a record (or a component to a result), then find every construction site and
  every reader the change breaks (`callers`, `constructionsOf(Appointment)`, `readersOf`).
- Reorder or rename a field: is that one `rename` operation with no call-site edits (named),
  or an edit at every site (positional)?
- Change one nested field in an update: the address of the update expression and of the path
  segment inside it.
- What the compiler or tool reports for a missing field, an unknown field, a destructuring arity
  mismatch, and an assignment to an immutable value.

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

- **NOME-10 outcome** (`research/NOME-10/outcome.md`): named-only construction (P-5) and
  copy-with (P-7) adopted on argument; experiment 5 (H12, positional with nominal ID types versus
  named) is the planned test and never ran.
- **TEST-0 outcome** (`research/TEST-0/outcome.md`): manual reconstruction was dominated; copy-with
  and path update tied at depth 2 on 2 samples each; F# needed bug fixes for nested
  copy-and-update (PR #18964, #18927).
- **Revision 1** (`spec/NOME-LANGUAGE.md`, `af72c0b`): named construction, `with`, exhaustive
  `match`, no tuples, positional calls.
- **NOME-12**: models used `match` correctly but often broke syntax around it (commas between
  arms, a missing `if` expression). Syntax drift, not logic, was the main small-model failure.

## Subject checks available

`homelab/gemma4:e4b-it-qat` (home Ollama server, `num_ctx` 16384) can be given each variant's
short description, one example and a task above, and asked for code. The `nome` CLI compiles
revision 1 only (R-N, U-W), so other variants are scored by reading or by a script under
`$S/check/` (for example: is every field present, are any same-typed values swapped). Five
samples per variant per check.
