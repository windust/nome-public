# NOME-2 brief: AST editing and compiler feedback

Source: [NOME-2](NOME-2), *S02, AST editing and
compiler feedback*. Context: *Introduction to Nome* (Confluence MN/7766017). Build task that will
implement the result: [NOME-15](NOME-15) (`nome edit`
and a tool-mode bench).

## Question

Which edit representation, and which compiler feedback, help coding agents make small,
correct changes to Nome code? In particular: how should an agent **find and address** the code
it changes, and how should tools **add, update and delete** language constructs?

## Variants to compare (from NOME-2)

- **L: guarded line edits.** Replace lines 12–15. The edit carries the expected current text
  or a hash, and is rejected if the file changed since the agent read it.
- **S: symbol-addressed text fragments.** Replace the text of `Booking.book`, or of
  `Reasons.httpStatus`. The address is a symbol name and the payload is source text.
- **T: structured subtree edits.** Operations on AST paths, for example
  `insert Reasons.httpStatus/match arm OutsideHours(open) => 422`, `delete Booking.field[notes]`,
  `rename Reason.Conflict.with -> booking`. The payload is a typed node, not free text.

## What this discussion must produce

From NOME-2's completion criteria:
1. A **worked edit transcript** for the booking change below under each variant, by reading,
   with the tool calls written out.
2. The **failure classes** to measure: wrong targets, rejected edits, regressions, and cost
   (tokens and round trips).
3. A **recommendation**, with the experiments that would confirm or overturn it on NOME-15's
   bench.

It produces hypotheses and experiments, not final decisions.

## Rubric dimensions

- Target accuracy: the edit lands where intended.
- Stale-view safety: the file changed since the agent read it.
- Diagnostics and repair: what the agent sees when an edit is wrong, and whether one repair round
  fixes it.
- Agent editability, scored twice: **text edits** and **tool edits**.
- Cost: tokens and round trips per change.
- Human reviewability of the resulting diff.
- Small-model reliability: whether gemma4-class local models can use it.
- Implementation cost in the `nome` toolchain.

## Situations to exercise (from NOME-2)

Stale revisions, unresolved calls, typed stubs (a placeholder whose type is known but whose body
is not written yet), and publish checks (the gate that must pass before an edit is written).

## Shared example: the booking change

Starting from the NOME-10 sketch, with `Reason = InvalidSlot | Conflict(booking: BookingId)`
and the three consumers `describe`, `httpStatus` and `auditLine` in a second file:

1. Add `OutsideHours(open: Time)` to `Reason`.
2. In `book`, reject a request whose `slot.start` is before the clinic's `opensAt` with
   `Rejected(reason = OutsideHours(open = opensAt))`. This changes `book`'s signature (a new
   `opensAt: Time` parameter) and every caller of `book`.
3. Update every consumer of `Reason`.
4. Delete the now-unused helper `legacyCheck`.

## Tool operations

This is the subject of the spike. Every proposal must state its addressing scheme and the
operations needed for each step of the booking change: add a variant, change a signature and
its callers, add an arm to each consumer, and delete a declaration.

## Constraints (Nome's goals)

- Favor reliable LLM generation and editing over runtime performance.
- Keep diffs readable for humans; measure reviewability separately from agent correctness.
- Nome runs on the JVM. Errors must be worded in Nome terms; raw javac text never reaches the
  agent (NOME-10).
- Measure each idea.

## Evidence already available

- **NOME-10 outcome** (Confluence 8290305, `research/NOME-10/outcome.md`):
  - one repair round with a Nome-worded diagnostic fixed every annotation failure (52/54 →
    54/54);
  - mixing two forms of one construct caused drift;
  - an agent once invented catch-all arms that would silently absorb the next variant.
  - Decision list items deferred to this spike: the AST edit protocol, and the exhaustiveness
    error carrying a stub-arm patch.
- **CodeStruct (2026)**, cited in NOME-10: AST-entity reads and syntax-validated edits gained
  1.2–5.0 points on SWE-bench Verified, and 20.8 points for a small model
  [Evidence: https://arxiv.org/html/2604.05407].
- **The `nome` CLI** (NOME-14) parses sketch 0 into an immutable AST with source spans. It
  translates to Java and maps javac errors back to Nome lines. There is no edit tool yet
  (NOME-15).

## Subject checks available

The laptop gemma (`laptop/gemma4:e4b-it-qat`) can be prompted to emit edits in each variant's
format (line edits, symbol replacements, or JSON tool calls) for the booking change. Samples are
scored by reading, by applying them to the file by hand, or with a small script. There is no
`nome edit` tool yet.
