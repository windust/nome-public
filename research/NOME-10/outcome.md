# NOME-10 outcome — language design, syntax, and grammar

Judge's inputs: `research/NOME-10/brief.md` and `research/NOME-10/discussion.md` (Rounds 0–5), plus the persona and protocol files. I did not open any evidence files or URLs. Cited evidence is treated as cited, not verified. Throughout, **[E]** marks a claim backed by a Round 4 subject check, a bench run in the repo, or a cited source. **[O]** marks opinion or argument.

## 1. Question

NOME-10 asks two things. Which principles of language design should guide Nome's syntax and grammar? And what should Nome's surface syntax look like, given that coding agents (LLMs) write it first and humans review it? The work runs under Nome's constraints: prefer reliable LLM generation and editing over performance, keep source and diffs readable, make behavior visible (immutable values, explicit effects, typed drafts, deliberate Java boundaries), run on the JVM, and measure every idea. The discussion produces a rubric, at least two equivalent sketches, a grammar outline for the leading sketch, and a prioritized syntax/tooling/library list. These are hypotheses and experiments, not final decisions.

## 2. Design rubric

Weights are the judge's synthesis. The last column says whether the weight rests on Round 4 evidence or on opinion.

| Dimension | Weight | Rationale | Basis |
|---|---|---|---|
| Diagnostics | High | Required-type failures (2 of 54) were all fixed by one repair round using a Nome-worded diagnostic. The optional-types cell leaked raw javac text (`cannot assign a value to final variable`). | **[E] Round 4 c1** |
| Agent generation | High | A brief constraint. But every variant scored 4/5–5/5 in c2 and 50–52/54 in c1, so at this sample size generation does not separate the candidates. It is a high weight with low resolution. MultiPL-E links performance to language popularity, which is correlational. | Constraint + **[E] c1/c2** (null differences) + sourced |
| Consistency | High | The only systematic drift seen was in function-body form. M dropped `return` in `overlaps` in 3/5 samples when two body forms were on offer. The sketch-0 baseline wrote bare expression bodies in 2/5 leap samples. | **[E] c2, bench baseline** |
| Human reviewability | High | A brief constraint, and the brief requires measuring it separately. Every debater ranked it high. Nobody measured it. | **[O]** / constraint |
| Ambiguity | High | One parse and one form per construct. Specific cases (`->` used for both arms and lambdas, `with` as both label and copy) were raised but never checked. | **[O]** |
| Agent editability | Medium | c3 found no difference when the prompt named every consumer. The case for exhaustiveness rests on one sample (S-3) that invented catch-all arms. | **[E] c3 (null) + [O]** |
| Evolution | Medium | Same evidence as editability: the argument is about future variants, and no check has tested it. | **[O]** + one S-3 sample |
| Error recovery | Medium | Agent-loop recovery is supported by c1 (one repair round). Parser-level error recovery was never discussed. | **[E] c1** (loop only) / gap |
| Naming and scoping | Medium | The `Conflict(with:)` vs `b.with(...)` collision was argued but not tested. Invented library names (`.some`) were observed. | **[E] c2** (library names) + **[O]** |
| Formatting | Medium | Everyone wants a canonical formatter enforced in CI. The research found no study measuring formatter effects. | **[O]** (sourced as rationale only) |
| Precedence | Low | Nobody discussed it. Default: Java's precedence, comparisons non-associative. | **[O]**, gap |
| Composability | Low | Not discussed beyond "library functions, not comprehensions". | **[O]**, gap |

## 3. Annotated examples

Both sketches have the same semantics. **Sketch A** is the Java-shaped sketch with sum types that the JVM pragmatist and the Model-behavior critic converged on in Round 2. The Type-safety designer accepted its shape in Round 5. **Sketch B** is the Minimalist's expression-oriented sketch, with its Round 3 revisions applied: named-only construction and `=>` for match arms. Both rename the `with` field to `booking`, as all four debaters proposed in the documented example. Record declarations follow sketch 0, which the transcript does not show, so the forms below are illustrative.

### Sketch A: Java-shaped plus sum types (leading)

```
type Status = Active | Cancelled
record Slot(start: Time, end: Time)
record Booking(id: BookingId, clinician: ClinicianId, client: ClientId, slot: Slot, status: Status)
type Reason = InvalidSlot | Conflict(booking: BookingId)
type BookResult = Booked(booking: Booking) | Rejected(reason: Reason)

fn overlaps(a: Slot, b: Slot): Bool {
  return a.start < b.end && b.start < a.end
}

fn book(request: BookRequest, existing: List<Booking>, newId: BookingId): BookResult {
  if (request.slot.start >= request.slot.end) {
    return Rejected(reason = InvalidSlot)
  }
  for (b in existing) {
    if (b.status == Active && b.clinician == request.clinician
        && overlaps(b.slot, request.slot)) {
      return Rejected(reason = Conflict(booking = b.id))
    }
  }
  return Booked(booking = Booking(id = newId, clinician = request.clinician,
      client = request.client, slot = request.slot, status = Active))
}

fn cancelAndShorten(b: Booking, newEnd: Time): Booking {
  return b.with(slot = b.slot.with(end = newEnd), status = Cancelled)
}

// consuming a sum type: exhaustive, no default arm (keyword still open: match vs switch)
fn httpStatus(r: Reason): Int {
  return match (r) {
    InvalidSlot => 400
    Conflict(id) => 409
  }
}
```

### Sketch B: expression-oriented (Minimalist, revised)

```
fn overlaps(a: Slot, b: Slot) -> Bool {
  a.start < b.end && b.start < a.end
}

fn book(req: Request, existing: List<Booking>, newId: BookingId) -> BookResult {
  if req.slot.start >= req.slot.end {
    Rejected(reason = InvalidSlot)
  } else {
    match existing.find(b -> b.status == Active && b.clinician == req.clinician
                             && overlaps(b.slot, req.slot)) {
      Some(b) => Rejected(reason = Conflict(booking = b.id)),
      None    => Booked(booking = Booking(id = newId, clinician = req.clinician,
                   client = req.client, slot = req.slot, status = Active)),
    }
  }
}

fn cancelAndShorten(b: Booking, newEnd: Time) -> Booking {
  b.with(slot = b.slot.with(end = newEnd), status = Cancelled)
}
```

### Where they differ

| Point | Sketch A | Sketch B | Evidence |
|---|---|---|---|
| Control flow | Guard clauses, early `return` | Everything is an expression; no `return` | **[E] c2:** S 5/5, E 4/5, 0/5 stray `return` in E. The gap is within noise. |
| Search | `for (b in existing)` | Library `find` + `Option` + `match` | **[E] c2:** E-4 and M-4 invented JavaScript's `.some`. No `while` control was run. |
| Body form | Block bodies only | Last expression is the value | **[E]:** mixing the forms caused drift (M 3/5, baseline 2/5). **[O]:** which single form is better is untested. |
| Return type | `: T` (sketch 0) | `-> T` | **[O]** In B, `->` also marks lambdas, the same overload the Minimalist rejected for arms. |
| Conditions | Parenthesized | Bare | **[O]** |
| Nested update | Identical: named copy-with, carried from TEST-0 | Identical | TEST-0 (provisional) |
| Named arguments | `=` (critic, pragmatist) | `=` | The Type-safety designer used `:`. Nobody resolved this. **[O]** |

A third variant was proposed but not written out: the Type-safety designer's Round 5 rule. It is Sketch A where "a block's last expression is its value, and `return` is only for early exit". **[Hypothesis, untested]**

## 4. Candidate grammar outline (Sketch A, extending sketch 0)

The base productions (literals, identifiers, record syntax) are assumed to come from sketch 0, which this judge did not read. Comments mark items that are provisional or open.

```
file       = { decl } ;
decl       = typeDecl | recordDecl | fnDecl ;
typeDecl   = "type" Upper "=" variant { "|" variant } ;     (* closed sum -> Java sealed interface + records *)
variant    = Upper [ "(" fields ")" ] ;
recordDecl = "record" Upper "(" fields ")" ;               (* immutable; as sketch 0 *)
fields     = field { "," field } ;
field      = lower ":" type ;
fnDecl     = "fn" lower "(" [ fields ] ")" ":" type block ; (* block body only; no "= expr" form *)
type       = Upper [ "<" type { "," type } ">" ] ;         (* Option<T>; no null token, no T? *)
block      = "{" { stmt } "}" ;
stmt       = letStmt | varStmt | assign | ifStmt | forStmt | returnStmt | expr ;
letStmt    = "let" lower ":" type "=" expr ;                (* type required; diagnostic states the rule *)
varStmt    = "var" lower ":" type "=" expr ;
assign     = lower "=" expr ;                               (* var only; Nome-worded error for let *)
ifStmt     = "if" "(" expr ")" block [ "else" ( ifStmt | block ) ] ;
forStmt    = "for" "(" lower "in" expr ")" block ;          (* untyped loop variable, per c2 *)
returnStmt = "return" expr ;
expr       = orExpr ;
orExpr     = andExpr { "||" andExpr } ;
andExpr    = eqExpr { "&&" eqExpr } ;
eqExpr     = relExpr { ( "==" | "!=" ) relExpr } ;
relExpr    = addExpr [ ( "<" | "<=" | ">" | ">=" ) addExpr ] ;  (* non-associative *)
addExpr    = mulExpr { ( "+" | "-" ) mulExpr } ;
mulExpr    = unary { ( "*" | "/" | "%" ) unary } ;
unary      = [ "!" | "-" ] postfix ;
postfix    = primary { "." lower [ "(" [ args ] ")" ]
                     | "." "with" "(" namedArgs ")" } ;    (* copy-with; selection has no parens *)
primary    = literal | lower | ctor | "(" expr ")" | match | lambda ;
ctor       = Upper [ "(" namedArgs ")" ] ;                  (* construction is named-only *)
namedArgs  = lower "=" expr { "," lower "=" expr } ;
args       = expr { "," expr } ;                            (* fn calls stay positional *)
match      = "match" "(" expr ")" "{" arm { arm } "}" ;     (* exhaustive; keyword open: match|switch *)
arm        = pattern "=>" expr ;
pattern    = Upper [ "(" lower { "," lower } ")" ] ;        (* no "_" or default over a closed type *)
lambda     = lower "->" expr | "(" fields ")" "->" expr ;   (* "->" lambdas vs "=>" arms: untested *)
```

## 5. Decision list

The first column is priority within each group.

### Syntax

| # | Item | Tag | Evidence status |
|---|---|---|---|
| 1 | Familiar base: braces, `fn`, `let`/`var`, required signature types | Adopt-provisionally | **[E]** Sketch-0 baseline 16/18; c1 52/54 on the first pass. **Sourced:** MultiPL-E (correlational). |
| 2 | Required local types, enforced by a diagnostic rather than relaxed | Adopt-provisionally | **[E] c1.** The judge reads the gap as weaker than the debaters did; see the note below. |
| 3 | Closed sum types `type X = A \| B`, lowered to sealed interfaces | Adopt-provisionally | **[O]** All five participants agreed; no check. |
| 4 | One exhaustive consuming form, no default or `_` arm over a closed type | Adopt-provisionally | **[O]** + one sample (S-3 catch-all). **[E] c3** shows no first-pass benefit. |
| 5 | Exhaustive-form keyword: `match` vs `switch` | Defer | **[E] c2/c3:** a tie (0/5 drift both ways). Decide on reviewability. |
| 6 | Named-only record construction | Adopt-provisionally | **[O]** + TEST-0 drift toward names. The P4 swap check was not run. |
| 7 | `for (x in xs)` | Adopt-provisionally (the Minimalist dissents: Defer) | **[E] c2** S 5/5, but there was no `while` control. Weak. |
| 8 | Copy-with as the only update form | Adopt-provisionally | Carried from TEST-0. Not re-tested here. |
| 9 | Two function-body forms side by side (`= expr` plus blocks) | Reject | **[E] c2** M 3/5 drift; baseline 2/5 bare bodies. |
| 10 | Which single body form: block + `return`, expression-only, or "last expression + early return" | Defer | **[E]** E 0/5 stray `return`, which refuted the fears. The choice is untested. |
| 11 | `Option`, no `null` token | Adopt-provisionally | **[O]** |
| 12 | Rename the `with` field in the documented example | Adopt-provisionally | **[O]** |
| 13 | Making `with` illegal as an identifier | Defer | The reviewer's label check is **untested**. |
| 14 | Optional local types | Reject (for now) | **[E] c1:** no gain, plus a new failure class. |
| 15 | Comprehension syntax | Reject | **[O]** unanimous |
| 16 | `->` for both match arms and lambdas | Reject | **[O]** The Minimalist retracted its own use. The P2 check is untested. |
| 17 | Path updates | Defer | Per TEST-0 (wait for depth-3 checks). |
| 18 | Syntax for effects, typed drafts, and the Java boundary | Defer | **Not discussed.** This is a gap. |

**Judge's note on c1 [O, from the reported numbers]:** the repair step retried only parse and compile failures. After repair, both cells had fixed every compile-class failure. The remaining 54 vs 52 gap is the two reverse-string wrong-value samples, which the local-types rule plausibly did not cause. So c1 supports "diagnostic plus repair" under either policy. Keeping required types rests on keeping types visible in the diff (an opinion) and on the status quo, not on c1 showing that required types are better. The transcript also lists five failures in the optional cell against a first-pass score of 50/54. That count is not reconciled. And c1 ran 6 exercises × 9 samples, not the 18 × 3 the predictions specified.

### Tooling (formatter, diagnostics, edit protocol)

| # | Item | Tag | Evidence status |
|---|---|---|---|
| 1 | Nome-worded diagnostics with a fix to paste. Rewrite every leaked javac message, starting with reassigning a `let` and a missing `return`. | Adopt-provisionally | **[E] c1** (repair 2/2; javac leak) |
| 2 | One fed-back repair round as a standard step in the agent loop | Adopt-provisionally | **[E] c1** |
| 3 | Reject catch-alls over a closed type | Adopt-provisionally as a check. Severity (error vs lint) is Defer. | **[O]** + S-3 |
| 4 | An exhaustiveness error that lists the missing variants and carries a stub-arm patch | Adopt-provisionally | **[O]**. CodeStruct is a sourced analogy only. |
| 5 | "Did you mean `any`/`find`?" for foreign library names | Adopt-provisionally | **[E] c2** (2 samples: `.some`) |
| 6 | Canonical formatter, enforced in CI | Adopt-provisionally | **[O]**. No measured formatter effect was sourced. |
| 7 | Formatter writes inferred local types back into source | Defer | Moot while local types are required. |
| 8 | AST edit protocol (entity reads, syntax-validated edits) | Defer to its own experiment | **Sourced:** CodeStruct +1.2–5.0 pp, +20.8 for a small model; structure-aware diffs. Not tested on Nome. |
| 9 | Disambiguating `with` in the grammar (selection, label, copy) | Defer | **[O]** reviewer proposal |

### Library

| # | Item | Tag | Evidence status |
|---|---|---|---|
| 1 | `find`/`any`/`filter` under Java/Kotlin names, checked against what models emit | Adopt-provisionally | **[E] c2** foreign-name drift (2 samples) + **[O]** |
| 2 | Accepted alias list (for example `.some` → `any`) | Defer | **[O]** The Minimalist raised it; it conflicts with "one way". |
| 3 | Nullable returns from Java arrive wrapped in `Option` (compiler or interop layer) | Adopt-provisionally | **[O]** |

## 6. Where the participants agreed

**Caveat:** all four debaters are Claude models (Opus ×3, Sonnet ×1). The Model-behavior critic and the JVM pragmatist said themselves that their agreement "counts for nothing" as evidence. Only the independent reviewer (Codex) came from a different model family, and it was not asked to endorse any position. Agreement below is a record of positions, not a finding.

- **Familiar surface.** Braces, `fn`, typed signatures, no significant whitespace. **[O]**, with sourced support from MultiPL-E.
- **Closed sum types lowered to Java sealed types, with one exhaustive consuming form and no implicit default.** All four ended here. Three of them changed position after c3's S-3 sample, not because c3 showed an effect. **[O]**
- **Local types stay required, and the fix is a diagnostic plus one repair round.** All four ended here. The critic and the pragmatist withdrew their own inference proposals. **[E] c1**, but see the note under section 5.
- **javac messages must never reach users.** **[E] c1** (one leak observed) + **[O]**
- **The `with` field is renamed in documented examples.** In Round 5 the Minimalist, the critic, and the pragmatist accepted the reviewer's point that `with` can stay a legal identifier. **[O]**
- **Collection searches live in the library (`find`, `any`), not in comprehension syntax.** **[O]**
- **Named construction**, at least for same-typed fields. **[O]**
- **A canonical formatter and a lint or error on catch-alls.** **[O]**
- **Human reviewability is unmeasured and needs its own study.** Every debater said so in Round 5.
- **Path updates are deferred.**

## 7. Open disagreements

1. **`match` vs `switch` keyword.**
   - *For `match`/`=>` (Type-safety designer):* it is one form with no Java fall-through baggage, and c2/c3 showed 0/5 drift to `switch`, `case`, or `null`. **[E]**
   - *For `switch`/`case ->` (pragmatist):* Java reviewers already read it, and Java 21's exhaustive switch over sealed types lowers 1:1. **[O]** The exhaustiveness claim was flagged "not re-verified".
   - *Status:* a generation tie. Only a reviewer study can decide it.

2. **Function-body form.**
   - *Guard clauses with `return` (pragmatist, critic):* S scored 5/5 and Java reviewers read it from the entry point. **[E]+[O]**
   - *Expression-only (Minimalist):* E had 0/5 stray `return`, which refuted the fears. **[E]**
   - *Hybrid "last expression is the value, `return` only for early exit" (Type-safety designer):* it targets both observed missing-`return` failures. **[Hypothesis]**
   - All agree that mixing forms caused drift.

3. **For-each vs `find` as the documented search.**
   - *For-each (three debaters):* 5/5 in c2, and it is the strongest Java prior. **[E]**, but there was no `while` control.
   - *`find` only (Minimalist):* shipping both is two ways to do one thing, and X scored 4/5. **[O]** The failures were invented names, not syntax.

4. **Catch-all over a closed type: compile error or lint.**
   - *Error (Type-safety designer):* a lint can be ignored, and S-3's arms would silently cover the next variant. **[O]**
   - *Lint, scoped to types the module owns (pragmatist, Minimalist, critic):* `_` is legitimate when a consumer really treats the rest uniformly, as with types owned elsewhere. **[O]**

5. **Named-only vs named where it matters.**
   - *Named-only (Minimalist, Type-safety designer):* it is one form, and swaps of same-typed fields compile silently. **[O]**
   - *Partial (critic):* with distinct nominal ID types, a swap fails to compile, so names matter mainly for fields like `Slot(start, end)`. **[O]**
   - *Status:* P4 was never run.

6. **Is `with` legal?**
   - *Reviewer:* keep it legal. The grammar separates selection, constructor labels, and the copy call. **[O]**
   - *Type-safety designer, Round 3:* a field that shadows a generated method should not be legal. **[O]** The Minimalist gave up reserving `with`.
   - *Status:* untested.

7. **Rubric ordering.** The critic puts generation first. The pragmatist puts diagnostics first and generation last, as a tiebreaker. The Minimalist puts ambiguity first. All are **[O]**.

8. **Formatter write-back of inferred types.** The Minimalist still lists it in Round 5. The others call it unnecessary while types are required. This is a minor inconsistency.

**Gaps nobody argued (judge's blind-spot note):**
- **Effects, typed drafts, and deliberate Java-boundary syntax.** These are brief constraints. Only the Minimalist mentioned them, in its blind spot.
- **Precedence and parser-level error recovery.** Neither was discussed.
- **The design of the AST edit protocol.** The research cited it; nobody designed it.
- **Composability.**
- **Single-model evidence.** All evidence comes from one small model, with prompts that spelled out the tasks. No frontier or second local model was tested.
- **Reviewability.** No human reviewer took part in any check.

## 8. Hypotheses

| # | Hypothesis | Owner | Status |
|---|---|---|---|
| H1 | Required local types lose at least 2 of 54 to missing annotations | Pragmatist, critic | **Met** (exactly 2; c1, 6×9 not 18×3) |
| H2 | Optional local types pass at least as many as required | Pragmatist, Type-safety designer | **Refuted** (50 vs 52 first pass, 52 vs 54 after repair; within noise; remaining gap is behavioral) |
| H3 | One diagnostic repair round closes the annotation gap | Minimalist, critic | **Met** (54/54) |
| H4 | Guard clauses + `for` write `book` correctly in at least 4/5 | Critic, Type-safety designer | **Met** (5/5) |
| H5 | Expression-only drifts in at least 2/5, or inserts `return` in at least 1/5 | Critic, Type-safety designer | **Refuted** (0/5) |
| H6 | `find` + `match` correct in at least 4/5 with at least 1/5 drift | Critic | **Met** (4/5; the drift was a library name) |
| H7 | Minimalist's X (`find`/`match`) correct in at least 4/5 | Minimalist | **Met** (its drop trigger did not fire) |
| H8 | `match` drifts to a foreign keyword in at least 2/5 while `switch` drifts in at most 1/5 | Type-safety designer | **Refuted** (tie, 0/5) |
| H9 | An `if`/`else` chain misses a consumer in at least 2/5 when a variant is added | Type-safety designer, critic | **Refuted** (0/5; the prompt named the consumers) |
| H10 | Exhaustive matching yields at least 2 more fully correct final edits | Independent reviewer | **Refuted at this size** (0 vs 0 failures) |
| H11 | Indexed `while` is correct in at most 3/5 and `for` in at least 4/5 | Pragmatist, critic | **Untested** (no `while` variant ran) |
| H12 | Positional construction swaps arguments in at least 1/5 after field reordering; named in 0/5 | Pragmatist | **Untested** |
| H13 | Shared `->` for arms and lambdas causes parse confusion in at least 2/5 | Minimalist | **Untested** |
| H14 | A field labelled `with` causes at least 2 more read/update failures than `booking` | Independent reviewer | **Untested** |
| H15 | With consumers unnamed and a second variant added, the `if` chain loses at least 2/5 to silent catch-alls; exhaustive forms lose 0 | Type-safety designer, critic | **Untested** (the load-bearing hypothesis for syntax item 4) |
| H16 | "Last expression is the value, `return` only for early exit" removes missing-value errors | Type-safety designer | **Untested** |
| H17 | Library names that follow the dominant prior, plus "did you mean", cut invented names | Type-safety designer, critic, pragmatist | **Untested** |
| H18 | Reviewers catch a seeded wrong-arm bug more often in `match` diffs than in `if`-chain diffs | Pragmatist | **Untested** |
| H19 | Reviewers spot downstream effects of a changed initializer type better when inferred types are written into the source | Independent reviewer | **Untested** |
| H20 | A stub-arm patch in the exhaustiveness error speeds agent repair | Type-safety designer | **Untested** |
| H21 | A grammar small enough to fit in the prompt improves generation | Minimalist | **Untested** |

## 9. Experiments to run

These use the `nome` CLI (NOME-14) and `bench/exercism_bench.py` unless noted. Where a sketch has no parser yet, the first step is a minimal translator extension so that scoring can be done by machine. Use 10 samples per variant, not 5: the reviewer pointed out that 2-sample leads do not settle language rules. Wherever possible, add a second model alongside `gemma4:e4b-it-qat`.

1. **Catch-all hazard with unnamed consumers (H15). Highest priority, because syntax item 4 rests on it.**
   - *Task:* a module with `Reason` and three consumers, plus a fourth consumer in a second file. Step 1: "add `OutsideHours` (HTTP 422)", without naming the consumers. Step 2: feed the model its own output and ask it to add `Closed`.
   - *Variants:* S (`if`/`is` chain with `else`), W (`switch`, no `default`), M (`match`).
   - *Metric:* consumers missed, or silently absorbed by a catch-all, after step 2. Score by machine once the translator lowers sum types to sealed types plus switch; until then, score by reading.
   - *Changes the decision:* if S's silent misses are within 1 of W/M in 10 samples, exhaustiveness drops to an opinion and the catch-all check becomes a lint only. If S has at least 3 of 10 and W/M have 0, make catch-alls over closed types a compile error.

2. **Annotation policy at full size (H1–H3, H19).**
   - *Task:* 18 Exercism exercises × 5 samples.
   - *Variants:* types required vs optional, each with one repair round. Both cells get a Nome-worded diagnostic for reassigning a `let`.
   - *Metric:* first-pass and post-repair pass rates, reported separately for compile-class failures and behavior failures.
   - *Changes the decision:* if the optional cell matches or beats required on compile-class failures after repair, and the reviewer study (experiment 6) shows no loss, reopen local inference with formatter write-back. Otherwise keep the rule.

3. **Function-body form (H16, decision list syntax 9–10).**
   - *Task:* `book`, leap, and two more Exercism exercises.
   - *Variants:* (i) blocks with `return` (sketch 0); (ii) expression-only; (iii) last expression is the value, with `return` for early exit; (iv) mixed `= expr` and block bodies.
   - *Metric:* missing-value, missing-`return`, and stray-`return` errors. Score by machine; (ii)–(iv) need translator support.
   - *Changes the decision:* if (iii) gets 0 such errors while (i) gets at least 2 of 10, adopt (iii) in the grammar. If (iv) drifts again, the rejection of mixed body forms stands.

4. **Loop and search form (H11).**
   - *Task:* write `book`, with a correct `overlaps` helper supplied (the reviewer's control).
   - *Variants:* indexed `while`; `for (b in xs)`; `find` + `match`.
   - *Metric:* six read-checks (the Minimalist's list), scored by machine through the translator with booking test cases.
   - *Changes the decision:* if `for` does no better than `while`, move for-each to Defer (the Minimalist's position). If `find` scores the same as `for`, document only one of them.

5. **Named vs positional construction (H12).**
   - *Task:* edit `book` after `Booking`'s fields are reordered (client before clinician).
   - *Variants:* positional with distinct nominal ID types; positional with one shared ID type; named.
   - *Metric:* swapped arguments, compile-caught vs silent.
   - *Changes the decision:* if positional construction with distinct nominal types shows 0 silent swaps, allow positional construction when field types differ (the critic's position). If shared-type swaps show up, keep named-only.

6. **Human reviewer defect detection (H18, H19; the reviewability weight).**
   - *Task:* about 12 diffs with seeded bugs: wrong arm, swapped arguments, an invented catch-all, a changed inferred type.
   - *Variants:* Sketch A vs Sketch B, and `match` vs `switch`.
   - *Reviewers:* the maintainer plus any available Java developers.
   - *Metric:* catch rate and time per diff.
   - *Changes the decision:* the `match`/`switch` keyword and the choice between A and B. If B diffs are caught as well as A diffs, B's single form becomes the stronger candidate.

7. **The `with` label (H14).**
   - *Task:* the reviewer's change-and-read-back task.
   - *Variants:* field labelled `with` vs `booking`, with the copy operation held identical.
   - *Metric:* wrong reads, wrong updates, and malformed calls, counted separately.
   - *Changes the decision:* at least 2 more failures with `with` keeps it renamed in documentation and opens the question of reserving it. No difference keeps it legal and leaves the grammar's disambiguation in place.

8. **Foreign-name diagnostics (H17).**
   - *Task:* rerun c2 variant M.
   - *Variants:* with and without a "did you mean `any`/`find`" diagnostic in the repair round.
   - *Metric:* invented-name failures remaining after repair.
   - *Changes the decision:* if the diagnostic fixes them all, there is no alias list. If not, consider aliases.

9. **Cross-model replication.** Run c2 and c3 (as revised in experiment 1) on at least one other model. If its results differ from gemma's, re-weigh every item above whose evidence is a gemma check.

## 10. Draft decision

**Adopt provisionally:**
- *Grammar:* Sketch A and the grammar outline in section 4, as "sketch 1".
  - Sketch 0 base, with types required on signatures and locals.
  - Closed sum types lowered to sealed interfaces.
  - One exhaustive consuming form, with no default or `_` over a closed type.
  - Named-only construction, `Option` instead of `null`, `for (x in xs)`.
  - Named copy-with as the only update form.
  - Block bodies only. Rename the `with` field in documentation.
- *Tooling:* Nome-worded diagnostics with fixes to paste, replacing all leaked javac messages; a standard one-round repair step in the agent loop; a canonical formatter enforced in CI; a check on catch-alls over closed types; "did you mean" for foreign library names.
- *Library:* `find`/`any`/`filter` under Java/Kotlin names; Java nulls arrive as `Option`.

**What is evidence and what is opinion here:**
- Only the diagnostics-plus-repair items and the rejection of mixed body forms rest on Round 4 evidence.
- Sum types, exhaustiveness, named construction, the formatter, and `Option` are unanimous opinion among models from one family.
- Exhaustiveness rests on a single sample (S-3).

**Deferred:** the `match` vs `switch` keyword, the single body form, path updates, the AST edit protocol, the effect/draft/boundary syntax (not discussed), and whether `with` is legal.

**What would reopen it:**
- Experiment 1 shows no silent-catch-all difference: exhaustiveness becomes a lint, not grammar.
- Experiment 3 favors the hybrid or the expression-only form: change the body-form production.
- Experiment 4 shows `for` gives no advantage: drop for-each in favor of library `find`.
- Experiment 5 shows positional construction is safe with nominal types: relax named-only.
- Experiment 6 shows reviewers do better with Sketch B or with `switch`: change the sketch or keyword.
- Experiment 2 or 9 shows inference helps after repair, or that results differ on another model: revisit the local-types rule and the generation weights.

No sketch has been shown to generate better than another. At this sample size every variant scored 4/5 to 5/5, so the choice of Sketch A as the leading sketch rests on familiarity and the participants' convergence, not on a measured win.

## Orchestrator note on c1

The judge's note in section 5 ("five failures … against 50/54 … not reconciled") was correct. The optional-types first pass was **49/54**, not 50/54. Round 6 of the transcript corrects it. H2's status ("refuted") stands: the corrected figure makes optional types look slightly worse, not better.

## Cost

Token counts are as each runner reported them. Claude sub-agent counts are context tokens, not billed tokens. When a debater was resumed for a later round, only the increase in its count is logged.

| Runner / model | Tokens | Notes |
|---|---|---|
| Claude Opus (3 debaters, rounds 2, 3, 5) | 157,309 | 5 of 12 turns needed one re-prompt for length |
| Claude Sonnet (Minimalist) | 39,932 | |
| Codex (independent reviewer, round 3) | 74,188 | One turn, 23 s |
| Perplexity relay (deep research timed out) | 11,082 | The `perplexity_ask` fallback was called by the orchestrator. Perplexity does not report its own tokens. |
| Claude Opus (judge) | 62,209 | |
| gemma4:e4b-it-qat (laptop) | n/a | c1 108 generations plus repairs; c2 and c3 30 samples; baseline 30. Local and unmetered. |
| **Total** | **≈ 345,000** | Under the 2,000,000 soft stop |

- Logged turn time is about 39 minutes, mostly spent on the gemma checks.
- The orchestrator session's own tokens are not counted.
- No dollar estimate is given, because per-token prices for this account are not available here.

## Workflow notes from this run

- Perplexity deep research timed out again, the second time out of two. The fallback (`perplexity_ask` with a large search budget) worked and was relayed verbatim.
- Perplexity returned two citation lists with different numbering. `perplexity_turn.py` now uses only the first; this is fixed and tested.
- At the 600-word limit, 6 of 16 debater turns still needed a re-prompt (down from 8 of 8 in TEST-0).
- The subject checks led to two toolchain changes: the `sketch0-infer` grammar variant and a bench repair round. They also found one translator bug, fixed before the checks: a Nome name that is a Java keyword produced uncompilable Java. And they surfaced two diagnostics gaps: reassigning a `let` and a missing `return` both leak raw javac text.
