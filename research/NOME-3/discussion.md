
## Round 0 · Orchestrator · claude/brief

Real discussion for NOME-3 (S03: language features for agents). The question has two parts: result forms (R-N named record, R-P positional result, R-L labeled result) and update forms (U-M mutable fields, U-W copy-with per level, U-P path update, U-B scoped builder), plus whether positional function calls need named arguments or nominal ID types. The rubric (missed callers, swapped values, dropped fields, aliasing, text and tool edits, a human review lane), the CounselorOffice booking fixture, the five tasks and the tool operations are in [brief.md](brief.md) [Evidence: research/NOME-3/brief.md] [Evidence: NOME-3]. Revision 1 (commit `af72c0b`) is the baseline: named construction only, `with` per level, no tuples, positional calls [Evidence: spec/NOME-LANGUAGE.md].

> Direct Agent API in background mode (research/tools/perplexity_api.py), response resp_ec116242-6356-490a-8b86-1cd073f0de7e, cost 0.032 USD. First run with the no-verdict request template.

## Round 1 · Researcher · perplexity/deep-research

## 1. Argument and value swaps

Rice et al., “Detecting Argument Selection Defects” (OOPSLA 2017), manually examined 84 real Google defects: 79 were permutations of arguments. In the study, fixes occurred at about one per 1.5 million changesets; the checker found 459 true positives and 78 false positives at one sensitivity setting (85% true-positive rate). Defects were more likely in methods with over five arguments. [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf]

A 2026 online-first empirical study of 200 Python projects (about 1.9 million function definitions and 9.8 million call-site changes) found keyword-based argument passing less defect-prone than positional passing, after accounting for size-related confounding. This measured fix-proneness, not a controlled comparison of same-typed swaps. [Evidence: https://link.springer.com/article/10.1007/s10664-026-10956-7]

Error Prone’s `ArgumentSelectionDefectChecker` compares argument and parameter names and flags a potentially better-matching permutation; it is a static check, not a language guarantee. [Evidence: https://errorprone.info/api/latest/com/google/errorprone/bugpatterns/argumentselectiondefects/ArgumentSelectionDefectChecker.html] **No evidence found** in the searched sources measuring whether distinct nominal ID types reduce real-world swap rates versus named arguments or positional arguments.

**Inference (not a measured comparison):** A named call or distinct nominal types can make some same-typed swaps more visible or ill-typed; the cited swap studies establish the problem, not the comparative effect of these language designs.

## 2. LLM-generated code and API-change propagation

CodePlan (2023 preprint; repository-level package migration and temporal edits) evaluated tasks involving interdependent changes across 2–97 files. It passed validity checks on 5 of 6 repositories; its non-planning baselines passed none. These tasks were not specifically controlled signature or return-shape changes. [Evidence: https://ar5iv.labs.arxiv.org/html/2309.12499]

RefactorBench (NeurIPS 2024 workshop; 100 multi-file tasks in nine Python repositories) reported success rates of 12%, 22%, and 27% for three instruction settings; Claude 3.5 Sonnet reached 35% on the descriptive setting, and a human developer reached 87%. In about 44% of tests checking for a required change, agents given descriptive instructions did not edit target files. The benchmark does not isolate missed call sites after a signature change. [Evidence: https://openreview.net/pdf/93e31f395542f4a5c601b387790f694732f4e3e8.pdf]

**No evidence found** for a measured LLM/agent comparison of named records, positional results, and labeled tuples on signature or record-shape evolution.

## 3. Tuples versus named records

C# ValueTuple permits field names, but its documentation says tuple conversions and assignment are positional: names are ignored, and matching arity and element types govern assignment. [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-tuples] Swift 6.4 allows named tuple elements and states that an element name is part of the tuple type. [Evidence: https://docs.swift.org/swift-book/ReferenceManual/Types.html] Python documentation describes `namedtuple` as adding name-based access while remaining usable wherever regular tuples are used. [Evidence: https://docs.python.org/3/library/collections.html]

Kotlin’s current function guidance says to use a named data class for multiple related results with distinct meanings; `Pair` or `Triple` are also available, but their properties are generic (`first`, `second`, `third`). [Evidence: https://kotlinlang.org/docs/functions.html] Java’s JEP 395 (Records, delivered in Java 16) describes records as “nominal tuples” and gives names, validation, and behavior as reasons for choosing records over structural tuples. [Evidence: https://openjdk.org/jeps/395]

**No evidence found** for measured tuple-element order-change error rates or direct named-record-versus-tuple studies. **Inference (not measured):** Names provide access by label in the cited languages, but C# tuple names do not change positional assignment compatibility. [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-tuples]

## 4. Nested immutable updates

F#’s nested record copy-and-update feature is in F# 7.0; the F# 8 announcement (2023) shows updating several nested fields in one expression. The relevant proposal is RFC **FS-1049**, not FS-1123. Its discussion records unresolved questions around indexers and tuple updates; maintainers raised mutation ambiguity and performance concerns for indexed updates. [Evidence: https://devblogs.microsoft.com/dotnet/announcing-fsharp-8/] [Evidence: https://github.com/fsharp/fslang-design/discussions/733]

JEP 468, “Derived Record Creation” (created November 30, 2023; still listed as in progress by Project Amber), proposes record `with` expressions to derive a record while specifying changed components. Its rationale includes avoiding boilerplate withers and repeated per-component reconstruction; it also allows nested expressions. [Evidence: https://openjdk.org/jeps/468] [Evidence: https://openjdk.org/projects/amber/]

Redux’s immutable-update documentation says every nesting level must be copied and updated in hand-written immutable updates; Immer permits nested draft mutation but documents pitfalls, including that an inner `produce` result must be used or its changes are lost. [Evidence: https://redux.js.org/usage/structuring-reducers/immutable-update-patterns] [Evidence: https://immerjs.github.io/immer/pitfalls/]

**No evidence found** for controlled measurements comparing copy-per-level, path updates, lenses/optics, and scoped builders on omissions, stale copies, aliasing, or developer usability.

## 5. Aliasing and defensive copying

Java’s `Record` API calls records shallowly immutable and identifies defensive copies of mutable components as a reason to customize constructors or accessors. [Evidence: https://docs.oracle.com/en/java/javase/24/docs/api/java.base/java/lang/Record.html] SEI CERT’s Java rule says leaking references to internal mutable components can expose object state and advises defensive copying. [Evidence: https://wiki.sei.cmu.edu/confluence/display/java/OBJ06-J.+Defensively+copy+mutable+inputs+and+mutable+internal+components]

A 2017 Glacier study with 20 participants found that 80% omitted a defensive copy of an array in a constructor task; in a task modeled on the Java `getSigners()` bug, half of participants using ordinary `final` recreated the security bug. [Evidence: https://www.cs.cmu.edu/~NatProg/papers/p496-coblenz-Glacier-ICSE-2017.pdf]

Kotlin distinguishes read-only collection interfaces from mutable interfaces; its documentation does not equate read-only access with an immutable underlying collection. [Evidence: https://kotlinlang.org/docs/collections-overview.html] **No evidence found** for a frequency estimate of real-world aliasing/representation-exposure bugs or a measured Java–Kotlin/Scala interop comparison.

## 6. Human review

A code-review experiment with 50 participants seeded defects, including swapped method-call arguments classified as delocalized defects; it studied detection and review conditions, not named-versus-positional syntax. [Evidence: https://zenodo.org/records/2001923/files/article.pdf?download=1] A study of 77 open-source projects manually identified 187 bugs missed in 173 reviewed pull requests; its categories included semantic, API, and memory bugs, but it did not isolate dropped fields, tuple-order swaps, or aliasing. [Evidence: https://dl.acm.org/doi/10.1145/3524842.3527997]

A reviewability study had professional developers rate 98 changes and reported factors including change description, size, and coherent commit history; it did not compare named and positional code. [Evidence: https://uwplse.org/meet/serg/19wi.html] **No evidence found** for measured reviewer detection of dropped fields or aliasing bugs by update form, or for a named-versus-positional reviewability experiment.

## Gaps

Searched for direct controlled comparisons of result/record forms, LLM propagation after signature or record-shape changes, tuple-order-change rates, and nested-update forms including lenses and builders. Also searched for measured real-world aliasing frequency and reviewer detection of dropped fields or aliasing. The sources found report adjacent evidence, but not those specific comparisons or rates.

### Sources
1. https://ar5iv.labs.arxiv.org/html/2309.12499
6. https://openreview.net/pdf/93e31f395542f4a5c601b387790f694732f4e3e8.pdf
17. https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf
18. https://errorprone.info/api/latest/com/google/errorprone/bugpatterns/argumentselectiondefects/ArgumentSelectionDefectChecker.html
31. https://docs.swift.org/swift-book/ReferenceManual/Types.html
32. https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-tuples
48. https://openjdk.org/jeps/395
57. https://kotlinlang.org/docs/functions.html
60. https://immerjs.github.io/immer/pitfalls/
61. https://openjdk.org/jeps/468
72. https://redux.js.org/usage/structuring-reducers/immutable-update-patterns
74. https://openjdk.org/projects/amber/
75. https://docs.oracle.com/en/java/javase/24/docs/api/java.base/java/lang/Record.html
85. https://kotlinlang.org/docs/collections-overview.html
95. https://devblogs.microsoft.com/dotnet/announcing-fsharp-8/
105. https://docs.python.org/3/library/collections.html
108. https://dl.acm.org/doi/10.1145/3524842.3527997
116. https://uwplse.org/meet/serg/19wi.html
131. https://www.cs.cmu.edu/~NatProg/papers/p496-coblenz-Glacier-ICSE-2017.pdf
134. https://wiki.sei.cmu.edu/confluence/display/java/OBJ06-J.+Defensively+copy+mutable+inputs+and+mutable+internal+components
136. https://github.com/fsharp/fslang-design/discussions/733
155. https://link.springer.com/article/10.1007/s10664-026-10956-7
166. https://zenodo.org/records/2001923/files/article.pdf?download=1

## Round 2 · Type-safety designer · claude/opus

**Position.** Results: keep R-N (P-5 stands). Updates: U-W extended into U-P *inside the same `with`*, so a path of length 1 is today's copy-with and there is still only one update form (P-7 stands, and P-13 is adopted as part of it). Reject U-M and U-B. Calls: nominal ID types are required. Named arguments are required whenever two parameters share a type.

**Results.** R-L is structural. In C#, tuple names are ignored in conversion and assignment [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-tuples], so a reordered `(id, warnings)` would still fit a stale reader. A nominal record gives the compiler a name to blame. JEP 395 calls records "nominal tuples" for exactly that reason [Evidence: https://openjdk.org/jeps/395]. Task 1 in R-N:

```
record Booked(id: AppointmentId, warnings: List<String>)
fn book(req: BookingRequest): Booked { ... }
let r: Booked = book(req = q)
show(r.id)
```

A caller still typed `let id: AppointmentId = book(...)` fails to compile. The diagnostic should be "`book` returns `Booked`, not `AppointmentId`; read `.id`". That message names both the cause and the fix [Hypothesis]. R-P lets the warnings logger destructure `let (w, id)` with no error only if the types match. They don't here, but `(Int, Int)` results would swap silently [Opinion].

**Updates.** Task 3 at depth 3, in U-P:

```
let after: Appointment = a.with(schedule.slot.start = t, status = Rescheduled)
```

With U-W, the agent repeats the receiver three times (`a.schedule.with(slot = a.schedule.slot.with(...))`). Each repetition is a chance to write `b.schedule` for `a.schedule`, which is a stale-copy bug that type-checks [Hypothesis]. U-B's `edit { slot.end = e }` looks like mutation, and Immer documents lost-update pitfalls in that model [Evidence: https://immerjs.github.io/immer/pitfalls/]. U-M breaks Task 4 by construction: the "before" aliases the "after" [Opinion]. Under U-P, Task 4 is just `let before: Appointment = a`, which is free and safe.

**Scores** (1 to 5; R-N/R-P/R-L, then U-M/U-W/U-P/U-B):

| Row | R-N | R-P | R-L | U-M | U-W | U-P | U-B |
|---|---|---|---|---|---|---|---|
| Missed callers (compile error) | 5 | 3 | 3 | n/a | n/a | n/a | n/a |
| Swapped values | 5 | 2 | 3 | 3 | 4 | 5 | 4 |
| Dropped fields | 5 | 4 | 4 | 4 | 4 | 5 | 4 |
| Aliasing | 5 | 5 | 5 | 1 | 5 | 5 | 4 |
| Text edits | 4 | 3 | 4 | 5 | 2 | 4 | 4 |
| Tool edits | 5 | 2 | 3 | 3 | 3 | 5 | 3 |

All scores are [Opinion].

On tool edits: U-P gives one addressable node per path argument (`fn reschedule / let after / with / arg[schedule.slot.start]`), and a rename is a single `rename` on the field with no call-site edits. A positional rename touches every site [Opinion].

**Calls.** Rice et al. found that 79 of 84 argument defects were permutations [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf]. Distinct ID types make the three `Long` swaps in `Appointment.java` ill-typed, but `date`/`start` and two `Int` values remain swappable. That is why I require named arguments when parameter types repeat. A blind spot I admit: a rule that depends on the signature may itself cause drift in small models [Hypothesis].

**Human review lane.** I make no human claim yet. Lane: about 6 Java-background reviewers each get 10 diffs of the tasks in U-W and U-P, with seeded dropped-field, swap and stale-copy defects. Measure the detection rate and time per diff, scored apart from agent runs.

**Diagnostics.** A wrong segment gives "unknown field `slot` on `Appointment`; did you mean `schedule.slot`?". Assignment to a field gives "records are immutable; use `a.with(path = v)`".

**Prediction for gemma4 e4b.** Task 3 at depth 3, variants U-W and U-P, 5 samples each. A sample passes if all 7 fields plus the schedule survive, `start` and `status` change, there is no stale receiver, and the syntax stays in the variant. I predict U-P at 4/5 or better and U-W at 3/5 or worse [Hypothesis]. A second check: Task 2 with positional calls versus named calls over nominal IDs. I predict that named calls produce no swapped values in 5 samples [Hypothesis].

**Strongest objection to my position:** TEST-0 tied U-W and U-P at depth 2 [Evidence: research/TEST-0/outcome.md], and small models trained on Java may drift to setter-style or U-B forms under U-P, which would cancel its edit savings.

> re-prompted: over word limit (739 > 600)

## Round 2 · Type-safety designer · claude/opus

**Position.** Results: keep R-N, so P-5 stands. Updates: extend U-W into U-P inside the same `with`. A path of length 1 is today's copy-with, so Nome keeps one update form: P-7 stands and P-13 is folded into it. Reject U-M and U-B. Calls: require nominal ID types, and require named arguments whenever two parameters share a type.

**Results.** R-L is structural. C# ignores tuple names when it converts or assigns tuples [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-tuples], so a reordered result can still fit a stale reader. A nominal record gives the compiler a name to blame [Evidence: https://openjdk.org/jeps/395]. In Task 1, a caller still written as `let id: AppointmentId = book(...)` fails with "`book` returns `Booked`; read `.id`", which names the cause and the fix [Hypothesis]. R-P silently swaps same-typed components when a caller destructures them [Opinion].

**Updates.** Task 3 at depth 3, in U-P:

```
let before: Appointment = a
let after: Appointment = a.with(schedule.slot.start = t, status = Rescheduled)
```

U-W repeats the receiver at every level. Each repetition invites `b.schedule` where `a.schedule` was meant, a stale copy that still type-checks [Hypothesis]. U-B's assignments look like mutation, and Immer documents updates being lost in that model [Evidence: https://immerjs.github.io/immer/pitfalls/]. U-M fails Task 4 by construction, because "before" aliases "after" [Opinion].

**Scores** (1 to 5) [Opinion]:
- Swapped values: R-N 5, R-L 3, R-P 2.
- Dropped fields: U-P 5, U-W 4, U-B 4.
- Aliasing: U-M 1, every other form 5.
- Text edits: U-P 4, U-W 2.
- Tool edits: U-P 5, U-W 3, R-P 2.

U-P gives one addressable node per path argument, `with / arg[schedule.slot.start]`. Under R-N, renaming a field is a single `rename` with no edits at call sites.

**Calls.** In Rice et al., 79 of 84 argument-selection defects were permutations [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf]. Distinct ID types make the `Long` swaps in `Appointment.java` ill-typed. Same-typed pairs (two `Int`s, two `String`s) can still swap, so those calls need names. One blind spot I admit: a rule that depends on the signature may itself cause small-model drift [Hypothesis].

**Human review lane.** I make no human claim yet. The lane: Java-background reviewers each read 10 diffs in U-W and U-P with seeded dropped-field, swap and stale-copy defects. Measure detection rate and time per diff, scored separately from agent correctness.

**Prediction (gemma4 e4b).** Task 3 at depth 3, U-W against U-P, 5 samples each. A sample passes if every untouched field survives, `start` and `status` change, there is no stale receiver, and the syntax stays in the variant. I predict U-P scores at least 4/5 and U-W at most 3/5 [Hypothesis].

**Strongest objection to my position:** TEST-0 tied U-W and U-P at depth 2 [Evidence: research/TEST-0/outcome.md], and Java-trained small models may drift from U-P into setter or builder forms, which would cancel the edit savings.

> 1 Copilot request; Copilot returns no token count.

## Round 2 · JVM pragmatist · copilot/gpt-6.2-sol

[Opinion] Keep P-5 and R-N: `Booked` is an API contract worth naming, not just a pair. Java records offer a nominal precedent, not proof of fewer migration errors. [Evidence: https://openjdk.org/jeps/395] Keep P-7 and defer P-13 pending depth-three results. TEST-0 tied copy-with and paths at depth two, with only two samples each. [Evidence: research/TEST-0/outcome.md]

[Opinion] Keep positional calls where parameter types distinguish roles. Use nominal IDs for practice, client and location; trial named calls for repeated types with distinct roles. Names expose intent, not whether the supplied expression is right. Real argument permutations are documented; the Nome comparison remains open. [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf]

[Hypothesis] Provisional scores, 3 best; **C** missed callers, **S** swaps, **F** dropped fields, **A** snapshots, **T/E** text/tool edits, **D** diagnostics/one-repair, **G** small-model syntax, **H** human review, **V** revision fit/toolchain cost. Dash means no direct effect.

| Variant | C | S | F | A | T | E | D | G | H | V |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R-N | 3 | 3 | 3 | — | 3 | 3 | 3 | 3 | 3 | 3 |
| R-P | 2 | 1 | 2 | — | 2 | 2 | 2 | 2 | 1 | 1 |
| R-L | 3 | 3 | 3 | — | 3 | 2 | 3 | 2 | 2 | 1 |
| U-M | — | — | 2 | 1 | 3 | 3 | 1 | 3 | 2 | 1 |
| U-W | — | — | 2 | 3 | 2 | 2 | 2 | 2 | 3 | 3 |
| U-P | — | — | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 2 |
| U-B | — | — | 2 | 3 | 3 | 2 | 2 | 2 | 2 | 1 |

[Hypothesis] R-L assumes label-only matching; R-P catches arity changes, not same-type reorders. Even R-N can miss callers that ignore results. U-M changes aliases; U-W can copy a stale receiver; U-B needs nonescaping drafts.

[Opinion] Tasks 3–4, baseline then proposed path form (alternatives):

```nome
let before: Appointment = a
let after: Appointment = a.with(slot = a.slot.with(start = t), status = Rescheduled)
let afterPath: Appointment = a.with(slot.start = t, status = Rescheduled)
```

[Opinion] At Java ingress, snapshot mutable collections and convert mutable elements to owned values; records alone are shallow. [Evidence: https://docs.oracle.com/en/java/javase/24/docs/api/java.base/java/lang/Record.html]

[Opinion] Discover via `callers`, `constructionsOf`, `readersOf`; read/insert/replace/delete by field symbol, result label or tuple index, and by update-node/segment or draft statement. Rename resolved symbols atomically; named reorder leaves readers alone. Measure lines, declarations, tokens and one-repair success for “missing field,” “unknown path segment,” “expected N bindings,” and “cannot assign to immutable field.”

[Hypothesis] Gemma4 e4b, task 3 depth three: U-P beats U-W over five samples each. Pass: legal variant syntax, both intended changes, all other fields preserved. Compile U-W with `nome`; score paths in the bench. Blind Java/Kotlin reviewers to hypothesis; counterbalance plain diffs and measure defect recall, false alarms and time.

**Strongest objection to my position:** [Hypothesis] U-P may save more repair rounds than its compiler work costs.

## Round 2 · Minimalist · claude/sonnet

**Position.** Keep revision 1's result form, R-N. Keep copy-with, and generalize it to paths only if depth 3 forces it. Reject U-M and U-B. Positional calls stay for at most two parameters of distinct types. Beyond that, a function takes a record.

**Results.** R-P and R-L each add a second type form next to records, and R-L adds a second read syntax. C# tuple names don't change positional assignment compatibility. [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-tuples] Kotlin guides multiple related results to a named data class. [Evidence: https://kotlinlang.org/docs/functions.html] Neither source measures agents. [Evidence: research/NOME-3/discussion.md, Gaps]

**Updates.** U-M breaks the snapshot task, because `before` aliases `after`. [Opinion] U-B adds assignment inside a scope, which revision 1 deliberately lacks. [Evidence: research/NOME-3/brief.md] U-P is a superset of U-W: `a.with(status = x)` is a path of length 1. Adopting U-P generalizes `with`, so it adds no second way. I concede this is my blind spot: depth-3 U-W repeats the receiver and is where agents will drop fields. [Evidence: research/TEST-0/outcome.md, via the brief] [Opinion]

**Calls.** Positional swaps are the real defect class. [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf] There is no evidence that nominal IDs beat named arguments. [Evidence: research/NOME-3/discussion.md, §1] I propose a diagnostic instead of named-argument syntax. Two same-typed parameters in one function give "`book` has two `Int` parameters; take a record". [Hypothesis]

**Scores** (0 to 2, higher is better; opinion unless the row says otherwise):

| Row | R-N | R-P | R-L | U-M | U-W | U-P | U-B |
|---|---|---|---|---|---|---|---|
| Missed callers | 2 | 1 | 1 | – | – | – | – |
| Swapped values | 2 | 0 | 1 | – | – | – | – |
| Dropped fields | – | – | – | 1 | 1 | 2 | 2 |
| Aliasing | – | – | – | 0 | 2 | 2 | 2 |
| Text edit | 2 | 1 | 1 | 2 | 1 | 2 | 1 |
| Tool edit | 2 | 1 | 1 | 2 | 1 | 2 | 1 |
| Revision 1 consistency | 2 | 0 | 0 | 0 | 2 | 2 | 0 |

Tool edits in R-N are one `insert` at `Appointment.fields[2]`, then `constructionsOf(Appointment)` for each site. The tool offers the same `rename` with no call-site edits. A positional result needs an edit at every destructuring site.

**Task 2 (record grows and reorders)**
```
record Appointment(id: AppointmentId, practice: PracticeId,
                   clinician: ClinicianId, client: ClientId, ...)
Appointment(id = i, practice = p, clinician = c, client = k, ...)
```
The compiler reports "missing field `clinician`" at each of the 3 sites. Order is irrelevant, so reordering the declaration touches no site. The same change with R-P-style construction compiles silently whenever the swapped fields have the same type. [Opinion]

**Task 3 at depth 3**
```
a.with(schedule.slot.start = s, status = Rescheduled)
```
The U-W equivalent is `a.with(schedule = a.schedule.with(slot = a.schedule.slot.with(start = s)), status = Rescheduled)`. The path is written once instead of three times, and each segment is one AST address.

**Human review lane.** I make no human-versus-agent claim. A lane would show 10 or more reviewers diffs with one seeded swap or dropped field per variant. It would record detection rate and time per seeded defect. [Hypothesis]

**Testable prediction** (gemma4:e4b-it-qat, 5 samples per variant):
- **Task 2.** Named construction passes at 4/5 or better, meaning all 8 fields are present and match the script's expected binding. Positional construction scores below 4/5 on correct field-to-value binding.
- **Task 3 at depth 3.** U-W scores below 4/5 on "every other field survives". U-P scores 4/5 or better. If U-W reaches 4/5, I drop my U-P concession. [Hypothesis]

**Strongest objection to my position:** If gemma4 drifts to foreign syntax such as positional tuples regardless of the grammar (the NOME-12 failure), R-N's guarantee only holds after the compiler rejects the output. That moves the cost to repair rounds, which my small-grammar argument doesn't count.

> re-prompted: over word limit (673 > 600)

## Round 2 · Minimalist · claude/sonnet

**Position.** Keep revision 1's R-N for results and U-W for updates. Generalize `with` to paths (U-P) only if depth 3 forces it. Reject R-P, R-L, U-M and U-B. Positional calls stay for at most two parameters of distinct types. Beyond that, a function takes a record.

**Results.** R-P and R-L add a second type form beside records, and R-L adds a second read syntax. C# tuple names don't change positional assignment compatibility. [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-tuples] Kotlin guides related results to a named data class. [Evidence: https://kotlinlang.org/docs/functions.html] No source measures agents on this. [Evidence: research/NOME-3/discussion.md, Gaps]

**Updates.** U-M aliases the "before" snapshot (task 4). [Opinion] U-B adds assignment inside a scope, which revision 1 lacks. [Evidence: research/NOME-3/brief.md] U-P is a superset of U-W, since `a.with(status = x)` is a path of length 1. Adopting it generalizes `with` and adds no second way. My blind spot: at depth 3, U-W repeats the receiver, and that is where fields get dropped. [Evidence: research/TEST-0/outcome.md, as cited in the brief] [Opinion]

**Calls.** Argument swaps dominate real defects. [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf] No evidence shows nominal IDs beat named arguments. [Evidence: research/NOME-3/discussion.md, §1] I propose a diagnostic, not new syntax: two same-typed parameters give "take a record". [Hypothesis]

**Rubric, short.** Named construction scores best on missed callers, swapped values and both edit rows. [Opinion] A new field is one `insert` at `Appointment.fields[2]`. `constructionsOf(Appointment)` then lists the 3 sites. Reordering is one `rename` with no call-site edits. A positional result needs an edit at every destructuring site. Revision 1 consistency favors R-N and U-W, and U-P if it replaces rather than joins them.

**Task 2 (record grows and reorders)**
```
record Appointment(id: AppointmentId, practice: PracticeId,
                   clinician: ClinicianId, client: ClientId, ...)
Appointment(id = i, practice = p, clinician = c, client = k, ...)
```
The compiler reports "missing field `clinician`" at each site. Order is irrelevant. A positional form would compile silently whenever the swapped fields share a type. [Opinion]

**Task 3 at depth 3**
```
a.with(schedule.slot.start = s, status = Rescheduled)
```
U-W needs `a.with(schedule = a.schedule.with(slot = a.schedule.slot.with(start = s)), status = Rescheduled)`.

**Human review lane.** I claim nothing about human reviewers. A lane would show 10 or more reviewers diffs with one seeded swap or dropped field per variant. It would record detection rate and time per defect. [Hypothesis]

**Predictions** (gemma4:e4b-it-qat, 5 samples per variant):
- **Task 2.** Named construction passes at 4/5 or better, meaning all 8 fields are present with correct bindings under the script. Positional construction scores below 4/5.
- **Task 3 at depth 3.** U-W scores below 4/5 on "every other field survives". U-P scores 4/5 or better. If U-W reaches 4/5, I drop the U-P concession. [Hypothesis]

**Strongest objection to my position:** If gemma4 drifts to foreign forms such as tuples whatever the grammar says (the NOME-12 failure), R-N's guarantee only holds after the compiler rejects the output. That moves the cost to repair rounds, which my small-grammar argument does not count.

> 1 Copilot request; Copilot returns no token count.

## Round 2 · Model-behavior critic · copilot/gemini-4-neon

I favor **R-N** (named records), **U-P** (path updates in `with`), and **named function calls** [Opinion].

### Rubric scores (1=poor, 3=strong; [Hypothesis] unless cited)

- **Results (R-N / R-P / R-L):** missed callers 3/2/2, swapped values 3/1/2, dropped fields 3/2/2, text edits 3/1/2, tool edits 3/1/2, diagnostics 3/2/2, small-model reliability 3/2/1, human reviewability 3/1/2, rev-1 fit & tool cost 3/1/1.
- **Updates (U-M / U-W / U-P / U-B):** dropped fields 2/3/3/2, aliasing/snapshots 1/3/3/3, text edits 3/2/3/2, tool edits 2/2/3/2, diagnostics 1/3/3/2, small-model reliability 3/2/3/1, human reviewability 1/2/3/2, rev-1 fit & tool cost 1/3/2/1.

### Results and calls

**R-N** matches strong model priors (`r.id`, named fields), keeps one way to declare records [Evidence: spec/NOME-LANGUAGE.md], and gives tool edits a single named target for `constructionsOf` and `readersOf` [Hypothesis]. **R-P** breaks every destructuring caller when results grow, and agents already miss target files in 44% of descriptive multi-file tasks [Evidence: https://openreview.net/pdf/93e31f395542f4a5c601b387790f694732f4e3e8.pdf] [Hypothesis]. **R-L** splits training priors: C# ignores tuple labels on assignment [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-tuples] while Swift enforces them [Evidence: https://docs.swift.org/swift-book/ReferenceManual/Types.html], inviting syntax drift in small models [Hypothesis].

Positional calls are unacceptable [Opinion]. Argument permutations caused 79 of 84 Google defects, rising past five arguments [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf], and keyword passing was less defect-prone across 200 Python projects [Evidence: https://link.springer.com/article/10.1007/s10664-026-10956-7]. Distinct nominal IDs miss repeated scalars like `AppointmentBlock`'s three `String` fields [Evidence: research/NOME-3/brief.md]; named calls keep parameter names local at every call site [Hypothesis].

### Updates (Task 3, depth-3 sketch)

**U-M** risks snapshot aliasing in Task 4; 80% of Glacier participants omitted defensive copies [Evidence: https://www.cs.cmu.edu/~NatProg/papers/p496-coblenz-Glacier-ICSE-2017.pdf] [Hypothesis]. **U-B** adds mutation-lookalike blocks with Immer-style lost-update traps [Evidence: https://immerjs.github.io/immer/pitfalls/] [Hypothesis]. **U-W** tied **U-P** only at depth 2 on 2 samples [Evidence: research/TEST-0/outcome.md]; at depth 3, repeated receivers bloat tokens and text edits [Hypothesis]. **U-P** extends revision 1 `.with(...)` [Evidence: spec/NOME-LANGUAGE.md] so one tool edit addresses each path segment [Hypothesis]:

```
fn reschedule(a: Appointment, newStart: Time): Appointment {
  return a.with(schedule.slot.start = newStart, status = Rescheduled)
}
```

### Human review lane and subject check

Human reviewability should be measured via blind diff reviews containing seeded swapped-argument, dropped-field, and snapshot-aliasing bugs, recording detection rate and seconds-to-spot per variant [Opinion].

**Prediction for `gemma4:e4b-it-qat`:** On Task 3 at depth 3 (`schedule.slot.start` and `status`), comparing **U-W**, **U-P**, and **U-B** (5 samples each), a sample passes if it uses valid variant syntax and preserves all sibling fields. **U-P** will pass >=4/5, **U-W** <=3/5 (nested receiver/paren errors), and **U-B** <=2/5 (foreign mutation/return drift) [Hypothesis].

**Strongest objection to my position:** Mandatory named calls plus path updates combine syntax small models rarely see together, and depth-3 updates may be too rare to justify adding **U-P** over revision 1's **U-W** [Opinion].

## Round 2 · Edit-protocol engineer · codex/default

[Opinion] Keep P-5 and R-N. Keep P-7 as the baseline and test P-13 as a unified `with` grammar where a field is a one-segment path. Allow positional calls for unary functions and signatures with pairwise distinct parameter types. Require names throughout other signatures. [Hypothesis] Nominal IDs catch cross-role substitutions. Named binding catches reorder-induced swaps, while wrong same-typed expressions can still compile. Real positional permutations motivate the test. [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf]

[Hypothesis] Opening scores, 3 favorable, 1 unfavorable, — irrelevant to that construct. R-L assumes label-based binding and compatibility. Snapshot scores assume Nome-owned values. Small-model and review scores are predictions.

| Rubric | R-N | R-P | R-L | U-M | U-W | U-P | U-B |
|---|---:|---:|---:|---:|---:|---:|---:|
| Missed callers | 3 | 2 | 3 | — | — | — | — |
| Swaps | 3 | 1 | 3 | 2 | 2 | 2 | 2 |
| Dropped fields | 3 | 2 | 3 | 2 | 2 | 3 | 3 |
| Snapshots | — | — | — | 1 | 3 | 3 | 3 |
| Text edits | 2 | 2 | 3 | 3 | 1 | 3 | 2 |
| Tool edits | 3 | 1 | 2 | 2 | 2 | 3 | 2 |
| Diagnostics | 3 | 2 | 3 | 1 | 2 | 3 | 2 |
| Small-model reliability | 2 | 2 | 2 | 2 | 2 | 3 | 2 |
| Human review | 3 | 1 | 3 | 1 | 2 | 3 | 2 |
| Revision 1 fit and tooling cost | 3 | 1 | 1 | 1 | 3 | 2 | 1 |

[Hypothesis] Tasks 3–4 at depth two, using revision 1 bindings and proposed U-P:

```nome
let before = a
let after = a.with(slot.start = newStart, status = Rescheduled)
```

[Opinion] Use hash-guarded atomic declaration edits. Address R-N by `Booked/field[warnings]` and query constructors and readers. Address R-L by producer and label, R-P by producer and index. Reordering R-P requires remapping consumers. Under each update expression, address U-M by assignment target, U-W by nested `with` fields, U-P by full path, U-B by builder assignment target. Read, insert, replace or delete at those addresses. Rename bound fields across references. Canonically format both edit lanes.

[Opinion] Diagnose “Missing field clinician,” “Unknown field slot.finish,” “Expected 2 result components, found 1,” and “Cannot assign to immutable field start.” Measure one-repair success and lines, declarations and tokens changed. Blind reviewers to authorship, randomize seeded diffs, and measure defect detection, false positives and time.

[Hypothesis] On task 3 at depth three, gemma4 e4b passes ≥4/5 with U-P and ≤3/5 with U-W. Pass requires legal syntax, both intended changes and every other field preserved. Compile U-W with `nome`; bench-check U-P structurally. [Evidence: research/NOME-3/brief.md]

**Strongest objection to my position:** [Hypothesis] Whole-declaration replacement could erase U-P’s tool-edit advantage.

## Round 3 · Type-safety designer · claude/opus

**Testing the consensus.** All five openings chose U-P. Agreement that fast hides at least five places where U-P is underspecified.

1. **Overlapping paths.** `a.with(schedule.slot = s, schedule.slot.start = t)` has no obvious meaning. It must be a compile error: "path `schedule.slot.start` is inside `schedule.slot`, already replaced". If Nome leaves it unspecified, a later path silently wins and a field is dropped. This matters [Opinion].
2. **Paths through a closed type.** If `status` were `Rescheduled(at: Time)`, then `status.at = t` cannot type-check, because the variant is unknown at that point. U-P must stop at closed types, and the update needs `match`. So U-P does not remove nested reconstruction; it covers record-only spines [Opinion].
3. **Paths through a List.** Index segments (`items[i].qty`) bring out-of-bounds failures inside an update. F# maintainers flagged indexed updates as unresolved [Evidence: https://github.com/fsharp/fslang-design/discussions/733]. Exclude index segments from paths [Opinion].
4. **U-B for related changes.** U-B looks stronger when one change reads another, for example `end = start + minutes`. But inside the scope, does `minutes` read the old value or the new one? U-P answers by construction: every right-hand side reads the original `a`. That rule should be stated in the spec [Opinion]. Immer's lost-update pitfalls are the cost of draft semantics [Evidence: https://immerjs.github.io/immer/pitfalls/].
5. **Java interop and toolchain cost.** `with` applies only to Nome records. A mutable Java object is copied at ingress, as the JVM pragmatist said in round 2 [Evidence: https://docs.oracle.com/en/java/javase/24/docs/api/java.base/java/lang/Record.html]. U-P lowers mechanically to nested U-W, so the parser and desugar cost should be small [Hypothesis].

**Where R-N is weaker.** Every multi-value result needs its own declaration. R-L would save one line. The bigger hole is one the JVM pragmatist found in round 2: a caller that discards the result still compiles. Revision 1 allows `f(args)` as a statement [Evidence: spec/NOME-LANGUAGE.md], so in Task 1 a `book(...)` call used as a statement survives the change from `AppointmentId` to `Booked` silently. I propose a rule: discarding a non-Unit result is an error, "result of `book` (`Booked`) is unused" [Hypothesis].

**Calls: names required for every call with two or more arguments; unary calls stay positional.** I am changing my round 2 position. A rule keyed on "repeated types" makes legality depend on a signature the agent may not have read. It also makes adding a second `Int` parameter flip every call site's syntax. An arity rule is local and matches P-5: construction and calls bind the same way [Opinion]. The Minimalist's "take a record" pushes a declaration onto every two-`Int` function, which is the R-N cost made worse. The JVM pragmatist and the edit-protocol engineer (round 2) allow a second form, and NOME-10 saw two coexisting forms drift [Evidence: research/NOME-3/brief.md]. Swaps cluster in functions with many arguments [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf].

**Prediction, scriptable.** Task 3 at depth 3, variants U-W and U-P, 5 samples each on `homelab/gemma4:e4b-it-qat`.
- **Shared prompt:** the fixture with `record Schedule(slot: Slot, room: String)` and `Appointment.schedule` replacing `slot`, plus: "Write `fn reschedule(a: Appointment, t: Time): Appointment` that sets the start time to `t` and the status to `Rescheduled`; nothing else changes."
- **U-W prompt adds:** "`x.with(f = v)` copies `x` with field `f` replaced; nest for inner fields", with the example `p.with(home = p.home.with(city = c))`.
- **U-P prompt adds:** "`x.with(f.g = v)`: a dot path names the field", with the example `p.with(home.city = c)`.
- **Scoring script:** desugar U-P to U-W, compile with `nome`, and run one equality test on an appointment whose every field holds a distinct value.
- **Pass:** the sample compiles and the test passes. Field assignment, `copy(` or a setter fails the sample.

I predict U-P passes at least 4/5 and U-W at most 3/5 [Hypothesis].

**Strongest objection to my position:** Requiring names on every call with two or more arguments adds tokens everywhere to prevent a defect that Rice et al. found concentrated in long signatures. Gemma may also drop the names, so the rule would cost repair rounds before it pays off.

> re-prompted: over word limit (663 > 600)

## Round 3 · Type-safety designer · claude/opus

**Testing the consensus.** U-P is underspecified in five places:

1. **Overlapping paths.** `a.with(schedule.slot = s, schedule.slot.start = t)` must be a compile error ("`schedule.slot.start` is inside `schedule.slot`"). If it isn't, the later path silently wins and a field is dropped [Opinion].
2. **Closed types.** If `status` were `Rescheduled(at: Time)`, the path `status.at` cannot type-check, so U-P stops at closed types and `match` remains necessary there [Opinion].
3. **Lists.** Index segments bring bounds failures into updates. F# maintainers flagged indexed updates as unresolved [Evidence: https://github.com/fsharp/fslang-design/discussions/733]. Exclude them [Opinion].
4. **U-B for related changes.** In `end = start + minutes`, does `minutes` read the old value or the new one? U-P answers it: every right-hand side reads the original `a`. The spec should say so [Opinion]. Immer documents lost updates in the draft model [Evidence: https://immerjs.github.io/immer/pitfalls/].
5. **Java interop and toolchain cost.** `with` applies to Nome records only, and Java objects are copied at ingress, as the JVM pragmatist said in round 2 [Evidence: https://docs.oracle.com/en/java/javase/24/docs/api/java.base/java/lang/Record.html]. U-P desugars to nested U-W, so its toolchain cost is small [Hypothesis].

**Where R-N is weaker.** Each result needs its own declaration. Worse, revision 1 allows `f(args)` as a statement [Evidence: spec/NOME-LANGUAGE.md], so a caller that discards `book`'s result survives Task 1 silently. That hole was the JVM pragmatist's point in round 2. I propose an error: "result of `book` (`Booked`) is unused" [Hypothesis].

**Calls: names required for every call with two or more arguments; unary calls stay positional.** This revises my round 2 position. A rule keyed on repeated types depends on a signature the agent may not have read. Adding a second `Int` parameter would then flip every call site's syntax. An arity rule is local and matches P-5 [Opinion].

The Minimalist's "take a record" adds a declaration per function. The JVM pragmatist and the edit-protocol engineer (round 2) keep two call forms, and two coexisting forms drifted in NOME-10 [Evidence: research/NOME-3/brief.md].

**Prediction, scriptable.** Task 3 at depth 3, U-W against U-P, 5 samples each on `homelab/gemma4:e4b-it-qat`.

- **Shared prompt:** the fixture with `record Schedule(slot: Slot, room: String)` replacing `Appointment.slot` with `Appointment.schedule`, plus: "Write `fn reschedule(a: Appointment, t: Time): Appointment` setting the start time to `t` and the status to `Rescheduled`; nothing else changes."
- **U-W prompt adds:** "`x.with(f = v)` copies `x` with `f` replaced; nest for inner fields", with the example `p.with(home = p.home.with(city = c))`.
- **U-P prompt adds:** "`x.with(f.g = v)` names the field by dot path", with the example `p.with(home.city = c)`.
- **Script:** desugar U-P to U-W, compile with `nome`, then run one equality test on an appointment with a distinct value in every field.
- **Pass:** the sample compiles and the test passes. Field assignment, `copy(`, or a setter fails the sample.

I predict U-P passes at least 4/5 and U-W at most 3/5 [Hypothesis].

**Strongest objection to my position:** Requiring names on every call with two or more arguments adds tokens everywhere against a defect that clusters in long signatures [Evidence: https://www.cl.cam.ac.uk/~acr31/pubs/rice-defects.pdf], and gemma may drop the names, which costs repair rounds.

> 1 Copilot request; Copilot returns no token count.

## Round 3 · JVM pragmatist · copilot/gpt-6.2-sol

[Opinion] **Type-safety designer, round 2:** Keep R-N for service contracts, but a nominal result does not flag a caller that ignores it. R-P’s arity error is useful when every consumer must revisit its destructuring; label-only R-L also saves a declaration for a private helper. Neither benefit justifies a second result form for booking. Audit `callers(book)` separately from compiler errors.

[Opinion] **Minimalist and Edit-protocol engineer, round 2:** Keep P-7; defer P-13. Extending `with` adds no keyword, but still needs path binding, overlap checks, shared-prefix lowering and rename tests. Reject `schedule` plus `schedule.slot.start` in one update; require an explicit `match` through a closed type and explicit transformation through a `List`. U-W can show those steps directly. Measure whole-declaration edits before crediting U-P with tool savings.

[Opinion] **Model-behavior critic, round 2:** U-B is worth testing when later changes depend on earlier ones: replace a slot, then derive a field from the draft slot. Ordered statements make that dependency explicit; a simultaneous path update should not silently acquire ordering. That matters for multi-step edits, not independent reschedule fields. Neither form snapshots mutable Java elements; convert them to owned values at ingress. [Evidence: https://docs.oracle.com/en/java/javase/24/docs/api/java.base/java/lang/Record.html]

[Opinion] **Calls:** Allow positional calls for pairwise distinct parameter types, with nominal IDs; require all names if a type repeats. Against Minimalist, don’t force a request record solely for arity. Against Model-behavior critic, don’t require labels on `show(id)`. Named binding can prevent reordering mistakes, not a wrong expression under the right label.

[Hypothesis] **Gemma4 e4b, depth-three task 3:** Five fresh samples each, no repair. U-P passes ≥4/5 and U-W ≤3/5. Exact prompt: common block, then a newline and the selected variant sentence (without Markdown delimiters).

```text
record Slot(start: Time, minutes: Int)
record Schedule(slot: Slot, zone: String)
record Appointment(schedule: Schedule, status: Status, note: String)
Given a: Appointment and t: Time, produce a new appointment starting at t with status Rescheduled. Preserve everything else and leave a unchanged. Output only the update expression.
```

- U-W: `Use immutable copy-with at each level, e.g. p.with(inner = p.inner.with(x = v)).`
- U-P: `Use immutable dotted-path copy-with, e.g. p.with(inner.x = v).`

[Hypothesis] Pass only if a variant-specific parser consumes the entire trimmed response and finds exactly the two intended writes (`schedule.slot.start = t`, `status = Rescheduled`), in either order, rooted at `a`. For U-W, require intermediate receivers `a.schedule` and `a.schedule.slot`; reject extra writes or reconstruction.

**Strongest objection to my position:** [Hypothesis] If a signature gains a repeated type, my call rule forces existing callers to switch syntax; always-named calls would keep those edits local to the changed argument.

## Round 3 · Minimalist · claude/sonnet

**Moving on calls.** In round 2 I proposed a "take a record" diagnostic. I now favor names required for every call with two or more parameters. The Type-safety designer's rule (round 2) depends on whether parameter types repeat, so editing a signature silently changes how every caller must be written. The JVM pragmatist and Edit-protocol engineer (round 2) have the same flaw. Signature-dependent syntax is two ways to write a call. [Opinion] Construction is already named (P-5) and a record construction is a call, so one rule covers both. A record per call also costs a declaration. That is the strongest point against my old position. [Opinion]

**Testing the consensus on U-P.**
- **U-B for several related changes.** `with(a = x, b = y)` already batches. U-B only wins for computed or conditional edits, which is where Immer's lost-update pitfalls live. [Evidence: https://immerjs.github.io/immer/pitfalls/] It doesn't matter for the fixture. [Opinion]
- **Overlapping paths.** `with(slot = s, slot.start = t)` is ambiguous. U-P needs a diagnostic ("`slot.start` overlaps `slot`") and a rule that orders paths. That is real spec and compiler cost that U-W never paid. [Hypothesis]
- **Closed types and Lists.** A path cannot cross a sum type, because `status.x` exists in only some variants, or a list index. Those updates fall back to an ordinary expression as the value (`items = a.items.set(i, v)`). The rule is "paths walk records only", and it should be in the diagnostic. [Opinion]
- **Java boundary.** A Java object has no `with`, so a path ends at the boundary. This is outside NOME-3's scope (NOME-8). [Evidence: research/NOME-3/brief.md]
- **Toolchain cost.** U-P needs a parser rule, path resolution, overlap checks and a path address. That is the cost of generalizing `with`. [Hypothesis]

**Tool-edit scores are overrated.** Four openings score U-P at 3 to 5 on tool edits. The baseline interface edits whole declarations by qualified name (T-6). [Evidence: research/NOME-3/brief.md] At that granularity U-P and U-W differ in tokens, not in address. The Edit-protocol engineer's own objection says this. [Opinion] So U-P's case rests on text edits and small-model reliability, and both are untested. [Hypothesis]

**Sharpened prediction** (gemma4:e4b-it-qat, 5 samples per variant, scored by script).

*Check A: depth-3 update.*
- **Prompt, both variants.** The `Appointment`, `Schedule` and `Slot` declarations, then the task sentence: "Write `reschedule(a: Appointment, t: Time): Appointment` that sets the slot's start to `t` and the status to `Rescheduled`."
- **Variant U-W.** Adds one depth-2 example written with nested `with`.
- **Variant U-P.** Adds the same example written as a path.
- **Pass.** Parse the output into a set of (path, value) pairs. It must equal {(schedule.slot.start, t), (status, Rescheduled)}, with no other field assigned, no `edit {` block and no `.set(` call.
- **Prediction.** U-P passes at least 4/5 and U-W at most 3/5. If U-W reaches 4/5, I withdraw support for U-P. [Hypothesis]

*Check B: call binding.*
- **Setup.** The signature is `transfer(to: AccountId, from: AccountId, amount: Money)`. The task is "move 50 from `acct1` to `acct2`".
- **Variant P.** Positional calls only, with one example.
- **Variant N.** Named calls required, with one example.
- **Pass.** The script finds `from=acct1` and `to=acct2` in the right slots.
- **Prediction.** N passes at least 4/5 and P at most 3/5. [Hypothesis]

**Human lane.** I claim nothing about human reviewers. A lane would show seeded swaps in positional and named diffs and measure detection rate and time per defect. [Hypothesis]

**Strongest objection to my position:** Required names on every call add syntax small models haven't seen in call position. If gemma4 drops the names, the repair loop pays for a rule that distinct ID types would have made unnecessary in the fixture. [Hypothesis]

> re-prompted: over word limit (616 > 600)

## Round 3 · Minimalist · claude/sonnet

**Moving on calls.** In round 2 I proposed a "take a record" diagnostic. I now favor names required for every call with two or more parameters. The Type-safety designer's rule (round 2) depends on whether parameter types repeat, so editing a signature silently changes how every caller must be written. The JVM pragmatist and Edit-protocol engineer (round 2) share that flaw. Signature-dependent syntax is two ways to write a call. [Opinion] Construction is already named (P-5), so one rule covers both. The strongest point against my old position is that a record per call costs a declaration. [Opinion]

**Testing the consensus on U-P.**
- **U-B for related changes.** `with(a = x, b = y)` already batches. U-B only wins for computed or conditional edits, where Immer's lost-update pitfalls live. [Evidence: https://immerjs.github.io/immer/pitfalls/] The fixture doesn't need it. [Opinion]
- **Overlapping paths.** `with(slot = s, slot.start = t)` is ambiguous. U-P needs an overlap diagnostic that U-W never paid for. [Hypothesis]
- **Closed types and Lists.** A path cannot cross a sum type or a list index. Those updates use an ordinary expression as the value (`items = a.items.set(i, v)`). The rule is that paths walk records only. [Opinion]
- **Java boundary.** A Java object has no `with`, so a path stops there (NOME-8). [Evidence: research/NOME-3/brief.md]
- **Toolchain cost.** U-P needs a parser rule, path resolution and overlap checks. [Hypothesis]

**Tool-edit scores are overrated.** Four openings score U-P 3 to 5 on tool edits. The baseline edits whole declarations by qualified name (T-6). [Evidence: research/NOME-3/brief.md] At that granularity U-P and U-W differ in tokens, not address. The Edit-protocol engineer's objection says the same. [Opinion] So U-P's case rests on text edits and small-model reliability, which are untested. [Hypothesis]

**Sharpened predictions** (gemma4:e4b-it-qat, 5 samples per variant, scored by script).

*Check A: depth-3 update.*
- **Prompt, both variants.** The `Appointment`, `Schedule` and `Slot` declarations, then: "Write `reschedule(a: Appointment, t: Time): Appointment` setting the slot start to `t` and status to `Rescheduled`."
- **U-W.** Adds one depth-2 example using nested `with`.
- **U-P.** Adds the same example as a path.
- **Pass.** Parse the output into (path, value) pairs. They must equal {(schedule.slot.start, t), (status, Rescheduled)}, with no other field set and no `edit {` or `.set(`.
- **Prediction.** U-P passes at least 4/5 and U-W at most 3/5. If U-W reaches 4/5, I withdraw support for U-P. [Hypothesis]

*Check B: call binding.*
- **Setup.** `transfer(to: AccountId, from: AccountId, amount: Money)`. Task: "move 50 from `acct1` to `acct2`".
- **Variants.** P shows positional calls and N shows named calls, each with one example.
- **Pass.** The script finds `from=acct1` and `to=acct2` in the right slots.
- **Prediction.** N passes at least 4/5 and P at most 3/5. [Hypothesis]

**Human lane.** I claim nothing about human reviewers. A lane would show seeded swaps in positional and named diffs and measure detection rate and time per defect. [Hypothesis]

**Strongest objection to my position:** Required names add syntax small models rarely see in call position. If gemma4 drops them, the repair loop pays for a rule that distinct ID types might already cover in the fixture. [Hypothesis]

> 1 Copilot request; Copilot returns no token count.

## Round 3 · Model-behavior critic · copilot/gemini-4-neon

All five openings chose R-N and U-P, which the protocol treats as a warning sign [Evidence: research/PROTOCOL.md]. Stress-testing that consensus exposes real weaknesses.

### Where U-P and R-N are weaker

**U-P** breaks down on three cases. First, overlapping paths (`a.with(schedule.slot.start = t, schedule.slot = s2)`) create order-dependent updates unless rejected at compile time [Hypothesis]. Second, paths through closed types or `List` elements hit the exact indexing and mutation ambiguities recorded in F#'s FS-1049 [Evidence: https://github.com/fsharp/fslang-design/discussions/733]. Third, for several related changes inside one nested record, **U-B** avoids repeating long prefixes and matches imperative training priors, even with Immer's lost-update trap [Evidence: https://immerjs.github.io/immer/pitfalls/] [Hypothesis]. Adding U-P also carries compiler work that revision 1's U-W avoids (JVM pragmatist, round 2) [Opinion].

**R-N** is weaker for small, local helper returns: forcing a named record declaration adds boilerplate and pushes shape definitions away from the call site, increasing context distance [Hypothesis].

Do these matter? Overlapping paths and non-record segments matter: U-P must allow record-field paths only and diagnose overlapping prefixes, or small models will emit ambiguous updates [Opinion]. U-P's toolchain cost is acceptable only if depth-3 U-W fails in testing [Opinion]. R-N's helper verbosity matters less than avoiding C#/Swift tuple-label drift [Hypothesis].

### Open split: function calls

Type-safety designer (round 2), JVM pragmatist (round 2), and Edit-protocol engineer (round 2) allow positional calls when parameter types differ and require names when types repeat. Minimalist (round 2) rejects named calls for a "take a record" diagnostic.

Signature-dependent rules are the worst choice for small models: deciding whether a call needs names requires checking distant parameter types, which Type-safety designer (round 2) admits risks drift [Hypothesis]. Minimalist's diagnostic keeps one syntax, but multiplies wrapper records [Opinion]. I side with **required names on all multi-argument calls** (unary calls positional): one local rule, zero distant lookup, and parameter names stay visible at every call site [Opinion].

### Sharpened prediction (`gemma4:e4b-it-qat`)

- **Task & variants:** Depth-3 reschedule (update `schedule.slot.start` to `newStart` and `status` to `Rescheduled`), comparing **U-W** vs **U-P**, 5 samples each.
- **Exact prompt per variant:** Identical `Slot`, `Schedule`, `Appointment`, and `Status` declarations plus `fn reschedule(a: Appointment, newStart: Time): Appointment`; one depth-2 example (`U-W`: `a.with(slot = a.slot.with(end = e), status = Cancelled)`; `U-P`: `a.with(slot.end = e, status = Cancelled)`); instruction: "Output only the function in Nome, using `.with(...)` and no field assignment."
- **Script pass criterion:** Balanced delimiters, no foreign assignment/constructor reconstruction, `start = newStart` at depth 3 (`schedule`/`slot`/`start`), `status = Rescheduled`, and receiver `a` on every level.
- **Prediction:** U-P passes >=4/5; U-W passes <=3/5 [Hypothesis].

**Strongest objection to my position:** Requiring names on all multi-argument calls fights strong Java positional priors, so `gemma4` may drift to positional calls and burn repair rounds, whereas Minimalist's "take a record" rule reuses P-5 with zero new call syntax [Hypothesis].

## Round 3 · Edit-protocol engineer · codex/default

[Hypothesis] Type-safety designer, round 2, R-N gives tools a declaration to address, but an `id` projection can still compile after warnings become mandatory for a particular workflow. R-P’s arity break has an advantage when every reader must reconsider the result. Label-only R-L also saves a declaration for a private, single-producer result. [Opinion] Keep R-N for booking and use `callers(book)` to audit workflow obligations that types cannot express.

[Opinion] JVM pragmatist, round 2, keep U-W as the shipping baseline until U-P earns its parser, formatter, diagnostics and symbol-resolution work. Restrict paths to immutable record fields. Reject `schedule.slot` plus `schedule.slot.start` in one update and name both paths in the diagnostic. Use exhaustive `match` for closed types and explicit collection operations for lists. Snapshot Java values at ingress. [Evidence: https://docs.oracle.com/en/java/javase/24/docs/api/java.base/java/lang/Record.html]

[Hypothesis] Model-behavior critic, round 2, U-B has a stronger case when replacing a slot and deriving its duration from the replacement in the same edit. A nonescaping sequential draft can read the intermediate value directly. That matters for dependent changes. [Opinion] Booking task 3 has independent writes, so keep draft semantics out of this comparison.

[Opinion] Minimalist and Model-behavior critic, round 2, allow positional calls when parameter types are pairwise distinct and mutually nonassignable. Require labels for every argument otherwise. A “take a record” diagnostic forces a new API type even for unrelated scalars. Resolve tool arguments to parameter symbols in either form and preview all affected calls before a signature edit.

[Hypothesis] In five fresh samples per variant, gemma4 e4b passes ≥4 U-P and ≤3 U-W. Send exactly this common text followed by the corresponding line below.

```text
Nome task. Given a: Appointment and t: Time, return one
expression that reschedules a. Appointment has schedule:
Schedule, status: Status, and other fields. Schedule has
slot: Slot and zone: String. Slot has date: Date, start:
Time and minutes: Int. Set the start to t and status to
Rescheduled. Preserve all other fields. Output code only.
```

- U-W — `Use immutable with, copying each changed level. Example: p.with(point = p.point.with(x = n)).`
- U-P — `Use immutable with, naming nested fields by path. Example: p.with(point.x = n).`

[Hypothesis] The script parses the entire response as one expression in the assigned grammar. It normalizes U-W only when each nested receiver is the corresponding projection of `a`. Pass requires root `a` and exactly `schedule.slot.start → t` and `status → Rescheduled`, with no duplicate writes. This scores first-pass generation.

**Strongest objection to my position:** [Hypothesis] Whole-declaration replacement may erase U-P’s tool-edit savings, leaving rare deep text edits to pay for permanent compiler and formatter complexity.

## Round 3 · Independent reviewer · codex/default

[Opinion] Keep R-N and U-W as the baseline. Test whether U-P earns a language change against an editor that can already target a nested field. Keep positional calls for the distinct-ID fixture pending a call-migration check.

- [Hypothesis] **Results.** Give the warning logger `logId(book(q).id)` after the API already returns `Booked`. Now require that caller to log warnings. It still compiles, even with the Type-safety designer’s unused-result rule (round 3). An arity increase would force a positional destructurer to revisit its binding, though it could discard the new component.
- [Hypothesis] **Updates.** Give the agent two appointments, `a` and `b`, with different sentinel values. U-W can silently copy `b.schedule.slot` into `a`. U-P eliminates that intermediate receiver but still accepts `b.with(schedule.slot.start = t)`. A parser that extracts path/value pairs without checking receivers can count either error as success.
- [Hypothesis] **Calls.** `transfer(from = destination, to = source)` binds both labels correctly and reverses the transfer. `SourceAccountId` and `DestinationAccountId` catch that substitution once the values are typed, but a migration can wrap the wrong raw ID at ingress. Minimalist’s shared-`AccountId` check (round 3) leaves the distinct-type alternative untested.

[Opinion] **Competing design.** Add a bench-only operation that takes a hash-guarded `with` expression address and a batch of resolved field paths and replacement expressions. Validate paths against immutable records, reject overlaps, and emit ordinary U-W with each shared prefix copied once from the original receiver. Preview and publish through T-6. The agent can request a path edit while the checked-in program uses revision 1 syntax.

[Evidence: research/NOME-3/discussion.md] **Evidence corrections.** Model-behavior critic (round 2) changes RefactorBench’s denominator: 44% concerns tests checking a required change, rather than whole tasks. The critic’s round 3 U-P consensus overlooks conditional support and deferral. FS-1049’s indexing discussion does not establish the claimed closed-type limitation. [Evidence: research/NOME-10/outcome.md] NOME-10’s drift observation concerns function bodies, and H12 remained untested. [Evidence: spec/NOME-LANGUAGE.md] T-6 addresses whole declarations. The round 2 claim of a single field rename with no call-site changes conflates one tool command with the reference edits it would need to perform.

[Opinion] **Smallest experiment.** Give gemma4 five fresh samples per arm of the two-receiver depth-three edit, using U-P text or the bench operation. Compile the resulting U-W and assert both intended writes, preservation of every sibling, and unchanged inputs. Advance U-P if it passes at least 4/5 and the operation passes at most 2/5. Score plain-diff reviewer detection and time separately.

**Strongest objection to my position:** [Hypothesis] The operation shifts complexity into tooling and leaves agents writing nested U-W whenever that tool is unavailable.

> Local model; no token cost logged. Scorer: research/NOME-3/check/score.py.

## Round 4 · Subject checks · local/homelab/gemma4:e4b-it-qat

Model: `gemma4:e4b-it-qat` on the home Ollama server (`homelab`, `num_ctx` 16384). 5 samples per variant, 40 in total, about 375 s. Prompts: `evidence/c*/prompts/`. Per-sample scores: [Evidence: evidence/scores.jsonl].

Scored by script, and every failure and every surprising pass was read by hand. `research/NOME-3/check/score.py` (24 unit tests) evaluates each sample's function on records whose every field holds a distinct value, then compares the result with the expected record. For calls, it binds each `book(...)` call to the new signature. The copy-with samples were also compiled with the revision 1 `nome` CLI [Evidence: evidence/compile-U-W.txt]. Nome has no parser for path updates, edit blocks or named calls yet.

Fairness: every arm got the same revision 1 rules and one depth-3 example (`Person.address.city.zip` plus a sibling field) written in its own form. The path and edit descriptions state their read semantics, because that semantics is part of the variant. In c2's T arm, the literals are wrapped in their type (`Minutes(value = 50)`), so the type names the value.

| Check | Variant | Correct value | Also valid revision 1 or variant syntax | Notes |
|---|---|---|---|---|
| c1 depth-3 reschedule from `b`'s start time (TSD, Minimalist, critic, JVM, EPE, reviewer) | U-W | 4/5 | 2/5 compile | U-W-2 copied `b`'s whole slot, so date and minutes came from `b`. U-W-4 and U-W-5 used untyped `let`. |
| | U-P | 5/5 | 4/5 | Used a path in 4/5. U-P-3 used nested `with` with an untyped `let`. |
| c2 `book` gains `location`, and `minutes` moves before `start` (Minimalist, TSD, critic) | P positional | 0/5 | — | 5/5 **silent swaps**: `bookIntake` kept `540, 50` in the old order. All 5 reordered the `f.minutes` / `f.start` field arguments correctly. |
| | N named | 5/5 | 5/5 | |
| | T positional, one type per parameter | 4/5 | — | 0 swaps. T-3 passed `LocationId(value = 1)` instead of adding the parameter. |
| c3 move start to `t`, keep length (JVM, EPE, critic on U-B) | U-W | 5/5 | 3/5 compile | Untyped `let` in U-W-1 and U-W-3. 3/5 rebuilt a record with a constructor. |
| | U-P | 5/5 | 5/5 | Used a path in only 1/5. The others used nested `with` or rebuilt `Slot`. |
| | U-B | 3/5 | 3/5 | U-B-3 used `let` and `a.slot.start = t` inside the block. U-B-4 read an undefined `r`. |

[Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/] [Evidence: evidence/c2/homelab_gemma4_e4b-it-qat/] [Evidence: evidence/c3/homelab_gemma4_e4b-it-qat/]

**Against the stated predictions**
- **c1, U-P at least 4/5 and U-W at most 3/5:**
  - On the Minimalist's value-only criterion, U-W reached 4/5, so the prediction fails on that criterion. The Minimalist said a 4/5 U-W would withdraw U-P.
  - On the Type-safety designer's criterion (compiles and the test passes), U-W scores 2/5 and U-P 4/5, so it holds. U-W's compile failures are untyped `let`, the NOME-12 T-16 slip, not update errors.
  - The only stale-receiver error was U-W-2, which is the reviewer's two-receiver trap. [Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/U-W-2.md]
- **c2, named calls with no swaps and positional calls at most 3/5:** both hold. Every positional swap was in literals. Where the callers passed named fields, the model moved the arguments correctly. Distinct types prevented every swap, but the wrapped literals carry the type name, so T is partly a named arm. [Evidence: evidence/c2/homelab_gemma4_e4b-it-qat/P-1.md]
- **c3, edit blocks better for dependent changes (JVM, EPE) or at most 2/5 (critic):** neither is tested. All 8 samples that used a path or an edit block computed the length from the original `a`, so the draft-order question never arose. Edit blocks lost 2/5 to syntax drift (`let` and an assignment to `a` inside the block). [Evidence: evidence/c3/homelab_gemma4_e4b-it-qat/U-B-3.md]
- **Path uptake:** with paths offered, the model used them in 4/5 samples at depth 3 (c1) but only 1/5 at depth 2 (c3).

Untested: the R-N, R-P and R-L result forms (no check was run), aliasing and snapshots, the Java boundary, the unused-result rule, and the human review lane.

## Round 5 · Type-safety designer · claude/opus

**c1, depth-3 update.** My prediction held on my own criterion: U-P 4/5 and U-W 2/5 compile and pass the test [Evidence: round 4, evidence/scores.jsonl]. It held for the wrong reason, though. U-W lost two samples to untyped `let`, which is the NOME-12 slip, not an update error. On value alone, U-W scored 4/5 against U-P's 5/5 [Evidence: round 4]. The update-specific gap is one sample, U-W-2, which copied `b`'s whole slot. That is exactly the stale receiver the independent reviewer (round 3) predicted [Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/U-W-2.md]. I count this as direction, not proof [Opinion].

**c2, calls.** Both halves held. Named calls scored 5/5 with no swaps, and positional calls 0/5, with five silent swaps of `540, 50` [Evidence: evidence/c2/homelab_gemma4_e4b-it-qat/P-1.md]. The T arm, distinct wrapped types, also had zero swaps but passed only 4/5. Its literals carry the type name, so it does not separate types from names [Evidence: round 4].

**c3.** U-B scored 3/5, losing two samples to assignment drift inside the block [Evidence: evidence/c3/homelab_gemma4_e4b-it-qat/U-B-3.md]. The draft-order argument the JVM pragmatist and edit-protocol engineer made for U-B (round 3) was never exercised [Evidence: round 4]. The U-P arm used a path in only 1 of 5 samples, yet all five were correct, because nested `with` is still valid U-P. That supports generalizing `with` rather than adding a second form: a model that falls back does not fail [Opinion].

**Reviewer, round 3.** I concede the results counterexample. `logId(book(q).id)` uses the result, so my unused-result rule catches discards, not workflow obligations [Opinion]. Keep the rule as a cheap partial check, and audit obligations with `callers(book)`. The tool-only path operation is a fair competitor for the tool lane, but it leaves the text lane writing nested U-W, and the text lane is where U-W-2 happened [Opinion].

**Final recommendation.**
- **Results:** R-N; P-5 stands. R-P and R-L are untested. Run the reviewer's "caller must now log warnings" check before anyone claims more [Hypothesis].
- **Updates:** P-7 stands. Adopt P-13 as generalized `with`, conditionally, under these rules:
  - Paths walk immutable record fields only.
  - Overlapping paths are an error that names both.
  - Every right-hand side reads the original receiver.
  - It lowers to U-W.

  Gate it on a rerun of c1 at n=10 with the two-receiver trap and typed `let` scaffolded, run against the reviewer's operation [Hypothesis]. Reject U-M and U-B.
- **Calls:** require names on every call with two or more arguments; unary calls stay positional. c2 shows positional calls swap silently [Evidence: round 4]. Nominal IDs remain the recommended library convention. They are not a replacement for names, because a named call can still bind the right label to the wrong value [Opinion].

**Revision 1 gaps the checks exposed.**
1. Untyped `let` caused 4 of the 6 failures in c1 and c3 [Evidence: round 4]. The diagnostic should print the inferred type: "`let w` needs a type: `let w: Time = ...`", so one repair round fixes it [Hypothesis].
2. In c3, 3 of 5 U-W samples rebuilt a record with its constructor [Evidence: round 4]. That form drops fields the moment a field is added. A lint should flag "constructor copies every field from `a`; use `a.with(...)`" [Hypothesis].

**Strongest objection to my position:** P-13's compiler, formatter and overlap-checking cost rests on a one-sample update gap (U-W-2) at n=5. Once typed `let` is fixed, U-W may tie U-P, as it did in TEST-0.

> 1 Copilot request; Copilot returns no token count.

## Round 5 · JVM pragmatist · copilot/gpt-6.2-sol

**What held.** My depth-three U-P ≥4/5, U-W ≤3/5 prediction held on Round 4’s combined correctness-and-syntax score (4/5 vs. 2/5), not on values alone (5/5 vs. 4/5). Two U-W failures were untyped `let` bindings, not copy mistakes; the third copied `b`’s whole slot, confirming the independent reviewer’s stale-receiver counterexample. Path uptake was 4/5 at depth three but 1/5 at depth two. My case for U-B on dependent changes remains untested: no draft needed to read an earlier write, and U-B lost two samples to syntax drift. [Evidence: Round 4, c1 and c3]

**Updates.** [Opinion] Keep P-7/U-W in source, defer P-13/U-P, and don’t add U-B. Bench-test the reviewer’s hash-guarded path operation first: resolve record fields, reject overlapping paths, copy shared prefixes once from the original receiver, and preview the ordinary U-W diff. As the Edit-protocol engineer noted in round 3, whole-declaration replacement doesn’t give U-P a finer edit address. Compare text and tool lanes separately on the two-receiver fixture: compile with `nome`, assert both writes and unchanged siblings and inputs, then measure repair rounds and edit cost. Blind Java/Kotlin reviewers to authorship and measure seeded-defect detection, false alarms, and time separately.

**Results.** [Opinion] Keep R-N and P-5; don’t add R-P or R-L on untested migration benefits. The reviewer’s `book(q).id` counterexample matters: an unused-result diagnostic catches a discarded result, not a caller that reads the ID but owes the warnings. Audit `callers(book)` for that obligation. [Evidence: Independent reviewer, round 3; Round 4, Untested]

**Calls.** Round 4 found five silent positional swaps, all at literal sites; names passed 5/5, distinct types 4/5 with no swaps, but the wrappers themselves supplied labels. [Evidence: Round 4, c2] [Opinion] I withdraw my repeated-type trigger: as the Minimalist argued in round 3, a signature change shouldn’t also flip the call syntax. Trial required names for multi-argument Nome calls, keep unary calls positional, and retain nominal IDs for domain roles. Neither labels nor wrappers verify correct sourcing at ingress.

**Revision 1 gaps.** [Opinion] Prioritize a Nome diagnostic that names the missing local type annotation and offers a repair. Test discarded-result diagnostics separately from warning consumption, and test snapshots separately at Java ingress by copying mutable containers and converting mutable elements to owned values.

**Strongest objection to my position:** [Hypothesis] Tool-only paths leave agents writing the same error-prone nested copies during plain-text edits; if the tool arm loses the two-receiver comparison, U-P deserves the compiler work.

## Round 5 · Minimalist · claude/sonnet

**Predictions.**
- **Depth-3 update (c1), failed on my own stated criterion.** I said U-P would pass at least 4/5 and U-W at most 3/5, and that U-W reaching 4/5 would withdraw my U-P support. U-W got 4/5 on correct value. [Evidence: Round 4 turn, c1] I keep my word and withdraw U-P as a language feature.
- **Compile-and-test criterion.** U-W gets 2/5 and U-P 4/5, but the U-W failures are untyped `let`, not update errors. [Evidence: Round 4 turn, c1; evidence/compile-U-W.txt] The only stale-receiver error was one sample, U-W-2. [Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/U-W-2.md]
- **Call binding (c2), held.** Named calls got 5/5. Positional calls got 0/5, with 5/5 silent swaps in literals. [Evidence: Round 4 turn, c2] This was a different task from my `transfer` check, so it holds in spirit only. [Opinion]
- **Path uptake.** With paths offered, models used them in 4/5 samples at depth 3 but only 1/5 at depth 2. [Evidence: Round 4 turn] A second update form is only half-adopted by a small model, which is the drift I fear. [Opinion]

**Update forms.** The independent reviewer's tool-only path operation (round 3) is my final recommendation. The agent names paths in a hash-guarded batch, the tool rejects overlaps and emits ordinary U-W, and the checked-in language stays at revision 1. This keeps the work in the toolchain, where the Minimalist persona wants it. [Opinion] I reject U-B, which scored 3/5 and drifted into `let` and assignment inside the block. [Evidence: Round 4 turn, c3] I reject U-M for aliasing. The Type-safety designer's "U-P lowers to nested U-W" (round 3) supports the tool-only route, because the lowering is the whole feature. [Hypothesis] If measurement later shows agents cannot use the tool, revisit U-P. [Opinion]

**Result forms.** R-N stays. No check was run on R-N, R-P or R-L, so the choice rests on argument. [Evidence: Round 4 turn, "Untested"] The reviewer's point holds: a caller can compile while ignoring a new warnings field. `callers(book)` audits that, and the type system cannot. [Opinion]

**Calls.** Names are required on every call with two or more arguments, and unary calls stay positional. [Opinion] The typed arm scored 4/5 with no swaps, but its wrapped literals name the value, so it is partly a named arm. [Evidence: Round 4 turn, c2] The reviewer's `transfer(from = destination, to = source)` shows names do not catch a wrong expression. Distinct source and destination ID types would, so ID types complement names. [Hypothesis]

**Revision 1 gaps the checks exposed.**
- Untyped `let` hit 5 samples in c1 and c3. The diagnostic should say "add a type: `let x: T = ...`". [Opinion]
- Named calls are not yet parsed by `nome`. [Evidence: Round 4 turn]
- The unused-result error is untested. It is cheap, but it misses the reviewer's required-warnings case. [Opinion]

**Human lane.** Still unmeasured, so I make no claim about human reviewers.

**Strongest objection to my position:** With n=5, my withdrawal rests on 4/5 versus 5/5, which cannot be told apart. Part of the U-W gap is untyped `let`, which has nothing to do with the update form. A tool-only path operation also leaves agents writing nested U-W whenever the tool is missing, as the reviewer admits. [Evidence: Round 3 reviewer]

> 1 Copilot request; Copilot returns no token count.

## Round 5 · Model-behavior critic · copilot/gemini-4-neon

I accept the Independent reviewer's (round 3) corrections: RefactorBench's 44% was over tests checking a required change, not whole tasks; my round 3 summary overstated U-P consensus; and FS-1049's indexing thread did not establish the closed-type limit [Evidence: research/NOME-3/discussion.md].

### Predictions vs. round 4 results

- **c1 (depth-3 update):** My strict prediction (U-P >= 4/5, U-W <= 3/5) held on valid syntax and value (U-P 4/5, U-W 2/5), but my failure mechanism was partly wrong [Evidence: research/NOME-3/discussion.md] [Evidence: evidence/scores.jsonl]. U-W hit 4/5 on values without nesting collapse; its sole value error was the reviewer's two-receiver trap copying `b`'s slot (`U-W-2`) [Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/U-W-2.md].
- **c3 (U-B <= 2/5):** My threshold missed—U-B hit 3/5—yet U-B still lost 2/5 to syntax drift (`a.slot.start = t` in `U-B-3`, undefined `r` in `U-B-4`) with no dependent-edit win [Evidence: evidence/c3/homelab_gemma4_e4b-it-qat/U-B-3.md] [Evidence: research/NOME-3/discussion.md].
- **c2 (calls):** Held decisively. Positional calls had 5/5 silent literal swaps (`540, 50`); named calls hit 5/5 valid syntax with zero drift [Evidence: evidence/c2/homelab_gemma4_e4b-it-qat/P-1.md] [Evidence: evidence/scores.jsonl]. Distinct types (`T`) avoided swaps (4/5), largely because wrapped literals (`Minutes(value = 50)`) carried inline names [Evidence: research/NOME-3/discussion.md].

### Final recommendations

- **Result forms:** Keep **R-N** (P-5 stands) [Opinion]. Round 4 left R-N/R-P/R-L untested [Evidence: research/NOME-3/discussion.md]. The reviewer's round 3 counterexample stands—R-N misses a caller projecting `.id` when warnings become mandatory—so pair R-N with `callers` audits and an unused-result error [Opinion].
- **Update forms:** I soften my U-P push. With U-W at 4/5 on depth-3 values and path uptake only 1/5 at depth 2 (c3) vs 4/5 at depth 3 (c1) [Evidence: research/NOME-3/discussion.md], keep **U-W** (P-7) as baseline and run the reviewer's (round 3) two-receiver experiment pitting **U-P** against a **tool-only path operation** before changing the grammar [Opinion]. Reject **U-M** and **U-B** [Opinion].
- **Function calls:** Require **named arguments on all 2+ parameter calls**; keep unary calls positional [Opinion]. c2 refuted my fear of label-drop drift while proving positional literals swap silently [Evidence: research/NOME-3/discussion.md].

### Revision 1 gaps exposed

1. **Mandatory `let` types:** Untyped `let` broke four U-W samples (`c1 U-W-4/5`, `c3 U-W-1/3`) plus `c1 U-P-3`, outnumbering update-logic errors [Evidence: evidence/compile-U-W.txt] [Evidence: research/NOME-3/discussion.md]. Local inference (NOME-12) is a larger small-model bottleneck than `with` syntax [Hypothesis].
2. **Unused results:** Revision 1 allows `f(args)` as a statement, letting callers ignore grown results [Evidence: spec/NOME-LANGUAGE.md] [Hypothesis].

**Strongest objection to my position:** Deferring U-P to a tool-only operation leaves models writing nested U-W outside that tool—where `U-W-2` already hit a silent stale-receiver bug—and c2's 5/5 named-call score is a single-file check untested under multi-file context drift [Hypothesis].

## Round 5 · Edit-protocol engineer · codex/default

[Evidence: research/NOME-3/discussion.md, rounds 3–4] My depth-three thresholds held on the adapted check. U-P produced the correct value in 5/5 samples and used valid path syntax in 4/5. U-W produced the correct value in 4/5 and compiled in 2/5. The value-only result missed my predicted U-W ceiling. Two U-W samples used untyped `let`, and one copied `b`’s entire slot, importing its date and minutes. That last failure reproduced the Independent reviewer’s round 3 counterexample.

[Opinion] Keep P-7 and prototype the reviewer’s tool-only path operation before adopting P-13. As Minimalist and JVM pragmatist argued in round 3, T-6 already addresses whole declarations. Have the operation resolve immutable record fields, reject overlapping paths, copy each shared prefix once from the original receiver, and return a hash-guarded U-W preview with Nome diagnostics. Compare it with U-P text on the same two-receiver edit, checking both intended writes, every sibling and unchanged inputs. [Evidence: research/NOME-3/discussion.md, round 4] The tool arm was untested. At depth two, only 1/5 samples offered U-P actually used a path. U-B passed 3/5, and the check never required reading an earlier draft write. [Opinion] Defer U-B until a task exercises that dependency.

[Evidence: research/NOME-3/discussion.md, round 4] The call migration yielded 0/5 for ordinary positional calls, with five silent swaps, 5/5 for named calls, and 4/5 for typed positional calls with zero swaps. The typed literals carried their role names. [Opinion] I now side with Type-safety designer, Minimalist and Model-behavior critic, round 3. Require labels on multi-argument calls and keep unary calls positional. This avoids a migration rule whose call syntax changes when a signature gains a repeated type. Keep nominal IDs for domain distinctions.

[Opinion] Keep R-N and P-5 for stable field addresses. Use `callers(book)` to audit warning consumption, including callers that already project `.id`. Trial an unused-result diagnostic for discarded non-Unit calls, as Type-safety designer proposed. [Evidence: research/NOME-3/discussion.md, round 4] Result forms and that diagnostic went untested. The checks exposed two revision 1 gaps worth addressing directly: silent same-type argument swaps and recurring untyped bindings. [Opinion] Give the binding diagnostic a concrete typed rewrite.

**Strongest objection to my position:** [Hypothesis] The tool-only operation may be less reliable for small models than writing U-P directly, while editors without the operation still expose the stale-receiver trap.

## Round 6 · Orchestrator · claude/correction

Corrections the judge found, checked against the round 4 turn and the spec. Earlier turns are left as they were appended. [Evidence: research/NOME-3/outcome.md, "Corrections to claims in the turns"]

- **Type-safety designer, round 5:** untyped `let` caused 5 of the 6 failures in the U-W and U-P arms of c1 and c3 (5 of 8 counting U-B), not "4 of the 6". [Evidence: evidence/scores.jsonl] [Evidence: evidence/compile-U-W.txt]
- **Type-safety designer, round 5:** a constructor rebuild does not silently drop a newly added field. Revision 1 requires every field exactly once, so the rebuild fails with a missing-field error. The cost is a repair round. [Evidence: spec/NOME-LANGUAGE.md, section 1.4]
- **Type-safety designer and Minimalist, round 2:** renaming a field rewrites every `field =` and `.field` reference. Only a reorder touches no call site. (The reviewer flagged this in round 3.) [Evidence: research/NOME-3/discussion.md, Round 3, Independent reviewer]
- **Model-behavior critic, round 5:** in c2, T had 0 swaps in 5 samples and passed 4/5. The 4/5 is the pass rate, not a swap rate. [Evidence: evidence/scores.jsonl]
