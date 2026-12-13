
## Round 0 · Orchestrator · claude/brief

Real discussion for NOME-10 (S10: programming language design, syntax, and grammar). The question, the deliverables (rubric, two or more syntax sketches with equivalent semantics on the booking and nested-update examples, a grammar outline, a syntax/tooling/library decision list), the constraints, and the evidence already in the repository are in [brief.md](brief.md) [Evidence: research/NOME-10/brief.md] [Evidence: NOME-10].

> Perplexity deep research timed out (relay, 11,082 tokens). The orchestrator called perplexity_ask directly; the answer is appended verbatim. Perplexity's own token use is not reported by the API.

## Round 1 · Researcher · perplexity/ask-fallback

SOURCE: perplexity_ask fallback (deep research failed: The operation timed out.)

The strongest evidence supports **familiar, regular syntax plus strong tooling**, not a claim that any one surface style—braces, indentation, keywords, or annotations—has been proved best for LLMs. Direct controlled comparisons of most syntax choices do not yet exist.

## 1. What syntax studies show—and do not show

- **Familiarity and language priors:** MultiPL-E benchmarks HumanEval and MBPP across 19 languages. It finds performance generally tracks language popularity, though some niche languages do well; Codex matches or exceeds its Python performance in several languages. Static typing neither helped nor hindered overall. Racket errors included failures to know core syntax, illustrating the risk of unfamiliar constructs.[Evidence: https://par.nsf.gov/servlets/purl/10416465] This is evidence for training-data priors, not a clean experiment isolating syntax from libraries, prompts, and data.
- **New languages:** A benchmark result for an established language does not establish how models perform on a newly designed language. The available sources here do not provide measured head-to-head comparisons for Cangjie, MoonBit, Lean, or similar languages against familiar languages, controlling for training exposure.
- **Annotations and inference:** MultiPL-E’s aggregate result does not show a general advantage for static typing, but it does not isolate required versus inferred annotations. There is no supplied controlled evidence comparing annotation policies.
- **Blocks and expression styles:** No supplied study directly compares indentation-based blocks with braces, keyword-heavy with symbol-heavy syntax, named with positional arguments, or expression-oriented with statement-oriented constructs for LLM accuracy. Avoid treating conventionality as proof of superiority; syntax familiarity and prompt examples are confounds.
- **Practical implication:** Prefer a small, consistent set of constructs, familiar tokens, and signatures that make types and argument roles clear. Treat this as a testable design hypothesis, not a settled empirical result.

## 2. Languages explicitly aimed at AI

MoonBit’s 2024 design paper describes an AI-friendly language and a real-time, semantics-based sampler that steers generation toward syntactically valid, type-correct code. The paper reports improved code quality with minimal responsiveness impact, but the available summary gives no numeric effect size or enough detail to compare its surface syntax against alternatives.[Evidence: https://dl.acm.org/doi/10.1145/3643795.3648376] MoonBit’s public description also cites its type system and sampler as part of this approach.[Evidence: https://www.moonbitlang.com/about-us/] This is primarily evidence for **tool-assisted generation**, not proof that MoonBit’s grammar itself improves LLM accuracy.

## 3. Grammar, formatting, and agent edits

- **Grammar:** The available sources do not measure whether LL(1), unambiguous context-free grammars, or a particular error-recovery strategy improve agent performance. Still, a grammar that is deterministic to parse, with localized errors and stable syntax, is a sensible toolchain goal: it supports parsers, formatters, diagnostics, and structured editing. That rationale is engineering judgment, not a measured LLM result.
- **Formatters:** No supplied study measures whether gofmt, rustfmt, or Black improves LLM correctness or human review accuracy. Canonical formatting is a reasonable way to reduce style variation and make diffs more predictable; its effects on review should be evaluated rather than assumed.
- **Editing interfaces:** A 2026 CodeStruct study reports AST-entity-based reading and syntax-validated edits improve SWE-Bench Verified Pass@1 by 1.2–5.0 percentage points for several models; GPT-5-nano improves 20.8 points, from 19.6% to 40.4%. For some models, token use also falls. This supports structured agent interfaces, although it is a repository-editing result, not a comparison of language grammars.[Evidence: https://arxiv.org/html/2604.05407]
- **Text diffs:** A separate 2026 paper reports that structure-aware block/function diffs outperform line-level diff formats in its evaluated editing tasks; adaptive selection matches full-code accuracy while reducing latency and cost by over 30% on long-code tasks.[Evidence: https://arxiv.org/html/2604.27296] Results depend on task, model, and edit representation; “AST edits always win” is too broad.

## 4. Human review, sum types, and errors

The available sources contain **no measured comparison** of human code-review accuracy by syntax, verbosity, named arguments, pattern matching, or exception versus result types. They also provide no direct benchmark showing that sum types or pattern matching improve LLM generation correctness, or that `Result`-style errors outperform exceptions. These choices may improve explicitness and make cases visible, but that is a design rationale, not established comparative evidence.

## Design takeaway

For an agent-authored JVM language, prioritize familiar notation, regular grammar, explicit argument roles where ambiguity matters, compiler diagnostics suited to repair, a canonical formatter, and AST-aware read/edit tools. Consider pattern matching and typed result values for explicit control flow, but benchmark them rather than claiming proven LLM gains. Build a controlled pilot that compares syntax variants on the same tasks, models, prompts, and training exposure; measure compile success, test pass rate, repair turns, diff quality, and reviewer defect detection.

### Sources
1. https://par.nsf.gov/servlets/purl/10416465
2. https://dl.acm.org/doi/10.1145/3643795.3648376
3. https://www.moonbitlang.com/about-us/
4. https://arxiv.org/html/2604.05407
5. https://arxiv.org/html/2604.27296

> re-prompted: over word limit (778 > 600)

## Round 2 · Type-safety designer · claude/opus

**Position.** ML semantics on a Java/TypeScript surface: closed sum types, an exhaustive `match` that is an expression, `Option` instead of null, named construction and immutable values. The tokens stay familiar: braces, `fn`, `let`, `:`. [Opinion] My blind spot is training priors. MultiPL-E saw Racket failures from unknown core syntax [Evidence: https://par.nsf.gov/servlets/purl/10416465], so I give up unfamiliar notation and keep the guarantees. [Opinion]

**(a) Dimensions I weight highest**
1. **Diagnostics.** An error that names the missing variant or the misspelled field is the cheapest repair loop an agent has. [Opinion]
2. **Agent editability.** Adding a variant turns every exhaustive `match` that needs a change into a compile error. An `if`/`else` chain stays silent. [Hypothesis]
3. **Ambiguity.** One form per construct. Conditionals that are expressions show the data flow. [Opinion]
4. **Naming and scoping.** The brief's `Conflict(with: BookingId)` collides with TEST-0's `b.with(...)` [Evidence: research/NOME-10/brief.md] [Evidence: research/TEST-0/outcome.md]. Nome must reserve `with` or give updates their own namespace. [Opinion]

**(b) Sketch**

```
type Reason = InvalidSlot | Conflict(with: BookingId)
type BookResult = Booked(booking: Booking) | Rejected(reason: Reason)

fn overlaps(a: Slot, b: Slot): Bool = a.start < b.end && b.start < a.end

fn book(req: Request, existing: List<Booking>, newId: BookingId): BookResult {
  if (req.slot.start >= req.slot.end) { return Rejected(reason: InvalidSlot) }
  let clash: Option<Booking> = existing.find(fn (b: Booking): Bool =>
    b.status == Active && b.clinician == req.clinician && overlaps(b.slot, req.slot))
  return match (clash) {
    Some(b) => Rejected(reason: Conflict(with: b.id))
    None    => Booked(booking: Booking(id: newId, clinician: req.clinician,
                 client: req.client, slot: req.slot, status: Active))
  }
}
```

A `match` gets a default arm only if `_` is written. Unwrapping takes `.expect("reason")`, which is longer to type than a match. [Opinion]

**(c) Tooling and libraries, not syntax**
- **Tooling.** The exhaustiveness error lists the missing variants and carries a stub-arm patch that can be applied mechanically. CodeStruct reports gains from syntax-validated edits [Evidence: https://arxiv.org/html/2604.05407].
- **Lint.** A warning on `_` over a sum type the same module owns.
- **Library.** `find`, `any` and `filter`, with no comprehension syntax. [Opinion]

**(d) Predictions** (gemma4:e4b-it-qat, 5 samples per variant)
- **P1, drift (scored by reading).**
  - Task: write `book`.
  - Variant M: the sketch's syntax, given as one unrelated example plus a reference of about 150 words.
  - Variant J: Java-style `sealed` and `switch`/`case ->`.
  - Prediction: M is correct in at least 4 of 5 samples, and at most 1 of 5 drift to `switch`, `case`, `null` or a missing arm.
  - If M drifts in 2 or more samples while J does not, I adopt J's keywords with the same exhaustiveness rule. [Hypothesis]
- **P2, evolution (scored by reading).**
  - Task: add `OutsideHours` to `Reason` in a file with three consumers.
  - Prediction: with sketch-0 records using a `kind: String` field and `if` chains that end in `else`, at least 2 of 5 samples miss a consumer. With exhaustive `match`, at most 1 of 5 do. [Hypothesis]
- **P3, scored by machine on the Exercism bench.**
  - Change: allow omitted annotations on local `let`/`var` (the translator emits Java `var`), and keep signatures annotated.
  - Prediction: over 3 runs of the 18 exercises, the `let n = number` failure class drops to 0 and passes stay at or above 16 of 18 [Evidence: research/NOME-10/brief.md]. [Hypothesis]

**Strongest objection to my position:** Gemma may write Java `switch` far more reliably than `match`/`=>`. The guarantees would then come only behind Java keywords. What survives is exhaustiveness and `Option`, which are semantics, not syntax.

> re-prompted: over word limit (751 > 600)

## Round 2 · JVM pragmatist · claude/opus

**Position:** grow sketch 0 into Java 21 minus its sharp edges: braces, `fn`, sealed sum types mapping 1:1 to Java sealed interfaces and records, for-each, named record arguments. No new surface syntax until a measured failure demands it. [Opinion]

**(a) Top dimensions**
1. **Human reviewability:** people approve merges; a plain diff must read correctly to a Java developer without Nome tooling. [Opinion]
2. **Agent generation via familiarity:** MultiPL-E performance tracks training exposure, and models failed unfamiliar core syntax [Evidence: https://par.nsf.gov/servlets/purl/10416465]. Gemma passes 16/18 on Java-like sketch 0 [Evidence: research/NOME-10/brief.md].
3. **Consistency:** one form per construct. [Opinion]
4. **Diagnostics:** sketch 0's one real model failure, a missing annotation, needs a better message, not new grammar. [Evidence: research/NOME-10/brief.md]

**(b) Sketch**

```
type Reason = InvalidSlot | Conflict(booking: BookingId)
type BookResult = Booked(booking: Booking) | Rejected(reason: Reason)

fn overlaps(a: Slot, b: Slot): Bool {
  return a.start < b.end && b.start < a.end
}

fn book(request: BookRequest, existing: List<Booking>, newId: BookingId): BookResult {
  if (request.slot.start >= request.slot.end) {
    return Rejected(InvalidSlot)
  }
  for (b: Booking in existing) {
    if (b.status == Active && b.clinician == request.clinician
        && overlaps(b.slot, request.slot)) {
      return Rejected(Conflict(b.id))
    }
  }
  return Booked(Booking(id = newId, clinician = request.clinician,
      client = request.client, slot = request.slot, status = Active))
}
```

- Guard clauses keep flow obvious; `type X = A | B` becomes a sealed interface plus records, so Java stack traces show familiar names. [Opinion]
- I renamed `with` to `booking`: it collides with TEST-0's provisional copy-with `b.with(...)` [Evidence: research/TEST-0/outcome.md]. Reserved words should never double as field names. [Opinion]
- Named arguments above three fields: gemma drifted toward them unprompted in TEST-0 [Evidence: research/NOME-10/brief.md], and five positional IDs invite swaps reviewers miss. [Hypothesis]

**(c) Tooling and libraries, not syntax**
- Collection helpers (`any`, `firstOrNone`) in a small library, not comprehension syntax. [Opinion]
- Java-boundary nulls: the compiler wraps nullable returns in `Option`; `null` never becomes a token. [Opinion]
- Missing-annotation diagnostics print the exact line to paste. [Hypothesis]

**(d) Predictions**

*P1 (machine-scored, Exercism bench):* 18 exercises, gemma4:e4b-it-qat, 3 runs each. A: local types required (today). B: local `let`/`var` may omit types; signatures stay typed (needs small translator inference). Prediction: B passes at least as many as A; A shows ≥2 missing-annotation compile failures in 54 runs, B none. Refuted if B fails more exercises or A shows fewer than 2. [Hypothesis]

*P2 (read-scored):* write `book` from the brief, 5 samples per variant. A: `while` with index only. B: adds `for (x: T in xs)`. Prediction: B ≥4/5 correct; A ≤3/5, failing via bounds, missing increment, or wrong adjacency in `overlaps`. [Hypothesis]

Blind spot: I may defend statement style agents don't need; if expression `match` beats guard clauses on a P2-style check, I yield. [Opinion]

**Strongest objection to my position:** familiarity is a prior, not proof: the bench largely measures gemma's Java exposure, so Java shape may import Java's mistakes, and my sketch ignores AST-edit tooling, which CodeStruct suggests may matter more than syntax [Evidence: https://arxiv.org/html/2604.05407].

> re-prompted: over word limit (612 > 600)

## Round 2 · Minimalist · claude/sonnet

**Position.** Keep sketch 0's Java-like core, add almost nothing, and spend the budget on a canonical formatter and compiler diagnostics. The researcher found no measured syntax winner [Evidence: research/NOME-10/discussion.md, Round 1], so the smallest design is the cheapest to test. [Opinion]

**(a) Rubric weights**
1. **Ambiguity and precedence.** One parse per program and one way to write each thing. TEST-0 saw gemma drift toward named constructor arguments [Evidence: research/NOME-10/brief.md]. [Hypothesis]
2. **Agent generation.** Familiar tokens, and a grammar small enough to fit in the prompt. MultiPL-E performance tracks language popularity [Evidence: https://par.nsf.gov/servlets/purl/10416465]. [Hypothesis]
3. **Formatting.** A canonical formatter gives stable diffs and removes style choices. [Opinion]
4. **Diagnostics.** The one sketch 0 model failure was a missing type annotation that the reference already forbids [Evidence: research/NOME-10/brief.md]. The compiler error has to carry the rule. [Hypothesis]

**(b) Sketch.** Everything is an expression, with one `match` and one `if`. There is no `T?`, no early `return`, and no operator overloading. [Opinion]

```
fn overlaps(a: Slot, b: Slot) -> Bool {
  a.start < b.end && b.start < a.end
}

fn conflictWith(xs: List<Booking>, c: ClinicianId, s: Slot) -> Option<BookingId> {
  xs.find(b -> b.status == Active && b.clinician == c && overlaps(b.slot, s))
    .map(b -> b.id)
}

fn book(req: Request, xs: List<Booking>, newId: BookingId) -> BookResult {
  if req.slot.start >= req.slot.end {
    Rejected(InvalidSlot)
  } else {
    match conflictWith(xs, req.clinician, req.slot) {
      Some(id) -> Rejected(Conflict(id)),
      None -> Booked(Booking(newId, req.clinician, req.client, req.slot, Active)),
    }
  }
}
```

Records are built positionally. Copy-with is the only update form: `b.with(slot = b.slot.with(end = newEnd), status = Cancelled)`. [Opinion] This keeps TEST-0's provisional result [Evidence: research/NOME-10/brief.md]. Nested `with` gets noisy at depth 3 and may need a construct then. [Opinion]

**(c) Tooling, not syntax.** The "any existing booking such that…" pattern belongs in library functions (`find`, `any`), not in a comprehension form. Exhaustiveness errors and "missing annotation" repair hints belong in diagnostics. Agent edits belong in an AST edit protocol [Evidence: https://arxiv.org/html/2604.05407]. [Opinion]

**(d) Prediction (machine-scored on the sketch 0 Exercism bench).**
- **Task:** the 18 starter exercises, gemma4:e4b-it-qat, 5 samples each.
- **Variants:** A is sketch 0 with the prompt rule "types are required". B is A plus one fed-back compiler diagnostic, such as `error: let n needs a type: let n: T = ...`.
- **Prediction:** B passes at least 1 more exercise of 18 on average than A, with fewer unannotated-`let` failures. [Hypothesis]
- **Fail criterion:** if the pass counts differ by less than 1 exercise, repair diagnostics add no measurable value at this scale, and my "diagnostics over syntax" claim weakens. [Hypothesis]

**Blind spot.** A minimal core pushes safety into conventions the compiler cannot check. Some guarantees need syntax, such as visible effects and typed drafts, and I may undercount them. [Opinion]

**Strongest objection to my position:** "One way to write it" is itself a hypothesis, because a single `match` form can be longer and harder for humans to review than the specialized constructs it replaces, and nothing measured in this repo separates generation accuracy from reviewability.

> re-prompted: over word limit (664 > 600)

## Round 2 · Model-behavior critic · claude/opus

**Position.** Nome's syntax should be the notation models already emit most: braces, keywords, Kotlin/Java-shaped declarations. Add new syntax only to remove a failure we have observed, and choose by what gemma emits, not by elegance [Opinion].

**(a) Highest-weighted rubric dimensions**

1. **Agent generation.** Across MultiPL-E's 19 languages, performance tracks popularity, and Racket failures included not knowing core syntax [Evidence: https://par.nsf.gov/servlets/purl/10416465]. Unfamiliar constructs cost first-pass correctness [Hypothesis].
2. **Agent editability (locality).** An edit should need only the function's signature and body: no implicit conversions, no distant declarations [Opinion]. AST-entity edits gained 1.2–5.0 points, and 20.8 for a small model [Evidence: https://arxiv.org/html/2604.05407].
3. **Ambiguity and lookalikes.** No significant whitespace. The brief's `Conflict(with: BookingId)` collides with TEST-0's `b.with(...)` [Evidence: research/NOME-10/brief.md] [Evidence: research/TEST-0/outcome.md].
4. **Diagnostics.** Errors should name the rule and give a fix the model can paste. MoonBit's gains come largely from tooling [Evidence: https://dl.acm.org/doi/10.1145/3643795.3648376].

**(b) Sketch: sketch 0 plus three additions**

```
fn overlaps(a: Slot, b: Slot): Bool {
  return a.start < b.end && b.start < a.end
}
fn book(req: Request, existing: List<Booking>, newId: BookingId): BookResult {
  if (req.slot.start >= req.slot.end) { return Rejected(reason = InvalidSlot) }
  for (b in existing) {
    if (b.status == Active && b.clinician == req.clinician && overlaps(b.slot, req.slot)) {
      return Rejected(reason = Conflict(other = b.id))
    }
  }
  return Booked(Booking(id = newId, clinician = req.clinician,
      client = req.client, slot = req.slot, status = Active))
}
```

- **`for (x in xs)`.** Sketch 0's indexed `while` invites off-by-one errors [Hypothesis].
- **Named constructor arguments.** Gemma drifted to them unprompted in TEST-0 [Evidence: research/TEST-0/outcome.md, H10].
- **Rename `with` to `other`** so no field name reuses the copy method's name [Opinion].

There is no `match` here, because an early-return chain is the most common shape [Opinion]. `match` would be for consuming `BookResult`, and only after testing.

**(c) Tooling instead of syntax: local types.** Signatures keep required types, and `let` types are inferred. `nome fmt` writes the inferred types into the source, so reviewers still see them [Opinion]. The baseline's one model failure was an untyped `let n = number` [Evidence: research/NOME-10/brief.md]. A rule that models forget belongs in the formatter [Opinion].

**(d) Testable predictions**

- **P1 (machine-scored, Exercism bench).**
  - Variants: (i) the current reference, which requires local types; (ii) the same reference with local types optional. Signatures stay typed in both.
  - Runs: 3 × 18 exercises on gemma4:e4b-it-qat.
  - Prediction: (i) loses at least 2 of 54 to missing annotations, and (ii) loses 0. If (i) loses at most 1, I withdraw (c) [Hypothesis].
- **P2 (scored by reading).**
  - Task: write `book`.
  - Variants: `while` only, versus `for (x in xs)`. 5 samples each.
  - Prediction: the `while` variant has a loop-bound or missed-return error in at least 1 of 5, and `for` in 0 of 5 [Hypothesis].
- **P3 (scored by reading).**
  - Setup: keep a field named `with` alongside `b.with(...)` in the prompt.
  - Prediction: at least 1 of 5 samples confuses the two [Hypothesis].

**Blind spots I accept.** Designing for gemma's priors locks in 2026 habits, and small models may overstate failures that frontier models do not have [Opinion].

**Strongest objection to my position:** Inferring local types trades a guarantee visible in generated text for a formatter pass. Its benefit shows up in later review and editing, which my first-generation predictions do not measure.

> re-prompted: over word limit (717 > 600)

## Round 3 · Type-safety designer · claude/opus

**Concessions**
- **`with` field.** All four openings flagged the collision. Rename the field (the JVM pragmatist's `booking` or the critic's `other`) rather than reserving `with`. A field name that shadows a generated method should not be legal. [Opinion]
- **Local inference.** The JVM pragmatist's P1, the critic's P1 and my P3 are one experiment: run it once. I adopt the critic's addition: `nome fmt` writes the inferred types back, so review keeps the types and the model need not remember the rule. [Opinion]
- **For-each plus early return when producing a value.** The pragmatist and the critic are right that `book` is a search that reads plainly to Java reviewers. Using `find` plus `match` there is not worth the familiarity cost. [Opinion]

**Where I hold**
- **Consuming a sum type.** The critic, round 2, defers `match`. But the guarantee matters at every consumer of `Reason` when a variant is added, not where `BookResult` is produced. An `if` chain that ends in `else` absorbs the new variant silently, while an exhaustive form fails to compile. That follows from the semantics [Evidence: research/TEST-0/outcome.md, the same silent-new-field class]. Only the size of the error class needs testing.
- **Keywords.** The pragmatist lowers sum types to Java sealed interfaces. Java 21's `switch` is exhaustive over sealed types [Hypothesis: not re-verified]. I accept `switch (r) { case InvalidSlot -> … }` with no `default` if gemma emits it more reliably than `match`. What I want is the semantics, not the keyword. [Opinion]
- **Positional construction.** The Minimalist's `Slot(start, end)` has two fields of the same type, so a swap type-checks silently [Evidence: research/TEST-0/outcome.md]. Gemma also drifted toward named arguments unprompted [Evidence: research/NOME-10/brief.md]. I side with the pragmatist and the critic. [Opinion]
- **No early `return`.** The Minimalist bans it. The other three sketches all used guard clauses, which suggests a strong prior. Check it. [Hypothesis]

**Revised predictions** (gemma4:e4b-it-qat, 5 samples per variant, scored by reading)
- **R1, evolution.**
  - Setup: a file with three consumers of `Reason`. Task: add `OutsideHours` and update the file.
  - Variants: S, `if` chains that end in `else`; W, `switch` with no `default`; M, `match`.
  - Score: a consumer counts as missed when `OutsideHours` falls into a generic branch.
  - Prediction: S misses at least one consumer in at least 2 of 5 samples. W and M do so in at most 1 of 5. [Hypothesis]
  - Under W and M, each miss is also a compile error.
- **R2, drift.**
  - Task: write `toResponse(r: BookResult)`.
  - Variants: W versus M, each with one unrelated example.
  - Score: drift means a foreign keyword, `null`, a `default` arm or a missing arm.
  - Prediction: W drifts in at most 1 of 5. If M drifts in 2 or more of 5 while W stays at most 1, adopt W's keywords. [Hypothesis]
- **R3, expression-only.**
  - Task: write `book`.
  - Variants: guard clauses with `for`, versus `if`/`match` expressions with no `return`.
  - Prediction: guard clauses are correct in at least 4 of 5. The expression-only variant inserts a `return` or leaves a branch without a value in at least 1 of 5. [Hypothesis]
- **R4.** Merged into the shared local-inference check, at the critic's threshold.

**Strongest objection to my position:** If Java's `switch` over sealed types already gives exhaustiveness, my position reduces to sealed sum types plus a compile error or lint on `default` over a closed type. The Minimalist and the pragmatist could fairly say that I argued for a compiler rule, not a grammar.

## Round 3 · JVM pragmatist · claude/opus

**Agreement first.** Three of four openings independently flagged the `Conflict(with:)` field colliding with copy-with `b.with(...)` [Evidence: research/NOME-10/discussion.md, Round 2]. Treat `with` as reserved and rename the field; that is settled enough to stop debating. [Opinion] The Model-behavior critic (round 2) and I proposed nearly the same sketch, which is a warning sign: two Java-leaning priors agreeing is not evidence. [Opinion]

**Type-safety designer, round 2: concede the semantics, contest the keyword.** Their evolution argument is the strongest point raised: adding `OutsideHours` to `Reason` should break every consumer at compile time, and my guard-clause `if` chains stay silent. [Hypothesis] I concede exhaustive matching over sum types belongs in Nome. My remaining objection is the surface: `existing.find(fn (b: Booking): Bool => ...)` costs a reviewer a double take compared with a for-each, and Java 21 already has exhaustive `switch` with `case X(var id) ->` that reviewers and gemma have seen. [Opinion] Their own strongest objection says the same. [Evidence: research/NOME-10/discussion.md, Round 2]

**Minimalist, round 2: two disagreements.** Positional five-field construction (`Booking(newId, req.clinician, req.client, ...)`) puts two ID-typed arguments side by side; a swap compiles if the IDs share a type, and a reviewer reading a diff will not catch it. [Hypothesis] Banning early `return` forces nested `if/else` around a `match`, which is harder to read from the entry point than two guard clauses. [Opinion] Their diagnostic-feedback prediction is good, and I fold it into P1 below.

**Model-behavior critic, round 2: concede on local types.** Their formatter idea beats my "print the line to paste" diagnostic: models may omit local types, and `nome fmt` writes them back, so the reviewed diff still shows them. [Opinion] My cost: Nome now depends on a tool in the commit path, which my persona distrusts. A CI check that fails on an unformatted file makes it acceptable. [Opinion]

**Revised predictions (gemma4:e4b-it-qat)**

- **P1, merged with the critic's and the Type-safety designer's P1/P3 (machine-scored, Exercism bench, 3 runs × 18).**
  - A: local types required.
  - B: local types optional.
  - C: A plus one round of compiler feedback (Minimalist).
  - Prediction: A loses at least 2 of 54 to missing annotations; B and C lose 0 to them; the B total is at least the A total. Refuted if A loses at most 1. [Hypothesis]
- **P2 (read-scored, 5 samples per variant).**
  - Task: write `book`.
  - Variants: `while` with an index versus `for (b in xs)`.
  - Prediction: `while` is correct in at most 3 of 5, `for` in at least 4 of 5. Errors that count: loop bounds, a missing increment, or a strict/non-strict mix-up in `overlaps`. [Hypothesis]
- **P3, new (read-scored).**
  - Task: the Type-safety designer's evolution task (add `OutsideHours`, three consumers).
  - Variant S: exhaustive Java-style `switch (r) { case Conflict(id) -> ... }`.
  - Variant M: their `match ... =>`.
  - Prediction: both miss a consumer in at most 1 of 5; S has at most as many syntax errors as M. If M has no more errors than S, I drop my keyword objection. [Hypothesis]
- **P4, new (read-scored).**
  - Task: edit `book` after the prompt swaps the field order of `Booking` (client before clinician).
  - Variants: positional versus named construction.
  - Prediction: positional swaps the arguments in at least 1 of 5 samples, named in 0 of 5. [Hypothesis]

**Strongest objection to my position:** none of my predictions measure human reviewability, the dimension I weight highest. I am still judging it by my own taste, which is exactly the "familiar equals correct" blind spot my persona admits.

## Round 3 · Minimalist · claude/sonnet

**Concessions**

- **Type-safety designer, round 2.** I concede that exhaustiveness is a guarantee that needs syntax. Adding `OutsideHours` to `Reason` should break every consumer that cannot handle it, and an `if` chain never will. That is a measured-class-of-bugs argument, which is the test I apply to features. So `match` earns its place. [Opinion] Its prediction P2 (3 consumers, count missed ones) is the right check. I back it. [Hypothesis]
- **All three.** `with` collides with copy-with. I originally wrote `Conflict(with: ...)` as the brief did. I now say `with` should be a reserved word the compiler rejects as a field name, so the fix lives in the compiler and not in each author's discipline. [Opinion]
- **My own sketch.** I used `->` for both lambdas and match arms. That is an overload I would reject in anyone else's grammar. The type-safety designer's `=>` for arms is better. [Opinion]

**Disagreements**

- **JVM pragmatist and Model-behavior critic** both add `for (x in xs)` and return-chains. I already offer `find`/`any` in a library. Shipping both gives two ways to search a list, which is the overlap I push back on. I would take for-each only if it beats `find` on a test. [Opinion]
- **Same two, on named arguments.** Both cite TEST-0 drift [Evidence: research/TEST-0/outcome.md]. Drift shows models want names, not that Nome needs two forms. My revision: record construction is named-only and positional is a compile error, so `Booking(newId, ...)` in my sketch is withdrawn. This costs verbosity, which I accept for five same-typed IDs. [Opinion]
- **Critic's (c), `nome fmt` writing inferred local types.** I agree, and it is minimalist-compatible. The canonical form is always annotated, so there is one way, and the model can omit annotations without penalty. The pragmatist's "optional annotations" without a formatter would create two forms. [Opinion]

**Runnable predictions**

*P1 (read-scored, 5 samples each, gemma4:e4b-it-qat).* Task: write `book` from the brief with a 150-word reference. Variants:
- X: `find` plus expression `match`.
- Y: `for` plus early `return`.

A sample is correct if it passes all six read-checks: invalid slot, adjacent slots allowed, Cancelled ignored, other clinician ignored, `Conflict` carries the id, and `Booked` has all fields. Prediction: X is correct in at least 4 of 5. If Y is correct in at least 4 of 5 and X in at most 3, I drop `find`/`match` for the Y shape as the one documented form. [Hypothesis]

*P2 (read-scored, 5 samples).* Task: write a `match` whose arm body is a lambda. Variants:
- `->` used for both.
- `=>` for arms, `->` for lambdas.

Prediction: the shared-`->` variant has a parse-level confusion in at least 2 of 5, and the split variant in at most 1. [Hypothesis]

*P3 (machine-scored, Exercism bench).* The critic and pragmatist both run 3×18 on annotation policy. I would run a third arm, C: annotations required, with the diagnostic fed back once. If C matches the optional-types arm, then no grammar change is needed. [Hypothesis]

**Strongest objection to my position:** The critic is right that my "one way to write it" has a cost I have not measured. If gemma writes Java-shaped `for`/`return` correctly 5 of 5 and `match` only 3 of 5, my smaller expression-only core loses on the generation criterion I rank second, and my reviewability claim has no evidence either way.

> re-prompted: over word limit (642 > 600)

## Round 3 · Model-behavior critic · claude/opus

**On agreement.** The JVM pragmatist's round 2 sketch nearly matches mine, and three of us proposed the same P1. All four debaters are Claude models, so this agreement counts for nothing [Opinion]. Below, the three P1s become one run.

**Type-safety designer (round 2): conceded in part.** Their P2 is the strongest point against my sketch. A new `Reason` variant passes silently through an `if` chain ending in `else`. Exhaustive `match` errors exactly where the change is needed, which is locality, my own dimension [Hypothesis]. I accept `match` for *consuming* sum types. I dispute `find` + lambda + `Option` inside `book`: that is three constructs where gemma has a Java prior for one loop [Hypothesis]. Their own objection (gemma prefers `switch`) is tested in R2.

**Minimalist (round 2).**
- **No early `return`.** It goes against what Java- and Python-trained models emit, so I expect stray `return` statements or missing `else` branches [Hypothesis].
- **Positional records.** Partly conceded. If the ID types are distinct and nominal, a swap fails to compile, so named arguments matter mainly for same-typed fields like `Slot(start, end)` [Opinion].
- **Diagnostic feedback round.** This beats my formatter-only answer, so it is merged into R1.

**JVM pragmatist (round 2).** I adopt their failure class, wrong adjacency in `overlaps`. Their typed loop variable breaks "types on signatures only". That is minor, and R2 logs it [Opinion].

**Revised predictions** (gemma4:e4b-it-qat)

- **R1 (machine-scored, Exercism bench).**
  - Design: 2×2, local types required or optional, crossed with zero or one diagnostic-repair round. 3 × 18 exercises per cell.
  - Prediction: without repair, "required" shows at least 2/54 missing-annotation failures and "optional" shows 0. With one repair round, the gap is at most 1.
  - If repair closes the gap, the rule stays and the fix is a diagnostic, the Minimalist's position, which I would accept [Hypothesis].
- **R2 (scored by reading): write `book`.**
  - Setup: 150-word reference plus one unrelated example, 5 samples per variant.
  - Variants: S (guard clauses and `for`); E (Minimalist expression-only); M (Type-safety `find`/`match`).
  - Correct: `>=` invalid-slot test, `Active` and clinician filters, strict `<` in `overlaps`, the conflicting id returned.
  - Drift logged: `return` in E; `switch`, `case` or `null` in M; a typed loop variable in S.
  - Prediction: S at least 4/5. E drifts in at least 2/5. M correct in at least 4/5 but drifts in at least 1/5 [Hypothesis].
- **R3 (scored by reading): Type-safety P2, with my sketch as the control.**
  - Task: add `OutsideHours` to `Reason` in a file with three consumers.
  - Variants: exhaustive `match` versus an `if` chain with `else`.
  - Prediction: `match` misses a consumer in at most 1/5, the `if` chain in at least 2/5. If both miss at most 1/5, `match` rests on review value, not editability [Hypothesis].

**Withdrawn.** P3 on the `with` collision. Everyone renames the field, so nothing would be decided by testing it [Opinion].

**Strongest objection to my position:** My predictions mostly measure first-pass generation on one small model, which is my persona's bias. The Type-safety designer's guarantees (exhaustiveness, nominal IDs) pay off in later edits that 5-sample gemma checks barely see, and only R3 measures that.

## Round 3 · Independent reviewer · codex/default

[Evidence: research/NOME-10/discussion.md, Round 3] The four debaters converge on renaming `Conflict.with` and treating exhaustive matching as a way to locate consumers that need edits. The Model-behavior critic withdraws the `with` check after the rename. [Opinion] Keep `with` legal. In a competing grammar, `Conflict(with = id)` supplies a constructor label, `c.with` selects a field, and `c.with(with = newId)` invokes a compiler-defined copy operation. Distinguish selection from invocation in the grammar and check field labels in the type checker. The formatter can preserve all three forms.

[Hypothesis] Give Gemma five samples per variant with a matched reference and one unrelated example. Ask it to change a conflict ID and then read it back, leaving the original value unchanged. Compare `with` against `booking` as the field label, keeping the copy operation identical. Count wrong reads, wrong updates, and malformed calls separately. If `with` produces at least two more failures than `booking`, I would prefer `booking` in the documented example. [Opinion] A generation difference would justify changing the example before restricting legal identifiers.

[Hypothesis] Exhaustiveness locates missing branches. A fully exhaustive edit can still give `OutsideHours` the conflict response, omit its audit event, or reuse the wrong retry policy. Adding an arm at each site can therefore satisfy a missing-consumer count while failing the migration. [Evidence: research/NOME-10/discussion.md, Round 3] The Type-safety designer's R1 counts a consumer as missed when `OutsideHours` falls into a generic branch. [Opinion] Compare two forms over the same closed `Reason` type. Use exhaustive matching and an `if` chain with a final `else`. Give both one repair turn and the same behavioral specification. Score first-pass coverage and final behavior separately.

[Hypothesis] In five samples per variant, exhaustive matching will eliminate more missing branches than wrong behaviors. Use three consumers with distinct expected outputs for the new variant, plus regression cases for existing variants. If matching yields at least two more fully correct final edits, I would prioritize the compiler guarantee for edit reliability. [Opinion] Choose `switch` versus `match` in a separate check with identical coverage rules.

[Evidence: research/NOME-10/discussion.md, Round 3] The JVM pragmatist's loop comparison counts wrong adjacency alongside bounds and increment errors. The Model-behavior critic's annotation factorial predicts zero missing-annotation failures where annotations are optional. [Opinion] Supply the same correct `overlaps` helper to both loop variants. For annotations, use final test passes and repair turns as outcomes. Add an edit where an initializer changes type and ask reviewers to identify downstream consequences from the diff. That directly tests the case for writing inferred types back into source.

**Strongest objection to my position:** [Opinion] Five samples can expose a failure mode, but an apparent two-sample lead is too fragile to settle a language-wide rule.

> Local model; token use is not metered. Seconds is approximate wall-clock for c1–c3.

## Round 4 · Subject checks · local/laptop/gemma4:e4b-it-qat

Three checks, all on `gemma4:e4b-it-qat`. c1 is **scored by machine** with the `nome` CLI. c2 and c3 are scored by reading, because Nome has no parser for those sketches yet. Prompts and samples are under `evidence/`.

**c1: required vs. optional local types, plus one repair round** [Evidence: evidence/c1/sketch0/summary.md] [Evidence: evidence/c1/sketch0-infer/summary.md]
- Setup: 6 Exercism starter exercises × 9 samples = 54 per cell. The only change between cells is the reference's rule on local types (`sketch0` vs. `sketch0-infer`).
- "Repair" means one retry, with the compiler's diagnostics, for each parse or compile failure.

| Cell | First pass | Missing-annotation failures | After 1 repair |
|---|---|---|---|
| Types required (`sketch0`) | 52/54 | 2 | 54/54 |
| Types optional (`sketch0-infer`) | 50/54 | 0 (not possible) | 52/54 |

- Failures in the optional cell [Evidence: evidence/c1/sketch0-infer/laptop_gemma4_e4b-it-qat]:
  - 2 × `let` used for a variable that is later reassigned. Javac reported `cannot assign a value to final variable`, which is not a Nome-worded diagnostic.
  - 1 × a stray backtick in the reply.
  - 2 × reverse-string returned the wrong value.
- Both required-cell failures were `let s = …` without a type. Each was fixed by its one repair, using the diagnostic `let s needs a type: write let s: <Type> = ...` [Evidence: evidence/c1/sketch0/laptop_gemma4_e4b-it-qat/difference-of-squares-4.repair.json].
- Against the predictions:
  - "Required loses ≥2 of 54 to missing annotations": **met, exactly 2.**
  - "Optional passes at least as many as required": **not met** (50 vs. 52 first pass, 52 vs. 54 after repair). A 2-sample gap on 54 is within noise.
  - "One repair round closes the gap": **met.**

**c2: write `book`, 5 samples per variant** [Evidence: evidence/c2/laptop_gemma4_e4b-it-qat]

| Variant | Correct | Notes |
|---|---|---|
| S: guard clauses + `for` | 5/5 | Typed loop variable 0/5; `Status.Active` qualified in 3/5 |
| E: expression-only | 4/5 | Stray `return` **0/5**; E-4 invented `.some` on the result of `find` |
| M: `find` + `match` | 4/5 | M-4 called `existing.some(...)` (the JavaScript name); `switch`/`case`/`null` 0/5; 3/5 dropped `return` in `overlaps`, mixing in the expression style |

- "Correct" requires all of: `>=` for the invalid slot, the Active and clinician filters, strict overlap, the conflicting id, and all fields. All 15 samples got the adjacency rule right.
- Predictions:
  - "E drifts ≥2/5" (critic) and "E inserts `return` ≥1/5" (Type-safety designer): **refuted, 0/5.**
  - "S ≥4/5": **met.**
  - "M ≥4/5 correct, ≥1/5 drift": **met.** The drift was a foreign library name, not a foreign keyword.

**c3: add `OutsideHours` to three consumers of `Reason`, 5 samples per variant** [Evidence: evidence/c3/laptop_gemma4_e4b-it-qat]

| Variant | Consumers missed | Wrong behavior | Notes |
|---|---|---|---|
| S: `if`/`is` chain with `else` | 0/5 | 0/5 | S-3 added catch-all arms returning `"UNKNOWN_REASON"` and `0` |
| W: `switch`, no `default` | 0/5 | 0/5 | `_` bindings in 1/5 |
| M: `match` | 0/5 | 0/5 | `_` bindings in 2/5 |

- "S misses ≥1 consumer in ≥2/5": **refuted, 0/5.** In every sample the task text named all three functions and their new outputs.
- The independent reviewer's split, scoring coverage and behavior separately, shows no difference at this size.
- The real hazard was S-3's invented catch-all: the *next* variant added to `Reason` would get status `0` with no error, and exhaustive forms rule that out.

**Baseline side-observation** [Evidence: bench/runs/baseline-gemma-e4b]: gemma wrote leap as a bare expression body with no `return` in 2 of 5 samples under the plain sketch 0 reference. Javac reported `not a statement`.

**Limits:** one small model, 5 to 9 samples per cell, and prompts that spelled out the tasks in detail. These results rule out large effects. They cannot separate small ones. [Opinion]

## Round 5 · Type-safety designer · claude/opus

**My predictions against the checks**
- **Evolution, R1/c3: refuted.** The `if`/`else` chain missed 0 of 5 consumers, the same as `switch` and `match` [Evidence: research/NOME-10/discussion.md, Round 4, c3]. The prompt named every consumer, so the check measured whether gemma follows instructions, not whether it finds the consumers that need edits. I concede that exhaustiveness showed no generation benefit at this size. [Opinion] The real finding was S-3's invented catch-all (`"UNKNOWN_REASON"`, `0`): the *next* variant would pass silently. Only an exhaustive form with no wildcard over a closed type rules that out. [Evidence: same, c3 notes]
- **Keyword drift, R2: tie.** Neither M nor W drifted to a foreign keyword. M-4's `.some` was a foreign *library* name [Evidence: same, c2]. The keyword choice stays open on generation, so decide it on reviewability.
- **Expression-only, R3: refuted.** There were 0 of 5 stray `return`s [Evidence: same, c2]. Models drift the other way. M dropped `return` in `overlaps` in 3 of 5 samples, and the sketch 0 baseline lost `return` in 2 of 5 leap samples [Evidence: bench/runs/baseline-gemma-e4b]. My sketch caused this by mixing `= expr` bodies with block bodies. [Opinion]
- **Local inference, P3: refuted.** With types required plus one repair round, all 54 of 54 passed. With types optional, 52 of 54 passed [Evidence: evidence/c1/sketch0/summary.md] [Evidence: evidence/c1/sketch0-infer/summary.md]. The Minimalist was right: keep the rule and fix it in the diagnostic. The optional cell also produced a raw javac error for reassigning a `let`. Nome must word that error itself. [Opinion]

**Final recommendations**

*Rubric weights.* These are opinions.
- **High: diagnostics and consistency.** Repair closed every annotation failure. Mixed body forms produced the only systematic drift. [Opinion]
- **High: agent generation, and human reviewability measured on its own.** [Opinion]
- **Medium, pending a harder check: agent editability under evolution.** [Opinion]

*Adopt in grammar:*
- closed sum types, `type X = A | B`, lowered to sealed interfaces
- one exhaustive consuming form, with no `default`/`_` arm over a closed type
- named-only record construction
- `Option` and no `null`
- required local types
- for-each, which was correct in 5 of 5 [Evidence: Round 4, c2]

All of these are opinions, except for-each, which rests on c2.

*Defer:*
- `match` versus `switch` keywords
- `find`/lambda inside `book`
- the function-body form [Opinion]

My hypothesis for the body form: one rule, "a block's last expression is its value, and `return` is only for early exit", removes both observed missing-`return` failures. Test it with c2's task plus leap: 5 samples per variant, counted by missing-value errors. [Hypothesis]

*Tooling:*
- Nome-worded diagnostics, with one repair round built into the agent loop.
- An error, not a lint, on catch-all arms over a closed type.
- A formatter.
- The `with` label: rename it in the documented example. The independent reviewer's grammar-level disambiguation can wait. [Opinion]

*Libraries:*
- Collection functions named after the dominant prior, so models do not invent `.some`. [Hypothesis]

**Next check.** Rerun c3 without naming the consumers. Then add a second variant to the S-3-style file. Prediction: S loses at least 2 of 5 samples to silent catch-alls, while W and M lose 0 because they fail to compile. [Hypothesis]

**Strongest objection to my position:** Every prediction of mine that was tested was refuted or tied. The guarantees I still defend rest on semantic arguments about future edits, which no check has yet shown to matter for an agent. That is the mirror image of the "tests will catch it" stance I push back on.

> re-prompted: over word limit (648 > 600)

## Round 5 · JVM pragmatist · claude/opus

**Scorecard**
- **P1A met:** required local types lost exactly 2 of 54 to missing annotations. [Evidence: evidence/c1/sketch0/summary.md]
- **P1B not met:** optional types passed 50 of 54 against 52; within noise, but no support for inference. [Evidence: evidence/c1/sketch0-infer/summary.md]
- **P1C met:** one repair round with a Nome-worded diagnostic reached 54 of 54. [Evidence: evidence/c1/sketch0/laptop_gemma4_e4b-it-qat/difference-of-squares-4.repair.json]
- **P2 half-tested:** `for` was correct in 5 of 5; no `while` variant ran. [Evidence: evidence/c2/laptop_gemma4_e4b-it-qat]
- **P3:** `switch` and `match` each missed 0 of 5 consumers, and `match` drifted to `switch`/`case`/`null` in 0 of 5. [Evidence: evidence/c3/laptop_gemma4_e4b-it-qat] [Evidence: evidence/c2/laptop_gemma4_e4b-it-qat] As promised, I drop my generation argument against `match`; any case for `switch` is about reviewers. [Opinion]
- **P4** (positional versus named) was not run. [Hypothesis]

**What I concede**
- **Local inference:** required types plus a repair diagnostic scored best and keep types visible in plain diffs, so formatter write-back is unnecessary for now. [Evidence: evidence/c1/sketch0/summary.md]
- **Guard clauses:** expression-only code put a stray `return` in 0 of 5 samples, so my readability preference is taste. [Evidence: evidence/c2/laptop_gemma4_e4b-it-qat] [Opinion]
- **Exhaustive matching, no default:** adopted. Sample S-3's invented catch-all arms (`"UNKNOWN_REASON"`, `0`) are exactly what reviewers miss. [Evidence: research/NOME-10/discussion.md, Round 4]

**Java boundary leak:** in the optional cell, `let` reassignment surfaced as raw javac text (`cannot assign a value to final variable`). [Evidence: evidence/c1/sketch0-infer/summary.md] Nome users should never see javac messages. [Opinion]

**Final recommendations**

*Rubric weights* [Opinion]
1. Diagnostics and repair
2. Agent editability through exhaustiveness
3. Consistency
4. Human reviewability: high but unmeasured, so it needs its own study
5. Agent generation: a tiebreaker, since differences were small at this size

*Grammar: adopt* [Opinion]
- Braces and `fn`; types required on signatures and locals
- `for (x in xs)`
- Closed sum types with exhaustive `match` and no implicit default
- Named construction, provisionally until P4 runs
- `booking`, not `with`, in the documented example; per the Independent reviewer (Round 3), `with` may stay legal

*Defer* [Opinion]
- `match` versus `switch`, and early `return` versus expression-only bodies, to a reviewer study
- Expression bodies `fn f(): T = expr`: gemma emitted bare bodies in 2 of 5 baseline leap samples [Evidence: bench/runs/baseline-gemma-e4b], so diagnose them first
- Path updates

*Tooling and libraries* [Opinion]
- Rewrite every javac error into Nome terms with a fix to paste
- Lint a catch-all `else` or `_` over a closed sum type owned by the same module
- "Did you mean `any`/`find`?" for foreign names like `.some` [Evidence: evidence/c2/laptop_gemma4_e4b-it-qat]
- Canonical formatter enforced in CI
- `find`/`any` in the library, no comprehensions

*Next experiments* [Hypothesis]
- P4, the field-order swap
- A reviewer defect-detection study: seed a wrong-arm bug in `match` and `if`-chain diffs, then count catches

**Strongest objection to my position:** reviewability is my top concern, yet every measured result concerns generation. Named construction and deferring `match` for reviewers' sake still rest on untested taste.

## Round 5 · Minimalist · claude/sonnet

**Predictions scored** [Evidence: research/NOME-10/discussion.md, Round 4]
- **c1 diagnostics (my P3).** Types-required lost exactly 2 of 54 to missing annotations, as predicted. One repair with the diagnostic fixed both, and it reached 54/54, against 52/54 for optional types. So the rule is met: **a diagnostic carries the rule, and grammar need not change.** The critic's optional-types arm lost 0 to annotations but 2 to `let` on reassigned variables, with a non-Nome javac message. I read this as a tie on first pass and a win for the diagnostic path. [Opinion] The 2-sample gaps are within noise. [Evidence: research/NOME-10/discussion.md, Round 4, limits]
- **c2 `book` (my P1).** X (`find` plus `match`) scored 4/5, so my threshold was met. Guard clauses plus `for` scored 5/5, and expression-only scored 4/5 with 0 stray `return`. The failures were foreign library names (`.some`), not foreign syntax. So **my own expression-only core did not drift, and the ">=2/5 drift" fears of the critic and type-safety designer were refuted.** But I did not show X beat Y, so my "drop `find`/`match`" trigger did not fire. [Evidence: research/NOME-10/discussion.md, Round 4]
- **c3 evolution.** The `if`-chain missed 0 of 5 consumers, which refutes the type-safety designer's R1 claim and my concession that exhaustiveness is proven at this scale. The checked hazard is S-3's invented catch-all (`"UNKNOWN_REASON"`, `0`), which silently covers the next variant. That is real but unmeasured by count. [Evidence: research/NOME-10/discussion.md, Round 4, c3] I keep `match` on the guarantee argument only, and I mark it a hypothesis, not a result. [Hypothesis]

**Concession.** Codex's point holds: five samples with detailed prompts cannot settle a language-wide rule [Evidence: research/NOME-10/discussion.md, Round 3 reviewer]. I also withdraw my claim that `with` must be a reserved word. Codex's grammar separates selection, labels and invocation, so the compiler need not reject it. I would still rename it in the documented example, pending the reviewer's `with` vs `booking` check. [Opinion]

**Final recommendations**

*Rubric weights (highest first):* ambiguity, diagnostics, agent generation, human reviewability. I move reviewability up, since no result measures it and the pragmatist's argument stands. [Opinion]

*Adopt in grammar:*
- Sketch 0's braces, `fn`, `let`, and required signature types.
- Sum types and one `match` expression. This is the only syntax added for a guarantee, and its justification is the unmeasured catch-all hazard. [Hypothesis]
- Named-only record construction. [Opinion]
- Copy-with as the one update form. [Opinion]

*Defer:* `for-each`, comprehension syntax, path updates, and optional local types. Each needs a measured failure before it enters. [Opinion]

*Tooling and diagnostics:*
- Nome-worded diagnostics. A javac `final variable` message cost c1 two failures.
- A formatter that writes inferred types into source.
- A lint for `_` or `else` catch-alls over a closed type the module owns.
- A fed-back single repair turn as a standard agent loop step. c1 shows it recovers all failures.
- Library names like `find`/`any`. A list of accepted aliases is better than a new keyword. [Opinion]

**Strongest objection to my position:** Every check passed at 4/5 to 5/5, so these tests cannot rank sketches. My "smallest grammar" claim is therefore untested against Java-shaped `for`/`return`, which scored highest (5/5), and the adopted `match` rests only on an unmeasured hazard.

## Round 5 · Model-behavior critic · claude/opus

**Scorecard on my predictions**

- **R1 (local types): met, and the result goes against my proposal.** Requiring types cost exactly 2/54 on the first pass, and one repair round with a Nome-worded diagnostic closed the gap to 54/54 [Evidence: evidence/c1/sketch0/summary.md]. Optional types did not do better: 50/54, then 52/54 after repair. They also created a new failure class, a `let` that is later reassigned, which javac reported in Java terms [Evidence: evidence/c1/sketch0-infer/summary.md]. By the criterion I set in round 3, I withdraw (c). Local types stay required, and the fix is the diagnostic. This is the Minimalist's position [Opinion].
- **R2 (write `book`): partly refuted.**
  - S reached 5/5, as predicted.
  - My prediction that E drifts in at least 2/5 was refuted: E had 0/5 stray `return` [Evidence: evidence/c2/laptop_gemma4_e4b-it-qat]. My prior that models resist expression bodies was wrong.
  - The drift ran the other way. M dropped `return` in `overlaps` 3/5, and the sketch 0 baseline wrote a bare expression body in 2/5 [Evidence: bench/runs/baseline-gemma-e4b].
  - M's real failure was a foreign library name, JavaScript's `.some`, not a foreign keyword [Evidence: evidence/c2/laptop_gemma4_e4b-it-qat].
- **R3 (add `OutsideHours`): refuted.** No variant missed a consumer (0/5 each) [Evidence: evidence/c3/laptop_gemma4_e4b-it-qat].

**What I concede**

- **Exhaustive matching.** The Type-safety designer and the independent reviewer were right that the hazard shows up in later edits, not first ones. Sample S-3 invented catch-all arms (`"UNKNOWN_REASON"`, `0`), so the next new variant would pass silently [Evidence: evidence/c3/laptop_gemma4_e4b-it-qat]. A first-generation check cannot see that, which is the blind spot I named [Opinion].
- **The `with` field name.** The reviewer's point stands: the evidence never tested it, so I re-open that check instead of settling it by convention [Opinion].

**Final recommendations for NOME-10**

*Rubric weights*
1. Agent generation, measured as first pass *and* after one repair round. c1 shows that the two can rank options differently [Evidence: evidence/c1/sketch0/summary.md].
2. Diagnostics.
3. Agent editability, including follow-on hazards such as catch-alls.
4. Ambiguity.

Human reviewability is scored separately, and so far nobody has measured it [Opinion].

*Grammar: adopt*
- Sketch 0's braces and `fn`.
- Required types on signatures and locals.
- `for (x in xs)`.
- Named record arguments.
- `type A = B | C` lowered to Java sealed interfaces.
- One exhaustive form, with its keyword (`switch` or `match`) chosen by a check, because both scored 0/5 drift [Evidence: evidence/c3/laptop_gemma4_e4b-it-qat].

*Grammar: defer*
- Expression bodies. Models already drift toward them, but adding a second function form needs its own check first [Hypothesis].
- Path updates.
- Banning `with` as an identifier.

*Tooling*
- **Nome-worded diagnostics wherever javac leaks through.** First targets: final-variable reassignment, and a missing `return` with the fix spelled out [Hypothesis].
- **"Did you mean `any`?" for foreign library names** [Hypothesis].
- **A lint on `else`/`_` over a sum type the module owns.**
- **A canonical formatter.**

*Libraries*
- `find` and `any` under Java/Kotlin names, checked against what models emit [Opinion].

**Next check**
- Task: the c3 task again, without naming the consumers in the prompt.
- Variants: S versus M.
- Pass: S misses a consumer or adds a catch-all in at least 2/5, M in at most 1/5 [Hypothesis].

**Strongest objection to my position:** Most of my recommendations now rest on null results from 5 to 9 samples on one small model, with prompts that spelled out the tasks. The case for exhaustive matching comes from a single S-3 sample, so my reversal is a judgment call, not a measured effect.

## Round 6 · Orchestrator correction · claude/orchestrator

**Correction to Round 4, c1.** The optional-types cell (`sketch0-infer`) passed **49/54** on the first pass, not 50/54. The five failures listed in Round 4 are correct and add up to 49. The after-repair figure (52/54) and the required-types figures (52/54, then 54/54) are unchanged [Evidence: evidence/c1/sketch0-infer/summary.json]. The judge found the inconsistency. The debaters' Round 5 turns quoted 50/54. Every conclusion they drew still holds in the same direction: optional types did not do better than required ones.
