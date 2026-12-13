# NOME-3 outcome: value and result forms for agent-led API evolution

Judge: fresh reader (claude/opus), given only `research/NOME-3/brief.md` and `research/NOME-3/discussion.md`. The orchestrator checked the judge's corrections 1 and 2 against `evidence/scores.jsonl` and spec section 1.4 (every field is given exactly once); both hold. They are also appended to the transcript as a Round 6 correction turn.

## Question

NOME-3 asks which value and result forms make agent-led API evolution safer in Nome, across three parts. (1) Results: a named record (R-N, the revision 1 form), a positional result (R-P) or a labeled result (R-L). (2) Updates: mutable fields (U-M), copy-with per level (U-W, revision 1), a path update inside `with` (U-P) or a scoped builder (U-B). (3) Calls: whether function calls should take named arguments, or whether distinct nominal ID types make positional calls safe. The rubric covers missed callers, swapped values, dropped fields, aliasing, text and tool edit cost, diagnostics, small-model reliability, human reviewability and fit with revision 1. The spike must say whether P-5, P-7 and P-13 stand, define a human review lane, and name the experiments that would settle what is open. Sources: `research/NOME-3/brief.md` and `research/NOME-3/discussion.md` (rounds 0 to 5). Where a persona has two turns in a round (an attempt re-prompted for length, then the accepted one), I judged the accepted one. As in earlier spikes, the `>` runner notes sit above the turn they describe, not below it.

Tags: **[E]** means evidence, either a round 4 subject check (gemma4:e4b-it-qat, n=5 per arm, scored by `research/NOME-3/check/score.py`) or a cited source. **[O]** means opinion or argument. I did not open the evidence files. The [E] tags rest on the round 4 turn as written.

## Rubric scores

Scale: 1 is poor and 3 is strong. "—" means the item does not apply. "unmeasured" means nobody produced a basis for a score. Each cell gives the score, its tag and the reason.

### Results (no subject check was run on any result form)

| Rubric item | R-N named record | R-P positional | R-L labeled |
|---|---|---|---|
| Missed callers | 2 [O]: a typed caller `let id: AppointmentId = book(...)` breaks, but a discarded result and a `book(q).id` projection still compile (reviewer, round 3; conceded in round 5) | 2 [O]: an arity change forces destructuring sites to revisit, but discards still pass | 2 [O]: depends on binding semantics nobody specified (by label or by position) |
| Swapped values | 3 [O]: access is by name, so there is no positional binding | 1 [E by analogy]: c2 showed positional binding after a reorder swapping same-typed values 5/5 silently (calls, not results). C# docs [sourced] confirm structural tuples bind by position | 2 [O + sourced]: C# ignores labels on assignment and Swift enforces them. The Nome semantics are undecided |
| Dropped fields | — | — | — |
| Aliasing | — | — | — |
| Text edits | 2 [O]: one extra declaration for each multi-value result | 2 [O]: an edit at every destructuring site | 3 [O]: no declaration; saves about one line |
| Tool edits | 3 [O]: a stable named address (`Booked/field[warnings]`). A rename still edits every reference (correction below) | 1 [O]: index addresses need remapping after a reorder | 2 [O]: label addresses with no declaration to anchor queries |
| Diagnostics | 3 [O]: "`book` returns `Booked`; read `.id`" is proposed and has not been built | 2 [O]: "expected 2 bindings, found 1" | 2 [O]: unspecified |
| Small-model reliability | 3 [O]: already in revision 1, so no new form | 2 [O] | 1 [O]: training priors split between C# and Swift (hypothesis, not tested) |
| Human reviewability | unmeasured | unmeasured | unmeasured |
| Revision 1 fit and toolchain cost | 3 [E]: this is revision 1 (brief) | 1 [O]: a second type form | 1 [O]: a second type form plus a second read syntax |

### Updates (c1: depth 3 with a two-receiver trap; c3: depth 2 with a length that must be kept)

| Rubric item | U-M mutable | U-W copy-with | U-P path in `with` | U-B scoped builder | Tool-only path operation (reviewer) |
|---|---|---|---|---|---|
| Dropped fields | 2 [O]: no check | 2 [E]: in c1, U-W-2 copied `b`'s whole slot and lost `a`'s date and minutes (1/5). In c3, 3/5 rebuilt a record by constructor | 3 [E, weak]: correct value 5/5 in c1 and 5/5 in c3; c3 mostly measured nested `with` (see the small-model row) | 2 [E]: 3/5 in c3, with failures from syntax and none from drops | untested |
| Stale receiver and swaps | — | 2 [E]: one stale receiver in 5 (U-W-2), and it type-checks | 3 [E, weak]: none in 5. The reviewer notes `b.with(path = ...)` still compiles [O] | 2 [O] | 3 [O]: copies shared prefixes from one receiver; untested |
| Aliasing and snapshots | 1 [O]: "before" aliases "after" by construction; untested | 3 [O]: untested | 3 [O]: untested | 3 [O]: the draft must not escape; untested | 3 [O] |
| Text edits | 3 [O] | 2 [O]: the receiver repeats at each level | 3 [O]: the path is written once | 2 [E]: drift to assignment and `let` inside the block | — (the agent writes no update text) |
| Tool edits | 2 [O] | 2 [O]: under T-6, whole-declaration edits by qualified name | 2 [O]: same address as U-W under T-6; differs in tokens only (Minimalist, EPE and JVM in round 3; TSD did not contest it) | 2 [O] | 3 [O]: a hash-guarded batch of resolved paths; untested |
| Diagnostics | 1 [O] | 2 [E]: nothing catches U-W-2 | 2 [O]: needs a new overlap diagnostic and a record-only diagnostic | 2 [O] | 3 [O]: can reject overlaps before publishing |
| Small-model reliability | untested | 2 [E]: compiles 2/5 (c1) and 3/5 (c3). Every compile failure was untyped `let`, not the update form | 3 [E]: valid 4/5 (c1) and 5/5 (c3). It used a path in only 4/5 at depth 3 and 1/5 at depth 2 | 2 [E]: 3/5, losing 2 to assignment drift and an undefined name | untested |
| Human reviewability | unmeasured | unmeasured | unmeasured | unmeasured | unmeasured |
| Revision 1 fit and toolchain cost | 1 [O]: contradicts immutable records | 3 [E]: revision 1, and it compiles with `nome` | 2 [O]: generalizes `with`, but needs a parser, path resolution, overlap checks and the formatter | 1 [O]: assignment inside a scope | 3 [O]: no language change; the cost moves to tooling |

### Calls (c2: `book` gains `location`, and `minutes` moves before `start`)

| Rubric item | C-P positional | C-N named (2+ arguments) | C-T positional, distinct types |
|---|---|---|---|
| Swapped values | 1 [E]: 0/5 correct, 5/5 silent swaps of the literals `540, 50` | 3 [E]: 5/5, no swaps. A wrong expression under the right label still compiles (reviewer's `transfer`) [O] | 3 [E, confounded]: 0 swaps, but the wrapped literals (`Minutes(value = 50)`) name the type at the call site |
| Missed callers | not isolated | not isolated | 2 [E]: in T-3 the model wrapped a literal instead of adding the new parameter (round 4's wording is ambiguous) |
| Text edits and tokens | 3 [O] | 2 [O]: more tokens on every call with 2+ arguments | 2 [O]: wrapper tokens |
| Diagnostics | 1 [E]: swaps compile silently | 3 [O]: missing or unknown argument name; not built | 3 [O]: type mismatch |
| Small-model reliability | 3 [E]: syntax was fine; the failures were binding errors | 3 [E]: 5/5 valid by script (`nome` has no parser for named calls) | 2 [E]: 4/5 |
| Human reviewability | unmeasured | unmeasured | unmeasured |
| Revision 1 fit | 2 [O]: the status quo, but it binds differently from construction (P-5) | 3 [O]: calls and constructions bind the same way | 3 [O]: a library convention with no syntax change |

## Where the participants agreed

- **R-N stays and P-5 stands** (all five, final round). [O] No result form was tested. The case rests on nominal precedent (JEP 395, Kotlin guidance) [sourced] and on C#'s positional tuple binding [sourced].
- **R-N does not catch every missed caller.** A caller that projects `.id` but now owes the warnings compiles cleanly. `callers(book)` audits that obligation, and the type system cannot (all accepted the reviewer's round 3 counterexample). [O]
- **P-7 stands** as the update form in force. [O, with weak E]
- **Reject U-M** (all). [O] No check was run. The aliasing argument is by construction. The Glacier study [sourced] shows people omitting defensive copies, not U-M failures.
- **If P-13 is ever adopted, its rules are settled** [O, uncontested]:
  - paths walk immutable record fields only;
  - a path never crosses a closed type or a list index;
  - overlapping paths are a compile error that names both paths;
  - every right-hand side reads the original receiver;
  - U-P lowers to nested U-W.
- **Under T-6 whole-declaration edits, U-P gains no finer tool address than U-W.** Its case rests on text edits and small-model reliability. [O]
- **Calls: names are required on every call with two or more arguments, and unary calls stay positional** (TSD, Minimalist, critic, JVM and EPE by round 5). Nominal IDs remain a library convention that complements names. A trigger keyed on repeated parameter types is rejected, because a signature change would flip the syntax at every call site. [E for C-N over C-P, from c2; O for the choice of rule]
- **Revision 1 gap: untyped `let`** was the most common small-model failure in c1 and c3, and needs a diagnostic that offers a typed rewrite. [E]
- **No human-versus-agent claim** is made by anyone. [O]
- **Java boundary:** copy mutable containers and convert mutable elements to owned values at ingress. It is out of scope here (NOME-8). [sourced: Record API, CERT OBJ06-J; O on the policy]

## Open disagreements

1. **P-13: adopt now, gated, or keep it in tooling.**
   - *For conditional adoption (TSD):* the only update-specific error in c1 was a stale receiver (U-W-2), which U-P removes by construction. A tool-only operation leaves the text lane writing nested U-W, and the text lane is where U-W-2 happened. U-P is also forgiving: in c3, models that fell back to nested `with` still passed, because nested `with` is valid U-P.
   - *For deferral and a tool-only operation (Minimalist, JVM, critic, EPE):* on value alone, U-W reached 4/5 against U-P's 5/5, which n=5 cannot tell apart (Fisher two-sided p ≈ 1.0, my arithmetic). The combined-criterion gap (2/5 against 4/5, p ≈ 0.52) comes from untyped `let`, not from the update form. Path uptake was 1/5 at depth 2, a half-adopted second form, which is the drift NOME-10 saw. The lowering is the whole feature, so it can live in a bench operation.
   - *Judge's view:* the evidence does not favor either side. One sample (U-W-2) carries the whole update-specific difference.
2. **U-B: reject or defer.**
   - *Reject (TSD, Minimalist, critic, JVM):* 3/5 with assignment drift [E]; Immer documents lost updates [sourced].
   - *Defer (EPE):* the case for U-B, dependent changes that read an earlier draft write, was never exercised. All 8 path and edit-block samples in c3 read from the original `a` [E].
3. **Names or distinct types for calls.**
   - *Names (all debaters by round 5):* c2 gives 5/5 against 0/5. The rule is local and matches P-5.
   - *Distinct types (the reviewer in round 3, never revisited; the T arm):* T had zero swaps too. Names do not catch a wrong value bound to the right label (`transfer(from = destination, to = source)`), but `SourceAccountId` and `DestinationAccountId` would. The T arm's wrappers carried role names, so c2 does not separate names from types.
   - Unresolved: the cost in tokens and repair rounds of required names in long multi-file contexts. c2 was a single file.
4. **Unused-result error.**
   - *For (TSD, EPE, critic):* it is cheap and catches discards.
   - *Against or limited (Minimalist, JVM, reviewer):* it misses the `.id`-projection case, and it is untested.
5. **R-L for private, single-producer helpers.** The JVM pragmatist, EPE and critic each noted that R-N costs a declaration. Nobody pressed R-L, and the evidence is nil.

Dissent to record: TSD keeps conditional adoption of P-13 against a 4-to-1 majority. EPE keeps U-B deferred rather than rejected. The independent reviewer's round 3 position (positional calls for the distinct-ID fixture, pending a check) was overtaken by the c2 result but never separately answered on the T arm.

## Hypotheses

| # | Hypothesis | Status after round 4 |
|---|---|---|
| H1 | Positional binding swaps same-typed values silently after a reorder (H12 territory) | **Supported by subject check** for calls: c2 P, 5/5 swaps. For record construction (H12 itself) it is still untested; it is supported only by analogy |
| H2 | Named binding prevents reorder swaps without small-model syntax drift | **Supported** (c2 N, 5/5 valid, no swaps; single file; scored by script) |
| H3 | Distinct nominal types alone prevent swaps | **Partly supported, confounded** (c2 T: 0 swaps, 4/5 correct; the wrappers name the type) |
| H4 | Names catch wrong-value-right-label errors | **Untested**; argued false (the reviewer's `transfer`) |
| H5 | U-P beats U-W at depth 3 | **Mixed**: holds on compile-and-test (4/5 against 2/5) and fails the Minimalist's value criterion (5/5 against 4/5); n.s. both ways |
| H6 | U-W invites stale-receiver copies | **Weakly supported** (1/5, U-W-2) |
| H7 | Small models use path syntax when it is offered | **Depth-dependent**: 4/5 at depth 3, 1/5 at depth 2 |
| H8 | U-B helps dependent changes | **Untested** (never exercised) |
| H9 | U-B drifts into assignment syntax | **Weakly supported** (2/5) |
| H10 | Untyped `let` is the dominant small-model failure in revision 1 | **Supported** (5 of the 8 failed samples in c1 and c3) |
| H11 | Models rebuild records by constructor instead of `with` | **Observed** (3/5 in c3 U-W). The claim that this "drops fields" when a field is added is **untested**, and see the correction below |
| H12' | R-N catches missed callers better than R-P and R-L | **Untested** |
| H13 | An unused-result error catches discarded results | **Untested**; it is known by argument not to catch `.id` projections |
| H14 | A tool-only path operation is as reliable as U-P text | **Untested** |
| H15 | U-M breaks snapshots | **Untested** (argued by construction) |
| H16 | Java values need a copy and conversion at ingress | **Sourced** (Record API, CERT, Glacier); the Nome policy is untested |
| H17 | U-P's toolchain cost is small, because it lowers to U-W | **Untested opinion** |
| H18 | R-L causes drift from split C# and Swift priors | **Untested**; the semantic split itself is sourced |
| H19 | Human reviewers detect seeded defects better in some forms | **Unmeasured**; the lane is defined below |

### Corrections to claims in the turns (checked against round 4)

1. **TSD, round 5:** "Untyped `let` caused 4 of the 6 failures in c1 and c3." Round 4 lists five untyped-`let` samples: c1 U-W-4, U-W-5 and U-P-3, and c3 U-W-1 and U-W-3. The U-W and U-P arms had 6 failures, so the figure is 5 of 6. Counting U-B too, there were 8 failures and the figure is 5 of 8. The Minimalist (5 samples) and the critic (four U-W plus U-P-3) counted correctly.
2. **TSD, round 5:** a constructor rebuild "drops fields the moment a field is added." Under P-5, construction is by name only, so a rebuild that omits a new required field should fail with "missing field" unless revision 1 has field defaults. The brief does not say it does. The risk is a repair round, not a silent drop. That makes the lint an editability aid, not a safety fix.
3. **TSD and the Minimalist, round 2:** "renaming a field is a single `rename` with no edits at call sites." Under named construction, a rename must rewrite every `field =` and every `.field` reference. Only a *reorder* touches no site. The reviewer flagged this in round 3.
4. **Critic, round 2:** RefactorBench's 44% refers to tests checking for a required change, not to whole tasks. The reviewer corrected it, and the critic accepted the correction in round 5.
5. **Critic, round 3:** "All five openings chose R-N and U-P." The Minimalist made U-P conditional, the JVM pragmatist deferred P-13, and EPE proposed only to test it. The critic also cited FS-1049 for a closed-type limit that the thread does not establish. The critic accepted both corrections.
6. **Critic, round 5:** "Distinct types (T) avoided swaps (4/5)." T had 0 swaps in 5 samples and passed 4/5. The 4/5 is the pass rate, not the swap rate.
7. **TSD, round 5:** "rerun of c1 ... with the two-receiver trap." c1 already had that trap (it rescheduled from `b`'s start time). The new elements of the rerun are the typed-`let` scaffold, n=10 and the tool arm.
8. **Scope note, not an error:** c2 tested a function-call migration, not the brief's Task 2 (record construction grows and reorders). H12 for construction remains unrun. The Minimalist noted this for its own `transfer` check.

## Experiments to run

All of these run on `homelab/gemma4:e4b-it-qat` through `research/tools/subject_check.py`, with fresh samples and no repair unless stated. Compile revision 1 forms with `nome`. Score the other forms with `research/NOME-3/check/score.py`, or by lowering them to revision 1 and compiling.

**X1. Update form at depth 3 (decides P-13).**
- Task: c1's two-receiver reschedule (from `b`'s start time), with typed `let` scaffolded. Either the signature and `let before: Appointment = a` are given, or the rule "every `let` has a type" is stated with one example.
- Variants: U-W text, U-P text, and the tool-only path operation (the agent emits a hash-guarded batch of path and value pairs; the bench lowers it to U-W).
- n: 10 per arm at depth 3, plus 10 per arm at depth 2.
- Metric:
  - the output compiles (after lowering);
  - the equality test passes on distinct-valued fields;
  - both intended writes are present, every sibling field survives, and the inputs are unchanged;
  - no stale receiver.
- What changes the decision:
  - **Adopt P-13** (with the agreed rules) if U-P is at least 9/10 at depth 3, beats U-W by at least 3 samples, and the tool arm scores at most U-P minus 2.
  - **Adopt the tool-only operation, and reject P-13 as syntax,** if the tool arm is within one sample of U-P.
  - **Close P-13** if U-W is at least 9/10 at depth 3.
  - Separately, depth-2 path uptake below 5/10 counts as evidence of mixed-form drift.

**X2. Untyped `let` diagnostic (revision 1 gap).**
- Task: the failing samples from c1 and c3 (U-W-1, 3, 4, 5 and U-P-3), plus fresh failing samples up to 10.
- Variants: the current error text, against "`let w` needs a type: `let w: Time = ...`" with the inferred type.
- Metric: fixed in one repair round, and the result compiles.
- Pass: at least 9/10 with the new text.
- What changes the decision: if the new text is no better, mandatory local types (NOME-12) become the open question rather than the wording.

**X3. Names against distinct types for calls (decides the named-call rule).**
- Task: c2's `book` migration (new parameter plus a reorder), and the reviewer's `transfer` with a wrong-value-right-label risk.
- Variants:
  - P (positional, same-typed);
  - N (named);
  - T-unwrapped (distinct types, with values arriving as typed locals declared away from the call, so no wrapper names the role at the site);
  - N+T.
- n: 10 per arm, single-file. Then rerun N and T-unwrapped in a multi-file bench setting through `bench/exercism_bench.py` or an equivalent fixture, with 3 callers spread across files.
- Metric: silent swaps, wrong-value bindings, syntax drift (dropped names), and tokens per call site.
- What changes the decision:
  - If T-unwrapped has 0 swaps and N shows drift of 2/10 or more in multi-file, keep positional calls with nominal IDs and drop required names.
  - If N is at least as good as T-unwrapped and drift is at most 1/10, adopt required names.
  - If neither form catches `transfer`'s wrong value, record that the remaining defense is review (X8).

**X4. H12 for construction (decides whether P-5 rests on evidence).**
- Task: the brief's Task 2 (`clinician` inserted between `practice` and `client`), with 3 construction sites, one of them in a test.
- Variants: positional construction against named construction (revision 1, compiled).
- n: 10 each.
- Metric: field-to-value binding (swaps) and missing fields.
- What changes the decision: if positional construction shows no swaps at 10/10 with nominal IDs, P-5's safety rationale weakens to consistency only. P-5 would then stand on X3's "one binding rule" argument.

**X5. Result forms and the unused-result rule (R-N, R-P, R-L).**
- Task: the brief's Task 1, with 3 seeded callers (shows the id, logs the warnings, passes the id on), plus a discarding caller and a `.id`-projecting caller that must now log warnings. Add a two-`Int` result variant to expose destructuring swaps.
- Variants: R-N (compiled); R-P and R-L (script-scored, with R-L's binding stated as by label); R-N plus the unused-result error.
- n: 10 each.
- Metric: callers left wrong but compiling, destructuring swaps, syntax drift, and declarations and tokens touched.
- What changes the decision:
  - R-L is reconsidered (private helpers only) if it matches R-N on misses and drift and saves edit cost.
  - The unused-result error is adopted if it turns the discard case into a compile error at 10/10 with no false positives on Unit calls.

**X6. Snapshot (Task 4).**
- Variants: U-M (script), U-W, U-P.
- n: 5 each.
- Metric: "before" unchanged after the edit.
- Low priority, since U-M is rejected unanimously. Run it only if U-M is reopened.

**X7. Dependent changes for U-B.**
- Task: replace the slot, then derive `end` from the *new* slot.
- Variants: U-B (sequential draft semantics stated), against U-P plus `let`.
- n: 10 each.
- Metric: correct value, syntax validity, and the draft not escaping.
- What changes the decision: U-B is reopened only if it beats U-P plus `let` by at least 3/10 with drift of at most 1/10.

**X8. Human review lane (prerequisite for any human-versus-agent claim).**
- Reviewers: at least 8 with a Java or Kotlin background, blind to the hypothesis and to authorship.
- Material: about 12 plain diffs each, counterbalanced in a Latin square across U-W/U-P and C-P/C-N. Each diff has zero or one seeded defect: a stale receiver, a dropped field, a swapped argument, or a wrong-value-right-label call. Include clean diffs to measure false alarms.
- Metrics: recall per defect class, false-positive rate, and seconds per diff. Score these apart from agent correctness.
- Until this runs, no outcome may claim a reviewability advantage for any form. All rubric rows for human reviewability stay "unmeasured".

## Draft decision

**Result forms**
- R-N stands and P-5 stands: **adopt** [O, unanimous, untested]. Re-examine with X4 and X5.
- R-P: **reject** for now [O]. Reopen only on X5.
- R-L: **defer** [O]. Reopen for private helpers only on X5.
- Unused-result error ("result of `book` (`Booked`) is unused"): **adopt with experiment** (X5). It is a partial check. Pair it with `callers(book)` audits for obligations like the warnings caller.

**Update forms**
- P-7 / U-W stays the update form in force: **adopt** [E, weak; O].
- P-13 / U-P: **defer** (4 to 1; TSD dissents for conditional adoption). It is gated on X1. If it is adopted, the agreed rules become spec text: record-only paths, overlap errors that name both paths, right-hand sides that read the original receiver, and lowering to U-W.
- Tool-only path operation (bench, hash-guarded, emits U-W through T-6): **adopt with experiment** (X1).
- U-M: **reject** [O, unanimous].
- U-B: **reject** for this fixture [E, 3/5 with drift; O]. EPE dissents for deferral. Reopen only on X7.
- Constructor-rebuild lint ("use `a.with(...)`"): **adopt with experiment**. Reframe it as editability, since P-5 likely already catches a missing field at compile time (correction 2).

**Function calls**
- A new spec item: named arguments are required on every call with two or more arguments, and unary calls stay positional. **Adopt with experiment** (X3) [E: c2, 5/5 against 0/5; O: the choice of rule]. This reopens if T-unwrapped matches N without drift, or if N drifts in multi-file contexts.
- Nominal ID types (`PracticeId`, `ClientId`, `LocationId`, and role-distinct IDs where values can be confused): **adopt** as a library convention that complements names [O; E, confounded].
- Positional calls gated on repeated parameter types: **reject** [O, unanimous by round 5].

**Revision 1 gaps**
- Untyped-`let` diagnostic with an inferred typed rewrite: **adopt** [E: 5 of 8 failures], and confirm it with X2.

**Out of scope**
- Java boundary (copy containers and convert elements at ingress): **defer** to NOME-8 [sourced; O].
- Human reviewability claims: none until X8 runs.

**What would reopen this**
- X1 decides P-13 and the tool operation.
- X3 or X4 showing distinct types alone suffice reopens the named-call rule and P-5's rationale.
- X5 showing R-L at parity reopens result forms.
- X7 showing a U-B win on dependent changes reopens U-B.
- Any X8 result showing reviewers miss a defect class more often in the adopted form reopens that form.

## Cost

Tokens and seconds come from `sessions.json` (one entry per appended turn) plus the judge. Times are the sum of per-turn run times, not wall-clock time; turns in a round ran in parallel.

| Runner | Turns | Tokens | Seconds |
|---|---|---|---|
| perplexity/deep-research | 1 | 215,997 | 47 |
| claude/opus (type-safety designer) | 5 (2 re-prompts) | 61,281 | 136 |
| claude/sonnet (minimalist) | 5 (2 re-prompts) | 66,763 | 130 |
| copilot/gpt-6.2-sol (JVM pragmatist) | 3 | not reported (3 Copilot requests) | 59 |
| copilot/gemini-4-neon (model-behavior critic) | 3 | not reported (3 Copilot requests) | 209 |
| codex/default (edit-protocol engineer, reviewer) | 4 | 921,429 | 104 |
| local/homelab/gemma4:e4b-it-qat (40 samples) | 1 | not counted | 375 |
| claude/opus (judge) | 1 | 74,869 | 179 |
| **Total** | 23 | **1,340,339** | **1,239** |

Dollar figures, estimates only:
- Perplexity: 0.032 USD measured for the report (Agent API usage).
- Claude, Codex and Copilot ran under subscriptions or plan credits, so no per-token price was recorded. Codex counts include re-sent session context on resumed turns.
- Local samples: no API cost.

Run notes: first spike with the research template that forbids a recommendation; the report had no verdict section and passed `check_turn.py` first time. The JVM pragmatist ran on Copilot (`copilot-gpt-6.2-sol`) for the first time. Four Claude turns were re-prompted once for the word limit. Subject checks were scored by `research/NOME-3/check/score.py` (24 unit tests); the copy-with samples were also compiled with the revision 1 `nome` CLI, which had to be rebuilt first (the installed binary predated revision 1).
