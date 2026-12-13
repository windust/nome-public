# NOME-10 brief: programming language design, syntax, and grammar

Source: [NOME-10](NOME-10), *S10, Programming language
design, syntax, and grammar*. Context: *Introduction to Nome* (Confluence MN/7766017).

## Question

Which principles of good language design should guide Nome's syntax and grammar? And what
should Nome's surface syntax look like, given that its first users are coding agents (LLMs) and
that humans must still review the result?

## What this discussion must produce

From NOME-10's completion criteria:
1. A **design rubric** for judging syntax choices.
2. **Annotated examples**: at least two syntax sketches with equivalent semantics, each written
   out for the two shared examples below.
3. A **candidate grammar outline** for the leading sketch.
4. A **prioritized decision list** of what belongs in syntax, what in tooling (formatter,
   compiler diagnostics, AST edit protocol), and what in libraries.

The discussion produces hypotheses and experiments. It does not take final decisions.

## Rubric dimensions to evaluate (from NOME-10)

Consistency · composability · ambiguity · precedence · naming and scoping · error recovery ·
diagnostics · formatting (a canonical formatter) · evolution · human reviewability · agent
generation · agent editability.

## Constraints (Nome's goals)

- Favor reliable LLM generation and editing over runtime performance. Revisit only when a
  measured workload needs it.
- Keep source and diffs readable for humans. Measure human reviewability separately from agent
  correctness.
- Make important behavior visible: immutable values, explicit effects, typed drafts, and
  deliberate Java boundaries.
- Nome runs on the JVM and interoperates with Java and Spring.
- Measure each idea. Compare grammar choices with equivalent semantics.

## Shared example 1: booking (CounselorOffice appointment booking)

Semantics to express in each sketch:

```
records:  Slot(start: Time, end: Time)          -- half-open interval [start, end)
          Booking(id: BookingId, clinician: ClinicianId, client: ClientId, slot: Slot, status: Status)
          Status = Active | Cancelled
result:   BookResult = Booked(Booking) | Rejected(reason: Reason)
          Reason = InvalidSlot | Conflict(with: BookingId)

book(request: (clinician, client, slot), existing: List<Booking>, newId: BookingId) -> BookResult
  - if slot.start >= slot.end            -> Rejected(InvalidSlot)
  - if any existing booking b with b.status == Active, b.clinician == request.clinician,
    and overlaps(b.slot, slot)           -> Rejected(Conflict(b.id))
  - otherwise                            -> Booked(new Active booking)
overlaps(a, b) = a.start < b.end && b.start < a.end      -- adjacent slots do not overlap
```

The effect of saving the booking is out of scope here (NOME-5 covers it). This is the pure
decision.

## Shared example 2: nested update

Return a copy of booking `b` whose slot ends at `newEnd` and whose status is `Cancelled`.
Prior discussion of this update form is in `research/TEST-0/outcome.md`. Its provisional result:
named copy-with (`b.with(slot = b.slot.with(end = newEnd))`) as the one documented form, with
path updates deferred until depth-3 checks.

## Evidence already available in this repository

- **Sketch 0** (`toolchain/docs/sketch0-reference.md`) is the plain Java-like placeholder
  grammar. A translator to Java exists (`nome` CLI, NOME-14).
- **Gemma baseline on sketch 0** (`bench/runs/`, Exercism starter exercises, scored by
  machine): gemma4:e4b-it-qat passed 16 of 18 on its first run. Of the two failures, one was a
  translator bug (a Java keyword used as a Nome name, now fixed). The other was a model writing
  `let n = number` with no type annotation, although the reference says types are required.
- **TEST-0** subject check (2 samples per variant): with one example in the prompt, gemma wrote
  all three update forms correctly. It drifted once, toward named constructor arguments.

## Subject checks available

Subject checks can now run on the laptop gemma (`laptop/gemma4:e4b-it-qat`). Claims about new
syntax sketches are still scored by reading, because only sketch 0 has a parser. A prediction
about sketch-0-style choices (for example, required type annotations) can be scored by machine
with `bench/exercism_bench.py`.
