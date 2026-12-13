# NOME-2 outcome

Sources read: `research/NOME-2/brief.md`, `research/NOME-2/discussion.md`, `research/NOME-2/evidence/scores.md` and `scores.json`, the c2 prompts (`evidence/prompts/c2/S-BARE.md`, `P-BARE.md`) and the c1 samples S-2, T-4, P-4 and P-6. Tags used below: **[E]** means a subject check or a file I checked. **[S]** means sourced but not checked by me. **[H]** means a hypothesis. **[O]** means a participant's opinion.

## Question

Which edit representation and which compiler feedback help coding agents make small, correct changes to Nome code? The question covers how an agent finds and addresses the code it changes, and how tools add, update and delete constructs. The options were guarded line edits (L), symbol-addressed whole-declaration text (S) and typed subtree edits (T). A fourth variant appeared in round 3: node paths with Nome-text payloads (P). The shared example is the booking change: add `OutsideHours(open: Time)` to `Reason`, add `opensAt: Time` to `book` and update its callers, add an arm to `describe`, `httpStatus` and `auditLine`, and delete `legacyCheck`. Per the brief, the outcome is hypotheses, experiments and a provisional recommendation for NOME-15's bench, not a final decision.

## Rubric scores

Scale: 1 (poor) to 5 (strong). "n/t" means not tested. The subject-check evidence is one 4B model (gemma4:e4b-it-qat), one fixture, 5 to 10 first-pass samples, no repair round, and a prompt that supplied the caller and consumer inventory and the exact text of every new construct. A 1-point gap rests on 1 to 3 samples, which is within noise.

| Rubric item | L (guarded lines) | S (symbol + whole declaration) | P (node path + Nome text) | T (node path + typed JSON) |
|---|---|---|---|---|
| Target accuracy | 2: 5/10 rejected by the `expect` guard (wrong line, off-by-one, miscopied text). 1/10 off-by-one passed the guard and put 3 arms outside their switch [E] | 4: 0 wrong targets in c1 and c3, but the inventory was supplied, so discovery was not tested [E] | 2: 3/10 bad statement index or path (2 omitted `after`, 1 `describe/body`), 1/10 hash copied from `book` onto `schedule` [E] | 2: 2/10 skipped both callers. The other failures were payload errors, not targeting [E] |
| Stale-view safety | 3: the guard rejects changed lines, but c2 never tested L, and one wrong range passed the guard silently [E/O] | 3: 4/5 when the rejection carried the current text. 0/5 with the hash only, and 4 of those silently deleted the concurrent line [E]. Safe only under the fresh-text contract | 4: 4/5 with the hash only, because local inserts do not overwrite the concurrent line. This is structural and confounded (see Errors) [E] | n/t |
| Diagnostics and repair | 2: the failures are miscopied `expect` text, so repair needs a re-read [H] | 3: all 5 c1 failures were one mechanical class (unbalanced braces) that a parser can name. Repair is untested [E for the class, H for repair] | 3: notation errors look fixable by message (leading comma, missing index). Untested [H] | 2: off-schema nodes and invalid JSON. Repair needs schema knowledge the model lacked [H] |
| Agent editability: text edits (I read this as close to plain text editing and to the model's prior) | 4: closest to ordinary text editing [O] | 4: plain Nome declarations [O] | 3: Nome text, but fragment boundaries (commas, indexes) are new [E/O] | 1: a second syntax for Nome [O] |
| Agent editability: tool edits (driving the variant's calls) | 2: 4/10 first pass [E] | 3: 5/10 first pass, 4/5 on c3 [E] | 2: 2/10 on the c1 batch, 4/5 on c3 [E] | 1: 2/10 first pass [E] |
| Cost (reply size, round trips) | 3: 2127 chars [E, chars not tokens] | 3: 2676 chars [E] | 5: 1206 chars, the shortest [E] | 2: 3561 chars, 1.33x S and 2.95x P [E]. All variants used one batch, one round trip on the first pass |
| Human reviewability | n/t. Range ops are hard to review before applying [O] | n/t. Ordinary diffs [O] | n/t. Small Nome fragments [O] | n/t. JSON trees [O]. Once applied, every variant yields the same canonical diff, so review differs only before apply [O] |
| Small-model reliability (gemma4:e4b) | 2: 4/10 [E] | 3: 5/10 (c1), 4/5 (c3), 4/5 (c2 with fresh text) [E] | 2: 2/10 (c1), 4/5 (c2, c3) [E] | 1: 2/10 [E] |
| Implementation cost in `nome` | 5: cheapest [O] | 4: NOME-14 has spans; needs a declaration-fragment parser [O]. Round 4 says Nome has no sum-type parser yet [E per round 4] | 3: also needs a path grammar and parsing by node kind [O] | 2: needs a full node schema to maintain [O] |

## Where the participants agreed

By round 5 all five debaters and the reviewer's design converged on the points below. Four of the five debaters are Claude models, so their agreement is a shared opinion, not independent evidence. The Model-behavior critic (round 3) and the Independent reviewer (round 3) both flagged this.

1. **S first for NOME-15.** Address by qualified declaration name, send whole-declaration Nome text, guard with a hash per declaration [O, supported by c1 at 5/10 vs 4/10, 2/10, 2/10, a weak lead].
2. **No typed constructor payloads (T) as an agent format** [E: 2/10, off-schema nodes]. **No L as an agent format** [E: 4/10 plus one silent regression]. The engineer keeps L, P and T as bench variants only.
3. **Explicit `delete` that refuses while references remain and names them.** The Minimalist withdrew "delete = empty replace" in round 3 [O].
4. **Per-declaration hash, not a per-file revision.** A per-file revision makes each edit to one file falsely stale the next (JVM pragmatist, round 3) [O].
5. **Staged batch with atomic publish.** Publish revalidates the whole project against the current revision, rechecks the caller and consumer sets, and writes nothing on failure. This catches a caller added in another file after the read, which every per-symbol hash misses (Edit-protocol engineer round 2, Independent reviewer round 3) [O; the counterexample itself is untested H].
6. **The stale rejection carries the new hash and the current text** [E: S 4/5 vs 0/5, with the caveats under Errors].
7. **All diagnostics are worded in Nome terms, never javac text** [brief constraint, carried over from NOME-10].
8. **The tool never silently auto-closes braces or guesses repairs.** It rejects with a precise message [O].
9. **No catch-all arms.** An exhaustiveness error carries typed stub arms. A `_` arm over a closed type is rejected [O; stub fill (H/H20) was never scored].
10. **The evidence is narrow.** Everyone named it: one 4B model, one fixture, inventory supplied, first pass only.

## Open disagreements

1. **Whole-declaration replace (S) vs node-local insert (P) for in-body edits.**
   - *For S:* P's failures were spread over several notation errors, while S's were one class a parser can detect [E: c1]. Re-emitting the declaration caused no drift at 12 arms [E: c3, 0/4 applied samples drifted] [O].
   - *For P:* the shortest replies [E]. It survived a hash-only stale rejection without clobbering [E: c2 4/5]. Its c1 failures look like notation, not the idea: 4 of its 8 failures were a leading comma `", opensAt: Time"` that a different fragment contract would accept [E: P-6 and three others; H that it would then pass]. S's risk grows with declaration length, which no check exercised [H].
   - Settled by experiments E1, E3 and E6.
2. **How the stale guard is scoped.**
   - Options: a per-declaration hash alone, a per-declaration hash plus a dependency-set hash (Model-behavior critic, round 3), or a recheck of the full inventory at publish (Engineer, Independent reviewer).
   - *For the extra hash:* it catches staleness when the declaration is unchanged but a caller or consumer is new.
   - *Against:* cost and false-stale rate are unknown [O].
3. **Clobber detection at publish.** The critic (round 5) and the Type-safety designer (round 5) propose flagging lines that are in the current text but missing from both the base view and the payload.
   - *For:* a hash cannot see this failure [O].
   - *Against:* nobody argued against it; its recall and false positives are unknown [H].
4. **How S's text travels on the wire.** The critic suspects the JSON-escaped `\n` strings cause the missing braces [H]. Nobody else engaged with this.
5. **Is S's 5/10 a repairable slip or a structural weakness?**
   - *For repairable:* the Minimalist and the Type-safety designer predict one repair round brings S to at least 9/10 [H].
   - *For structural:* the Minimalist's own objection is that S may turn half of all edits into two round trips, which small inserts avoid [O].
6. **Gaps nobody argued.**
   - Overload addressing (`Decl#n`, critic round 2) and `rename` (in the brief, never designed or tested).
   - Target discovery tools (`callers(sym)`, `matchesOn(type)`) vs discovery through diagnostics.
   - Whether the clinic-hours guard composition (writing new logic, not copying given text) changes the ranking.
   - Brief completion criterion 1 (a worked transcript per variant) is met for S, P and T in the debate. For L it exists only as the c1 prompt format.

## Hypotheses

| # | Hypothesis | Status |
|---|---|---|
| H1 | With a Nome-worded brace diagnostic, one repair round brings S on c1 to at least 9/10 | Untested (Type-safety designer, Minimalist, critic, JVM pragmatist) |
| H2 | P with a corrected notation (separators tolerated or forbidden by contract, anchors keyed by name rather than index) matches or beats S | Untested. Partly supported: 4 of P's 8 c1 failures are one separator slip [E] |
| H3 | JSON string escaping causes most of S's missing braces; raw fenced blocks remove them | Untested |
| H4 | A stale rejection with current text plus new hash gives at least 8/10 one-round repair, and a bare one at most 5/10 | Supported by a subject check (S 4/5 vs 0/5), but confounded: the bare prompt had no read operation and did not show the change |
| H5 | Local inserts (P) are structurally robust to concurrent edits elsewhere in the declaration | Supported by a subject check (P-BARE 4/5), n=5, with a canned correct batch in the prompt |
| H6 | S drifts in untouched lines on long declarations (50 to 80 lines) | Untested. No drift seen at 12 arms (c3) or in c1 [E, n small] |
| H7 | Publish-time recheck catches a caller added in another file during the edit | Untested (a deterministic tool test, not a model test) |
| H8 | Exhaustiveness stub patches (H20) and a canned-stub fill (variant H) beat S for adding arms | Untested (H was not run) |
| H9 | Without a supplied inventory, agents miss callers and consumers; diagnostics or `callers` reads recover them | Untested |
| H10 | The ranking holds on a second, larger local model | Untested |
| H11 | The clobber check at publish has high recall on S-BARE-style replies | Untested |
| H12 | CodeStruct's small-model gain (+20.8) carries over to Nome entity-addressed edits | Sourced [S: arxiv 2604.05407]. It does not separate S from P or T |
| H13 | Line numbers are unreliable for LLMs | Sourced [S: Aider unified-diffs page, introduced by the critic]. Consistent with c1 L [E] |

## Experiments to run

All run on NOME-15's bench, scored by the real `nome edit` parser where it exists, otherwise by the check script. Use 10 samples per variant and log wrong target, rejection, regression, omission, output tokens (real tokens, not chars) and round trips. **Record every error per sample, not only the first** (see Errors).

- **E1: one repair round on c1.**
  - Task: re-run c1 and give every rejected sample one Nome-worded diagnostic, for example "`httpStatus`: payload ends inside a block; 1 closing `}` missing".
  - Variants: S, P, L, T.
  - Metric: pass after at most one repair round.
  - Changes the recommendation if S ends below 8/10, or P ends within 1 of S. Either reopens P for inserts.
- **E2: payload encoding.**
  - Task: c1 under S.
  - Variants: JSON-escaped strings vs raw fenced text blocks per operation.
  - Metric: rate of unbalanced braces.
  - If fenced brings brace errors to at most 1/10, adopt fenced text as the wire format.
- **E3: P notation fix.**
  - Step 1, cheap and needing no new samples: re-score the existing c1 P replies with a parser that strips a leading separator.
  - Step 2: new samples with a contract that states "no separators" and anchors keyed by name (`after: "first if"`) instead of `after: K`.
  - Metric: c1 pass.
  - If P reaches at least S plus 2, adopt P for arm, parameter and argument inserts, and keep S for whole rewrites.
- **E4: stale view, de-confounded.**
  - Task: `book` changes after the read. The prompt shows the agent's own earlier batch, not a canned correct one; failing that, ask for the change from scratch.
  - Variants: S-FRESH; S-BARE with a `read` operation available; P-BARE; P-FRESH.
  - Metric: one-round success with the concurrent line preserved.
  - If S-BARE+read matches S-FRESH, the contract can drop the mandatory text for a cheaper "re-read" rejection. If P-BARE still beats S-BARE+read, the case for P strengthens.
- **E5: clobber check.**
  - Task: run the proposed publish check on all S-BARE-style replies plus correct replies.
  - Metric: recall and false-positive rate.
  - If recall is at least 0.9 with no false positives, adopt it as a standing publish check.
- **E6: long declarations.**
  - Task: `book` at 50 and 80 lines, `describe` at 25 arms.
  - Variants: S vs P.
  - Metric: regressions in untouched lines.
  - If S has 2 or more regressions in 10, move in-body edits to P (or T, if E3 fails).
- **E7: discovery.**
  - Task: the booking change with no inventory in the prompt.
  - Variants: tools `callers(sym)` and `matchesOn(type)` vs discovery from publish diagnostics only.
  - Metric: missed caller or consumer, round trips.
  - Decides whether NOME-15 ships the discovery reads.
- **E8: composition.**
  - Task: state the requirement ("reject before opening time") without giving exact code.
  - Variants: S, P.
  - Metric: pass and type errors.
  - If the ranking flips, the c1 conclusions were format-transcription only.
- **E9: cross-file caller race.**
  - Task: a deterministic tool test. Add a caller of `book` in a third file between read and publish.
  - Metric: publish rejects with an unresolved-call diagnostic naming the new site.
  - This is a correctness gate, not a model metric.
- **E10: stub fill (H) and the catch-all ban.**
  - Task: step 3 only.
  - Variants: S rewrite vs filling compiler-supplied stub arms. Also include a reply carrying a `_` arm.
  - Metric: pass, catch-all rejected.
  - If H beats S by at least 2, exhaustiveness repair ships stubs as patches.
- **E11: second model.** Repeat E1 and E6 on a larger local gemma4-class model. If the ranking changes, the recommendation is model-specific.
- **E12: reviewability.** A human rates S and P tool calls and the resulting diffs for 10 changes. Metric: review time and errors spotted. Brief requirement; nobody has measured it.

## Draft decision

**Adopt provisionally for NOME-15. Open is a valid label for every item marked so.**

1. **Representation: S.** Address by qualified declaration name (module-qualified when ambiguous). The payload is complete Nome declaration text. The tool parses it as a declaration of the same kind before staging.
2. **How tools change each construct in the booking change:**
   - *Add a variant:* `replace Reason@h "type Reason = InvalidSlot | Conflict(booking: BookingId) | OutsideHours(open: Time)"`. Publish then reports every non-exhaustive consumer, with stub arms.
   - *Change a signature and its callers:* `replace book@h "<whole new book>"`, then `replace schedule@h` and `replace rebook@h` (whole declarations). How the agent finds the callers is open (E7): a `callers(book)` read before editing, or the unresolved-call diagnostic at publish naming each site and the required signature.
   - *Add an arm to each consumer:* `replace describe@h`, `replace httpStatus@h` and `replace auditLine@h`, each the whole function with one new explicit arm. A `_` arm over a closed type is rejected (proposed, untested; E10). Node-local arm insertion (P) is **open** pending E1, E3 and E6.
   - *Delete a declaration:* `delete legacyCheck@h`. It is refused while references remain, and the refusal names them.
   - **Open:** `rename`, overload addressing (`Decl#n`), and the discovery reads `callers` and `matchesOn`.
3. **Guards and publish.**
   - Every write carries the read hash of its declaration. The batch stages against one snapshot.
   - Publish re-resolves callers and consumers against the current project, validates the whole candidate, and commits atomically against the revision it validated. Nothing is written on any failure.
4. **The stale-rejection contract.** The batch is rejected whole and nothing is written. The rejection lists every stale declaration with:
   - its address;
   - the expected and current hash;
   - its **current text**;
   - any change in the caller or consumer inventory relevant to the batch.

   A hash-only rejection is not allowed under S [E: 0/5 and 4 clobbers, with the confound below]. A clobber check at publish is proposed but not adopted until E5.
5. **Scope of the one repair round.** One round, all diagnostics Nome-worded and tied to the operation or declaration, no javac text. It covers:
   - a malformed fragment, naming the declaration and the unclosed block;
   - a stale or wrong hash, with the fresh text;
   - an unknown or ambiguous symbol, with nearest matches or overload candidates;
   - an unresolved call, with the required signature and the affected sites;
   - a non-exhaustive match, with typed stub arms (allowed in drafts, rejected at publish);
   - a delete blocked by references, naming them.

   No silent auto-repair.
6. **Rejected, and why.**
   - *T as an agent format:* 2/10, off-schema nodes and invalid JSON, longest replies [E]; it is also a second syntax for reviewers [O].
   - *L as an agent format:* 4/10, and one off-by-one passed its own guard and misplaced 3 arms [E].
   - *Per-file revisions:* they cause false stale rejections [O].
   - *Delete as an empty replace:* a truncated payload could erase a declaration [O].
   - *Auto-closing braces:* it hides malformed payloads [O].
   - *P is not rejected.* It is deferred: its failures were concentrated in a notation the bench can change.
7. **What reopens this.**
   - S below 8/10 after one repair round (E1).
   - P with fixed notation reaching S plus 2 (E3).
   - S drifting 2 or more times in 10 on long declarations (E6).
   - S-BARE with a read path matching S-FRESH (E4, which relaxes the contract).
   - The ranking flipping on a second model (E11) or on composition (E8).

   **This decision rests on a 1-sample lead over L and a 3-sample lead over P and T, on one model.**

## Errors in the transcript

**Round 4 (orchestrator, subject checks)**

1. **"the model's first batch, which was correct, was rejected" is wrong.** The batch was a canned correct batch pasted into the prompt ("You sent this batch:"), the same for every sample [E: `prompts/c2/S-BARE.md`, `P-BARE.md`]. So c2 measures copying a shown correct answer plus a hash or text update. This likely explains P going from 2/10 in c1 to 4/5 in c2, and it inflates every c2 pass rate.
2. **The S-BARE arm was rigged against S.** It offered no `read` operation, did not show the concurrent line, and asked for "only the corrected JSON array". A whole-declaration rewrite could not preserve a line the model never saw. The 4/5 clobbers show that a hash-only rejection with no re-read path is unsafe for S. They do not show that the model ignores available information. The round 5 turns call this "worse than predicted" model behavior.
3. **"The token predictions held only for T: T replies averaged 1.33x S's length" is imprecise.**
   - The critic's prediction of at least 1.5x S failed.
   - The Minimalist's prediction of at least 1.3x S held.
   - The JVM pragmatist's prediction of at least 1.5x P held (2.95x).
   - The measure was characters, not tokens, and the turn's own note says no token count was recorded. "Mean reply chars" is not in `scores.md`, so I could not verify it there.
4. **The prediction summary leaves things out.**
   - It omits the Edit-protocol engineer's prediction (T at least 4/5), which failed.
   - "S came in below every prediction (7–8/10 or better)" overstates: the engineer gave no number for S.
5. **Failure counts are first-error only.** For example, S-2 drops the closing `}` in four declarations (`httpStatus`, `auditLine`, `schedule`, `rebook`), and P-6 also omits `after` [E]. The per-class counts understate how often errors co-occur.
6. **The "tool would parse" stand-in is a brace-balance and golden-token check.** Its strictness choices set outcomes: a leading comma in the parameter payload was a rejection (4/10 of P), never tested against a parser that tolerates it.
7. **The prompts supplied the exact text of every new construct and the full inventory.** c1 therefore tests transcription into a format, not composing the change or finding targets. This limit is stated only partly.
8. **Deviations from the protocol, not flagged.** c1 used 10 samples (the protocol says 5), though debaters asked for it. Scoring was by script, not by reading.

**Layout**

9. **Transcript notes sit above the turn they describe.** For example, "65 samples…" sits above the Round 4 header. The note "second attempt still over (607 > 600), appended as-is" follows the failed research turn, so it must belong to the Type-safety designer's round 2, which was therefore appended over the limit. This is ambiguous to a reader.
10. **Round 1 recorded a research failure; no fallback briefing exists.** The only external sources are CodeStruct (from the brief) and the Aider page (introduced by the critic, not verified here).

**Debaters**

11. **Model-behavior critic, round 5: "P scored 4/5 in C2 and C3, both single-operation tasks."** C2 was the full 9-operation batch; only C3 was single-operation. The critic's "P for single inserts" inference rests on this.
12. **Model-behavior critic, round 5: "S-2 drops it in three declarations".** It is four.
13. **Type-safety designer, round 5 ("S drift 0/10 in c1"), and Minimalist, round 5 ("c1 S had none").** Only 5 c1 S samples applied, so drift was observable in 5, not 10.
14. **Type-safety designer, round 5: "Gemma invented path notation".** Of P's 8 c1 failures, only 1 was an invented path (`describe/body`). 4 were a payload separator, 2 an omitted index, 1 a misattributed hash.
15. **Edit-protocol engineer, round 3, adopts "empty text deletes" from the Minimalist.** The Minimalist withdrew it in the same round. The engineer moved to an explicit delete in round 5, so the inconsistency is resolved but remains in round 3.

## Orchestrator corrections after judgment

The judge's errors 1–8 in the Round 4 turn are accepted and recorded in the transcript as Round 6 (correction plus erratum). One result came from the judge's E3 step 1, which needed no new samples: re-scoring the c1 P replies with a parser that strips a leading `,` or `|` raises P from 2/10 to **4/10**, against S's 5/10. This narrows the S–P gap to one sample and strengthens H2. It does not change the draft decision, which already holds P open pending E1, E3 and E6.

## Cost

Token counts are as each runner reported them. Claude sub-agent counts are context tokens, not billed tokens. A resumed agent logs only the increase in its count. Codex counts include its cached context on each resumed turn.

| Runner / model | Tokens | Notes |
|---|---|---|
| Claude Opus (3 debaters, rounds 2, 3, 5) | 188,212 | 7 of 9 turns needed a re-prompt for length; the Type-safety designer's round 2 turn was appended at 607 words after two attempts |
| Claude Sonnet (Minimalist, rounds 2, 3, 5) | 58,377 | 3 of 3 turns re-prompted |
| Codex (Edit-protocol engineer, rounds 2, 3, 5) | 458,641 | Resumed session; each turn re-reads the growing transcript |
| Codex (Independent reviewer, round 3) | 79,155 | |
| Perplexity relay (research failed) | 13,053 | Deep research timed out; the relay's `perplexity_ask` fallback was blocked by the permission classifier |
| Claude Opus (judge) | 82,272 | |
| gemma4:e4b-it-qat (laptop) | n/a | 65 samples (c1 40, c2 15, c3 10), 55 minutes; local and unmetered |
| **Total** | **≈ 880,000** | Under the 2,000,000 soft stop |

- The orchestrator session's own tokens are not counted. That includes building the edit applier (`research/NOME-2/check/`, 13 tests).
- No dollar estimate is given, because per-token prices for this account are not available here.

## Workflow notes from this run

- **Truncated subject samples.** The laptop Ollama defaulted to a 4,096-token context, and gemma's thinking plus a 2,300-token prompt filled it. Fixed in commit 979a778: endpoints may set `num_ctx`, and a reply stopped for length is now a failed sample. NOME-10's prompts were short enough not to be affected.
- **Copilot runner.** From the next discussion, the model-behavior critic runs on Gemini and the JVM pragmatist on GPT-5.2, both through the GitHub Copilot CLI (commits 48c2e01, ef53a5a). NOME-2 kept Claude for both so their turns stayed comparable across rounds.
- **Length re-prompts** were the most common protocol event: 10 of 12 Claude debater turns. A 500-word target in the prompt was not enough.
- **Open protocol question for the maintainer:** move each `> note` line under the turn header it describes, rather than above it (judge error 9).
