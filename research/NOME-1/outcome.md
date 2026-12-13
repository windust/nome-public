# NOME-1 outcome

Sources read: `research/personas/judge.md`, `research/PROTOCOL.md`, `research/NOME-1/brief.md` and `research/NOME-1/discussion.md` (Rounds 0 to 5). To check claims I also opened `evidence/scores.md`, the prompts `evidence/prompts/c1/B.md`, `c1/K.md` and `c2/Crot.md`, and the c1 and c3 samples (sample K-1 in full, the rest by search). I used the heading layout of `research/NOME-2/outcome.md` but none of its conclusions.

Tags: **[E]** means a subject-check result or a file I checked. **[S]** means a participant cited a source that I did not check. **[H]** means a hypothesis that is testable but untested. **[O]** means an opinion.

## Question

How does a traceable link from a requirement to the symbols that enforce it change an agent's ability to find and change booking behavior? Should Nome make that link explicit, and in what shape? The options are:

- **N:** no link. The requirement is prose and the agent searches.
- **C:** a `// REQ` comment.
- **K:** a compiler-checked link. Proposed forms were a central `requirement` block, a local `enforces` clause and a checked sidecar map. Round 4 tested the local clause.
- **T:** the Type-safety designer's level. A smart constructor (`ValidSlot.of` / `makeValidSlot`) leaves one enforcement site.
- **B:** the Independent reviewer's boundary-trace design. Test-derived traces of where 239, 240 and 241-minute requests diverge.

The other factors are call-graph hops, the number of enforcement sites (including a dead duplicate) and a supplied-target control. The shared task is the change request "at least 15 and at most 180 minutes". The brief asks for a measurement design, a recommendation with the experiments that would confirm or overturn it, and the limits on transfer to the CounselorOffice Java app. Per the brief, this produces hypotheses and experiments, not final decisions.

## Rubric scores

**How to read this table.**
- Scale is 1 (poor) to 5 (strong). "n/t" means not tested.
- All subject-check evidence comes from one run: gemma4:e4b-it-qat, 5 samples per variant, first pass, list-only localization, on a 2-file, ~70-line fixture that was entirely in the prompt.
- No patch was scored and no oracle ran. Differences of 1 to 2 in 5 samples are within noise.
- "K" means the local `enforces` clause as tested. Where the central block or the sidecar differ, the cell says so.

| Rubric item | N (none) | C (comments) | K (checked link) | T (type holds the rule) | B (boundary trace) |
|---|---|---|---|---|---|
| Localization accuracy (exact set) | 3: c1 0/5 exact, but live-site recall 5/5 and every miss was the dead copy [E] | 3: 2/5 exact, recall 5/5, dead copy 3/5 [E] | 3: 1/5 exact, recall 5/5, dead copy 4/5. Incomplete K (Ki) 0/5 exact and still found the unlinked `rebook` 5/5 [E] | 3: 1/5 exact against a one-site true set, dead copy 4/5 [E] | 3: 0/5 exact, recall 5/5, dead copy 5/5. Hand-written report on a different fixture from the one the reviewer proposed [E] |
| Missed live sites (separate count) | 5: 0/5 in c1, c2 and c3, and found `describe` 5/5 [E] | 5: 0/5 [E] | 4: 0/5 in c1. One c3 sample skipped `describe` (1/5) [E] | 5: 0/5 [E] | 5: 0/5 [E] |
| Behavior pass rate | n/t (no oracle) | n/t | n/t | n/t. Its main claim, that the type checker forces callers to change, needs an oracle [H] | n/t |
| Regressions | n/t | n/t | n/t | n/t | n/t |
| Link maintenance | 5: nothing to maintain. A derived call graph cannot rot [O] | 2: unverified strings survive renames [S: ReqToCode]. Rot was not measurable because N was already 5/5 on the dead copy [E] | 3: resolution catches missing or renamed targets. It cannot catch an unrelated target or an omitted site ("target resolves", not "rule verified": JVM pragmatist round 2) [O]. A sidecar adds a second file to every split [H, not run] | 4: one site by construction [O]. Signature churn when introduced [H] | 4: regenerated from tests, so it cannot rot. It sees only paths the tests exercise [O] |
| Agent editability: text edits | 5: no new syntax [O] | 4: familiar comment form [O] | 2: in K arms gemma listed the `requirement` itself as a target (c1 K 3/5, Ki 3/5, c3 2/5). The mangled names (`Booking.fn legacyCheck`) appear only in K and Ki samples (K-3, Ki-1, Ki-5) [E]. A K arm got credit only after two scorer changes (see Errors) | 3: a familiar pattern, but multi-site signature churn [H] | 5: no production syntax [O] |
| Agent editability: tool edits | 4: T-6 whole-declaration replace covers the change. `callers` and `matchesOn` are reads with no new write path [O]. Whether gemma calls them is unmeasured [H] | 3: the comment travels inside a whole-declaration replace, but no tool checks it [O] | 3 local / 2 sidecar: the local clause travels inside the T-6 replace. A sidecar needs two-file hash-guarded transactions [O]. The critic's split-locality prediction was not run | 3: hash-guarded `replace` of `ValidSlot.of`, then the type checker lists callers [O] | 4: edit the test group, regenerate the report [O]. Needs a tracing runner that does not exist yet |
| Cost (tokens, round trips, time) | n/t per arm. Tokens were not recorded per variant | n/t | n/t. Reading the links adds prompt tokens [O] | n/t | n/t. Report size is "comparable" by design (reviewer round 3) [O] |
| Human reviewability | n/t. Depends on the call chain being readable [O] | n/t. The tag shows in the diff [O] | n/t. Local: shown beside the check [O]. Sidecar: kept out of the code diff (JVM pragmatist round 3, Edit-protocol engineer round 3) [O] | n/t [O] | n/t. Kept out of the diff unless attached [O] |
| Small-model reliability (gemma4:e4b) | 3: finds live sites, always lists the dead copy [E] | 3: same, dead copy 3/5 [E] | 2: same recall, plus target-formatting noise from the new syntax [E] | 3: same dead-copy error [E] | 3: same [E] |
| Implementation cost in `nome` | 5 (4 with `callers` / `matchesOn`, which reuse the NOME-14 AST) [O] | 5: no compiler work. A lint would be optional [O] | 3 local (grammar plus resolution). 1 to 2 for the round 2 block with `entries:`, reachability and `reports:` (call-graph and flow analysis) [O] | 4: uses today's types, no language change [O] | 2: a branch-tracing test runner [O] |

## Where the participants agreed

**Who took part.**
- Type-safety designer: Claude Opus.
- Minimalist: Claude Sonnet.
- JVM pragmatist: Copilot, recorded as `gpt-6.2-sol`.
- Model-behavior critic: Copilot, recorded as `gemini-4-neon`.
- Edit-protocol engineer and Independent reviewer: both Codex/default (same runner and model).

That is four model families. This agreement is more independent than one drawn from a single family. It is still correlated: every round-5 position reacted to the same round-4 table from one model on one fixture.

**What they agreed on by round 5.** All five debaters agreed on items 1 to 6.

1. **No link construct in the language now.** The Type-safety designer defers K. The JVM pragmatist and the Edit-protocol engineer withdraw the sidecar as the default pilot. The critic moves to the Minimalist. [O, based on E: live-site recall 54/55 at every level]
2. **Build read-only discovery first.** That means `callers(sym)`, with `matchesOn` per the Minimalist and the Edit-protocol engineer, plus a flag on declarations with no entry-point callers. Proposers: the Type-safety designer as a diagnostic, the Minimalist, the critic and the Edit-protocol engineer as a tool, and the JVM pragmatist as "live vs apparently unused" discovery. [O, aimed at the one error seen: E, 50/55 listed `legacyCheck`]
3. **The next bench must put the code out of view and score patches.** That means a fixture larger than the context, or code retrieved on demand, with an oracle. Everyone said round 4 cannot tell links from derivation, because everything was in the prompt. [O]
4. **Give every arm the same navigation tools.** Otherwise a K win is just a tool win (JVM pragmatist round 3, Edit-protocol engineer round 3, Minimalist round 5). [O]
5. **Count dead targets separately from missed live sites.** Keep message consumers such as `Reasons.describe` in their own inventory, not in enforcement recall. The Type-safety designer counted `describe` as a true site in round 2, but did not contest the separation in round 5. [O]
6. **If links come back, use the local `enforces` form over a central block.** The Type-safety designer moved to it in round 3 and the critic argued for it. The JVM pragmatist and the Edit-protocol engineer keep the sidecar only as a comparison arm. [O, the split-locality test was not run]
7. **Test T separately.** It changes the site count under study (JVM pragmatist round 3, Edit-protocol engineer round 3). The Minimalist withdrew it as a first arm, and the Type-safety designer keeps it for a behavior test. [O]
8. **Java transfer needs a seeded rule.** Seed it in `BookingFormController.validate` and `AppointmentService.book`, plus a dead helper. Exercise both the form and direct service calls. Treat the result as a check of the mechanism, not of the effect size. [O]

## Open disagreements

1. **Authored link vs derived index when the agent cannot see the whole program.**
   - For links: a derived index sees only what it can resolve. A rule enforced by a differently spelled literal (`3 * 60`) or a renamed duplicate is invisible to it, and only an authored link states the intended scope. The Minimalist names this as the strongest objection to their own position in rounds 2, 3 and 5. The JVM pragmatist adds in round 5 that derived traces miss paths the tests never exercise. [O]
   - Against: the only measurement shows zero effect on live sites. Authored links can rot [S]. Two forms of one construct caused drift in NOME-10 [S]. [E for the zero effect; S and O for the rest]
   - Status: untested. Round 4 could not reach the regime where this matters.
2. **Local `enforces` vs a checked sidecar.**
   - For local: the link stays inside the T-6 whole-declaration edit unit and shows in the code diff (critic round 3, Type-safety designer round 3).
   - For the sidecar: it gives a requirement-level inventory with no grammar change (JVM pragmatist and Edit-protocol engineer, rounds 2 and 3).
   - Against the sidecar: it adds a second address space and file kind, which is NOME-10's drift moved out of the grammar (Minimalist round 3). [O]
   - Status: the split prediction (critic round 3, #2) was never run.
3. **Boundary traces (B) vs authored links.**
   - For B: it needs no production syntax, cannot rot, and is the only design aimed at the reviewer's `None`-through-wrapper counterexample, where a checked link to `book` resolves but the real predicate is missed.
   - Against B: the probes already encode where to look in input space. Stateful rules or rarely used entry points may be easier to find from a partial map (the reviewer's own objection).
   - Status: round 4's B arm did not test this (hand-written, wrong fixture).
4. **Reachability as a compile diagnostic vs a clue.**
   - For a diagnostic: "no callers from any entry point" is derived, cannot rot, and supplies the negative statement that positive lists lacked (Type-safety designer round 5).
   - Against a gate: not across Spring dispatch, and a reachable method can still enforce the wrong rule (JVM pragmatist rounds 3 and 5, Edit-protocol engineer round 3).
   - Open sub-question: what a test-only caller means (Type-safety designer check (b)).
5. **Variant-based coverage (`reports: InvalidSlot`).**
   - For: it follows the rejection variant rather than a literal, so a rename does not defeat it (Type-safety designer round 3).
   - Against: shared rejection helpers give false positives, and a check that throws, returns `None` or returns `Conflict` escapes it (reviewer round 3, and the Type-safety designer's own objection). Its supporting prediction failed: `describe` was found without help.
   - Status: open in principle, but no one defended it after round 4.
6. **Gaps no participant argued.**
   - **Whether listing the dead copy is an error at all.** The prompt asks for "every declaration you must change … and no others" [E: prompts/c1/B.md]. `legacyCheck` encodes the old 240-minute rule. A careful engineer might reasonably change or delete it. Participants called the listing "harmless" or a "scoring artifact", but nobody tested whether an explicit instruction ("leave declarations with no callers untouched") removes it. The headline finding, that the dead copy dominates at every level, may be instruction ambiguity rather than a tooling need.
   - **Frontier models.** Only the critic raised them, in the objections of rounds 2, 3 and 5. Nobody proposed running one.
   - **Requirement IDs.** How they are named, versioned and deleted was not discussed.
   - **Unlinked enforcement sites.** The brief's last tool-operation bullet ("a rule is enforced somewhere no link names") got only the variant-coverage answer, which the reviewer's counterexample undercuts.

## Hypotheses

**From the subject checks:**

| # | Hypothesis | Status |
|---|---|---|
| H1 | With the whole program in context, link level (N, C, K, Ki, B, T) does not change live-site recall | Supported by a subject check (54/55, ceiling; one model, n=5) [E] |
| H2 | The dominant localization error is listing the dead duplicate, at every link level | Supported by a subject check (50/55) [E]. Whether it counts as an error depends on the prompt criterion (Open disagreement 6) |
| H3 | An incomplete link makes the agent stop searching (critic, JVM pragmatist, Type-safety designer #3) | Refuted in context (Ki missed `rebook` 0/5) [E]. Untested out of context [H] |
| H4 | Without `reports:`, agents miss the message consumer `describe` | Refuted at this size (N 5/5, K 4/5 found it) [E] |
| H5 | A stale comment is worse than no comment (rot) | Untested: N was already 5/5 on the dead copy and `book` was never renamed |
| H6 | A "no callers from any entry point" warning cuts dead-copy listing to ≤1/5 and keeps recall at 5/5. With a test-only caller it stays ≤2/5 | Untested [H] (Type-safety designer round 5, (a) and (b)) |
| H7 | Out of context with a `callers` tool, K beats N+`callers` by ≥2/5 on exact live sets (Type-safety designer). Or by at most 1/5 (Minimalist) | Untested [H] |
| H8 | A sidecar link fails on a split more often than a local one (<3/5 vs ≥4/5) | Untested [H] (critic round 3, #2, not run) |
| H9 | T helps localization (≥4/5 edit only the type) | Not supported (1/5 exact, 4/5 dead copy) [E]. The behavior claim (callers forced) is untested [H] |
| H10 | Generated boundary traces find the live predicate in the `None`-through-wrapper fixture (≥4/5 exact plus oracle) where a sidecar listing `book` gets ≤2/5 | Untested [H]. The round 4 B arm was a different fixture |
| H11 | New link syntax adds target-formatting noise for small models | Partly supported [E]: the requirement was listed as a target in K arms, and the `fn` name mangling occurs only in K and Ki samples. Its effect on scores was neutralized by the scorer changes |
| H12 | gemma4 calls discovery tools when they are offered | Untested [H] (Minimalist round 3) |
| H13 | Fixture results transfer to the Java app in mechanism, not in effect size | Untested [O/H] |

**From the research:**

| # | Hypothesis | Status |
|---|---|---|
| R1 | Call-graph structure improves localization | Sourced [S: CoSIL, function Top-1 43.3% vs 38.3% without the call graph]. This is SWE-bench issue localization, not requirement links |
| R2 | Explicit requirement links improve change correctness | No source found (research round 1, bottom line) [S] |

## Experiments to run

These are for the NOME-15 bench. Unless stated, each runs gemma4:e4b-it-qat and gemma4:12b (the default local worker) at 5 samples per variant. Add one frontier model where marked.

**E1. Dead-copy instruction control and dead-code diagnostic.** Run this first because it is cheap and prompt-only.
- **Task:** the c1 fixture and the list-only task from round 4.
- **Variants:**
  - N.
  - N plus the instruction "leave declarations that no entry point calls untouched".
  - N plus a simulated warning "`Booking.legacyCheck` has no callers from any entry point".
  - The warning variant again, with `legacyCheck` given a test-only caller.
- **Metric:** dead-copy listing and live-site recall.
- **Pass criteria:**
  - The warning variant reaches ≤1/5 dead copy with recall 5/5.
  - The test-caller variant reaches ≤2/5.
- **What would change the plan:**
  - If the instruction alone gets ≤1/5, the dead-copy finding is prompt ambiguity, and TR-2 drops in priority.
  - If the warning fails, TR-2 is not worth building for this purpose.

**E2. Out-of-context localization with matched tools.** This is the decisive experiment.
- **Fixture:** a Nome fixture larger than 16k tokens, with at least 6 files and at least 20 declarations. It has two live duration checks at 2 or more hops (`schedule → book → validate`, and `rebook` inline), a dead copy, a message consumer, and one literal spelled `3 * 60`. Source is retrieved only through `read(qualifiedName)`, `callers(sym)`, `matchesOn(type)` and text search. Every arm gets the same tools.
- **Variants:**
  - N with no tools beyond `read`.
  - N + `callers`.
  - C.
  - K-local, complete.
  - Ki (one live link missing).
  - K-sidecar.
  - B, generated if a runner exists, otherwise marked hand-written.
- **Metrics:**
  - Exact live set, recall, missed live sites, dead copy, consumer found.
  - Tool-call count and whether `callers` was called at all.
  - Tokens, round trips, wall time.
- **Pass criterion for K:** complete K beats N + `callers` by ≥2/5 on exact live sets on both gemma models, and Ki does not trail N + `callers`.
- **Pass criterion for the Minimalist's position:** that gap is ≤1/5.
- **Frontier model:** add one frontier model to address the critic's generalization objection.
- **What would change the plan:** a K pass reopens TR-5.

**E3. Rot.**
- **Task:** E2's fixture after renaming `validate` to `checkSlot`, with a C tag left behind on the dead copy only.
- **Variants:**
  - C stale.
  - N.
  - K-local renamed through the tool (link moves).
  - K-local renamed by hand (compile error in Nome terms shown to the agent).
- **Metric:** listing the stale target, missing the renamed site.
- **Pass criterion for the rot hypothesis:** C stale ≥3/5 lists the dead copy or omits the renamed site, while N ≤1/5. This needs E2's out-of-context setting so that N is below ceiling.

**E4. Edit plus oracle.** This covers what round 4 skipped. Run it on E2's fixture, or on the seeded Java app until a Nome runner exists.
- **Variants:**
  - Each E2 arm, with targets unsupplied and with targets supplied (the control).
  - Text edits and T-6 tool edits, scored separately.
- **Oracle:**
  - 14 and 181 minutes are rejected and 15 and 180 are accepted, through both `schedule` and `rebook`.
  - Reversed-slot and overlap rejections are preserved.
  - The dead copy is either untouched or deleted, decided before the run.
- **Metrics:** pass rate, regressions, missed sites.
- **Pass criterion:** a link arm counts as helping only if its unsupplied pass rate beats N + `callers` by ≥2/5 while the supplied-target scores stay within 1/5 of each other. That pattern means the gain is in localization, not editing.

**E5. The reviewer's counterexample.**
- **Fixture:** a duration check two calls below `rebook` returns `None`, and `rebook` maps `None` to `InvalidSlot` through a shared helper. Rejection text is neutral, and there is a dead copy.
- **Variants:**
  - A checked sidecar listing `book` only.
  - K plus a simulated variant-coverage warning.
  - A B report generated from real 239/240/241 tests.
- **Prompts:** same caller info and a comparable token budget in every arm.
- **Metric:** exact live set plus oracle pass.
- **Pass criterion:** B ≥4/5 and sidecar ≤2/5, which would mean piloting test-derived traces (TR-10) ahead of any authored link.

**E6. Split maintenance.**
- **Task:** extract the duration check into `checkDuration`, and separately into a forwarding wrapper that keeps the old symbol.
- **Variants:** K-local and K-sidecar, each as text edits and as T-6 tool edits.
- **Metric:** the link is updated validly in the same publish, and the new site is linked.
- **Pass criterion for the critic:** sidecar <3/5 and local ≥4/5. This decides the form if TR-5 reopens.

**E7. T as a behavior design.**
- **Task:** the E4 oracle task.
- **Variants:** `ValidSlot.of` holding the rule, against N with the rule inline in `book` and `rebook`.
- **Metric:** oracle pass and all callers updated.
- **Pass criterion:** T beats N by ≥2/5 on pass rate. Otherwise drop T from Nome guidance.

**E8. Java transfer.**
- **Seeding:** in CounselorOffice at `91f47d5`, seed the duration rule in `BookingFormController.validate` and `AppointmentService.book`, plus a dead helper. Two of five seeded variants spell the limit `3 * 60`.
- **Variants:** none, `// REQ`, and `@Enforces(Requirement.DURATION)` checked by an annotation processor.
- **Tests:** form calls and direct service calls. Rejected requests must neither save nor audit.
- **Metric:** same as E2 and E4.
- **Pass criterion:** the direction of the E2 and E4 result reproduces, whatever its size. A reversal means the fixture result does not transfer.

**E9. Reviewability.**
- **Task:** human reviewers get diffs under four conditions: no link, a local `enforces`, a sidecar plus code diff, and the code diff with `trace` output attached. They identify the requirement touched and spot an omitted link without running a command.
- **Metric:** accuracy and time.
- **Pass criterion:** any condition beats "no link" on identification by ≥20 percentage points. This informs only the form, not whether to add links.

## Draft decision

**Status: provisional.** It rests on one 4B model, list-only, with everything in context.

1. **Do not add a link construct (K in any form) or a `// REQ` convention to Nome now.** [E: no measurable effect on live-site recall; O: cost and rot]
   - Tool edits: nothing to address.
   - Reopen if E2 shows K ≥2/5 over N + `callers` on both models, or E4 shows a pass-rate gain, or E3 shows rot penalizes C but not K.
2. **NOME-15 builds read-only discovery first.** These are `callers(sym)` and `matchesOn(type)` (variant consumers, for example who switches on `InvalidSlot`), addressed by qualified name on the T-6 baseline. Each result is flagged as reachable from an entry point, test-only, or uncalled.
   - Tool edits: none. These are reads with no write path.
   - Trace output must separate derived candidates from any declared links.
   - Reopen if E2 shows gemma does not call the tools (H12). Discovery would then have to arrive through diagnostics.
3. **Dead-declaration warning ("no callers from any entry point"): pending E1.** Make it a warning, not an error or release gate.
4. **If links reopen, the local `enforces` clause is the default form.** It is carried inside the whole-declaration replace, dropped by `delete`, and rewritten by a tool rename, and a manual rename gives a Nome-worded resolution error. [O; E6 decides]
5. **Message consumers (`describe`) form a separate inventory from enforcement sites.** [O, agreed]
6. **The bench order:** E1, E2 with E3, E4, then E5 and E6. E7 to E9 when a runner and reviewers are available.

## Errors and deviations in the transcript

1. **Round 4 host change.** The laptop endpoint required by the brief and the runbook was unreachable. The checks ran on the orchestrator's machine (endpoint `local`) with the same model tag and `num_ctx` 16384. The change is disclosed, and the effect is probably small, but hardware and runtime differ.
2. **Scorer changes after the first read.** Two changes, both disclosed:
   - `Booking.fn legacyCheck` was normalized to `Booking.legacyCheck`.
   - Naming the requirement was moved out of "extra names".

   I checked the samples: both patterns occur only in K and Ki arms (the `fn` forms in c1 K-3, Ki-1 and Ki-5). Both post-hoc changes therefore helped the K arms. Without them, K and Ki would score lower on exactness. This strengthens, not weakens, the "no measured benefit for K" reading.
3. **Predictions not tested as stated.**
   - The Type-safety designer's rot prediction ran without the rename.
   - The JVM pragmatist's and Edit-protocol engineer's sidecar predictions ran on local `enforces`.
   - The critic's split prediction (#2) was not run.
   - The reviewer's B ran on the c1 fixture, not the `None`-through-wrapper fixture, and the report was hand-written. The B prompt nevertheless tells the model the report "is generated from tests, not written by hand" [E: `prompts/c1/B.md`].
   - The supplied-target control was not run. Patches, oracle, regressions, cost, text versus tool edits and reviewability were not scored.
4. **A prediction that held for the wrong reason.** The Edit-protocol engineer's "incomplete K ≤2/5 exact" held numerically (0/5) because of the dead copy, not omission. The engineer said so in round 5. Round 4 did not score this prediction.
5. **The fixture differs from the brief's table.** Round 4 added `validate` and an inline `rebook` check, and changed the `describe` text between checks: "invalid slot" in c1 and "at most 4 hours" in c3. The brief permits such variants. Cross-check comparisons (c1 vs c3) are not matched.
6. **The exactness criterion counted the dead copy as an error** under an instruction that does not say whether dead code should change (Open disagreement 6).
7. **Transcript notes sit above the turn they describe** (the known `append_turn.py` issue). Examples:
   - "re-prompted: over word limit (642 > 600)" sits under the research turn but refers to the Type-safety designer's round 2.
   - "Codex session tokens …" sits under the critic's round 5 but refers to the Edit-protocol engineer.

   This is easy to misread.
8. **Copilot turns carry no token counts.** Round 0 records the models as `gpt-6.2-sol` and `gemini-4-neon`. I did not verify those labels.
9. **Research round.**
   - It used the `perplexity_ask` fallback.
   - Sources 2, 3, 4 and 10 in its list are never cited in the text.
   - No source measures the effect of requirement links on agents.
   - The Type-safety designer's round 5 cites a new Rust lint URL that the research did not include.

   I checked none of these sources [S].

## Items touching the language or its tooling

| ID | Item | Tool edit and addressing | Status |
|---|---|---|---|
| TR-1 | `callers(sym)` read tool with entry-point reachability flags (reachable / test-only / uncalled) | Read by qualified name. No write path | Proposed |
| TR-2 | Dead-declaration warning, "no callers from any entry point", worded in Nome terms | Diagnostic only. A warning, not a gate | Proposed, pending E1 |
| TR-3 | `matchesOn(type)` / variant-consumer query (a separate inventory from enforcement sites) | Read | Proposed |
| TR-4 | `trace(id)` / `whoEnforces(sym)` output that separates declared links from derived candidates | Read. Meaningful only if TR-5 or TR-7 exists | Deferred |
| TR-5 | Local `requirement` declaration plus an `enforces <req>` clause, with a resolution check | Carried in the T-6 whole-declaration replace, dropped with `delete`, rewritten by a tool rename. A manual rename gives a dangling-link error. Behavior on split is open | Deferred (E2, E3, E6) |
| TR-6 | Central `requirement` block with `entries:` / `enforcedBy:` / `reports:` and a reachability check | A two-site edit per new site | Rejected (withdrawn by its author, rounds 3 and 5) |
| TR-7 | Checked sidecar requirement map (`requirements[id]/sites[sym]`) | Whole-record hash-guarded replace, atomic publish with source | Deferred (bench arm only) |
| TR-8 | `// REQ` comment convention (C) | None checked | Rejected as a supported convention (two-form drift, rot). Kept as a bench arm |
| TR-9 | Variant-coverage warning ("reports InvalidSlot but no requirement names it") | Diagnostic | Rejected for now (its prediction failed. Counterexample: `None` via a shared helper) |
| TR-10 | Test-derived boundary-trace report (B) | Tests are edited as a group, the report is regenerated | Deferred (E5) |
| TR-11 | Smart-constructor guidance (T: `ValidSlot.of`) as a library or idiom convention, not syntax | `replace` of the constructor, the type checker lists callers | Deferred (E7) |
| TR-12 | Java `@Enforces` annotation plus processor for the transfer arm | Not applicable to Nome | Deferred (E8) |

## Orchestrator corrections after judgment

A Round 6 correction turn was appended to `discussion.md`:
- The c1/B prompt told the subject model the trace report was "generated from tests"; the orchestrator wrote it by hand (see Errors, item 3).
- Sample c1 K-2 also uses the `Booking.fn.validate` form, so the `fn` forms are in K-2, K-3, Ki-1 and Ki-5. The conclusion in Errors, item 2 is unchanged.

## Token limits

No participant ran out of tokens or context in this run.
- All 55 subject samples came back complete; none was flagged `truncated` at `num_ctx` 16384. The prompts are about 1,000 tokens.
- Every Copilot, Codex and Claude call returned a full turn. The three re-prompts (Type-safety designer round 2, Minimalist rounds 2 and 5) were for the 600-word turn limit, and the critic's round 3 re-prompt was for a missing header; none was a truncation.
- The one growing context is the edit-protocol engineer's resumed Codex session: 43k tokens after round 2, 103k after round 3, 330k after round 5, because each turn re-reads the transcript. It finished without hitting a limit. If a later spike's Codex session nears its context window, start a fresh session for that debater (the prompt names the whole discussion, so nothing is lost) and record the new id in `sessions.json`.

## Cost

Token counts are as each runner reported them. Claude sub-agent counts are context tokens, not billed tokens. Codex counts include cached context on each resumed turn. Copilot bills AI credits per call and the runner reports no token count.

| Runner / model | Tokens | Wall time | Notes |
|---|---|---|---|
| Claude Opus (Type-safety designer, rounds 2, 3, 5) | 106,376 | 2 min | Round 2 re-prompted for length |
| Claude Sonnet (Minimalist, rounds 2, 3, 5) | 101,386 | 2 min | Rounds 2 and 5 re-prompted for length |
| Codex (Edit-protocol engineer, rounds 2, 3, 5) | 330,211 | 1 min | One resumed session |
| Codex (Independent reviewer, round 3) | 113,317 | 0.5 min | |
| Copilot `gpt-6.2-sol` (JVM pragmatist, 3 calls) | n/a | 1 min | AI credits; not reported by the runner |
| Copilot `gemini-4-neon` (Model-behavior critic, 4 calls) | n/a | 5 min | Round 3 re-prompted for a missing header |
| Perplexity relay (Haiku; `perplexity_ask` fallback) | 22,947 | 1.5 min | Deep research timed out again |
| gemma4:e4b-it-qat (local) | n/a | 7 min | 55 samples, unmetered; ran after a 13-minute wait for the GPU |
| Claude Opus (judge) | 75,608 | 3 min | |
| **Total** | **≈ 750,000** | **≈ 23 min of runner time** | Under the 2,000,000 soft stop |

- The orchestrator session's own tokens are not counted. That includes the scorer and prompt builder (`research/NOME-1/check/`, 17 tests).
- **Dollar estimate (estimate only):** the Copilot calls cost roughly $0.07 to $0.30 each, about $1 to $2 in total, based on GitHub's published per-token prices and the measured ~24k-token CLI overhead per call. No estimate is given for Claude, Codex or Perplexity, because this account's prices are not available here.
