# NOME-12 outcome: null-free core and explicit absence

Judge: fresh reader. Sources are `research/NOME-12/brief.md` and `research/NOME-12/discussion.md`. I also read `research/NOME-12/evidence/scores.md` only to check the Round 4 numbers that turns quote. The quoted numbers match it. Tags used below: **[E]** means a subject check or a cited source backs the point. **[Op]** means it was argued but not measured.

## Question

Should Nome keep implicit `null` out of its core, and if so, how should absence be written? The brief compares three variants:
- **O:** a built-in `Option<T> = None | Some(value: T)`, consumed by the existing exhaustive `match`.
- **Q:** checked nullable `T?`, where the compiler narrows the type after a null check.
- **D:** per-field domain sum types, the control. Revision 1 already supports it.

The spike must also set rules for three boundaries: Java returns that may be null, required fields, and JSON or persistence fields that are omitted, explicitly null, or set. It must propose diagnostics and a conformance suite, and name the experiments that would confirm or overturn the recommendation. The brief says this stays an open design decision: hypotheses and experiments, not a final ruling.

## Rubric scores

Scale is 1 to 5, where 5 is best. All Round 4 evidence comes from one model (`gemma4:e4b-it-qat` on `homelab`), 5 samples per variant, scored by reading. "Logic" means the sample meets the check's pass criterion. "Syntax" means it uses only revision 1 forms plus the variant's own construct. Following the Minimalist's rule, a gap of 1 sample is noise.

| Rubric item | O | Q | D |
|---|---|---|---|
| Hidden-test pass rate | 4. [E] Logic 5/5 in c1, c2 and c3. No hidden tests were executed; logic was judged by reading. | 4. [E] Logic 5/5 in c1 and c2. Q was never run at the Java boundary (c3). | 2. [E] Logic 4/5 in c1 and 2/5 in c3. |
| Missed cases | 4. [E] No sample missed absence (0 of 15). [Op] The reviewer's `None => Differs` shows that a forced arm is not necessarily a correct arm. | 4. [E] Narrowed before `==` in 5/5 (c1). Kept all three outcomes 5/5 under the non-null `==` rule (c2). | 3. [E] c1 D-3 sent mail to the invented address `"unknown"`. |
| Unsafe escapes | 4. [Op] No `get` or `!!` exists by design, but `None => ""` remains possible (the designer conceded this in round 3). [E] 0 observed. | 3. [E] 0 observed, but `!!` was never offered. [Op] The score is 4 only if `!!` and `?:` are excluded, as in the reviewer's Q. | 3. [E] Sentinels were observed: `"unknown"` in c1 and `""` in c3 D-2. |
| Text edits | 3. [E] Syntax 2/5 in c1 and 0/5 in c2. Every c2 failure was an `if` inside a `Some` arm. | 4. [E] Syntax 3/5 in c1. In c2, 5/5 only if narrowing flows past an early `return`, and 0/5 under the brief's literal rule. | 2. [E] Syntax 2/5 in c1 and 0/5 in c3. |
| Tool edits | 4. [Op] Arm paths are named and `matchesOn(Option)` gives a closed inventory. Not measured. | 3. [Op] A guard has no stable address when one reader has several checks. Not measured. | 3. [Op] Arms are named, but each invented type needs its own query. Not measured. |
| Diagnostics | 4. [Op] Reuses the missing-arm stub. The reviewer corrected the claim: the stub repairs an existing match, while a `T` to `Option<T>` mismatch needs a new diagnostic. No repair round was run. | 3. [Op] Narrowing errors would be new work. Not measured. | 4. [Op] Existing diagnostics apply. Not measured. |
| Boundary fidelity | 4. [E] c3 logic 5/5, with one shared `Option<String>`. PATCH works through a three-state sum, but no check ran it. | 3. [Op] `T?` has only two states, so it needs the same PATCH sum. Q was not run in c3. | 2. [E] c3 2/5. 4/5 samples rebuilt `Option` by hand. |
| Small-model reliability | 3. [E] Logic 15/15, but syntax only 6/15. | 4. [E] Logic 10/10 and syntax 8/10, where c2 counts only with early-return narrowing. | 2. [E] Logic 6/10 and syntax 2/10. Constructor names drifted. |
| Human reviewability | 3. [Op] Verbose. Not measured. | 4. [Op] Familiar to Java and Kotlin reviewers. Not measured. | 3. [Op] Names are clear for PATCH (Edit-protocol engineer) but noisy elsewhere. Not measured. |
| Consistency with revision 1, cost | 4. [Op] Adds one built-in generic next to `List` and reuses `match`. It also needs an `if` expression to write cleanly [E c2]. | 2. [Op] Adds a `null` token, a type suffix and flow narrowing, including past an early `return`. [E brief] The translator infers types only partly. | 4. [E] Adds nothing. But in c3 models reinvented a general type under four different names, which is the drift D was meant to avoid. |

## Where the participants agreed

By their final round (Round 5), all five debaters agreed on these points.

- **No implicit null in core values, and no `!!`, `.get()` or unwrap.** [Op] No one argued otherwise.
- **D is not the answer for general absence or Java lookups.** [E c3: O 5/5 vs D 2/5] The Edit-protocol engineer moved from D to O on this result.
- **No helpers on `Option`.** Consumption is by `match` only, with no `orElse`. [Op] This is by consensus only. The evidence is neutral: gemma used `orElse` in 0 of 5 samples.
- **Three-state PATCH as a named closed sum.** It is written per field (`Keep | Clear | Set(value)`) until a second PATCH endpoint, or user generics, justify a shared type. The designer and the critic withdrew their built-in `Patch<T>`. [Op] No check tested this (Task 3 was never run).
- **No raw Java null reaches Nome code.** Nullable or unspecified Java returns are converted explicitly. The exact trust rule is still disputed (see below).
- **Revision 1 has gaps that every variant hit.** Commas between `match` arms (14 of 40 samples), untyped `let`, a missing `return`, and no `if` expression usable inside an arm. [E Round 4]
- **The reviewer's `None => Differs` case belongs in the conformance suite.** It compiles in every variant, so only a hidden test catches it. [Op]
- **NOME-10 did not measure drift from two coexisting forms.** The reviewer corrected this and the designer withdrew the claim. [E reviewer, round 3]
- **The research figure was misquoted.** The 43.1% is an overall robustness comparison, not a count of missing null checks. The unversioned paper reports 35.2%. [E reviewer, round 3]

## Open disagreements

**1. O against Q for the core spelling. This is the main open question.**
- **For O:** one consumption form that revision 1 already has, and named arm paths for tools. A built-in generic is arguably cheaper than flow narrowing that must survive an early `return`. O's c2 failure came from revision 1's missing `if` expression, and Q and D samples made the same slip in c1 and c3. [E for the cause; Op for "cheaper"]
- **For Q:** logic tied 10/10, and on the only check where the two separated, Q scored syntax 5/5 against O's 0/5 (c2). Q is also what Java reviewers already read, and JSpecify `@Nullable` maps onto it directly. [E c2; Op for reviewability]
- **What decides it, as the judge sees it:** the reviewer's pre-stated trigger in round 3 counted a pass as valid syntax plus correct outcomes, and said "Q at least 4/5 and beats O by at least 2 → move Q ahead for the full trial". Under the generous reading of Q (narrowing past an early `return`), that trigger fired: 5/5 against 0/5. The debaters then attributed O's loss to a revision 1 gap. That is plausible, but it was argued after the result, not tested. Both variants are syntax-clean only with a feature that does not exist yet: an `if` expression for O, early-return narrowing for Q. The comparison is therefore confounded, and the question stays **open**.

**2. Java trust rule.**
- **Always `Option` unless annotated `@NonNull`** (designer, Minimalist; the critic also includes `@Nullable` and unannotated returns). Strongest argument: the NullAway study traces the remaining NPEs to exactly the unchecked or wrongly annotated code that a trust rule would let through. [E fse19-nullaway]
- **Trust `@NonNull` and `@NullMarked`, with a generated `Objects.requireNonNull`** (JVM pragmatist, round 5). Strongest argument: wrapping JDK calls such as `String.valueOf` floods code with matches that guard nothing, and reviewers learn to skim them. A wrong annotation then fails at the call site. [Op]
- **Not answered by anyone:** whether JDK methods count as annotated.

**3. How to fix O's syntax gap.**
- **Add an `if` expression or block-bodied arms** (designer, pragmatist, Minimalist, critic). This helps every program, not just absence handling. [Op]
- **Add a pasteable "extract helper function" rewrite for a conditional in an arm, and trial the `if` expression separately** (Edit-protocol engineer). This adds no grammar. [Op]

**4. Whether `orElse` should exist.** Settled by vote, not by evidence. The c1 task offered no natural place for a default, so 0/5 usage tells us nothing about whether the helper invites hidden defaults.

**5. The long-term shape of PATCH.**
- **A built-in `Patch<T>` at the second endpoint** (pragmatist, round 3).
- **A library `Patch<T>` once user generics exist** (Minimalist).
- **Per-field names that carry intent, such as `ClearPreferredName`** (Edit-protocol engineer).

**6. Lowering to Java.** Only the pragmatist addressed it: a sealed interface internally, and `java.util.Optional` in exported Java signatures. No one engaged with this, so it is unreviewed.

**Gaps nobody raised (judge's note, not argued in the discussion):**
- **Equality on `Option` values.** If `c.email == Some("x@y")` type-checks, O has its own silent-compare trap, the mirror of the one argued against Q. The core rule must say whether `==` is allowed on `Option`.
- **Variant-name collisions.** The c3 scoring counted "`None` declared in two types" as malformed. That implies variant names may need to be unique across types in revision 1. If so, per-field `Keep | Clear | Set` collides at the second PATCH field, and a built-in `None`/`Some` reserves those names. The spec needs to settle this.
- **Nested absence.** For example `Option<Option<T>>`, or `List<Option<T>>`, and how a second built-in generic interacts with `List`.
- **JSON `null` against Q's `null` literal.** Under Q, the literal and the JSON value may be confused at the decoder.
- **Single scorer.** One person scored all samples, by reading and without blinding. No compiler checked them.

## Hypotheses

| # | Hypothesis | Status |
|---|---|---|
| H1 | A general absence construct beats per-field D for lookups and Java returns. | Supported by a subject check: c3, O 5/5 vs D 2/5. One model only. |
| H2 | Under D, models invent inconsistent type and constructor names. | Supported by a subject check: c3 produced 4 different names, and 3 declarations were malformed. |
| H3 | Q's compare reader type-checks silently, so models skip absence. | Refuted on this model: c1, 5/5 samples narrowed before `==`. The prompt may have stated the rule. |
| H4 | Q invites unsafe escapes. | Not supported: 0 observed. Untested with `!!` offered. |
| H5 | `orElse` invites hidden defaults such as `orElse("")`. | Untested: the helper was used 0/5 times. |
| H6 | O's syntax failures come from the missing `if` expression, and closing that gap gives O at least 4/5. | Cause supported by reading c2. The fix is untested. |
| H7 | Q's clean syntax depends on narrowing past an early `return`. | Supported by a subject check: c2 is 5/5 with that rule and 0/5 under the literal rule. |
| H8 | Exhaustive `match` makes the absence decision visible but not correct (`None => Differs`). | Argued (reviewer). Not sampled. |
| H9 | Q wins Task 1 first-shot through familiarity. | Untested. The check was not run. |
| H10 | The missing-arm stub enables a one-round repair. | Untested for O and Q. Sourced only for revision 1 (NOME-10 c1). |
| H11 | `readersOf` plus `matchesOn(Option)` and named arm paths make tool edits reliable. | Untested opinion. |
| H12 | Per-field PATCH sums stop scaling at the second endpoint (24 names across 8 fields). | Untested. Arithmetic only. |
| H13 | Nullability bugs cluster at the Java boundary. | Sourced: 284 of 310 problematic interactions were NPE-related (arXiv 2405.04602). Kotlin platform types (kotlinlang.org). |
| H14 | A generated `requireNonNull` on trusted returns makes a wrong annotation fail at the call. | Untested. |
| H15 | Two coexisting consumption forms cause drift. | Unsourced as a measurement (correction accepted). |
| H16 | Commas between arms are a cross-variant revision 1 slip. | Supported by a subject check: 14 of 40 samples. |

### Round 4 predictions: held or failed

| Who, round | Prediction | Result |
|---|---|---|
| Type-safety designer, R2 | O at least 4/5 on Task 2 | Held on logic (5/5). Syntax was 2/5. |
| Type-safety designer, R2 | Q at most 3/5, failing on the compare reader | Failed: 5/5. |
| Type-safety designer, R2 | D at most 3/5 | Failed narrowly: 4/5, which is noise. |
| JVM pragmatist, R2 #1 | 2 or more Q samples escape on the pass-on reader | Failed: 0. |
| JVM pragmatist, R2 #2 | Task 1: Q at least 4/5, O at least 3/5 | Not run. |
| JVM pragmatist, R3 #1 | O plus `orElse` fails the no-hidden-default test in 2 or more samples | Untestable: 0 uses. |
| JVM pragmatist, R3 #2 | Q fails the compare reader in 2 or more samples | Failed: 0. |
| Minimalist, R2 | O at least 4/5 and Q at most 3/5 on Task 2 | Held for O, failed for Q. |
| Minimalist, R3 | At the Java boundary, O at least 4/5 and D at most 3/5 | Held: 5/5 vs 2/5. The mechanism was rebuilding a general type, not duplicating per-field types. |
| Model-behavior critic, R2 and R3 | O at least 4/5 after one repair; Q at most 3/5 | Repair was not run. Q failed (5/5). |
| Edit-protocol engineer, R2 | O and Q at least 4/5, D at most 3/5, valid syntax required | Logic: O and Q held, D failed (4/5). With syntax required, every variant fails (2, 3 and 2 of 5). |
| Edit-protocol engineer, R3 | After repair, Q has more surviving comparison failures than O | Untested: no repair round. |
| Independent reviewer, R3 | If Q is at least 4/5 and leads O by 2 or more, Q goes first in the full trial | Triggered on syntax-plus-logic, under the early-return reading. Not acted on (see open disagreement 1). |

## Experiments to run

All of these are for NOME-14. They assume the `nome` CLI gains two experimental grammar variants, `option` and `nullable`, built next to `sketch0`, so that samples are parsed and run against hidden tests instead of read. Use at least 10 samples per variant on `gemma4:e4b-it-qat`, plus one second gemma4-class model. Score the samples blind to variant.

1. **c2 rerun: the deciding experiment.**
   - **Task:** the reviewer's comparison reader (`MissingEmail` / `Matches` / `Differs`).
   - **Variants:**
     - O with an `if` expression.
     - O with the "extract helper" diagnostic and one repair round.
     - Q with early-return narrowing and the non-null `==` rule.
     - Q with the literal "inside that branch" rule.
   - **Metric:** parse success plus hidden-test pass, scored first-shot and after one repair.
   - **What changes the decision:** if O with the `if` expression scores 3/5 or less (scaled to 10 samples) while Q stays at least 2 ahead, Q leads the core spelling. If O reaches at least 4/5, O stays provisional.

2. **Full required-to-optional trial (Task 2), text and tool.**
   - **Task:** the seeded 3-reader fixture.
   - **Variants:** O and Q, each as a text edit and as a T-6 tool sequence: `replace(Client.email/type)`, then `readersOf(Client.email)`, then an arm insert or guard insert at each site.
   - **Metric:** hidden-test pass per reader, first-shot and after one Nome-worded repair; wrong-target edits; number of tool calls.
   - **What changes the decision:** Q at least 2 ahead after repair, or O's named arm paths producing no fewer wrong-target edits, removes O's tool-edit argument.

3. **PATCH (Task 3), never checked.**
   - **Task:** PATCH on two fields at once (`preferredName` and `email`).
   - **Variants:**
     - Per-field sums with bare names (`Keep | Clear | Set`), to probe the name collision.
     - Per-field sums with prefixed names (`KeepPreferredName`).
     - A built-in `Patch<T>`.
   - **Metric:** a hidden test on these four request bodies: `{}` → unchanged; `{"preferredName":null}` → cleared; `"Sam"` → set; `""` → set to `""`. Also check that the declarations are well formed.
   - **What changes the decision:** if the per-field forms trail `Patch<T>` by 2 or more, adopt the built-in `Patch<T>` now rather than at the second endpoint.

4. **Task 1, the familiarity test.**
   - **Task:** display name and designation, giving both variants the same blank-string and age helpers.
   - **Variants:** O and Q.
   - **Metric:** hidden test on four rows: blank and whitespace-only `preferredName`, exact 18th birthday, unknown birth date, and `isMinor` absent, true and false.
   - **What changes the decision:** Q at least 2 ahead adds a measured familiarity advantage for Q.

5. **Java boundary with Q, and the trust rule.**
   - **Task:** c3 rerun.
   - **Variants:** O, Q, O with the "always Option" rule, and O with "trust `@NullMarked` plus generated `requireNonNull`".
   - **Metric:** c3 logic; number of `match` sites that guard nothing; whether a wrongly annotated stub returning null fails at the call (a runtime test).
   - **What changes the decision:** Q at least 2 below O here restores a boundary argument for O. If the trust rule halves the useless matches and still fails at the call, adopt it.

6. **`orElse` with a natural default.**
   - **Task:** the "N/A" age line, plus an email formatter whose spec forbids a placeholder.
   - **Variants:** match-only O and O plus `orElse`.
   - **Metric:** how often `orElse` is used, and the rate of hidden defaults (`""` or `"unknown"` where the spec forbids them).
   - **What changes the decision:** if `orElse` is used, adds no hidden defaults, and improves syntax by 2 or more, add it as the one helper.

7. **Reviewability.**
   - **Task:** the maintainer reviews O and Q diffs of Task 2 blind, with a seeded `None => Differs` or equivalent Q bug in half of them.
   - **Metric:** review time and the bug-detection rate.
   - **What changes the decision:** a large Q advantage, combined with a tie from experiment 1, moves the core decision to Q.

## Draft decision

**Provisional:** explicit absence with no implicit null, using O as the working default. O versus Q stays **open** and is decided by experiments 1 and 2. O is preferred for now because of revision 1 consistency and cost. That preference is [Op], and the reviewer's round 3 trigger argues against it.

| Item | Tag | Reason | How tool edits address and change it |
|---|---|---|---|
| No implicit `null` in core values, and no `null` token in the core | **Adopt** | Unanimous. Revision 1 already has none. | Not applicable. |
| A general absence construct instead of D for ordinary absence and Java lookups | **Adopt with experiment** | [E c3] 5/5 vs 2/5. One model. | `readersOf(T.field)` and `matchesOn(Option)`. Not built. |
| `Option<T> = None \| Some(value: T)` as a built-in generic, consumed only by exhaustive `match`; lowers to a sealed interface with `None`/`Some` records | **Adopt with experiment** (experiments 1, 2, 4) | Logic ties Q. Syntax depends on the `if`-expression fix. | Change a field's type: `replace(Client.email/type)`. Find the sites it breaks: `readersOf` plus constructor discovery. A missing branch is one insert at the named arm path `…/match/arm[None]`. Untested. |
| `java.util.Optional` in exported Java signatures | **Deferred** | Only one proponent; no one reviewed it. Decide with NOME-8. | Open. |
| `==` on `Option` values | **Open** (gap) | Not argued. Must be decided before the conformance suite is fixed. | Open. |
| Q (`T?`) with no `!!`, no `?.` or `?:`, the non-null `==` rule, and early-return narrowing | **Deferred**, live alternative, not rejected | [E c2] Strongest syntax result. Needs narrowing the translator lacks. | A guard is addressed by the expression it protects. Identity is open when one reader has several guards. |
| D for general absence | **Rejected** | [E c3] Models rebuilt `Option` by hand. | Not applicable. |
| D for domain states such as PATCH | **Adopt with experiment** (experiment 3) | Unanimous, but Task 3 was never checked. Variant-name collisions are unresolved. | Arms are named. The decoder maps omitted → Keep, null → Clear, value → Set, keeping `""` as a supplied value. |
| Built-in `Patch<T>` | **Deferred** | Wait for a second endpoint, user generics, or experiment 3. | Open. |
| Helpers `orElse`, `get`, `!!` | **Rejected for now** (`orElse` reopens on experiment 6) | Consensus is [Op]. The evidence is neutral. | Not applicable. |
| Java boundary: no raw null reaches Nome; nullable or unannotated reference returns become `Option` through an explicit wrapper | **Adopt with experiment** (experiment 5) | [E sourced] Most interop trouble sits at this boundary (H13). | The wrapper is inserted or deleted at one call expression. Diagnostic: `findEmail(id) may return null: wrap it as Option<String>`. Wording is a proposal. |
| Trusting `@NullMarked` code with a generated `requireNonNull` | **Open** | See disagreement 2. | A trusted call that returns null fails at the call. |
| An `if` expression, or block-bodied arms | **Adopt with experiment** (experiment 1) | [E c2] Every O syntax failure was this construct. | An expression inside an arm; its address within the arm is open. |
| Nome-worded diagnostics for commas between arms, untyped `let`, and a missing `return` | **Adopt** (tooling) | [E] 14 of 40 samples had arm commas, across all variants. | Each comes with a pasteable fix. |
| Type-mismatch diagnostic: `error: c.email is Option<String>, not String: match (c.email) { None => ... Some(email) => ... }` | **Adopt with experiment** (experiment 2, repair column) | A repair round was never run. | One `replace` per site returned by `readersOf`. |

**Conformance suite (seed):**
- **Must compile:**
  - The O versions of Task 1 and of c3, with `contactFor` falling back from email to phone to `"no contact"`.
  - The Task 3 apply function covering all three states.
- **Must be rejected, each with a diagnostic:**
  - Reading `Option<String>` as `String`.
  - A `match` on `Option` without a `None` arm (the missing-arm stub).
  - A `null` literal.
  - `.get()` or `.orElse` on an `Option` ("did you mean `match`").
  - An unwrapped nullable Java return.
  - Commas between arms.
- **Boundary cases with expected values:**
  - The four PATCH bodies in experiment 3.
  - A non-string `preferredName` → `preferredName expects a string or explicit null. Remove the key to keep the current name.`
  - A Java null → `None`.
  - A trusted return that is null → fails at the call.
- **Hidden-test-only case:** `None => Differs` compiles but must fail its test.

**What would reopen the draft:**
- **The core spelling switches to Q** if experiment 1 or 2 shows Q 2 or more ahead after O gains the `if` expression.
- **D comes back for general absence** if O loses its c3 advantage on a second model.
- **`orElse` comes back** if experiment 6 favours it.
- **A built-in `Patch<T>` is adopted now** if experiment 3 favours it or variant names collide.
- **The core decision moves to Q** if the maintainer's blind review (experiment 7) strongly favours Q's diffs and experiments 1 and 2 are tied.

## Cost

Tokens and seconds come from `sessions.json` (one entry per appended turn) plus the judge. Times are the sum of per-turn run times, not wall-clock time; turns in a round ran in parallel.

| Runner | Turns | Tokens | Seconds |
|---|---|---|---|
| perplexity/deep-research | 2 (1 failure, 1 report) | 237,832 | 165 |
| claude/opus (type-safety designer, JVM pragmatist) | 6 | 124,543 | 332 |
| claude/sonnet (minimalist) | 3 | 54,454 | 151 |
| copilot/gemini-4-neon (model-behavior critic) | 3 | not reported (3 Copilot requests) | 261 |
| codex/default (edit-protocol engineer, reviewer) | 4 | 870,512 | 112 |
| local/homelab/gemma4:e4b-it-qat (40 samples) | 1 | not counted | 363 |
| claude/opus (judge) | 1 | 69,905 | 160 |
| **Total** | 20 | **1,357,246** | **1,544** |

Dollar figures, estimates only:
- Perplexity: 0.034 USD measured for the report (Agent API usage). The failed MCP attempt was not priced.
- Claude, Codex and Copilot ran under subscriptions or plan credits, so no per-token price was recorded. Codex counts include re-sent session context on resumed turns.
- Local samples: no API cost.

Run notes: the JVM pragmatist ran on claude/opus instead of copilot/gpt-6.2-sol, because LiteLLM has no GPT route. The critic used the LiteLLM route `copilot-gemini-4-neon`. Subject checks ran on `homelab` (`localhost`), which replaced the unreachable laptop. Four Claude turns were re-prompted once for the word limit.
