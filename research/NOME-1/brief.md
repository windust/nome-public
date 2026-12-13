# NOME-1 brief: spec-to-code distance

Source: [NOME-1](NOME-1), *S01, Spec-to-code distance*.
Context: *Introduction to Nome* (Confluence MN/7766017). Reference app: the CounselorOffice
appointment booking (`<private path>`, baseline commit `91f47d5`).

## Question

How does traceability from a requirement to the symbols that enforce it affect an agent's
ability to **find** and **change** booking behavior? Should Nome make that link explicit (in
the language, in tooling, or not at all), and what shape should it take?

## Factors to vary (from NOME-1)

Each factor is varied independently. The intended behavior and the executable oracle stay fixed.

- **Explicit symbol links.** How a requirement names its enforcing code. Levels to compare:
  - **N: none.** The requirement is prose; the agent searches.
  - **C: comments.** A free-text tag such as `// REQ booking.max-length` next to the check.
  - **K: checked links.** A declaration the compiler resolves, for example a named
    `requirement` that lists the declarations enforcing it, or an `enforces` clause on each
    enforcing declaration. A link to a missing symbol is a compile error.
- **Call-graph hops.** Distance from the entry point the requirement talks about (`schedule`,
  `rebook`) to the line that enforces it: 0, 1 or 2+ calls away.
- **Number of enforcement sites.** One site, or the same rule checked in several places
  (duplicates, including a dead duplicate).
- **Supplied-target control.** The agent is told exactly which declarations to change. This
  separates localization errors from editing errors.

## What this discussion must produce

From NOME-1's completion criteria:
1. A **measurement design** that reports localization accuracy, behavior pass rate, missed
   sites, regressions, and time and tokens across matched runs, with the factor levels above.
2. A **recommendation** on whether Nome adds a link construct, and its shape, with the
   experiments that would confirm or overturn it.
3. The **limitations**, including whether results from the Nome fixture transfer to the Java
   app.

It produces hypotheses and experiments, not final decisions.

## Rubric dimensions

- Localization accuracy: the set of declarations the agent says it must change, against the
  true set (precision and recall; missed sites counted separately).
- Behavior pass rate: the oracle passes after the change.
- Regressions: other behavior the change breaks.
- Link maintenance: what keeps links true after renames, deletes, splits and new sites (link
  rot), and what the agent sees when a link is wrong.
- Agent editability, scored twice: **text edits** and **tool edits**.
- Cost: tokens, round trips and wall-clock time per change, including the cost of reading links.
- Human reviewability: can a reviewer see which requirement a diff touches?
- Small-model reliability: whether gemma4-class local models benefit or get confused.
- Implementation cost in the `nome` toolchain.

## Shared example: the booking rules

The NOME-2 fixture (`research/NOME-2/check/fixture/`, two files, `Booking` and `Reasons`)
already has rules at different distances:

| Rule | Enforced in | Hops from `schedule`/`rebook` | Sites |
|---|---|---|---|
| R1: a slot ends after it starts | `book` (inline) and `legacyCheck` (unused duplicate) | 1 | 2 (one dead) |
| R2: an appointment lasts at most 240 minutes | `book` (inline) | 1 | 1 |
| R3: no overlap with an existing booking | `book` loop, through `overlaps` | 1–2 | 1 |

The **change request**, given in plain words without symbol names: *"Appointments now last at
least 15 and at most 180 minutes. A too-short or too-long request is rejected as an invalid
slot."* Debaters may propose fixture variants that add hops (a `validate` step between
`schedule` and `book`) or sites (the same limit checked in `rebook`), as long as the behavior
and oracle stay fixed.

**Real-app check.** In the CounselorOffice Java app at `91f47d5`, booking's only rules are two
required-field checks in `BookingFormController.validate` ("Client is required", "All fields
are required"). `AppointmentService.book` saves and audits without checks. A real multi-site
rule does not exist yet, so a Java comparison needs a seeded rule. Say how you would seed it.

## Tool operations

For every construct proposed: how does an agent address a requirement and its links, and what
do these look like as tool calls (read, insert, replace, delete, rename on an AST path)?
- Find: from a requirement to its enforcing declarations, and back (`trace`/`whoEnforces`).
- Add a link when a new site is written; update it on rename or split; delete it with the site.
- What the compiler or tool reports when a link points at a missing, renamed or unrelated symbol,
  and when a rule is enforced somewhere no link names.

NOME-2's provisional edit interface (T-6: whole-declaration edits by qualified name, hash guard,
explicit delete, atomic publish) is the baseline these operations build on.

## Constraints (Nome's goals)

- Favor reliable LLM generation and editing over runtime performance.
- Keep diffs readable for humans; measure reviewability separately from agent correctness.
- Nome runs on the JVM. Errors are worded in Nome terms; raw javac text never reaches the agent.
- Measure each idea. Links that can lie are a cost, not a free win.

## Evidence already available

- **NOME-10 outcome** (`research/NOME-10/outcome.md`): Nome-worded diagnostics and one repair
  round fixed every annotation failure; mixing two forms of one construct caused drift.
- **NOME-2 outcome** (`research/NOME-2/outcome.md`): edits by qualified declaration name (S) led
  on gemma4:e4b at 5/10 first pass, but the prompt **supplied the caller and consumer
  inventory**, so target discovery was never tested. NOME-2 left discovery tools
  (`callers(sym)`, `matchesOn(type)`) vs discovery through diagnostics as an open gap. This
  spike picks it up.
- **The `nome` CLI** (NOME-14) parses revision 0 into an AST with source spans. No edit or trace
  tool exists yet (NOME-15).

## Subject checks available

The laptop gemma (`laptop/gemma4:e4b-it-qat`) can be given the fixture under each link level and
the change request, and asked for (a) the list of declarations to change, by qualified name, and
(b) the edits. Localization can be scored by script against the true site set; edits by reading
or with NOME-2's `edit_check.py`. There is no `nome trace` tool yet.
