# NOME-11 outcome: lessons from OpenRewrite and AST refactoring tools

Judge: fresh reader (claude/opus), given only `research/NOME-11/brief.md` and `research/NOME-11/discussion.md`. The orchestrator checked the judge's corrections against the fixture, `evidence/` and the toolchain: the 4-call count, the LTK status levels, the critic's caller count and the c2 caveat hold, and the `nighthacks.com` attribution is flagged as unverified. One more error, in the brief itself (revision 1 has no cross-module calls, so the brief's Nome version of the example cannot be written), was added. All are appended to the transcript as a Round 6 correction turn. Two small points on the judge's text: the F arm's replay was computed by the scorer (it was clean in 5/5, as the edits were idempotent; `evidence/scores.jsonl`), and the brief cites Danny Dig's dissertation because the Jira spike names it, not because the research found it.

I am the judge for NOME-11 and took no part in the discussion. I read `research/NOME-11/brief.md`, `research/NOME-11/discussion.md` (rounds 0 to 5), `research/personas/judge.md` and nothing else. I could not check anything in `evidence/`, the toolchain or the research sources myself. Round 4 facts are therefore as the orchestrator reported them. Where a persona had two turns in a round, I judged the accepted (second) one.

The panel is less independent than five voices suggest. The Type-safety designer (Opus) and the Minimalist (Sonnet) are both Claude. The JVM pragmatist and the Model-behavior critic both run through Copilot over the same LiteLLM proxy. The Edit-protocol engineer and the Independent reviewer both run on Codex. In round 2 all five predicted "fragments at most 2/5, rename at least 4/5", and all five put B-R first. I treat that agreement as shared priors, not as five confirmations. Only round 4 is evidence about behavior.

## Question

What should Nome take from OpenRewrite, Jackpot/NetBeans hints, Eclipse JDT and Spoon for symbol-addressed edits, reusable transformations, compiler feedback and readable diffs? For each idea: does it belong in the tooling (the edit protocol on top of T-6 and a recipe surface), or does it need a language guarantee that every valid Nome program must satisfy? The spike produces hypotheses and experiments, not a decision.

## Rubric scores

Scale: 1 to 3, where 3 is best. For the cost rows, 3 means cheapest. [E] means round 4 evidence or a source cited in round 1. [O] means opinion, including mine. Round 4 ran only on Java, because revision 1 has no cross-module calls. No Nome edit was measured.

**Axis A: how an edit finds its target**

| Rubric | A-F fragment | A-N name-addressed | A-B binding-attributed |
|---|---|---|---|
| Target accuracy | 1 [E]: c1 F 0/5, every sample missed the self-call. c3 blanket replace hit 14 lines. c3 regex hit a comment. | 2 [O]: exact for declarations only if overloads are banned. It does not resolve references. | 3 [E]: c1 R 5/5. c3 run 1 caught the self-call. But c3 run 2 was a silent miss. |
| Diff churn | 2 [E]: model fragments left the protected text alone. Blanket replace churned. | unmeasured | 3 [E]: R output byte-identical to gold |
| Behavior preservation | 1 [E]: c3 run 3 changed the log output and still compiled and passed the test | unmeasured | 3 [E]: c3 run 1 kept behavior. A stale comment is not behavior. |
| Repeatability | unmeasured: F replay was not reported, because F failed at javac | unmeasured | 3 [E]: second run 0 changes |
| Composition | unmeasured | unmeasured | unmeasured |
| Feedback | 2 [E]: javac caught all 5 misses | 2 [O]: T-6 stale rejection (NOME-2, 4/5 vs 0/5) | 1 [E] for OpenRewrite as built: run 2 reported nothing. Nome's FATAL design is [O]. |
| Agent editability, text edits | 2 [E]: 5/5 applied cleanly, with one systematic miss | 1 [E]: M arm (whole declarations) 0/5, all retyping errors | n/a |
| Agent editability, tool edits | n/a | unmeasured on Nome | 3 [E]: 5/5 exact signatures, given one fully qualified example |
| Human reviewability | unmeasured | unmeasured | unmeasured |
| Toolchain cost | 3 [O]: nothing to build | 2 [O]: T-6 itself | 1 [E]+[O]: needs cross-module calls first (reviewer's code check), then a binding scan |
| Language cost | 3 [O] | 2 [O]: needs an overloading ban | 3 [O]: only deterministic binding, already near-implied |

**Axis B: recipe surface**

| Rubric | B-0 per site (T-6 after `callers`) | B-R fixed ops | B-D typed rules | B-I visitors |
|---|---|---|---|---|
| Target accuracy | 2 [E]: M had the callers list. It failed on retyping, not targeting. | 3 [E]: c1 R 5/5 | unmeasured. An untyped regex rule hit a comment (c3 run 4) [E]. | unmeasured |
| Diff churn | 1 [E]: lost braces, mangled log string (M-1, M-5) | 3 [E] | unmeasured | unmeasured |
| Behavior preservation | 1 [E]: M-5 changed the log line | 3 [E] on one fixture. Tested engines still had 63 behavior bugs (Soares) [E sourced]. | unmeasured | unmeasured |
| Repeatability | unmeasured | 3 [E] | 2 [E sourced]: RewriteTest second-run check exists. Nothing measured here. | 2 [E sourced]: same |
| Composition | 1 [O] | 1 [O]: fixed ops cannot build `Slot` (reviewer) | 3 [E sourced]: OpenRewrite declarative lists | 3 [E sourced] |
| Feedback | 2 [O] | 3 [E sourced]: LTK status and preview. Not built for Nome. | 2 [O] | 1 [O] |
| Agent editability, text | 1 [E]: 0/5 | n/a | n/a | n/a |
| Agent editability, tool | n/a | 3 [E]: 5/5 | unmeasured ("no training priors" is [H]) | 1 [O] |
| Human reviewability | unmeasured | unmeasured | unmeasured | unmeasured |
| Toolchain cost | 3 [O] | 2 [O] | 1 [O] | 1 [O] |
| Language cost | 3 [O] | 3 [O] | 3 [O] | 3 [O] |

**Axis C: feedback**

The two columns are a compile gate only (status quo) and full C: status, preview, rejection with reasons, coverage check, replay check.

| Rubric | Compile gate only | Full C |
|---|---|---|
| Target accuracy | 2 [E]: caught all 5 F misses, but missed every wrong target in c3 run 3 | 3 [O]: a coverage check would have caught c3 run 2 |
| Behavior preservation | 1 [E]: the renamed log string passed | 2 [O]: the proposed comment/string WARNING is untested |
| Repeatability | 2 [E]: the replay check worked as a harness step | 3 [O] |
| Feedback | 1 [E]: run 2 produced no message at all | 3 [E prior]: NOME-2 current-text rejection 4/5 vs 0/5 |
| Agent editability (both) | unmeasured: no repair round was run | unmeasured |
| Composition, churn, human reviewability | unmeasured | unmeasured |
| Toolchain cost | 3 [O] | 1 [O] |
| Language cost | 3 [O] | 3 [O] |

**Axis D: formatting and comments**

The columns are: D-L, the lexer keeps trivia and the tool patches spans. D-G, comments are grammar nodes and the canonical format is a validity rule. D-P, trivia plus T-5 applied on publish.

| Rubric | D-L | D-G | D-P |
|---|---|---|---|
| Diff churn | 3 [E sourced]: LST, ASTRewrite and Spoon sniper all aim at minimal diffs. The research found no measured churn comparison. | 2 [O] | 2 [O]: the first publish of a hand-edited file may reformat it |
| Behavior / stale prose | 1 [E]: c3 run 1 kept a now-stale comment. No variant fixes prose. | 1 [E]: same | 1 [E]: same |
| Agent editability, text | 3 [O] | 1 [H]: dangling-comment errors may break small-model output (critic) | 3 [O] |
| Agent editability, tool | unmeasured | unmeasured | unmeasured |
| Target, behavior, repeatability, composition, human reviewability | unmeasured | unmeasured | unmeasured |
| Toolchain cost | 2 [E]+[O]: the lexer skips comments today | 2 [O] | 1 [O]: trivia plus T-5 |
| Language cost | 3 [O] | 1 [O] | 3 [O] |

## Tool capabilities

All entries come from the round 1 research turn (Perplexity). "Sourced" means it cited documentation or a paper. I did not open any of those sources.

| Tool | Symbol resolution | Missing type information | Comments / format | Composition | Preview / rejected edits |
|---|---|---|---|---|---|
| OpenRewrite | Sourced: method patterns with declaring type and argument types separate overloads; there is an override flag. | Sourced: types become `JavaType.Unknown`, so matches are missed or type validation fails. Observed in c3 run 2 as a silent no-op. | Sourced: the LST keeps whitespace; inserted code follows local style. | Sourced: declarative lists, imperative visitors, cycles, RewriteTest with a second-run check. | Sourced: search recipes are separate from transforms, and preconditions skip files. No rejection status was reported. |
| Jackpot / NetBeans hints | Sourced: patterns must resolve classes. A documented limit: only the first binding is reported for repeating multi-variable patterns. | Not found | Not found | Sourced: several fixes per pattern; batch mode takes the first applicable one. Java escape hatch (2007 article). | Editor hints, batch mode. No preview semantics were reported. |
| Eclipse JDT / LTK | Sourced: bindings on request; rename updates the workspace. Bug 571913 (missed method references, fixed in 4.27). | Sourced: null bindings; binding recovery returns incomplete bindings. | Sourced: `ASTRewrite` produces minimal text edits and keeps comments and indentation. | Not covered | Sourced: initial and final condition checks. `RefactoringStatus` has OK, INFO, WARNING, ERROR, FATAL. UI preview. |
| Spoon | **Not sourced**: no document on overload or reference behavior | **Not sourced** | Sourced: sniper mode prints only changed elements; the standard printer reformats. | Sourced: processors, before/after tests | Not found |
| Refaster | Sourced: checks invoked overloads, then javac type checking. Misses where explicit type arguments are needed. | Not covered | Not covered | Sourced: before-template alternatives; run through OpenRewrite with recipe tests. | Not covered |
| JavaRefactor | **Not sourced**: only a jEdit plugin listing was found | — | — | — | — |

Cross-tool evidence (sourced):
- Correctness studies of refactoring engines: Soares (57 compile-error and 63 behavior-change bugs), Gligoric, Daniel.
- Usage: tools were used for about 10% of refactorings (Murphy-Hill).
- CoRenameAgent reached 2.3× the F1 of the best baseline, but with no text-only control arm.
- In FreshBrew, OpenRewrite succeeded on 7.0% of repositories against 52.3% for Gemini, on whole migrations rather than targeted edits.
- No controlled study compares tool edits with text-only agent edits. No measured churn study was found.

## Observed failures

All are from round 4, on the Java fixture.

- **Missed target.** All five c1 F samples missed the unqualified self-call `book(..., 50)` inside the 4-argument overload. javac caught every one. There were no wrong targets: `WaitlistService.book`, the comment and the log string were untouched.
- **Retyping corruption.** c1 M arm, 0/5: invalid JSON (M-2, M-4), a lost brace (M-3), a broken log line (M-5), and statements given instead of methods plus a dropped `(` (M-1).
- **Silent miss.** c3 run 2: with `AppointmentService.java` left out of the sources, OpenRewrite changed 0 files and reported nothing. The callers in two files were skipped.
- **Behavior regression the checks missed.** c3 run 3: a blanket replace changed 14 lines, including both overloads, `WaitlistService.book`, two comments and the log string. It compiled and passed the fixture test.
- **Wrong target in prose.** c3 run 4: a 5-argument regex was exact on code but rewrote the example inside a comment.
- **Stale documentation.** c3 run 1: OpenRewrite was exact but left the comment `book(practice, client, day, 9:00, 90)` naming a call that no longer exists.
- **Second-run changes.** None were seen. R and c3 run 1 changed nothing on replay. F and M replay was not reached.
- **Not tested.**
  - Task 2 (changeSignature) and task 3 for changeSignature.
  - A repair round for F.
  - Token and round-trip cost.
  - Human review.
  - The reviewer's malformed-caller counterexample.

A fairness caveat: only the M arm got the `callers` list, and that list contained the self-call site F missed. So F's failure is at least partly a discovery gap, and "F plus callers" was never run.

## Where the participants agreed

These are the final (round 5) positions.

- **B-R first, in tooling, starting with `rename`.** All five agree. The JVM pragmatist and the engineer would trial `changeSignature` separately. The other three would ship it now.
- **No agent-written visitors (B-I).** All five agree.
- **Whole-declaration B-0 is not a multi-site path.** All five retreated from it after M scored 0/5.
- **Deterministic binding is a language guarantee.** Every reference in a valid program resolves (all five).
- **No empty success.** Incomplete coverage must be reported with the uncovered spans and must block automatic publish (all five, prompted by c3 run 2).
- **Gate the result, not the input.** A broken caller is repaired inside the same staged transaction, and publish checks that every candidate is accounted for. This came from the reviewer and all five took it up.
- **Comments are kept as tooling trivia.** No dangling-comment parse error (all five).
- **Java overloads need signature addressing in tooling** (all five).
- **Revision 1 needs cross-module calls before any Nome B-R check** (all five, after the reviewer's claim check).

## Open disagreements

1. **Banning overloading.**
   - *For* (Type-safety designer, Minimalist, critic): one address per function. A T-6 address survives task 2's signature change. c2 measured no generation cost.
   - *Against* (JVM pragmatist, engineer, reviewer): deterministic binding is enough. Agents can pick a displayed signature. c1 R spelled all 5 signatures right. The ban's benefit is unmeasured.
   - Two proponents now label the ban as opinion or preference, and the critic still cites c2 as evidence. c2's prompt steered toward distinct names, so neither side has evidence.
2. **Canonical format as a validity rule.**
   - The Minimalist keeps T-5 as a language guarantee because there should be one print form.
   - The others apply T-5 as tooling, so hand-written text is never rejected for its layout.
3. **When to build B-D.**
   - The Type-safety designer and the engineer would trial typed templates now; the `Slot` migration is out of reach of fixed ops.
   - The Minimalist and the critic wait for a third pattern-shaped transformation, since a rule language is a second language to teach.
4. **Repair-lane unit.**
   - Guarded span batches (reviewer, critic, Minimalist's arm (c)) against batched T-6 (engineer, JVM pragmatist as the baseline).
   - For spans: M's 0/5 came from retyping whole bodies.
   - Against spans: NOME-2 found guarded line ranges at 4/10 and node paths at 2/10 (critic's own objection).
5. **Index form.** The Type-safety designer would persist the compiler's output. The JVM pragmatist and the engineer would start with a per-snapshot scan and measure latency first. Nobody has data.
6. **Arguments nobody made, or measured.**
   - Discovery-aided fragments with a repair round, which may close most of the F gap at a lower toolchain cost.
   - Token cost of each arm.
   - Reversibility (see the draft decision).

## Tooling or language guarantee

| Idea | Side | Who | Firmness |
|---|---|---|---|
| Deterministic, total binding in valid programs | Language | All | Firm. Consensus; no measurement needed. |
| Overloading ban for Nome declarations | Language | For: TSD, Min, critic. Against: JVMP, engineer, reviewer. | Weak, split 3 to 3 on opinion |
| Signature addressing / snapshot handles | Tooling | All; for Java `extern` at least | Firm in principle. `extern` resolution does not exist yet. |
| Binding scan / symbol index | Tooling | All | Firm. Form open. |
| `rename`, `changeSignature` with status, preview, atomic apply | Tooling | All | `rename` firm ([E] Java only). `changeSignature` untested. |
| Typed B-D rules | Tooling | TSD, engineer (trial); Min, critic (defer) | Open |
| B-I visitors | Tooling (rejected) | All | Firm |
| Coverage check, FATAL on unresolved spans | Tooling on a language guarantee | All | Firm. Motivated by [E] c3 run 2. |
| Staged repair in the transaction | Tooling | All, from the reviewer | Moderate. Untested. |
| Replay check, before/after tests | Tooling | All | Firm |
| Comment and whitespace trivia | Tooling | All (TSD and Min moved there) | Firm |
| Comments as grammar nodes, dangling = error | Language (dropped) | Nobody by round 5 | Rejected |
| Canonical formatter T-5 | Tooling (4) / language (Min) | Split | Moderate |
| WARNING for comments and strings naming the old symbol | Tooling | TSD; JVMP (flag for human) | Moderate. Untested. |

## Hypotheses

- **H1** [E Java, untested on Nome]: a single binding-attributed `rename` call beats fragment edits for a small model on multi-site renames. Predicted by all five; held at 5/5 vs 0/5.
- **H2** [H] (JVMP, critic): the B-R advantage comes from discovery, not from the op. With a callers list and one repair round, fragments approach B-R. Untested.
- **H3** [H] (reviewer, critic, Min): guarded span batches beat whole-declaration T-6 batches for bespoke migrations, because retyping causes the failures. Motivated by M 0/5. Untested.
- **H4** [H] (TSD, R3): small models keep writing overloads, so a ban moves errors to generation. 0/10 in c2, under a steering prompt.
- **H5** [H] (Min, critic, TSD; R2/R3): signature spelling is a wrong-target risk. 0/5 mistyped, but with a qualified example in the prompt.
- **H6** [H] (TSD, R3): typed B-D rules are checked before any site changes, so they never partially apply. Untested.
- **H7** [H] (critic, R3): a dangling-comment parse error breaks small-model builds. Untested; the position was abandoned.
- **H8** [H] (TSD, R5): a WARNING listing comments and strings that name the old symbol prevents c3 run 3-style regressions. Untested.
- **H9** [H] (Min, TSD): `callers` is cheap because it is the resolver's output. The reviewer says no reusable caller index exists today.
- **H10** [H] (TSD, Min, critic): preview diffs are reviewed faster and more accurately than rules or raw diffs. Untested.

## Corrections

- **Brief.** It lists `RefactoringStatus` as "OK, warning, error, fatal" and calls it JDT. The research says it belongs to Eclipse LTK and has five levels including INFO.
- **Brief.** It cites "Danny Dig's dissertation". The research cited Dig and Johnson 2006 and Dig et al. 2006, not the dissertation.
- **Minimalist, round 2.** It calls the LTK ladder (OK, WARNING, ERROR, FATAL) "unchanged". It omits INFO; the reviewer flagged this.
- **Minimalist, round 2.** "A fragment edit would rewrite `Waitlist.book`, the comment and the log string." In c1 all 5 model fragments left all three untouched. Only the blanket replace in c3 run 3 did.
- **Minimalist, round 2 (accepted turn).** It lists four ops, yet its objection says "five fixed ops". The Type-safety designer and the JVM pragmatist (round 3) attacked five ops including `inline`, which appears only in the rejected attempt.
- **Type-safety designer, rounds 2 and 3, and Minimalist, round 3.** They expect "3 call sites" and a golden set of "the declaration and 3 calls". The fixture has 4 calls, including the self-call (c3 run 1). The missed self-call is exactly what sank F.
- **Type-safety designer, round 3.** It used NOME-2's typed JSON 2/10 as evidence against signature spelling. NOME-2 did not test signature spelling. The citation was withdrawn in round 5.
- **Type-safety designer, round 2.** "Nome's compiler resolves every call anyway." Per the reviewer, revision 1 resolves only module-local calls and has no `extern` resolution or caller index.
- **Critic, round 2.** It credits CoRenameAgent's 2.3× to "structured rename APIs". The research says it was compared against benchmark baselines, with no text-only control.
- **Critic, rounds 2 and 3.** It uses FreshBrew against OpenRewrite. That benchmark measures whole migrations. The 7.0% is overall; 10.1% applies where the LST was built.
- **Critic, round 2.** "gofmt shows canonical formatting avoids the LST cost": the research does not say this.
- **Critic, round 5.** "c2 showed zero generation cost" is stated as evidence. Round 4 itself warns that the task text steered the models.
- **Critic, round 3.** It refers to "3 caller methods". The M listing gave four: the overload, `submit`, `rebook`, `main`.
- **Rounds 3 and 5 (several debaters).** They describe OpenRewrite/JDT misses as "silent". The reviewer correctly noted that the research also reports type-validation failures and incomplete bindings. Round 4 did show one silent case (c3 run 2).
- **Research turn (unverified by me).** It cites a "Tom Ball 2005 account" at `nighthacks.com/jag`. To my knowledge that is James Gosling's blog. The attribution may be wrong; check it before quoting.

## Experiments to run

**X1: the discovery confound.**
- Task: c1 (rename only the 5-argument `book`).
- Arms:
  - (a) F
  - (b) F plus the same `callers` list M got
  - (c) (b) plus one repair round fed with javac errors
  - (d) R
- Setup: gemma4 e4b, n=10 per arm. Runs on the existing Java harness (`check/score_c1.py`, OpenRewrite 8.90.4); nothing new to build.
- Metrics: the c1 pass criterion, plus tokens and round trips.
- Decision rule: if (c) reaches 8/10 or more at no more total tokens than (d), the case for B-R rests on discovery plus the compiler. In that case, ship `callers` plus guarded fragments first and give `rename` its own experiment. If (c) is 5/10 or less, B-R `rename` stands.

**X2: the `Slot` migration with a malformed caller.**
- Task: the reviewer's counterexample (round 3).
- Arms:
  - S: guarded span batch
  - T: batched T-6 declarations
  - D: typed rule plus a repair span
  - F: fragments plus one repair round
- Setup: n=5 per arm. All arms get identical discovery output, including the unresolved span.
- Where it runs: preferably one revision-1 Nome module (records exist). That needs a small Java harness that applies span and declaration batches with hash guards and runs `nome build`. The Java fixture is the fallback.
- Pass: builds, fixture test passes, gold match, `// local time` beside `start`, the 4-argument overload kept, empty replay.
- Decision rule:
  - T at 4/5 or more and tying or beating S: T-6 is the repair surface, and span editing is deferred.
  - S beating T by 2 or more: adopt spans as the repair lane.
  - D below S: drop B-D.
  - F at 4/5 or more: drop B-D, and do not build `changeSignature` ahead of other work.

**X3: overloading at generation, unsteered.**
- Prompt: port the Java `AppointmentService` (two `book` overloads) to Nome, with and without a no-overloading sentence. n=10 each.
- Runs on the `nome` CLI with `score_c2.py`.
- Measure: overload rate, and repair rounds after a "declared twice" diagnostic.
- Decision rule: if at least 3/10 overload without the sentence and the diagnostic is not fixed in one round, the ban has a generation cost and needs a better diagnostic. If 0 to 1/10, the ban's cost stays negligible.

**X4: signature addressing without a crutch.**
- Task: the c1 R arm, with three variants:
  - (a) no qualified example
  - (b) select from a displayed signature list
  - (c) the current prompt
- Also a Nome-style `Booking.book(Int,Int,Date,Time,Int)` on a paper fixture, scored by string match.
- Setup: n=10. Runs on the Java harness.
- Decision rule: (a) at 8/10 or more removes the last argued benefit of the ban, and the overload decision should go to signature handles. (a) at 6/10 or less with (b) at 9/10 or more makes "select, don't type" a protocol rule.

**X5: coverage and the no-empty-success rule.**
- Build first: cross-module calls in the translator, a per-snapshot binding scan, and a prototype `rename` in a Java harness over the Nome AST.
- Test: deterministic tests that reproduce c3 run 2 (a module omitted) and an unresolved caller.
- Pass: FATAL with spans, every time.
- Decision rule: any empty success blocks shipping `rename`.

**X6: the comment and string WARNING.**
- Task: c1, with the WARNING list given to the model after `rename`. n=10.
- Measure: stale comments fixed, protected strings wrongly edited, false-positive warnings.
- Runs on the Java harness.
- Decision rule: if models "fix" the log string (a behavior change) in 2/10 or more, the WARNING goes to humans only (JVMP's variant).

**X7: comment trivia vs grammar attachment.**
- Build first: a `sketch0` lexer variant that keeps comments.
- Task: gemma writes Nome with inline notes, n=10. Count parse failures under the grammar-attached rule against round-trip fidelity under trivia.
- Decision rule: confirms or reopens the rejection of D-G.

**X8: T-5 churn.**
- Build first: a T-5 prototype.
- Run it over `spec/examples`, and over 10 model-written modules from c2 and X3.
- Measure: lines changed on the first publish; a second run must change nothing.
- Decision rule: first-publish churn above about 5% of lines argues against format-on-publish. Apply it to changed syntax only, and keep it out of language validity.

**X9: human review (only if reviewers are available).**
- Seed one wrong target in a preview against a raw diff. The Minimalist's design: 8 reviewers × 6 changes.
- Measure: detection rate and seconds to verdict.
- Without that, the reviewability row stays unmeasured.

## Draft decision

This is for the maintainer to accept. It is not a decision.

1. **Deterministic, total binding in every valid program (language guarantee). Adopt.** Overturned if `extern` Java interop needs a dynamically resolved call.
2. **Ban overloading of Nome declarations (language guarantee). Adopt with experiment (X3, X4).** This is my own reasoning [O], which no participant stated. The spec's silence makes T-6 addresses ambiguous today, so something must be specified. A ban can later be lifted without breaking any program; adding it later would break programs. Overturned if X4(a) reaches 8/10 or more and X3 shows a generation cost.
3. **Signature addressing and snapshot handles for Java `extern` (tooling). Adopt with experiment (X4).** Prefer selecting from displayed signatures over retyping them.
4. **`rename` over binding-attributed references, with status, preview and atomic apply (tooling). Adopt with experiment (X1, X5).** Build it after cross-module calls. Overturned if X1(c) matches it.
5. **`changeSignature` (tooling). Adopt with experiment.** It was never run. Run task 2 on the Java harness against OpenRewrite `ChangeMethodSignature` (or its equivalent) and F plus repair first.
6. **`addField`, `inline` and other fixed ops. Defer.** Delete stays in T-6.
7. **Typed B-D rules (tooling). Defer, with X2 as the trigger.** Adopt a trial if D beats S and F in X2, or when a third pattern-shaped transformation appears (P-29 named arguments is the candidate).
8. **Agent-written visitors (B-I). Reject.**
9. **Whole-declaration T-6 as a multi-site mechanical path. Reject.** Keep T-6 for single-declaration edits. Overturned if X2's T arm reaches 4/5 or more.
10. **Repair lane: guarded spans vs T-6 batches. Adopt with experiment (X2).**
11. **Coverage rule: never an empty success; FATAL with missing inputs and unresolved spans; incomplete coverage told apart from a verified no-op. Adopt.**
12. **Gate the result, not the input; broken callers repaired in the same staged transaction. Adopt with experiment (X2).**
13. **Status ladder in Nome terms (T-1). Adopt.** The levels (LTK's five, or OK/WARNING/FATAL) are still open.
14. **Preview diff before apply. Adopt.** Its reviewability is unmeasured (X9).
15. **Replay check and before/after tests for every op and rule. Adopt.**
16. **Comments and whitespace kept as lexer trivia; ops patch bound spans (tooling). Adopt.** This is a prerequisite for any AST rewrite. Comments inside replaced spans need explicit placement.
17. **Comments as grammar nodes, dangling comment as an error (language). Reject.** Reopen if X7 shows trivia attachment is ambiguous in practice.
18. **T-5 canonical formatter. Adopt as tooling for new or changed syntax. Defer the question of making it a validity rule (X8).**
19. **WARNING listing comments and strings that name the old symbol. Adopt with experiment (X6).**
20. **Symbol index: per-snapshot compiler scan first, persistent index later. Adopt.** Reopen if scan latency limits the X5 prototype.

What would reopen the whole draft: any Nome-side measurement once cross-module calls exist. Every behavioral result here comes from Java and one fixture of five files.

## Cost

Tokens and seconds come from `sessions.json` (one entry per appended turn) plus the judge. Seconds are the sum of per-turn run times, not wall-clock time; turns in a round ran in parallel. The subject-check samples were not timed.

| Runner | Turns | Tokens | Seconds |
|---|---|---|---|
| perplexity/deep-research | 1 | 389,225 | 47 |
| claude/opus (type-safety designer) | 6 (3 re-prompts) | 71,579 | 175 |
| claude/sonnet (minimalist) | 6 (3 re-prompts) | 70,582 | 144 |
| copilot/gpt-6.2-sol (JVM pragmatist) | 3 | not reported (3 Copilot requests) | 52 |
| copilot/gemini-4-neon (model-behavior critic) | 3 | not reported (3 Copilot requests) | 214 |
| codex/default (edit-protocol engineer, reviewer) | 4 | 1,085,472 | 127 |
| local/homelab/gemma4:e4b-it-qat (25 samples) | 1 | not counted | not timed |
| claude/opus (judge) | 1 | 85,554 | 179 |
| **Total** | 25 | **1,702,412** | **938** |

Dollar figures, estimates only:
- Perplexity: 0.04488 USD measured for the report (Agent API usage).
- Claude, Codex and Copilot ran under subscriptions or plan credits, so no per-token price was recorded. Codex counts include re-sent session context on resumed turns (the engineer's round 5 turn alone logged 609,839).
- Local samples and the OpenRewrite runs: no API cost.

Run notes: the research report again had no verdict and passed `check_turn.py` first time. This is the first spike whose round 4 ran a real refactoring engine: OpenRewrite 8.90.4 (`check/rewrite-harness/`, JDK 21; the parser does not run on JDK 27) applied the model's R answers and the c3 tool runs. Subject checks were scored by `check/score_c1.py` (11 unit tests) and `check/score_c2.py` (3 tests). Six Claude turns were re-prompted once for the word limit. The Codex reviewer's code check found an error in the brief (no cross-module calls in revision 1).

## Language spec

Recorded in `spec/NOME-LANGUAGE.md` section 4 (P-36 to P-39, T-22 to T-31) and section 5. Nothing is implemented; revision 1 is unchanged.
