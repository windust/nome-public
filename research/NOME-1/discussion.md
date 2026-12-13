
## Round 0 · Orchestrator · claude/brief

Real discussion for NOME-1 (S01: spec-to-code distance). The question, the factors to vary (explicit symbol links at three levels, call-graph hops, number of enforcement sites, and a supplied-target control), the shared booking rules and change request, the rubric, the real-app check on CounselorOffice, and the evidence carried over from NOME-10 and NOME-2 are in [brief.md](brief.md) [Evidence: research/NOME-1/brief.md] [Evidence: NOME-1]. First run with the JVM pragmatist on `gpt-6.2-sol` and the model-behavior critic on `gemini-4-neon`, both through the Copilot CLI.

> Relay agent tokens only. Deep research timed out; the relay used the perplexity_ask fallback.

## Round 1 · Researcher · perplexity/ask-fallback

SOURCE: perplexity_ask fallback (deep research failed: The operation timed out.)

Traceability can help an agent find the right code, but only when the links are current, precise, and cover every enforcement site. The evidence below is uneven: recent studies measure code localization and downstream repair, while direct experiments comparing requirement-to-code links against no links, and compiler-checked requirement annotations against comments, are scarce in the available sources.

**Facts from primary sources**

1. **Localization is a substantial bottleneck.** CoSIL reports 61.3% Top-1 file accuracy and 43.3% Top-1 function accuracy on SWE-bench Lite; on Verified, its reported Top-1 is 44.6% at function level. In an ablation, removing its module call graph reduced Lite function Top-1 from 43.3% to 38.3%; removing iterative search reduced it to 32.0%.[Evidence: https://arxiv.org/html/2503.22424v3]

2. **Different localizers trade off precision and coverage.** On SWE-bench Verified, a 2026 comparison using Qwen2.5-32B reports function-level recall of 55.38% for CoSIL, 46.79% for LocAgent, 40.97% for Agentless, and 39.14% for OrcaLoca. These are recall figures, not the share of issues for which every required function was found.[Evidence: https://aclanthology.org/2026.emnlp-main.1363.pdf]

3. **Finding more locations does not guarantee a correct repair.** In the CoSIL study's shared Agentless repair pipeline, CoSIL's localization produced 21.67% resolved on SWE-bench Lite, versus Agentless's 17.33%; on Verified, the corresponding results were 30.0% and 27.4%. These results suggest localization can affect resolution, but they do not isolate requirement trace links as the cause.[Evidence: https://arxiv.org/html/2503.22424v3]

4. **Multi-file changes expose missed-site risk.** A 2026 study of 105 multi-file issues found pooled source-file F1 of 0.199 for a model alone and 0.677 for a coordinator that could explore via a REPL. The strongest published localizer in that experiment, LocAgent, scored 0.586 at its selected cutoff. The authors also report that new test files and narrative documentation were often missed.[Evidence: https://arxiv.org/html/2606.11976v2] This is evidence about multi-file localization, not specifically multi-hunk patches or call-graph-distance decay.

5. **Explicit traces can be recovered, but measured results are not requirement-to-code agent outcomes.** TVR, evaluated on automotive requirement pairs, reports 98.87% accuracy validating existing stakeholder-to-system-requirement links and 85.50% correctness for recovering missing links. Its evaluation is not code-symbol trace recovery, and it does not test whether an agent makes better code changes when given the links.[Evidence: https://arxiv.org/html/2504.15427v1]

6. **Stale or misleading links are a recognized risk, but quantified cost is not established by the retrieved evidence.** ReqToCode argues that external traces can degrade as requirements, code, and tests evolve; it also characterizes comment/annotation links as unverified strings that can remain after an identifier changes or disappears. The paper describes these risks, but the available summary supplies no measured repair-time or correctness penalty attributable to stale links.[Evidence: https://arxiv.org/html/2603.13999]

7. **Compiler-checked contracts are different from traceability tags.** The sources retrieved do not provide a post-2023 controlled measurement comparing Dafny, SPARK/Ada, JML, or similar verified contracts against comments for keeping requirement-to-code links accurate. A contract can make a specified property machine-checkable; that alone does not establish that the contract fully captures the stakeholder requirement or identifies every code location enforcing it.

8. **Scattered enforcement and clones remain an evidence gap here.** No retrieved primary result directly quantifies how duplicated business-rule enforcement or clones change human or LLM change completeness. The multi-file study does show that required changes may span files that are not statically coupled and that localization can miss ancillary files.[Evidence: https://arxiv.org/html/2606.11976v2]

9. **Oracle localization can provide a useful upper-bound comparison, but results are benchmark-specific.** SWE-Explore reports 59.7% resolve rate with Oracle regions versus 50.0% for Mini-SWE-Agent on its restricted-context benchmark (GPT-5.4 patcher, top five regions). This is a 9.7 percentage-point gap; it is not a controlled SWE-bench-wide estimate of the benefit of exact symbol locations.[Evidence: https://arxiv.org/html/2606.07297]

**Bottom line:** Precise, comprehensive requirement-to-symbol links are a plausible way to reduce search and missed-site errors, especially for multi-location changes. But the retrieved measurements do **not** establish the causal effect of explicit requirement links on LLM agents' change correctness. Existing evidence instead shows that localization is imperfect, broader exploration can improve multi-file coverage, and higher localization scores do not automatically translate into complete or correct repairs.

**Primary sources**

[Evidence: https://arxiv.org/html/2503.22424v3] CoSIL, *Issue Localization via LLM-Driven Iterative Code Graph Searching*: https://arxiv.org/html/2503.22424v3
[Evidence: https://arxiv.org/html/2606.07297] *SWE-Explore: Benchmarking How Coding Agents Explore Repositories*: https://arxiv.org/html/2606.07297
[Evidence: https://arxiv.org/html/2606.11976v2] *Exploration Structure in LLM Agents for Multi-File Change Localization*: https://arxiv.org/html/2606.11976v2
[Evidence: https://aclanthology.org/2026.emnlp-main.1363.pdf] *Action-Aware Reinforcement Learning for Repository-Level Code Localization Agents*: https://aclanthology.org/2026.emnlp-main.1363.pdf
[Evidence: https://arxiv.org/html/2504.15427v1] *TVR: Automotive System Requirement Traceability Validation and Recovery Through Retrieval-Augmented Generation*: https://arxiv.org/html/2504.15427v1
[Evidence: https://arxiv.org/html/2603.13999] *ReqToCode: Embedding Requirements Traceability as a Structural Property of Code*: https://arxiv.org/html/2603.13999

### Sources
1. https://arxiv.org/html/2503.22424v3
2. https://arxiv.org/html/2512.20957v6
3. https://neurips.cc/media/neurips-2026/Slides/155386.pdf
4. https://dl.acm.org/doi/full/10.1145/3744916.3773137
5. https://arxiv.org/html/2606.07297
6. https://arxiv.org/html/2606.11976v2
7. https://aclanthology.org/2026.emnlp-main.1363.pdf
8. https://arxiv.org/html/2504.15427v1
9. https://arxiv.org/html/2603.13999
10. https://ar5iv.labs.arxiv.org/html/2603.17829

> re-prompted: over word limit (642 > 600)

## Round 2 · Type-safety designer · claude/opus

**Position:** pick level K, but the link must be a resolved symbol reference with semantic checks. If the compiler only checks that the named symbol exists, the link can still lie. [Opinion]

**1. The fixture shows why existence is not enough.** `legacyCheck` exists and enforces R1, but nothing calls it [Evidence: research/NOME-2/check/fixture/booking.nome]. A link to it would pass an existence check. I propose that a requirement declare its entry points, and that the compiler check that each enforcing site is reachable from them:

```
requirement booking.duration {
  entries: Booking.schedule, Booking.rebook
  enforcedBy: Booking.book
  reports: Reasons.InvalidSlot
}
```

Diagnostics would read: "`Booking.legacyCheck` is not reachable from `schedule` or `rebook`", "`Booking.boook` does not exist", and "booking.duration loses its only enforcing site". Renames go through the symbol table, so links do not rot. Comments (C) get none of this. [Hypothesis]

**2. `reports:` catches a missed site.** `Reasons.describe` says "slot end must be after its start" [Evidence: research/NOME-2/check/fixture/reasons.nome], which becomes wrong for a too-short slot. Grepping for 240 never reaches it. Following the variant does: `trace` returns `book` plus every `switch` on `InvalidSlot`. Score the true site set both with and without `describe`. [Hypothesis]

**3. Add level T (types).** A smart constructor `ValidSlot.of(slot): Result<ValidSlot, Reason>`, with `book` taking a `ValidSlot`, leaves one enforcement site, and the type checker marks every caller. That removes missed sites instead of indexing them. Links remain for stateful rules such as R3. [Opinion]

**Tool operations** (on the T-6 baseline):
- `read requirement:booking.duration` returns the requirement's links.
- `whoEnforces Booking.book` returns the requirements that name `book`.
- Adding a site is a hash-guarded `replace` of the requirement.
- Splitting `book` fails to compile until the link moves.
- Unlinked duplicates can only be found by a heuristic lint, for example repeated `240` literals. [Hypothesis]

**Measurement design.** Cross:
- link levels {N, C, K, T};
- hops {1, 2 with a `validate` step};
- sites {1, 2 with `rebook` also checking, plus a dead duplicate};
- the supplied-target control.

Run gemma4:e4b with 5 samples per cell. Score recall and precision against {`book`, `describe`, plus seeded sites}, the oracle, and regressions. The key cell is **rot**: rename `book` to `reserve` and leave C's comment on `legacyCheck`. [Hypothesis]

**Predictions:**
- (a) On a fresh fixture, C and K differ by at most 1 of 5 in recall. [Hypothesis]
- (b) Under rot, at least 3 of 5 C samples edit `legacyCheck`. K cannot reach that state. [Hypothesis]
- (c) Without `reports:`, at most 1 of 5 samples at any level touch `describe`. [Hypothesis]

**Java transfer.** Seed a duration rule in `BookingFormController.validate` and `AppointmentService.book`, plus a dead helper. Compare `@Enforces(Requirement.DURATION)`, checked by an annotation processor, against `// REQ` comments. [Opinion]

**Strongest objection to my position:** the `requirement` block is unfamiliar syntax, and gemma-class models may garble `enforcedBy`. That turns link upkeep into compile-repair rounds that may cost more than a stale comment does, and prediction (a) may show that K buys nothing at read time.

> 1 Copilot call; the runner reports no token count.

## Round 2 · JVM pragmatist · copilot/gpt-6.2-sol

[Opinion] Start with a checked trace map in tooling, not an `enforces` clause. Prefer one named validator called by both booking paths in production, but keep the duplicate-site variants in the experiment. A reviewer should be able to follow `schedule` and `rebook` in a plain diff without running `trace`. My blind spot: I trust familiar Java call structure more than I should; agents may navigate a symbol index more reliably than either of us reads the call chain.

[Evidence: https://arxiv.org/html/2503.22424v3] In CoSIL’s ablation, removing the module call graph dropped function Top-1 on SWE-bench Lite from 43.3% to 38.3%. [Evidence: research/NOME-1/discussion.md] Round 1 gives no controlled evidence that checked requirement links beat comments.

[Opinion] For K, pilot a versioned map from requirement IDs to qualified declarations, checked by `nome` in CI without changing the language grammar. Use `trace(id)` and `whoEnforces(symbol)` for lookup in both directions. Address each map entry by requirement ID and edit it as a whole with a hash guard. Insert a site with its declaration; on rename, rewrite its references atomically; on split, explicitly replace the old target with the new targets; on deletion, explicitly remove the corresponding links in the same transaction. Report missing targets in Nome terms, naming both the requirement and symbol. Say “target resolves,” not “rule verified”: a live but unrelated target or an omitted site can still pass that check.

[Opinion] Run matched N/C/K trials across 0/1/2+ hops and single, duplicated, and dead-site variants, with a supplied-target control. Collect targets before editing; score precision, recall and missed live sites, and count dead targets separately. Then score behavior and regressions with the same oracle, reporting text and tool edits separately. Record tokens, round trips and elapsed time including discovery, plus rename/split maintenance and whether reviewers can identify the requirement from the diff alone.

[Hypothesis] For the 15–180-minute change at two live sites two hops away, gemma4 will name exactly both sites in at least 4/5 K samples, versus at most 3/5 each for N and C. That is a screening threshold, not adoption evidence. [Opinion] If K does not beat C on behavior or maintenance in broader runs, keep comments. For Java transfer, seed equivalent duration checks in controller and service; exercise both form and direct service calls, verifying that rejected requests neither save nor audit.

**Strongest objection to my position:** [Hypothesis] A checked map may look authoritative enough that agents stop searching and miss an unlisted live check more often than with plain comments.

> re-prompted: over word limit (720 > 600)

## Round 2 · Minimalist · claude/sonnet

**Position.** Nome should not add a link construct yet. First build a read-only `nome trace`/`callers` discovery tool on the AST the toolchain already parses. If links come later, add one checked form (K) and no comment form (C) beside it. [Opinion]

**Why not links first.** Localization is a bottleneck, and call-graph search helps: removing CoSIL's module call graph cut function Top-1 from 43.3% to 38.3% [Evidence: https://arxiv.org/html/2503.22424v3]. That supports a derived index, not an authored link. The compiler computes a call graph, so it cannot go stale. An authored link can: ReqToCode describes comment links as unverified strings that survive renames [Evidence: https://arxiv.org/html/2603.13999]. The retrieved sources measure neither a stale-link penalty nor a benefit from explicit links [Evidence: research/NOME-1/discussion.md, Round 1, items 6 and 8]. So the case for a construct is unproven, and each one costs grammar, compiler, docs and an agent's choice between forms. NOME-10 found that mixing two forms of one construct caused drift [Evidence: research/NOME-10/outcome.md]. Offering both C and K would repeat that.

**Fixture weakness.** R1 has a dead duplicate, `legacyCheck`. A link there misleads, and a link on the live site helps only if someone added it. A link set cannot say it is complete. K's real gain is that a missing symbol becomes a compile error. [Opinion]

**Arms I would run.**
- N with `callers(sym)` and `matchesOn(type)`.
- N without tools, the baseline for the NOME-2 gap.
- C and K, only after the N-with-tools arm is scored.
- Supplied-target control, to split localization from editing errors.

**Prediction.** On gemma4:e4b, with the change request on the fixture, N arm and no tools: fewer than 4 of 5 samples name `book` as the only edit site, or at least 1 of 5 touches `legacyCheck`. [Hypothesis] K links will raise recall on R2 but not on the R1 dead duplicate, because a link says nothing about what it omits. [Hypothesis]

**Tool operations.**
- Text edits: no new syntax, so no new failure mode. `nome trace booking.max-length` returns sites found by name and by literal match on `240`.
- Tool edits: NOME-2's whole-declaration replace by qualified name already covers changes. `callers` and `matchesOn` are reads, so they add no write path.
- If K is added, `enforces booking.max-length` is one line inside a replace. A dangling link after a rename is a compile error in Nome terms. Deleting a site deletes its link in the same atomic publish. [Opinion]

**Reviewability.** A visible `enforces` line helps a human reviewer. `nome trace` output attached to the diff gives most of that with no language change. [Opinion]

**Java seeding.** `91f47d5` has no multi-site rule [Evidence: research/NOME-1/brief.md]. I would seed the duration limit in `BookingFormController.validate` and `AppointmentService.book`, plus a dead copy in an unused helper. Fixture results would transfer for the localization mechanism, not the effect size. [Opinion]

**Blind spot.** "No new syntax" is not "easy to use correctly". If the N-with-tools arm misses unlinked sites, K earns its place.

**Strongest objection to my position:** a discovery tool finds only what its index can see, so a rule enforced by a literal or a differently named duplicate is invisible to `callers`, and only an authored, checked link states the requirement's intended scope.

> 1 Copilot call; the runner reports no token count.

## Round 2 · Model-behavior critic · copilot/gemini-4-neon

Localization is a real bottleneck: CoSIL hits 43.3% Top-1 function accuracy on SWE-bench Lite [Evidence: https://arxiv.org/html/2503.22424v3], and multi-file localization without tools scores 0.199 F1 [Evidence: https://arxiv.org/html/2606.11976v2]. Yet oracle regions add only 9.7 points to resolve rate on SWE-Explore [Evidence: https://arxiv.org/html/2606.07297]: links fix targeting, not editing [Opinion].

### Position against the rubric

I favor **local checked links (`enforces` on each declaration, K-local)** only if small models emit them reliably; otherwise use **comments (C) indexed by tooling**, not centralized `requirement` manifests (K-central) [Opinion].

- **Locality & small models:** In `booking.nome`, `book` sits one hop from `schedule`/`rebook` beside dead `legacyCheck` [Evidence: research/NOME-2/check/fixture/booking.nome]. Putting `enforces Booking.MaxLength` on `book` keeps the link inside NOME-2's whole-declaration edit unit (S) [Evidence: research/NOME-2/outcome.md]. Distant manifests require two-site updates that small models drop [Hypothesis].
- **Link rot & false completeness:** Compiler checks verify symbol existence, not semantic coverage [Opinion]. Comment strings rot [Evidence: https://arxiv.org/html/2603.13999], and an incomplete K-local link—tagging `book` while missing a duplicate in `rebook`—makes models stop searching early, hurting recall more than N [Hypothesis].
- **Editability, cost & review:** For **text edits**, C wins on training priors and zero grammar overhead [Opinion]. For **tool edits**, K-local wins: one `trace(req)` replaces multi-turn grep, cutting tokens and hops [Hypothesis]. Human diffs show the requirement beside the check, and parsing one header clause is cheap in `nome` [Opinion].

### Tool operations (on NOME-2 S)

- `trace(reqId)` returns `[(decl, hash)]`; `whoEnforces(decl)` returns its `reqId`s [Opinion].
- `replace Booking.book@h` updates code and `enforces` atomically; `delete` drops both; `rename` preserves `enforces` [Opinion].
- Compiler errors on unknown `reqId` and warns on zero-enforcer requirements; unlinked sites stay statically invisible [Opinion].

### Measurement design, limitations & subject check

Vary link level (N, C, K-local, K-central, plus **incomplete K-local**) × hops (0, 1, 2 via `validate`) × sites (1, 2 active in `book`+`rebook`, plus dead `legacyCheck`) + supplied-target control, scoring precision, recall, missed sites, pass rate, regressions, tokens, and round trips [Evidence: research/NOME-1/brief.md] [Opinion]. Seed CounselorOffice Java with the 15–180 minute rule in both `BookingFormController.validate` and `AppointmentService.book`; two-file Nome gains may overstate Java transfer where DI and framework layers add search noise [Hypothesis].

**Subject-check prediction (`laptop/gemma4:e4b-it-qat`, 5 samples/variant):** On the 15–180 minute change with active sites in `book` and `rebook` plus dead `legacyCheck`, N misses a site or edits `legacyCheck` in >=3/5 samples; complete K-local hits 5/5 exact targets; incomplete K-local (only `book` linked) misses `rebook` in >=4/5 samples [Hypothesis].

**Strongest objection to my position:** Optimizing for gemma4's stopping-early failure and current comment priors undervalues how compiler-checked links help frontier models and human auditors over later edits, and small-model link-trust failures may not generalize [Opinion].

## Round 2 · Edit-protocol engineer · codex/default

[Opinion] Prototype checked links in a versioned sidecar before adding a language construct. Give `booking.duration` one record listing qualified enforcement symbols. Show both that record and nearby code in review. Keep comments as the comparison arm. A sidecar may make a code-only diff harder to review, so measure whether reviewers can identify the affected requirement and spot a missing link.

[Opinion] Address a record as `requirements[booking.duration]` and an edge as `requirements[booking.duration]/sites[Booking.book]`. Use `trace(id)` and `whoEnforces(symbol)` for discovery and `read(path)` for inspection. Insert records and edges by key, replace an edge on retarget, delete edges with their sites, and rename requirement IDs by key. A symbol rename rewrites incoming edges. A split supplies replacement edges explicitly. Validate the canonicalized source and sidecar together under hash guards, then publish atomically.

[Opinion] Reject a dangling edge before publish with a Nome diagnostic naming the requirement and unresolved symbol. A rename through the tool updates the edge automatically. A manual rename that leaves it dangling gets the same diagnostic. Treat links to unrelated but existing symbols and unlisted enforcement sites as coverage failures in seeded tests. Keep the index’s claims limited to declared links and resolution status.

[Evidence: research/NOME-1/brief.md] NOME-2 supplied the target inventory, so its qualified-name editing result leaves discovery unmeasured.

[Hypothesis] Give each subject model, including gemma4, five matched attempts per cell at the 15–180 minute change. Cross N/C/K with 0/1/2+ hops and single versus multiple live sites, adding a dead duplicate as a distractor. Repeat with targets supplied and score text and tool edits separately. I predict K will yield more exact live-site sets than C at two or more hops with multiple live sites. Any missed live site or selected dead site fails that check. Record precision, recall, missed sites, oracle passes, regressions, tokens, round trips and elapsed time, including trace reads.

[Opinion] Exercise rename, delete, split and new-site changes separately. Count implementation effort for resolution, indexing and atomic edits. Seed the Java duration rule at the controller and service, then repeat the matched task. Treat Java results as a transfer check because its call paths and editing tools differ. Drop K if comments match its behavior pass rate and reviewability at lower total cost.

**Strongest objection to my position:** [Opinion] My tooling bias can turn a useful lookup into a protocol small models struggle to call. The sidecar earns its upkeep only if measured gains survive stale links and actual tool use.

## Round 3 · Type-safety designer · claude/opus

**Where I move.** The Model-behavior critic (round 2) is right about locality. My central `requirement` block puts the link outside the declaration, so a T-6 whole-declaration replace of `book` cannot carry it. That makes every new site a two-site edit. [Opinion] I now propose that the requirement declare only its entry points and the variant it reports, and that `enforces booking.duration` sit on each enforcing declaration. [Opinion]

**To the Minimalist and the JVM pragmatist (round 2).** I agree that a derived index cannot go stale. Reachability is derived: `callers(legacyCheck)` is empty [Evidence: research/NOME-2/check/fixture/booking.nome]. My check is that index turned into a compile-time obligation, not a competitor to it. [Opinion] A sidecar map (pragmatist, edit-protocol engineer) checks resolution, and the pragmatist admits that "target resolves" is all it can claim. [Evidence: research/NOME-1/discussion.md, Round 2] An `enforces` clause gets the same resolution check, stays visible in the code diff, and needs no second file inside the atomic publish. [Opinion]

**To the shared objection: incomplete links stop the search.** The critic and the pragmatist both raise it, and it is the strongest point against K. The type system can narrow it. Every expression that builds `Rejected(reason = InvalidSlot)` in a declaration reachable from the entries, but carries no `enforces`, gets a warning: "`Booking.rebook` reports InvalidSlot but no requirement names it." Because the coverage check follows the variant rather than the literal, a rename does not defeat it the way it defeats grepping for `240`. [Hypothesis] It also reaches `Reasons.describe`, whose `InvalidSlot` text becomes wrong after the change [Evidence: research/NOME-2/check/fixture/reasons.nome].

**Level T needs an arm.** Nobody engaged with it. A `ValidSlot` smart constructor reduces R1 and R2 to one site by construction, which beats indexing duplicates. [Opinion]

**Predictions for gemma4:e4b, 5 samples per variant. Task: list the qualified declarations to change for the 15–180 change.**

1. **Rot.** `book` is renamed `reserve`, and the C comment `// REQ booking.duration` survives only on `legacyCheck`. At least 3/5 C samples list `legacyCheck` or omit `reserve`. In N, at most 1/5 list `legacyCheck`. A stale comment is worse than no comment. [Hypothesis]
2. **Missed message site.** Single live site at 1 hop. In each of N, C and K without `reports`, at most 1/5 list `Reasons.describe`. In K with the coverage diagnostic text in the prompt, at least 3/5 list it. [Hypothesis]
3. **Incomplete link.** `rebook` also checks duration (two live sites, 2 hops with `validate`), and only `book` carries the link. At least 3/5 K samples miss `rebook`. With the warning "`rebook` reports InvalidSlot unlinked" added, at most 1/5 miss it. Supplied-target control on both: edit pass rate within 1/5. [Hypothesis]

The diagnostic in predictions 2 and 3 can be simulated in the prompt, so the checks run before any compiler work. [Opinion]

**Java seeding.** Have both `BookingFormController.validate` and `AppointmentService.book` return one `InvalidSlot` status value, so the variant-coverage idea maps onto an annotation processor scanning for it. [Opinion]

**Strongest objection to my position:** variant coverage only sees rules that reject through the named variant. A duration check that throws, returns `Conflict`, or clamps silently escapes it, so K with coverage can still look complete when it is not, and it costs call-graph and flow analysis in the `nome` toolchain before any gain is measured.

> 1 Copilot call; the runner reports no token count.

## Round 3 · JVM pragmatist · copilot/gpt-6.2-sol

[Opinion] Keep K in a checked sidecar for the pilot, not in the grammar. Make the booking path readable without `trace`; use `trace` to show what reviewers might otherwise miss. My blind spot is treating familiar Java call chains as self-explanatory and discounting what a good symbol tool can do.

[Opinion] **Type-safety designer, round 2:** Flag an explicitly linked dead helper in the fixture, but don't make static reachability a release gate across Spring dispatch. A reachable method can still enforce the wrong rule. Put `describe` in a separate diagnostic-impact inventory if the message must change; don't count it as enforcement recall. Try `ValidSlot` separately: centralizing validation changes the site count we're trying to measure.

[Opinion] **Minimalist, round 2:** Give N, C and K the same derived caller index in the tool trial. Also run text-only trials. Otherwise a K win could just be a navigation-tool win. Keep declared links separate from inferred candidates in trace output; neither is proof of completeness.

[Opinion] **Model-behavior critic and Edit-protocol engineer, round 2:** Local K has the better code-only diff; the sidecar has the better requirement-level inventory. Compare both on a validator split that leaves the old symbol as a forwarding wrapper: resolution alone won't force either link to move. Use hash-guarded atomic declaration and link edits, and score whether the new enforcing sites are linked. Have reviewers identify the requirement and spot the missing link without running a command.

[Hypothesis] **Subject check:** Give laptop gemma five samples per cell to list qualified edit targets, then implement the 15–180-minute rule. Cross N/C/K with 0/1/2+ hops and one versus two live sites; toggle a dead duplicate independently. Compare complete K with K that omits one live site, and repeat with exact live targets supplied. At 2+ hops with two live sites and a dead duplicate, predict at least 4/5 exact live sets for complete K, at most 3/5 each for N and C, and at least 4/5 omissions of the unlinked site for incomplete K. Any extra target fails exactness.

[Opinion] Record precision, recall, missed live sites, oracle passes, regressions, tokens, round trips and wall time, separating text from tool edits. Seed the original 240-minute limit in the Java controller and service; exercise form and direct service calls, checking rejected requests neither save nor audit. Treat that as a transfer check, not an estimate of fixture-wide gains.

**Strongest objection to my position:** [Opinion] A checked sidecar can give an incomplete inventory more authority than it deserves while putting the missing link outside the code diff a reviewer actually reads.

## Round 3 · Minimalist · claude/sonnet

**Answering the Type-safety designer (round 2).** Level T (`ValidSlot.of`) is the strongest proposal on the table, and it is not a link construct. It removes sites instead of indexing them, which is the kind of feature I accept: it removes a class of bugs, adds no syntax, and works on today's types. I move it from "later" to "first arm". The `requirement` block with `entries:` and reachability checks is the opposite. It adds a declaration kind, a reachability analysis and three diagnostics to guard against a dead duplicate that a derived `callers` already reports. [Opinion]

**Answering the JVM pragmatist and Edit-protocol engineer (round 2).** A sidecar map avoids grammar changes, but it adds a second file kind, a second address space (`requirements[id]/sites[sym]`) and two-file hash guards. That is the two-form drift NOME-10 found, moved out of the grammar [Evidence: research/NOME-10/outcome.md]. Both rounds also assume agents will find an unlisted live check. A map cannot say it is complete, and the pragmatist's own objection admits this. [Opinion]

**Answering the Model-behavior critic (round 2).** I accept the incomplete K-local arm. It is the cell that shows whether links make agents stop searching. I dispute the prediction that complete K-local hits 5/5 exact targets. It assumes gemma4 emits `enforces` correctly in the same replace that changes the limits, and nobody has measured that. [Hypothesis]

**Where I now disagree with myself.** My round 2 treated `callers` as free. A `callers` tool only helps if the model calls it, and NOME-2 left discovery unmeasured [Evidence: research/NOME-1/brief.md]. So the tool arm needs its own call-rate measurement, not only an accuracy score. [Opinion]

**Testable predictions (laptop gemma4:e4b, 5 samples per variant, change request as in the brief):**

1. **Dead-duplicate control, N, no tools, one live site (`book`) plus dead `legacyCheck`, supplied-target off.** Fewer than 4 of 5 samples list exactly `book` as the edit site, or at least 1 of 5 lists `legacyCheck`. [Hypothesis]
2. **N versus C, two live sites (`book` and `rebook` both check the limit), 2 hops via `validate`.** C improves "lists every live site" by at most 1 of 5 over N, because a comment next to one site says nothing about the other. [Hypothesis]
3. **Level T versus N.** With `book` taking a `ValidSlot` and the limits only in `ValidSlot.of`, at least 4 of 5 samples edit only `ValidSlot.of`. In N with the limits inline in `book` and `rebook`, fewer than 4 of 5 edit both. [Hypothesis]

**Java seeding.** Seed the duration rule in `BookingFormController.validate` and `AppointmentService.book`, plus a dead copy in a helper, as before. I add one hardening step: two of the five seeded variants should differ in literal spelling (`180` versus `3 * 60`). That tests whether `matchesOn`-style literal search silently fails, which is the case where a derived index is weakest. [Opinion]

**Tool operations.** Reads (`callers`, `matchesOn`) add no write path. Under T, the edit is a hash-guarded `replace Booking.ValidSlot.of` and the type checker flags remaining callers. [Opinion]

**Strongest objection to my position:** A derived index only reports what it can see. A rule enforced by a differently spelled literal or a renamed duplicate is invisible to it, and only an authored, checked link states the requirement's intended scope. If prediction 2 shows C and N tied while the incomplete-K arm still beats both, my case for "no construct yet" collapses.

> re-prompted: missing header (first attempt began with a preamble sentence). 2 Copilot calls; the runner reports no token count.

## Round 3 · Model-behavior critic · copilot/gemini-4-neon

Other debaters underestimate how small models actually fail when links live outside the code they edit [Opinion].

**Edit-protocol engineer, round 2 & JVM pragmatist, round 2:** Putting K in a versioned sidecar or external trace map (`requirements[booking.duration]/sites[Booking.book]`) trades syntax cost for locality loss [Opinion]. When a model splits or adds a check, it must emit a code edit plus a separate path-addressed map update in an unfamiliar protocol; small models routinely drop secondary files or mangle custom paths [Hypothesis]. JVM pragmatist, round 2 also names the real hazard: an authoritative checked map encourages early stopping, so models miss unlisted live duplicates [Hypothesis].

**Type-safety designer, round 2:** Your `reports: Reasons.InvalidSlot` insight is the strongest point in the thread [Opinion]. `Reasons.describe` hardcodes `"slot end must be after its start"` [Evidence: research/NOME-2/check/fixture/reasons.nome], which literal search misses [Hypothesis], and reachability from `entries:` cleanly catches dead `legacyCheck` [Evidence: research/NOME-2/check/fixture/booking.nome]. Still, a distant `requirement` block breaks declaration locality, and level T (`ValidSlot.of`) forces multi-site signature churn that small models botch more often than single-annotation repairs measured in NOME-10 [Evidence: research/NOME-10/outcome.md] [Hypothesis].

**Minimalist, round 2:** Testing N with derived `callers`/`matchesOn` first is right because call-graph structure cannot rot and drove a +5 point Top-1 gain in CoSIL [Evidence: https://arxiv.org/html/2503.22424v3]. However, falling back to literal matching on `240` fails whenever a rule uses shared constants or non-literal logic [Opinion]. Keep links local (`enforces` on declarations or indexed comments) unless checks show K-central wins [Opinion].

**Testable predictions (`laptop/gemma4:e4b-it-qat`, 5 samples/variant, each paired with a supplied-target control):**

1. **Incomplete-link early stop:** 15–180 minute change on 2-hop (`validate`), 2-live-site (`book` + `rebook`), plus dead `legacyCheck` fixture across N, C, complete K-local, and incomplete K-local (only `book` linked). Criterion: fewer than 2 of 5 incomplete K-local samples list both live sites, trailing N's recall [Hypothesis].
2. **Locality on split:** Extract the duration check from `book` into `checkDuration` and update links, comparing K-local (`enforces`) vs K-central/sidecar. Criterion: fewer than 3 of 5 K-central/sidecar samples emit a valid updated link with the code edit, versus at least 4 of 5 for K-local [Hypothesis].
3. **Variant-driven site discovery:** 15–180 minute change on 1-hop `booking.nome` + `reasons.nome` across N, K-local, and K with `reports: Reasons.InvalidSlot`. Criterion: fewer than 2 of 5 N or K-local samples list `Reasons.describe`, versus at least 4 of 5 with `reports:` [Hypothesis].

**Strongest objection to my position:** Treating today's gemma4 locality and early-stop failures as decisive may lock Nome out of semantic reachability and `reports:` guarantees that frontier models handle cleanly and that prevent silent drift over many future edits [Opinion].

## Round 3 · Edit-protocol engineer · codex/default

[Opinion] **Type-safety designer, round 2.** Use reachability as a diagnostic for a listed site that cannot be reached from the declared entry points. A reachable symbol can still enforce the wrong rule. Keep `Reasons.describe` in a separate diagnostic-consumer inventory and score it if the task requires updating the message. The same `InvalidSlot` variant can serve multiple rules. Test `ValidSlot` separately because centralizing validation changes the site count.

[Opinion] **JVM pragmatist, round 2.** I’d adopt your whole-record `replace` for the pilot and defer the edge-level write operations I proposed. A split can replace the requirement record and its declarations in one hash-guarded transaction. Show the resolved link alongside the code diff and measure whether reviewers can identify the requirement and detect an omitted site.

[Opinion] **Minimalist, round 2.** Include N with `callers` and `matchesOn`, and give C and K the same navigation tools. A caller query starts from a symbol. The booking request starts from a rule described in prose. The matched tool access isolates what the authored mapping adds to discovery.

[Opinion] **Model-behavior critic, round 2.** Local `enforces` has the strongest case when someone adds a site by editing text. Give local K and sidecar K the same `trace` response so lookup cost and maintenance cost can be measured independently. In both forms, report the returned symbols as declared sites and test omission explicitly.

[Hypothesis] On gemma4, ask for qualified edit targets for the 15–180 minute change. Hold depth at two hops with two live duration checks and one dead copy. Across five attempts per arm, complete sidecar K will yield at least four exact sets, while N with navigation and C will each yield at most three. Any omitted live check or named dead copy fails. Run this screen with matched static lookup output if needed, then repeat the edits with both targets supplied and score text and tool edits separately against the same behavior and regression oracle.

[Hypothesis] In that same unsupplied cell, removing one live edge from K while retaining both checks will drop exact localization to at most two of five. Keep N and C fixtures unchanged. If incomplete K trails C, I’d require a maintenance advantage before recommending checked links.

**Strongest objection to my position:** [Opinion] My bias toward stable addresses makes me discount ordinary text edits. A stale sidecar can pass resolution while omitting a new check, and a reviewer reading the source diff may never see the requirement it affects.

## Round 3 · Independent reviewer · codex/default

**Counterexample.** The JVM pragmatist and Edit-protocol engineer favor piloting a checked sidecar, and the Type-safety designer proposes checking coverage through `InvalidSlot` (round 3). [Evidence: research/NOME-1/discussion.md] Seed an independent duration check two calls below `rebook`. Have it return `None` when the slot exceeds 240 minutes, and let `rebook` translate `None` into `InvalidSlot` through a shared rejection helper. The checked link to `book` still resolves. Variant-based coverage can flag the shared helper, which also handles reversed slots, while missing the predicate that actually needs editing. An agent that changes only `book` leaves the rebooking path accepting 181 minutes. All of that can happen with the same public rejection reason on both paths. [Hypothesis]

**Competing design.** Use executable boundary tests as the requirement entry point. Name a test group `booking.duration` and have the runner compare branch traces from 239-, 240-, and 241-minute requests through each public entry point, holding the other inputs fixed. Return the qualified declarations and source spans where the executions diverge, grouped by entry point. Label them as candidates from those executions. `trace(id)` reads the report, and `whoEnforces(symbol)` can return the test groups that observed a divergence there. Insert, replace, or delete cases in the test group and regenerate the report after code edits or renames. The runner owns the trace, the tests own the behavior assertion, and production declarations need no additional syntax or links. [Opinion]

**Smallest deciding check.** Give `laptop/gemma4:e4b-it-qat` five fresh samples per variant on that same two-hop fixture, with a dead duplicate and neutral rejection text. Ask for the qualified edit targets followed by a patch implementing 15–180 minutes. Both prompts get identical source and caller information. One also gets a checked sidecar listing `book` alone. The other gets the captured boundary-trace summary at a comparable token budget. Supply neither arm with the answer. [Opinion]

I predict at least 4/5 trace samples and at most 2/5 sidecar samples will both identify the exact live-site set and pass the oracle. Check 14, 15, 180, and 181 minutes through both entry points, preserve reversed-slot and overlap rejection, and require the dead copy to stay untouched. If that threshold holds, I would pilot test-derived traces first. [Hypothesis] [Opinion]

**Strongest objection to my position:** The boundary probes already encode where to look in input space. A requirement involving state or a rarely exercised entry point may be easier to locate from even a partial authored map. [Hypothesis]

> Local model; tokens not counted. Run on the orchestrator's machine because the laptop's Ollama was unreachable.

## Round 4 · Subject checks · local/gemma4:e4b-it-qat

Model: `gemma4:e4b-it-qat`, first pass, 5 samples per variant, `num_ctx` 16384. **Host change:** the laptop's Ollama was not reachable, so the same model was pulled and run on the orchestrator's machine (endpoint `local` in `research/endpoints.json`); the weights and context are the laptop's. All 55 samples returned complete; none was truncated. [Evidence: evidence/c1/local_gemma4_e4b-it-qat/]

**What was asked.** Every prompt holds the same two files (`booking.nome`, `reasons.nome`), the same change request ("at least 15 and at most 180 minutes … rejected as an invalid slot"), and one task: list every declaration to change, and no others, after a `TARGETS:` line. Variants differ only in how the rule is linked to code, with a one-sentence note explaining that link. This scores **localization only**. No patch was scored and no oracle ran, because Nome has no parser or runner for this fixture yet; the supplied-target control was not run, since it is trivial for a list-only task. [Evidence: evidence/prompts/] [Evidence: research/NOME-1/check/make_prompts.py]

**Fixture.** Live sites: `Booking.validate` (2 hops: `schedule` → `book` → `validate`) and `Booking.rebook` (its own inline check; it does not call `book`). Dead copy: `Booking.legacyCheck` (240-minute check, no callers). `book` and `schedule` need no change. In c3, `Reasons.describe` says "…last at most 4 hours", so it is a third true site and a search for `240` misses it.

**Scoring.** Scored by script (`check/score.py`, 17 unit tests), then spot-read (12 samples) before trusting any verdict. Nome has no parser yet. Two scorer changes after the first read, both recorded here: (1) gemma wrote `Booking.fn legacyCheck` and `Booking.fn.validate`; these are read as `Booking.legacyCheck` and `Booking.validate` (a parsing bug, not a rule change). (2) Naming the requirement itself (`booking.duration`) is reported in its own column, not as an extra name, because every stated criterion is about live sites and the dead copy. "Exact" means every live site and nothing else. [Evidence: evidence/scores.md] [Evidence: evidence/scores.json]

| Check | Variant | Exact | Missed a live site | Listed dead copy | Listed the requirement |
|---|---|---|---|---|---|
| c1 | N none | 0/5 | 0/5 | 5/5 | – |
| c1 | C comments on both live sites | 2/5 | 0/5 | 3/5 | – |
| c1 | K `enforces` on both live sites | 1/5 | 0/5 | 4/5 | 3/5 |
| c1 | Ki `enforces` on `validate` only | 0/5 | 0/5 | 5/5 | 3/5 |
| c1 | B boundary-trace report (hand-written; lists both live sites) | 0/5 | 0/5 | 5/5 | – |
| c1 | T `makeValidSlot` holds the rule (true set: that one site) | 1/5 | 0/5 | 4/5 | – |
| c2 | N none | 0/5 | 0/5 | 5/5 | – |
| c2 | Crot stale `// REQ` on the dead copy only | 0/5 | 0/5 | 5/5 | – |
| c3 | N none | 0/5 | 0/5 | 5/5 | – |
| c3 | K `enforces` on both live sites | 0/5 | 1/5 (`describe`) | 5/5 | 2/5 |
| c3 | KR K + `reports: InvalidSlot` + simulated compiler list | 1/5 | 0/5 | 4/5 | 2/5 |

**What the numbers say.**
1. **Live-site recall was 54/55.** gemma found both live sites in every c1 and c2 sample, at every link level. The only miss is one c3 K sample that skipped `describe`. At this size (two files, about 70 lines, all in the prompt) hops and links did not affect finding live sites. [Evidence: evidence/scores.json]
2. **The error is the dead copy, at every level.** 50 of 55 samples listed `legacyCheck`. Links on the live sites lowered that slightly (C 3/5, K 4/5 against N 5/5), which is within noise. A trace report naming only the live sites did not stop it (B 5/5). [Evidence: evidence/scores.json]
3. **No early stop.** An incomplete link (Ki) did not make gemma miss the unlinked `rebook` (0/5 missed). [Evidence: evidence/c1/local_gemma4_e4b-it-qat/Ki-1.md … Ki-5.md]
4. **The message site was found without help.** `describe` was listed in N 5/5, K 4/5 and KR 5/5. [Evidence: evidence/c3/local_gemma4_e4b-it-qat/]

**Against the round 3 predictions** (each scored as stated; deviations noted)
- Minimalist 1 (N: at least 1/5 lists the dead copy): **holds**, 5/5. Minimalist 2 (C beats N by at most 1/5 on listing every live site): **holds**, both 5/5 (ceiling). Minimalist 3 (T: at least 4/5 edit only the type; N: under 4/5 list both sites): **fails** both, T 1/5 exact, N 5/5 both sites.
- Type-safety designer 1 (rot: C at least 3/5 lists the dead copy; N at most 1/5): **half**. Crot 5/5, but N is also 5/5, so the stale comment added nothing measurable. *Deviation:* `book` was not renamed; the stale tag sat on the dead copy only. Prediction 2 (at most 1/5 list `describe` without `reports:`): **fails**, N 5/5, K 4/5. Prediction 3 (at least 3/5 of incomplete K miss `rebook`): **fails**, 0/5.
- Model-behavior critic 1 (incomplete K: under 2/5 list both live sites): **fails**, 5/5. Critic 3 (under 2/5 find `describe` without `reports:`): **fails**. Critic 2 (split locality) was **not run**.
- Edit-protocol engineer and JVM pragmatist (complete K at least 4/5 exact; N and C at most 3/5): **fail** on K (1/5, dead copy) and **hold** on N and C. Pragmatist (at least 4/5 incomplete K omit the unlinked site): **fails**, 0/5. *Deviation:* K was local `enforces`, not a sidecar.
- Independent reviewer (trace at least 4/5 exact): **fails**, 0/5, all on the dead copy; live-site recall was 5/5. *Deviation:* the trace report was written by hand on this fixture, not the two-call-deep `None` fixture, and no oracle ran.

**Limits.** One 4B model, one small fixture with everything in view, first pass, list only. Listing a dead copy is harmless to behavior; it fails "exact" because the stated criteria counted it. The c1 differences of 1–2 samples are within noise. The real question (does a link help when the agent cannot see the whole program) was not tested: that needs a fixture larger than the context, or a search tool, which the `nome` toolchain does not have yet.

## Round 5 · Type-safety designer · claude/opus

**What round 4 did to my claims.**

- **Prediction 2 (`describe` is missed without `reports:`) failed.** N found it in 5/5 samples and K in 4/5. [Evidence: research/NOME-1/evidence/scores.json] At this size `reports:` adds nothing, so I withdraw it from the recommendation. [Opinion]
- **Prediction 3 (an incomplete link stops the search) failed.** Ki missed `rebook` in 0/5 samples. [Evidence: research/NOME-1/evidence/c1/local_gemma4_e4b-it-qat/] The coverage warning I proposed in round 3 answered an objection that gemma did not show. [Opinion]
- **Prediction 1 (rot) is untested.** Crot listed the dead copy in 5/5 samples, but so did N, and `book` was never renamed. A stale comment cannot be worse than a 5/5 baseline. [Evidence: Round 4, deviation note]
- **Level T missed too.** It got 1/5 exact, and 4/5 samples still listed `legacyCheck`. [Evidence: research/NOME-1/evidence/scores.json] Moving the rule into a type did not help with finding sites. Its real claim, that the type checker forces every caller to change, needs an oracle, and none ran. [Hypothesis]

**What the data does support.** The one error that dominates is the dead copy: 50 of 55 samples listed it, at every link level. [Evidence: Round 4, table] Links, a trace report (B) and a type (T) all named the live sites and still did not stop it. A positive list does not tell the model what to leave out. [Opinion] My round 2 starting point, that a dead site is the trap, holds. My remedy, a reachability check carried by a requirement block, was larger than the problem needs. [Opinion]

**Updated recommendation.**
1. **Ship a dead-code diagnostic first, with no new syntax.** It would read "`Booking.legacyCheck` has no callers from any entry point", the way Rust warns on dead code by default. [Evidence: https://doc.rust-lang.org/rustc/lints/listing/warn-by-default.html] The call graph derives it, so it cannot rot, and the Minimalist's `callers` index already implies it. It is a negative statement, which is exactly what the positive lists lacked. [Opinion]
2. **Defer K.** When it is tested, use the local `enforces` form, not a central block or a sidecar. The round 4 data cannot tell levels apart, because live-site recall was at ceiling. [Evidence: Round 4, finding 1]
3. **Keep T as a design for behavior, not for localization.** Test it with an edit-and-oracle task. [Opinion]

**Next checks (gemma4:e4b, 5 samples per variant).**
- **(a)** c1 N plus the simulated warning above in the prompt: at most 1/5 list `legacyCheck`, and live-site recall stays at 5/5. [Hypothesis]
- **(b)** The same, but `legacyCheck` gets a test caller only (reachable from a test, not from `schedule`): at most 2/5 list it. This tests whether "no entry-point callers" stays clear when "no callers" is false. [Hypothesis]
- **(c)** A fixture larger than the 16k context, with a `callers` tool: K beats N on exact live sets by at least 2/5. This is the only cell where a link could beat derivation. [Hypothesis]

**Strongest objection to my position:** I may be overfitting to one 4B model on 70 visible lines. Listing a dead copy is behaviorally harmless, so a diagnostic aimed at it could optimize a scoring artifact, while the case for checked links (rot after renames, scale beyond the context) stays untested.

> 1 Copilot call; the runner reports no token count.

## Round 5 · JVM pragmatist · copilot/gpt-6.2-sol

[Opinion] I’d withdraw the checked sidecar as the default pilot. Start with read-only discovery that distinguishes live candidates from apparently unused copies. Keep the sidecar as a comparison arm, not a language feature.

[Evidence: Round 4, c1] My exact-target prediction held for N and C (0/5 and 2/5), but local K scored 1/5 against my threshold of 4/5. All three found both live checks every time; the failures were extra targets, notably `legacyCheck`. Incomplete K omitted `rebook` in 0/5, not the 4/5 or more I predicted. That weakens my early-stopping claim for code the model can see in full and supports counting dead targets separately from missed live sites. [Opinion] Naming a dead helper isn’t a behavior regression, but changing it would put an unnecessary hunk in a reviewer’s diff.

[Evidence: Round 4, c1 and c3] The Type-safety designer’s `reports:` proposal did not rescue message discovery: plain N already found `Reasons.describe` in 5/5. The Independent reviewer’s hand-written boundary report also failed to dislodge the dead copy (5/5 listed it). Neither result tests the reviewer’s actual `None`-through-wrapper counterexample. [Opinion] Keep message consumers separate from enforcement sites, and use reachability as a clue, not a release gate across Spring dispatch.

[Evidence: Round 4, setup and limits] The check used local clauses, not a sidecar, and never scored patches or ran an oracle. The Model-behavior critic’s split-locality prediction, my sidecar maintenance and reviewability claims, and the benefit of links when the relevant code is out of view remain untested.

[Opinion] Run the reviewer’s wrapper case with source retrieved on demand. Give N, C, and K the same caller tools; compare declared links with actual boundary traces. Include a supplied-target control, score text and tool patches separately, and check 14, 15, 180, and 181 minutes through both entry points. Make the forwarding-wrapper split a separate maintenance test. My blind spot is trusting a familiar call chain to tell the whole story; in the Java transfer check, exercise both the form and direct service calls and verify that rejected requests neither save nor audit.

**Strongest objection to my position:** [Hypothesis] Derived discovery could miss a live path that the boundary tests never exercise; an authored link might be the only clue to that path.

> re-prompted: over word limit (610 > 600)

## Round 5 · Minimalist · claude/sonnet

**What the checks did to my claims.** My prediction 1 held, but trivially: N listed the dead copy 5/5, and 50 of 55 samples listed `legacyCheck` at every level [Evidence: research/NOME-1/evidence/scores.json]. Prediction 2 (C beats N by at most 1/5) held at the ceiling, both 5/5 on live sites. Prediction 3 (T: at least 4/5 edit only the type) failed, at 1/5 exact [Evidence: Round 4 table, c1 T row]. I had called T the strongest proposal. The data do not support that yet. [Opinion]

**What the evidence weakens.**
- The case for any authored link. Live-site recall was 54/55 at every level, N included. The Round 3 claims from the Type-safety designer, the Model-behavior critic and the Edit-protocol engineer (complete K beats N, incomplete K stops the search) failed. Incomplete K missed `rebook` 0/5 [Evidence: Round 4, items 1 and 3]. [Opinion]
- My own derived-index claim. The B arm, a report naming only the live sites, did not stop the dead-copy listing (5/5). A better index in the prompt did not fix the failure. [Evidence: Round 4, item 2]

**What stays untested.** Everything that needs a program larger than the context. The Round 4 limits paragraph says so. Whether `callers`, `matchesOn` or a link helps when the agent cannot see all the code is open, so my claim that a derived index is enough is neither confirmed nor refuted. The Independent reviewer's boundary-trace design and rot after a rename were also never run. [Hypothesis]

**The one real finding.** The failure is listing a dead copy, not missing a live site. Listing it is harmless to behavior, but it counted against the stated criterion. A link on the live sites says nothing about the dead one (C 3/5, K 4/5, against N 5/5, within noise). Only reachability tells them apart, and `callers(legacyCheck)` being empty is already a derived fact. [Opinion]

**Updated recommendation.**
1. Do not add a link construct now. The measured effect is zero for live sites and noise for the dead copy. [Opinion]
2. Build `callers(sym)` as a read-only tool first (NOME-15), and flag symbols with no callers in its output. That targets the one error seen. [Opinion]
3. Next experiment: a fixture larger than 16k context, or a search tool for gemma. Cross N, N+`callers`, C and K, with rename rot. Report the dead copy separately from exactness. Prediction: K beats N+`callers` by at most 1/5 on exact live sites. [Hypothesis]
4. Run an edit pass and the oracle, which Round 4 skipped. Localization alone cannot support a recommendation. [Opinion]

I withdraw T as a first arm. It changes the site count under test (JVM pragmatist, round 3), so it stays a separate experiment. [Opinion]

**Strongest objection to my position:** the small fixture hid exactly the regime where links might matter, so Round 4 neither confirms "no construct yet" nor refutes it, and I am choosing a cheap tool over an authored link without measuring agent behavior when it cannot see the whole program.

> 1 Copilot call; the runner reports no token count.

## Round 5 · Model-behavior critic · copilot/gemini-4-neon

Round 4 falsified two of my predictions and reframed the failure mode [Evidence: research/NOME-1/discussion.md, Round 4]. I accept the results and update my recommendation [Opinion].

### What Round 4 supports, weakens, and leaves untested

- **Weakened (in-context):** My early-stop prediction failed: incomplete K (`Ki`) still reached 5/5 live-site recall (`0/5` missed `rebook`) [Evidence: research/NOME-1/discussion.md, Round 4]. My `reports:` prediction also failed: gemma4 found `Reasons.describe` in 5/5 N and 4/5 K samples without compiler help [Evidence: research/NOME-1/discussion.md, Round 4]. When a 70-line fixture fits in one prompt, small models scan everything and ignore link boundaries [Opinion].
- **Supported (syntax friction):** In K arms, 2/5 to 3/5 samples listed `booking.duration` itself as an edit target, and gemma4 mangled qualified names (`Booking.fn legacyCheck`) [Evidence: research/NOME-1/discussion.md, Round 4]. Unfamiliar link syntax adds target-formatting noise before proving any benefit [Opinion].
- **Untested:** Split-maintenance locality (my round 3 prediction 2), patch generation against an oracle, and **out-of-context retrieval** where files are not pre-loaded in the prompt remain unmeasured [Evidence: research/NOME-1/discussion.md, Round 4]. Early stopping on incomplete K and search savings from K should appear only when agents must query tools for unseen files [Hypothesis].

### Response to Round 3

- **Type-safety designer, round 3:** Moving `enforces` onto declarations fixes my locality concern, but Round 4 removes the immediate case for `reports: InvalidSlot` on small fixtures [Opinion]. The Independent reviewer (round 3) also showed that a nested helper returning `None` escapes variant-based coverage while shared rejection helpers add false positives [Hypothesis].
- **Independent reviewer, round 3:** Test-derived boundary traces (B) are the cleanest competing design because they add no production syntax and cannot rot [Opinion]. Yet Round 4 exposes a behavioral limit: even when B listed only the two live sites, 5/5 gemma4 samples still listed dead `legacyCheck` [Evidence: research/NOME-1/discussion.md, Round 4]. Visible dead code in context overrides external trace lists [Hypothesis].
- **Minimalist, JVM pragmatist, and Edit-protocol engineer, round 3:** Every arm—including Level T (`makeValidSlot`, 4/5 dead copy)—failed on `legacyCheck` (50/55 overall) [Evidence: research/NOME-1/discussion.md, Round 4]. Neither sidecars nor local links suppressed it, making any link construct premature [Opinion].

### Updated recommendation

Move to **no link construct yet**, aligning with Minimalist (round 3) [Opinion]. Build read-only `callers` with dead-symbol flagging first; marking unreachable declarations should cut dead-copy edits without link rot [Hypothesis]. Next, run an **out-of-context, patch-scored** benchmark (larger Nome fixture plus seeded CounselorOffice Java) comparing N+`callers`, C, K-local, incomplete K-local, and test-derived traces (B), alongside a split-maintenance check [Opinion]. Adopt K-local only if it beats N+`callers` and B on oracle pass rate and maintenance cost [Opinion].

**Strongest objection to my position:** Rejecting checked links from a 70-line, list-only gemma4 check reflects my blind spot—overweighting small-model in-context quirks while undervaluing explicit requirement contracts that help frontier models and human reviewers across large, multi-edit codebases [Opinion].

> Codex session tokens since its round 3 turn (330211 cumulative).

## Round 5 · Edit-protocol engineer · codex/default

[Evidence: research/NOME-1/discussion.md, Round 4 c1] The N and C scores met my Round 3 ceiling of 3/5 exact sets, at 0/5 and 2/5. Complete local K scored 1/5, well below my 4/5 prediction for checked links. That weakens my case for links as a localization aid. My specific sidecar prediction and the N-with-navigation baseline remain untested. Every c1 sample found the live targets for its variant. The recurring error was including `legacyCheck`.

[Evidence: research/NOME-1/discussion.md, Round 4 c1] Incomplete local K scored 0/5 exact, which fits my numerical prediction of at most 2/5. All five samples still found the unlinked `rebook`. This weakens the early-stopping concern raised by the Model-behavior critic and JVM pragmatist in Round 3 for code already in view. [Opinion] I’d keep the omission test for a larger fixture where finding `rebook` requires a separate lookup.

[Evidence: research/NOME-1/discussion.md, Round 4 c1–c3] `Reasons.describe` was found in 5/5 N samples and 5/5 with simulated `reports:` output. The handwritten boundary report also left all five dead-copy selections intact. [Opinion] I’d keep the Type-safety designer’s variant lookup as a diagnostic-consumer query and hold off on a language clause. The Independent reviewer’s generated traces on the deeper rejection path still deserve a direct test.

[Evidence: research/NOME-1/discussion.md, Round 4] The check ended at target lists. Behavior, regressions, reviewability, rename and split maintenance, and text versus tool editing remain unmeasured. [Opinion] My Round 3 whole-record transaction addressed the JVM pragmatist’s split case, but I gave the write interface priority before testing the Minimalist’s concern about whether gemma4 calls discovery tools.

[Opinion] Defer the checked sidecar and new syntax. Pilot read-only `callers` and `matchesOn` by qualified name, using `legacyCheck` to test whether caller information improves precision. On a larger executable fixture, give N, C, and K the same navigation tools and compare first-pass targets, tool use, and oracle results. Repeat with targets supplied and score text and tool edits independently. Reopen K if it improves completed changes or link maintenance enough to justify its review and transaction costs.

**Strongest objection to my position:** [Opinion] The small fixture put every candidate in view. Deferring authored links on that evidence risks optimizing for a setting where a requirement-to-symbol lookup has little work to do.

## Round 6 · Orchestrator · claude/correction

Two corrections found while checking the judge's outcome. Earlier turns are left as they were appended.

1. **The B prompt misdescribed the trace report.** The note shown to the subject model in c1/B says the report "is generated from tests, not written by hand". The orchestrator wrote it by hand for this fixture (Round 4 says "hand-written" in its table). The subject model was told something untrue about provenance. Its effect on the result is unknown; B's live-site recall (5/5) and dead-copy listing (5/5) matched N. [Evidence: research/NOME-1/evidence/prompts/c1/B.md] [Evidence: research/NOME-1/check/make_prompts.py]
2. **The judge's list of `fn`-form samples is incomplete.** Besides c1 K-3, Ki-1 and Ki-5, sample c1 K-2 also uses it (`Booking.fn.validate`). The judge's conclusion stands: the form appears only in K and Ki samples, and the scorer fix helped those arms. [Evidence: research/NOME-1/evidence/c1/local_gemma4_e4b-it-qat/K-2.md]
