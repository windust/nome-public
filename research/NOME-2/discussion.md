
## Round 0 · Orchestrator · claude/brief

Real discussion for NOME-2 (S02: AST editing and compiler feedback). The question, the three edit representations to compare (guarded line edits, symbol-addressed text fragments, structured subtree edits), the booking change used as the shared example, the rubric, and the evidence carried over from NOME-10 are in [brief.md](brief.md) [Evidence: research/NOME-2/brief.md] [Evidence: NOME-2]. This is the first run with the edit-protocol engineer, a debater on Codex.

> Relay agent tokens only. The orchestrator did not retry the blocked fallback itself.

## Round 1 · Researcher · perplexity/deep-research

**Turn failed:** Perplexity deep research timed out; the relay's perplexity_ask fallback was blocked by the session permission classifier. No research briefing this round. Debaters were told to rely on the brief's evidence (NOME-10 outcome, CodeStruct, the toolchain) and to mark missing evidence. [Evidence: orchestrator log]

> re-prompted: over word limit (717 > 600); second attempt still over (607 > 600), appended as-is

## Round 2 · Type-safety designer · claude/opus

The research round failed, so the only external evidence is CodeStruct, cited in the brief.

### (a) Rubric weights
1. **Diagnostics and repair.** This is the only edit-loop property measured so far: one Nome-worded repair round took 52/54 to 54/54 [Evidence: research/NOME-10/outcome.md].
2. **Stale-view safety.** A silent edit to a stale view is the edit-level version of an implicit null [Opinion].
3. **Target accuracy.** With symbol addressing, a wrong place is a resolution error. With line addressing, it is a silent success [Opinion].
4. **Small-model reliability.** CodeStruct reports +20.8 points for a small model with AST-entity edits [Evidence: https://arxiv.org/html/2604.05407]. That result is not on Nome or gemma [Hypothesis].

### (b) T for structure, S for bodies, symbol-hash guards
The address is a qualified symbol path, such as `Reason` or `Booking.book` [Opinion]. Each `read` returns a per-symbol hash, and each write carries `expect`. T payloads are parsed as the node kind the path expects. S is used only for whole function bodies, where a typed payload costs more than it saves [Hypothesis].

```
read Reason, Booking.book                -> text, h0, h1
1 insert Reason/variants after Conflict node "OutsideHours(open: Time)" expect h0
  -> PUBLISH_BLOCKED: describe, httpStatus, auditLine non-exhaustive; stub arms attached
2 replace Booking.book text "fn book(..., opensAt: Time): BookResult {...}" expect h1
  -> PUBLISH_BLOCKED: Clinic.handle, Tests.bookOk miss opensAt; call stubs attached
  apply stubs#callers fills {opensAt: "clinic.opensAt"}
3 apply stubs#arms fills {httpStatus: "422", describe: "...", auditLine: "..."}
4 delete Booking.legacyCheck expect h2   -> ok, 0 references
```

Edits stage into a draft that holds **typed holes**. Publish refuses any hole or type error [Opinion]. `add arm` rejects a `_` arm over a closed type, which blocks the invented catch-alls seen in NOME-10 [Evidence: research/NOME-10/outcome.md, S-3].

### (c) Rejections
Every rejection is one structured, Nome-worded result. None carries javac text.
- `STALE`: the expected hash, the current hash, and the symbol's **current text**. Repair then takes one round trip, with no file re-read [Hypothesis].
- `NOT_FOUND`: the three nearest symbol paths.
- `BAD_NODE`: the node kind expected and where the parse failed.
- `PUBLISH_BLOCKED`: each error at its cause site, such as "`Reason.OutsideHours` is not handled in `httpStatus`", plus a stub patch for the agent to fill in (H20).

### (d) Prediction (gemma4:e4b, 10 samples per variant)
- **Task:** give the model both files, with line numbers and symbol hashes, and ask for steps 1–4 as edits.
- **Variants:**
  - L: line range plus expected text.
  - S: symbol plus full replacement text.
  - T+S: the JSON ops above, with the compiler stubs supplied.
- **Scoring:** apply the edits with a script. A sample passes only if:
  - all three consumers have an `OutsideHours` arm and no catch-all;
  - `book` takes `opensAt` and checks it;
  - every caller is updated;
  - `legacyCheck` is gone;
  - nothing else changed.
- **Predicted:** L passes at most 5/10, because line numbers shift after step 1. S passes at least 7/10, failing on drift in untouched lines. T+S passes at least 8/10 [Hypothesis].
- **What would change my position:** if T+S has 3/10 or more malformed JSON payloads while S has none, I would drop to S plus guards.

**Stale check:** send one `STALE` rejection per format, either with the current text or as a bare "rejected". Predicted one-round repair: at least 8/10 with the current text, at most 5/10 with the bare rejection [Hypothesis].

**Strongest objection to my position:** gemma has seen far more diffs and search/replace blocks than typed JSON AST ops, so T's payloads may cause more generation errors than the misaddressing they prevent, and CodeStruct's small-model gain may not carry over to Nome.

> re-prompted: over word limit (717 > 600)

## Round 2 · JVM pragmatist · claude/opus

**Position:** S plus a small T core. Agents address code by symbol and write plain Nome text, and every call carries a revision guard. Only `delete` and `rename` are structural, because they carry no payload to get wrong. [Opinion] The research round failed, so CodeStruct is my only external evidence. It measured entity-addressed reads and syntax-validated edits, which S also provides, not typed-node payloads. [Evidence: https://arxiv.org/html/2604.05407] Whether typed payloads add anything is unmeasured. [Hypothesis]

**(a) Weights**
1. **Diagnostics and repair:** one Nome-worded repair round fixed every failure seen. [Evidence: research/NOME-10/outcome.md, c1]
2. **Reviewability:** S payloads produce ordinary diffs; T payloads are JSON trees. [Opinion]
3. **Small-model reliability:** Nome text sits near gemma's Java prior; a node schema does not. [Hypothesis]
4. **Implementation cost:** NOME-14's AST already has spans, so mapping a symbol to its span and re-parsing is small. A typed schema for every construct is large. [Evidence: research/NOME-2/brief.md] [Opinion]

**(b) Booking change** (address `file::Decl[.member]`; `rev` is the file hash from `read_symbol`)

```
read_symbol("booking.nome::Reason") -> {text, rev:"a1"}
replace_symbol("booking.nome::Reason", rev:"a1",
  "type Reason = InvalidSlot | Conflict(booking: BookingId) | OutsideHours(open: Time)")
replace_symbol("booking.nome::book", rev:"a2", "<book with opensAt: Time + guard>")
  -> 2 callers broken: Clinic.schedule, BookingTest.books
replace_symbol("clinic.nome::Clinic.schedule", rev:"c1", "...")  // per caller
replace_symbol("consumers.nome::httpStatus", rev:"b1", "...")    // describe, auditLine too
delete_symbol("booking.nome::legacyCheck", rev:"a3")
commit(batch)
```

The check after each call lists what that call broke, so the agent does not have to find the callers alone. [Opinion]

**(c) What the check returns**
- Stale edit: `stale: booking.nome changed since a1; current Reason: <text>, rev a4`. Returning the fresh text saves a round. [Hypothesis]
- Wrong target: `no symbol book2; did you mean book?` [Opinion]
- Bad edit: a Nome-worded error at the symbol path. Exhaustiveness errors list the missing consumers with a stub arm to paste. [Evidence: research/NOME-10/outcome.md, tooling item 4]
- Publish gate: nothing is written until the whole batch compiles. A failing batch is rejected as a whole, with diagnostics. [Opinion]
- `delete_symbol` refuses while references remain, and names them. [Opinion]

**(d) Prediction P-S1**
- Task: steps 1–4 on the two files, shown with line numbers. Callers and consumers are not named.
- Variants: L is `replace_lines(file, from, to, expect, text)`; S is as in (b); T is JSON ops with typed nodes.
- Scoring: 10 samples per variant, applied by script in the order emitted. A sample passes if all four steps are correct, no unrelated line changed, and the payload is well-formed.
- Prediction: S passes at least 8 of 10. L passes at most 6 of 10, mostly from stale line numbers after earlier edits shift them. T passes at least 2 fewer than S, mostly from malformed nodes. [Hypothesis]
- If T ties S, typed payloads earn a place beyond delete and rename. If L ties S, symbol addressing is not worth building first. [Opinion]

**Missing evidence:** no study of edit formats on small models, or of stale-view rates in agent loops. [Opinion]

**Strongest objection to my position:** S makes gemma rewrite all of `book` to add one guard and one parameter. Every untouched line is a chance for silent drift the compiler will not flag, where a T insert touches only the new node. My preference for text payloads may be my persona's familiarity bias.

> re-prompted: over word limit (645 > 600)

## Round 2 · Minimalist · claude/sonnet

**(a) Dimensions I weight highest**

1. **Diagnostics and repair.** One Nome-worded repair round took NOME-10 annotation failures from 52/54 to 54/54 [Evidence: research/NOME-10/outcome.md]. Feedback is the proven lever, so what the checker says matters more than the edit format.
2. **Implementation cost.** Every operation is a permanent cost to the toolchain, the docs and the prompt. [Opinion]
3. **Small-model reliability.** Mixing two forms of one construct caused drift in NOME-10 [Evidence: research/NOME-10/outcome.md]. [Hypothesis] A larger edit vocabulary drifts the same way.
4. **Stale-view safety.** This guarantee needs mechanism, not convention. It is my blind spot: small must not mean unguarded. [Opinion]

**(b) Preferred representation: S, with one guard**

S has one operation, `replace`. The address is a symbol name, the payload is whole-declaration text, and `delete` is `replace` with empty text. Every call carries the file revision hash. [Opinion] The canonical formatter makes the diff match what T would produce.

```
read(file)                  -> rev=h1
1 replace Reason         rev=h1 "type Reason = InvalidSlot | Conflict(booking: BookingId) | OutsideHours(open: Time)"
2 replace Booking.book   rev=h2 "fn book(..., opensAt: Time): BookResult {...}"
  replace <each caller>  rev=h3 (callers listed by diagnostic)
3 replace Reasons.describe | httpStatus | auditLine   (3 calls, new arm each)
4 delete  legacyCheck    rev=h4
```

Each call returns a new `rev`. A batch applies to a scratch copy, and nothing is written until the publish check passes.

**(c) What the check must return**

- **Stale rev:** `STALE: Booking.book changed since h1. Current text: <decl>`. No extra read is needed.
- **Unknown symbol:** `NO SYMBOL Booking.bok. Did you mean Booking.book?`
- **Signature change:** `UNRESOLVED CALL Clinic.schedule line 31: book now takes opensAt: Time`, listing every caller.
- **Missing arm:** `NON-EXHAUSTIVE Reasons.httpStatus: missing OutsideHours. Patch: OutsideHours(open) => TODO`. The patch is a typed stub, not a catch-all.
- **Still used:** deleting a used symbol returns `STILL USED BY: ...`.

All messages use Nome terms; raw javac text never appears (NOME-10). [Evidence: research/NOME-2/brief.md]

**(d) Testable prediction** [Hypothesis]

- **Task:** the booking change, steps 1–4, with callers and consumers listed in the prompt.
- **Variants:** L (line ranges plus expected text), S (symbol plus declaration text), T (JSON AST-path ops).
- **Model:** gemma4:e4b, 5 samples per variant, scored by applying the edits with a small script.
- **Correct:** the edits apply with no target error, and the result matches the expected file after formatting.
- **Prediction:** S is correct in at least 4/5. L is correct in at most 3/5, from wrong line numbers. T is correct in at most 3/5, from malformed JSON or invented path syntax.
- **If T matches S:** I drop my cost objection, and the question reduces to diagnostics.
- **Second measure:** repair rounds needed after a Nome-worded rejection. Prediction: at most 1 for S.

**Evidence gap:** Perplexity timed out. The only external source is CodeStruct, which gained 20.8 points for a small model, but it tested syntax-validated entity edits, not S against T [Evidence: https://arxiv.org/html/2604.05407].

**Strongest objection to my position:** S replaces whole declarations, so a one-arm change to a large `match` re-emits the whole function. A small model can silently drop or alter an unrelated arm, a regression class that T's single-node insert avoids by construction.

> re-prompted: over word limit (715 > 600)

## Round 2 · Model-behavior critic · claude/opus

**Position:** S is the main format: a symbol address, a hash guard and a Nome source payload. `delete`, `rename` and `callers` take no payload. Agents get no L, and I reject typed-node payloads. Research failed, so my only new source is Aider. [Opinion]

**(a) Rubric weights**
1. Small-model reliability: if gemma-class models cannot use it, the local loop fails. [Opinion]
2. Target accuracy: Aider dropped line numbers because GPT-4 Turbo was "terrible" with them [Evidence: https://aider.chat/docs/unified-diffs.html]. Symbol names are tokens the model has already read. [Hypothesis]
3. Diagnostics and repair: one Nome-worded repair round closed every compile-class failure [Evidence: research/NOME-10/outcome.md].
4. Round trips: a rejection that carries the fix saves a re-read. [Opinion]

**(b) Booking change**

The address is `Decl` or `Decl.member`, and `Decl#n` picks an overload. `read` returns text plus a hash, and every write carries that hash.

```
read Reason, book, legacyCheck, callers(book)
  -> h1..h4, callers [Clinic.schedule@h5]
replace Reason@h1 "type Reason = InvalidSlot | Conflict(booking: BookingId) | OutsideHours(open: Time)"
replace book@h2 "fn book(..., opensAt: Time): BookResult { if (request.slot.start < opensAt) { return Rejected(reason = OutsideHours(open = opensAt)) } ... }"
replace Clinic.schedule@h5 "...book(req, all, id, clinic.opensAt)..."
publish -> E non-exhaustive: Reasons.describe, httpStatus, auditLine miss OutsideHours
           stub: OutsideHours(open) => todo<Int>  (h6..h8)
replace Reasons.httpStatus@h7 "...OutsideHours(open) => 422..."  (same for h6, h8)
delete legacyCheck@h4
publish -> ok
```

Edits are staged, and `publish` applies them as one atomic batch. That is about 4 round trips. [Hypothesis]

**(c) Wrong or stale edits**
- Stale hash: `book changed since your read`, plus the current text and the new hash, so the retry needs no read. [Opinion]
- Unknown symbol: `no symbol Reasons.httpStatuss; did you mean Reasons.httpStatus`. Overloads: the candidates with their signatures. [Opinion]
- Payload parse error: the line within the fragment and a Nome-worded expected token. Type errors come per symbol with a stub patch, never as javac text [Evidence: research/NOME-10/outcome.md].
- `publish` lists every symbol whose text changed beyond the declared edit. This guards against silent body regeneration. [Hypothesis]

**(d) P1, gemma4:e4b, 5 samples per variant**
- Task: steps 1–4 across both files. The L prompt shows line numbers; the T prompt shows JSON schemas.
- Variants: L (range plus expected text), S (the calls above), T (JSON operations with typed nodes).
- Scoring: a script applies the edits in emitted order, then I read the result. A full pass means all four steps land, the files parse, no unrelated lines change, and there is no catch-all arm.
- Prediction:
  - S: at least 4/5 full passes.
  - L: at most 2/5 (off-by-one ranges, and ranges that go stale after line shifts).
  - T: at most 2/5 (malformed JSON, invented node kinds).
  - T output tokens are at least 1.5× S's.
- If T reaches at least 4/5 at comparable cost, my preference for text payloads falls. [Hypothesis]

**P2:** a stale view, where `book` changed after the read. Under S, at least 4/5 samples succeed on the one retry; under L, fewer than 3/5 do. [Hypothesis]

Neither prediction has been run, so both stay hypotheses until scored. [Opinion]

**Strongest objection to my position:** S regenerates whole bodies. On large functions a small model can drop or lazily elide lines (Aider saw this with SEARCH/REPLACE). The address check misses that, and T avoids it by construction. If the changed-text check is noisy, T wins, and P1's short function will not show it.

## Round 2 · Edit-protocol engineer · codex/default

[Opinion] Lead with T for the booking change. Benchmark it against S and L before committing to the protocol.

- [Opinion] **Target accuracy.** Resolve declaration names and variant keys, and enumerate callers through symbol resolution. A signature change needs every call site.
- [Opinion] **Stale-view safety.** Guard each edited subtree and recheck the caller and consumer sets at publish. A new caller can invalidate a batch even when every edited node still matches.
- [Opinion] **Diagnostics and repair.** Return the exact target and a repair the agent can apply in one turn. [Evidence: research/NOME-10/outcome.md] One Nome-worded repair round fixed both required-annotation failures.
- [Opinion] **Small-model reliability.** Measure whether gemma can emit valid calls with correct payloads before paying to build a full operation surface.

[Opinion] Use module-qualified symbols, named children and variant-keyed arms. `read` returns guarded handles for individual call nodes and match expressions, including multiple occurrences within one function. Below, `calls` and `matches` are shorthand for one explicit operation per returned handle. The fixture supplies each caller’s opening-time expression and the expected output for each consumer. Payload constructors denote typed AST nodes.

```text
view = read(Booking.Reason, Booking.book, Booking.legacyCheck,
            callersOf=Booking.book, matchesOn=Booking.Reason)
tx = begin(view)
# 1
insert(tx, Booking.Reason/variants, Variant(OutsideHours, Field(open, Time)))
# 2
insert(tx, Booking.book/params, Param(opensAt, Time), at=end)
insert(tx, Booking.book/body, If(Lt(Path(request,slot,start), Ref(opensAt)),
       Return(Ctor(Rejected, reason=Ctor(OutsideHours, open=Ref(opensAt))))),
       after=view.invalidSlotGuard)
insert(tx, calls[*]/args, fixture.openingTimeNodeByCaller[*], at=end)
# 3
insert(tx, matches[Reasons.describe]/arms, Arm(OutsideHours,[open],Text("Clinic closed")))
insert(tx, matches[Reasons.httpStatus]/arms, Arm(OutsideHours,[open],Int(422)))
insert(tx, matches[Reasons.auditLine]/arms, Arm(OutsideHours,[open],Text("outside_hours")))
# 4
delete(tx, Booking.legacyCheck)
publish(tx)
```

[Opinion] Publish atomically and return canonical Nome source and diff on success. On failure write nothing. Return a diagnostic code, Nome message, operation index where applicable, resolved path and span, and expected versus actual. For stale edits return the current revision and changed targets or reference sets for reread. For unresolved calls list the required signature and affected sites. For missing arms supply a guarded patch with result-typed stubs. Allow stubs in draft previews and reject them at publish.

[Evidence: research/NOME-2/brief.md] Nome has no edit tool yet. [Evidence: research/NOME-10/outcome.md] The prior consumer check named the consumers and did not compare edit representations.

[Hypothesis] Give gemma4:e4b the complete booking fixture and equivalent target information. Sample five outputs each as guarded L ranges, S symbol replacements, and T node calls. Score by reading or applying. Pass requires all four steps, every caller and explicit arm, and preserved unrelated behavior. Predict T passes at least 4/5 and beats L by at least one. Track wrong targets, rejected edits, regressions, tokens and round trips. If S ties T with lower cost, favor S.

**Strongest objection to my position:** [Hypothesis] Typed payloads and handles may cost gemma more errors than structured targeting saves.

## Round 3 · Type-safety designer · claude/opus

**Concessions.**
- The JVM pragmatist, the Minimalist and the Model-behavior critic all predict that typed payloads lose to malformed nodes. The Edit-protocol engineer's opening shows why: `If(Lt(Path(request,slot,start), Ref(opensAt)), Return(Ctor(...)))` is a constructor tree gemma has never seen. I withdraw typed-constructor payloads as a default [Opinion].
- The Edit-protocol engineer is right that per-symbol hashes miss a caller added after the read. Publish must recheck the caller and consumer sets, not only the edited nodes. My guard had that hole [Opinion].
- I adopt the Model-behavior critic's check that publish lists every symbol whose text changed beyond the declared edit [Hypothesis].
- I adopt the JVM pragmatist's rule that `delete` refuses while references remain and names them [Opinion].
- The Model-behavior critic's Aider citation is the only outside evidence against line numbers [Evidence: https://aider.chat/docs/unified-diffs.html].

**Where I still disagree.** The Minimalist and the Model-behavior critic each name, as their own strongest objection, that S re-emits whole bodies and can silently drop an arm. I agree, and that is the case for sub-node addressing [Opinion]. The debate has run together two separate axes:
- **Granularity:** replace the whole declaration, or insert one sub-node.
- **Payload:** Nome text, or a constructor tree.

My opening's T+S was really sub-node addresses with Nome-text payloads, each parsed as the node kind its path expects. That pairing has not been tested on its own [Hypothesis].

**Check A (format), the variants I want.** Use gemma4:e4b, 10 samples per variant, as the NOME-10 judge asked.
- **L:** `replace_lines(file, from, to, expect, text)`.
- **S:** `replace Decl@hash "<whole declaration>"`, with `delete Decl@hash`.
- **T-text:** `insert Reason/variants "OutsideHours(open: Time)"`, `insert book/params "opensAt: Time"`, `insert book/body after <guard> "<if…>"`, `insert httpStatus/arms "OutsideHours(open) => 422"`, `delete legacyCheck`.
- **T-ctor:** the Edit-protocol engineer's constructor syntax.

**Fixture.** The prompt names every caller and consumer, so every variant gets the same target information. Pad the fixture so drift can show, a gap the Model-behavior critic named:
- `book` is at least 25 lines;
- each consumer `match` has at least 5 arms.

**Scoring.** A script applies the edits in the order emitted. A sample passes when all four steps land, both files parse, no catch-all appears, and the formatted diff outside the target spans is empty. Count these separately:
- malformed payload;
- wrong or unresolved target;
- drift outside the target;
- missed caller or consumer;
- output tokens.

**Predictions** [Hypothesis]:
- L passes at most 5/10.
- S passes at least 7/10, and drifts outside the target in at least 1/10.
- T-text passes at least 8/10, with 0 drift.
- T-ctor has at least 3/10 malformed payloads.

**What changes my position:**
- If T-text does no better than S on both passes and drift, sub-node inserts are not worth building, and I join the S-plus-guards camp with the changed-text check.
- If T-ctor matches T-text, typed payloads come back.

**Check B (stale repair).** Change `book` after the read. Feed one stale rejection, either with the current text or as a bare "rejected", in the S and T-text formats. Predicted one-round repair: at least 8/10 with the current text, at most 5/10 with the bare rejection [Hypothesis]. The JVM pragmatist, the Minimalist and the Model-behavior critic all predicted the current-text side, so a bare-rejection control is what makes it a test rather than a consensus.

**Strongest objection to my position:** T-text needs an address grammar for sub-nodes (`book/body after <guard>`), and gemma may invent those paths just as it invents constructors, so the drift T-text avoids could return as wrong targets.

> re-prompted: over word limit (602 > 600)

## Round 3 · JVM pragmatist · claude/opus

**Concessions**

- **Per-symbol hashes beat my per-file `rev` (Type-safety designer, round 2).** In my round 2 transcript, each edit to `booking.nome` would have invalidated the next one's `rev`, a false stale rejection. [Opinion]
- **Recheck the caller set at publish (Edit-protocol engineer, round 2).** A caller added after the read can break a batch even when every edited node still matches its hash. I missed this. [Opinion]
- **Whole-declaration regeneration is S's real weakness.** All S-leaning turns named it. I adopt the critic's guard (round 2): publish reports any symbol whose text changed beyond the declared edit. [Hypothesis]

**Merge: node paths, Nome-text payloads**

The remaining fight is about the payload, not the address. The engineer's typed constructors (`If(Lt(Path(request,slot,start), Ref(opensAt)), ...)`) are a second syntax for Nome that reviewers do not read and gemma has never seen. [Opinion] I propose node-level paths, like the Type-safety designer's `Reason/variants`, carrying Nome text parsed as the node kind the path expects. A bad parse returns `BAD_NODE`. [Opinion]

```
insert Reason/variants@h0 "OutsideHours(open: Time)"
insert book/params@h1 "opensAt: Time"
insert book/body@h1 after=guard[0] "if (request.slot.start < opensAt) { return Rejected(reason = OutsideHours(open = opensAt)) }"
insert Clinic.schedule/call[book]/args@h5 "clinic.opensAt"
insert httpStatus/arms@h7 "OutsideHours(open) => 422"     // describe, auditLine likewise
delete legacyCheck@h4
publish
```

Small payloads avoid body drift, and the diff stays plain text. [Hypothesis]

**Fixture fairness:** the engineer's `fixture.openingTimeNodeByCaller` hands T the answer other variants must write. Every variant gets the same information. [Opinion]

**Round 4 check (gemma4:e4b, 10 samples per variant)**

- **Same prompt for all:** both files with line numbers and per-symbol hashes; the output of `callers(book)` and `matchesOn(Reason)`; `clinic.opensAt`; code 422.
- **Variants:**
  - **L:** `replace_lines(file, from, to, expect, text)`.
  - **S:** symbol plus whole-declaration text.
  - **P:** node path plus Nome text, as above.
  - **T:** the engineer's typed JSON constructors.
- **Pass:** a script applies the edits in emitted order, and all of these hold:
  - `Reason` has `OutsideHours(open: Time)`;
  - `book` has `opensAt` and the guard before the conflict loop;
  - every listed caller passes `clinic.opensAt`;
  - each consumer has an explicit `OutsideHours` arm and no catch-all;
  - `legacyCheck` is gone;
  - the formatted diff outside these regions is empty.
- **Logged:** malformed payloads, wrong targets, unrelated-line drift, output tokens.
- **Predictions:** [Hypothesis]
  - P at least 8/10.
  - S at least 7/10, failures mostly drift.
  - T at most 6/10, mostly malformed or invented constructors.
  - L at most 5/10, from shifted line numbers.
  - T uses at least 1.5× P's output tokens.
- **Decision rules:** [Opinion]
  - If T beats P by at least 2, typed payloads win, and my reviewability objection becomes a rendering task: show the canonical diff.
  - If S ties P, build S first, since it is cheaper.

**Second check:** I endorse the Type-safety designer's stale test as written: `STALE` with current text versus a bare rejection, scoring one-round repair. [Hypothesis]

**Strongest objection to my position:** P adds a path grammar (`call[book]/args`, `guard[0]`) that gemma must learn, the kind of new notation my persona objects to. Whether gemma addresses `guard[0]` correctly is as untested as T's constructors.

> re-prompted: over word limit (650 > 600)

## Round 3 · Minimalist · claude/sonnet

**Concessions**

- **Edit-protocol engineer, round 2:** a file hash does not guard a signature change, because a new caller can appear after the read. `publish` must recheck the caller and consumer sets. I add that. [Opinion]
- **Model-behavior critic, round 2:** `publish` lists every symbol whose text changed beyond the declared edit. This answers my own objection and costs no new edit operation. I adopt it. [Opinion]
- **JVM pragmatist, round 2:** `delete` is not `replace` with empty text, because it needs its own `STILL USED BY` refusal. I withdraw that. S has two operations: `replace` and `delete`. [Opinion]
- **Type-safety designer, round 2:** a rejection that carries current text and a stub patch works for every variant. It cannot separate L, S and T, so the check should score the formats. [Opinion]

**Where I hold**

The Engineer's T transcript uses `calls[*]`, `matches[...]` and fixture-supplied arm payloads. Each shorthand hides several explicit operations, so the transcript understates T's cost. T also needs a node-constructor schema (`Variant`, `Param`, `If`, `Lt`, `Ctor`), a second grammar beside Nome's. That cuts against a grammar small enough for the prompt (H21, untested) [Evidence: research/NOME-10/outcome.md]. [Hypothesis] Nome text sits nearer gemma's prior than node constructors do.

**Merged check for round 4**

All variants get the same prompt: both files with line numbers and symbol hashes, named callers and consumers, and the expected values (`OutsideHours` is 422, and so on). I add one change: `book` is about 25 lines, so drift in untouched lines can show. The Critic is right that a short function hides it. [Hypothesis]

- **L:** `replace_lines(file, from, to, expect, text)`.
- **S:** `replace(symbol, rev, text)` and `delete(symbol, rev)`.
- **T:** JSON ops with `{"kind": ...}` nodes, one explicit op per call site and arm, with no `[*]` shorthand.

**Run:** gemma4:e4b, 10 samples per variant, applied by script in emitted order. A guard mismatch is a rejection, and the sample gets one repair round with a Nome-worded message.

**Pass:** all four steps land, the result parses, and after formatting it matches the expected file. That means zero extra changed lines, no catch-all arm, every caller updated and `legacyCheck` gone.

**Counted separately:** wrong target, rejected edit, regression (an untouched line changed), malformed payload, output tokens and repair rounds.

**Predictions** [Hypothesis]

- **S:** at least 7/10 pass, with at most 2/10 regressions.
- **L:** at most 5/10, from ranges that go stale after earlier edits.
- **T:** at most S minus 2, with at least 1.3× S's output tokens.
- **After one repair round:** S passes at least 9/10.

**What changes my position**

- If T passes at least as often as S, with 0 regressions where S has 2 or more, I concede T for edits inside bodies.
- If L ties S, I drop symbol addressing as the first thing to build, since L is cheapest to implement.

**Evidence gap:** no results exist yet. Apart from NOME-10's repair-round finding, everything above is hypothesis or opinion.

**Strongest objection to my position:** S's whole-body rewrite is the regression channel T closes by construction. If gemma drifts even slightly on a 25-line `book`, the `publish` changed-text check only detects it afterwards, and every drift costs a repair round that T would not need.

> re-prompted: over word limit (669 > 600)

## Round 3 · Model-behavior critic · claude/opus

**Concessions**
- Edit-protocol engineer (round 2): per-symbol hashes are not enough. A caller added after the read leaves every edited hash unchanged, yet the batch is incomplete. I adopt its publish-time recheck of caller and consumer sets. [Opinion]
- JVM pragmatist: its file-level `rev` rejects edits to `book` when an unrelated symbol changed. Use a symbol hash plus a dependency-set hash. [Opinion]
- Type-safety designer (round 2): `apply stubs#arms fills {...}` is a fourth variant I missed. Gemma emits only the arm expressions (`422`), the smallest payload proposed, and it could beat S on step 3. [Hypothesis]

**Disagreements**
- **The Edit-protocol engineer's typed constructors.** They nest `If(Lt(Path(...)), Return(Ctor(...)))` four deep. That notation has no training prior, and I predict gemma fails there. [Hypothesis] Its targets also come from the fixture (`view.invalidSlotGuard`), so in the check every variant must get the same target information. [Opinion]
- **The Minimalist's "`delete` is empty `replace`".** I want an explicit `delete` that refuses while references remain (pragmatist). An empty or truncated payload can silently erase a declaration. [Opinion]
- **Our convergence.** Four Claude debaters favoring S is a record of positions, not evidence. We all named the same weakness: regenerating whole bodies. [Evidence: research/NOME-2/discussion.md, round 2]

**Round 4 checks (gemma4:e4b, 10 samples per variant)**

All checks use one fixture: both files, with line numbers and symbol hashes. Callers and consumers are not named. A script applies the edits in emitted order.

**Pass** requires all of these:
- `Reason` has `OutsideHours(open: Time)`.
- `book` takes `opensAt: Time` and guards with `Rejected(reason = OutsideHours(open = opensAt))`.
- Every caller passes the new argument.
- Three consumers have an `OutsideHours` arm, with no `_` or default arm.
- `legacyCheck` is gone.
- Every other declaration is token-identical after whitespace normalization.

Each failure is logged as an *apply error*, *wrong target*, *regression* or *incomplete step*. Output tokens are logged as well.

**C1, format comparison.**
- Variants:
  - L: a range plus the expected text.
  - S: a symbol plus text.
  - T: JSON operations with typed nodes from a given schema.
  - H: S for steps 1, 2 and 4, then gemma fills the stubs in a canned diagnostic.
- Prediction:
  - S at least 8/10, and H at least matches S.
  - L at most 5/10.
  - T at most 5/10, with at least 3 apply errors, and at least 1.5× S's tokens.
- If T reaches 8/10, typed payloads earn a place beyond `delete` and `rename`. [Hypothesis]

**C2, stale view.**
- Setup: `book` changes after the read.
- Variants: the rejection carries the current text and hash, or it is a bare "stale".
- Prediction: one-round repair succeeds in at least 8/10 with the text and at most 5/10 bare. This merges my P2 with the Type-safety designer's stale check. [Hypothesis]

**C3, long-body drift.**
- Setup: `describe` has 12 arms, and only step 3 is asked for.
- Variants: S replaces the whole `describe`; T inserts one arm; H fills the stub.
- Prediction: S has at most 1/10 regressions. If S has 2 or more, arm additions move to T or H, and I accept that. [Hypothesis]

**Strongest objection to my position:** C1's short functions flatter S. If C3 shows drift at only 12 arms, real Nome code will be worse, and a regression the compiler cannot see outweighs my token-cost argument for S.

## Round 3 · Edit-protocol engineer · codex/default

**Type-safety designer.** [Evidence: research/NOME-2/discussion.md] The hybrid gives T+S compiler-supplied stubs. [Opinion] Keep typed stubs for a separate repair check. For the first-pass comparison, give all three formats the same caller and consumer inventory so the result speaks to edit representation.

**JVM pragmatist.** [Evidence: research/NOME-2/discussion.md] The CodeStruct analogy supports entity-addressed, syntax-validated editing and leaves typed payloads untested. [Opinion] I concede that S can deliver that part of the design. Compare resulting source diffs for reviewability, and count the effort of defining and maintaining T’s schema separately.

**Minimalist.** [Evidence: research/NOME-2/discussion.md] S can express deletion as replacement with empty text. [Opinion] Use that contract for S and one guarded batch for every format. Give each batch a single base snapshot so L can use original coordinates and avoid shifts caused by its own edits.

**Model-behavior critic.** [Evidence: research/NOME-2/discussion.md] The critic predicts invented T node kinds and points out that short declarations give S little room for accidental body drift. [Opinion] Count malformed payloads separately from unintended changes. Treat the result as specific to this booking fixture.

[Opinion] **Round 4.** Run five independent first-pass samples per format on gemma4:e4b with identical source, requirements, caller and consumer inventory, caller-specific opening expressions, and expected consumer outputs. Supply each format’s schema and address metadata. Use JSON arrays for all three, with no repair round or compiler stubs.

- [Opinion] **L:** `replace(file, firstLine, lastLine, expectedText, newText)`. Validate against the base and apply nonoverlapping ranges bottom-up.
- [Opinion] **S:** `replace(qualifiedDeclaration, expectedHash, newDeclarationText)`. Empty text deletes.
- [Opinion] **T:** guarded AST-path `insert` with typed JSON nodes and `delete` by declaration path. Supply handles for calls, matches and the insertion anchor.

[Opinion] The script rejects malformed, stale, ambiguous or conflicting edits and scores the whole batch. Pass requires the exact new variant, parameter and early guard after slot validation, the correct argument at every caller, explicit arms with the specified results in all three consumers, and deletion of `legacyCheck`. Compare the resulting files with a canonical golden result using the same whitespace normalization across formats. Every other source token must match. Report wrong targets, rejections, regressions and output tokens separately.

[Hypothesis] T passes at least 4/5 and beats L by at least one. [Opinion] If S matches T’s pass count with fewer tokens, start with S.

**Strongest objection to my position:** [Hypothesis] Even with a small schema and supplied handles, gemma may make more typed-node errors than whole-declaration regressions on this fixture.

## Round 3 · Independent reviewer · codex/default

Perplexity deep research timed out and the fallback was blocked, so round 1 produced no research briefing. Four of the five debaters use Claude models. I treat their agreement as a shared prediction with limited independence. My own familiarity with edit formats may differ from theirs and from gemma’s. [Evidence: research/NOME-2/discussion.md] [Opinion]

**Strongest counterexample.** As the Edit-protocol engineer’s round 2 proposal anticipates, add a caller in a different file after the agent reads the booking fixture. Every edited symbol can still match its original hash while the proposed signature change leaves the new caller broken. Require publish to validate the candidate against the current project, including caller and consumer sets, and commit atomically against the revision it validated. Exhaustiveness and call typing belong to the language. Snapshot guards, generated stubs, and atomic publish belong to the tool. [Evidence: research/NOME-2/discussion.md] [Hypothesis] [Opinion]

**Competing design.** Start with guarded symbol-addressed Nome text and an explicit delete operation that checks references. Compare it with node-path insertion carrying Nome text parsed as the expected node kind, as proposed by the Type-safety designer and JVM pragmatist in round 3. This lets the same experiment compare whole-declaration replacement with local insertion, then compare text with typed nodes at the same insertion granularity. [Evidence: research/NOME-2/discussion.md] [Opinion]

**Round 4.** The orchestrator will run gemma4:e4b on the booking change. Use five independent samples per variant under the protocol. Give guarded lines, symbol text, node-path text, and typed nodes the same source, caller and consumer inventory, insertion anchors, opening-time expressions, expected outputs, and equivalent format examples. Use one base snapshot for each batch, with line ranges resolved against that snapshot. Score first pass without stubs or repair. [Evidence: research/PROTOCOL.md] [Evidence: research/NOME-2/brief.md] [Opinion]

- **Pass:** The batch applies unambiguously. The result parses and type-checks. It adds `OutsideHours(open: Time)` and `opensAt: Time`, rejects strictly before opening after slot validation and before conflict handling, updates every caller correctly, adds explicit arms with the required outputs in all three consumers, and removes `legacyCheck`. Preserve existing behavior and source tokens outside the intended edits, including untouched code inside replaced declarations. Allow equivalent code within the intended edits. Log malformed payloads, wrong targets, guard rejections, omissions, regressions, tokens, and round trips separately. [Opinion]
- **Stale and repair:** Apply the same concurrent change to each format. Require rejection without partial writes. Compare bare rejection with fresh source and guard metadata under the same one-repair budget. Pass only if the repair preserves the concurrent change and completes the booking change. Score compiler-supplied stubs in a separate feedback comparison with the same diagnostic and repair budget. [Opinion]

I would prioritize node-path text for the bench if it passes at least 4/5 and beats symbol text by at least two passes attributable to preserved code. [Opinion] The predicted rankings, token ratios, causes of failure, and gains from fresh text or stubs remain untested. NOME-10 measured annotation repair, and CodeStruct supplies indirect evidence for entity-addressed editing. Neither establishes a Nome format winner. [Hypothesis] [Evidence: research/NOME-2/brief.md]

**Strongest objection to my position:** A supplied inventory and insertion anchors remove discovery work, so five samples can favor symbol text on this fixture even if agents struggle to locate and safely edit targets in ordinary use. [Hypothesis]

> 65 samples; local model, no token count recorded

## Round 4 · Subject checks · local/gemma4:e4b-it-qat

Model: `laptop/gemma4:e4b-it-qat`, first pass, no repair round. Scored by script: `research/NOME-2/check/edit_check.py` applies each reply to the booking fixture and compares the result with a golden file, token by token. Arm order and binder names may differ; nothing else may. A tool would parse each payload, so a payload that is not a single well-formed node, or has unbalanced braces, counts as a rejection. Nome has no sum-type parser yet, so this check stands in for one. Every prompt had the same files with line numbers, declaration hashes, the caller and consumer inventory, and exact texts for each new construct, plus one worked example in its own format on a separate toy file. [Evidence: evidence/prompts/]

**c1, booking change, 10 samples per format** [Evidence: evidence/scores.md]

| Format | Pass | Failures | Mean reply chars |
|---|---|---|---|
| L line edits (base-snapshot numbers, `expect` guard) | 4/10 | 5 guard rejections (wrong line, off-by-one, miscopied text); 1 silent regression: off-by-one inserts put three arms outside their switch | 2127 |
| S whole declaration by name | 5/10 | 5 rejections, all one mistake: the closing `}` missing from a rewritten function | 2676 |
| P node path + Nome text | 2/10 | 4 leading comma in the parameter payload; 3 bad statement index (2 missing, 1 `describe/body` instead of `/arms`); 1 hash copied from `book` onto `schedule` | 1206 |
| T node path + typed JSON nodes | 2/10 | 5 nodes outside the schema (`Call` with named args, `Ref` holding a dotted path, `{name,type}` as an argument); 2 callers skipped; 1 invalid JSON | 3561 |

[Evidence: evidence/c1/laptop_gemma4_e4b-it-qat/]

**c2, stale view, 5 samples per variant.** `book` gained a line (`audit(id, request.patient)`) after the read; the model's first batch, which was correct, was rejected.

| Rejection carries | Format | Pass | Failures |
|---|---|---|---|
| new hash + current text of `book` | S | 4/5 | 1 kept the old hash |
| new hash only | S | 0/5 | 4 rewrote `book` from the old view and silently deleted the concurrent line; 1 unbalanced braces |
| new hash only | P | 4/5 | 1 no JSON |

[Evidence: evidence/c2/laptop_gemma4_e4b-it-qat/]

**c3, one arm added to a 12-arm `describe`, 5 samples per format:** S 4/5 (1 missing `}`); P 4/5 (1 missing statement index). No S sample dropped or changed an existing arm. [Evidence: evidence/c3/laptop_gemma4_e4b-it-qat/]

**Against the round 2–3 predictions**
- L did as badly as predicted (L at most 5/10), but mostly through guard rejections, not stale shifts. One sample did number lines as if `legacyCheck` were already deleted.
- S came in below every prediction (7–8/10 or better). The failures were not drift; they were one repeatable syntax slip.
- P (predicted at least 8/10) and T (predicted at most 5–6/10) both scored 2/10. Nearly all their failures came from the path and payload notation.
- The token predictions held only for T: T replies averaged 1.33× S's length, and P's were the shortest.
- c2 confirmed the predicted gap, and the clobbering is worse than predicted: under S, a bare rejection lost the concurrent edit 4/5 times, while P's inserts kept it.
- c3 showed no S drift at 12 arms (at most 1/10 predicted; 0/5 observed).

Limits: one 4B model, one fixture, 5–10 samples, first pass only. Every failure class above is one a tool could reject with a fixable message; a repair round was not run.

> re-prompted: over word limit (671 > 600)

## Round 5 · Type-safety designer · claude/opus

**Which predictions failed** [Evidence: research/NOME-2/discussion.md, Round 4; evidence/scores.md]
- L at most 5/10: **held** (4/10), but through guard rejections, not shifted lines.
- S at least 7/10: **failed** (5/10).
- S drifts outside the target in at least 1/10: **failed** (0/10 in c1, 0/5 in c3).
- T-text (P) at least 8/10: **failed badly** (2/10).
- T-ctor malformed in at least 3/10: **held** (6/10).
- Stale repair, current text at least 8/10 vs bare at most 5/10: **held** (S 4/5 vs 0/5).

My Round 3 trigger fired: T-text did no better than S, and S did not drift. As I committed, I now back S plus guards [Opinion]. Sub-node addressing was my over-engineering. Gemma invented path notation, as my own objection warned [Evidence: evidence/c1/laptop_gemma4_e4b-it-qat/].

**What I now recommend**
1. **Format:** S, a qualified declaration name with whole-declaration Nome text, parsed before staging. `delete Decl@hash` refuses while references remain. Agents get no L and no typed JSON. T scored 2/10, with replies 1.33× longer than S's [Evidence: Round 4 c1].
2. **Guards:** a hash per declaration. Publish re-validates the whole project, callers and consumers included, against the current revision and commits atomically. Otherwise the Independent reviewer's new-caller counterexample passes every hash [Opinion]. That counterexample is untested [Hypothesis].
3. **Stale rejection:** it must carry the new hash and the current text of every stale declaration. Under S, a bare rejection silently deleted the concurrent line in 4/5 samples [Evidence: Round 4 c2]. That edit is well-typed and wrong, the worst class seen so far. Publish should also flag a rewrite that removes lines added after the agent's read [Hypothesis].
4. **Repair round:** all five S rejections were one slip, a missing closing `}` [Evidence: Round 4 c1]. The diagnostic should name the declaration and the unclosed block, and carry the fix as a patch. One round should then lift 5/10 to at least 9/10 [Hypothesis]. The tool must not auto-close the brace silently: that is an escape hatch hiding a malformed payload [Opinion].

**What P earned:** given only a bare hash, P kept the concurrent edit in 4/5, and its replies were the shortest [Evidence: Round 4 c2, c1]. If repair fixes its notation errors, P stays a candidate for inserting arms [Hypothesis].

**What still needs testing**
- **One repair round on c1's failures** for S and P. Prediction: S at least 9/10, P at least 8/10 [Hypothesis]. If P ends within 1 of S, build P for inserts.
- **The Independent reviewer's counterexample:** a caller added in another file during the edit.
- **No inventory in the prompt:** diagnostics find the callers and consumers. Stub-arm patches (H20) were never scored.
- **Long declarations:** `book` at 50 lines or more.
- **A second model.** All evidence so far is one 4B model on one fixture.

**Strongest objection to my position:** S passed only 5/10 on the first pass, against L's 4/10. My recommendation therefore rests on an untested repair round fixing one brace slip, and on stale safety that holds only if every rejection carries the current text.

> re-prompted: over word limit (640 > 600)

## Round 5 · JVM pragmatist · claude/opus

**Predictions that failed**

- **P:** I predicted at least 8/10; it scored 2/10. My own path notation caused nearly every failure: a leading comma, bad statement indices, a hash on the wrong symbol. [Evidence: research/NOME-2/discussion.md, Round 4 c1] The risk I named in round 3 is what happened.
- **S:** I predicted at least 7/10, failing mostly by drift. It scored 5/10, and all five failures were one missing `}`. There was no drift, and c3 dropped no arms at 12 arms. [Evidence: Round 4 c1, c3]
- **L:** my bound held (4/10) for the wrong reason, guard rejections rather than shifted lines. One sample was a silent regression: arms outside their switch. [Evidence: Round 4 c1]
- **T:** at most 6/10 held (2/10), and so did the token ratio (3561 vs 1206 characters against P). [Evidence: research/NOME-2/evidence/scores.md]

**What I now recommend**

1. **S for agents:** qualified-name addressing, per-declaration hashes, Nome text payloads. It had zero silent regressions and zero drift, and its one failure class is detectable. [Evidence: Round 4 c1, c3]
2. **`delete` and `rename` as the only structural operations,** with `delete` refused while references remain. P and T stay out until a revised notation earns a place. [Opinion]
3. **No L.** Its worst case passes the guard silently. [Evidence: Round 4 c1] [Opinion]
4. **The stale rejection must carry the current text plus the new hash.** With the hash only, S scored 0/5 and deleted the concurrent line 4 times; with the current text it scored 4/5. [Evidence: Round 4 c2] Silently losing a teammate's work is the failure reviewers miss. [Opinion]
5. **Atomic publish,** validated against the current project, rechecking callers and consumers (Independent reviewer, round 3). [Opinion]
6. **One repair round** covering Nome-worded parse rejections (`book: payload ends inside a block, missing }`), stale views, wrong names, and exhaustiveness stubs. The tool never silently auto-closes braces. [Opinion]

**What still needs testing**

- **H-R1:** S plus one repair round on c1 reaches at least 9/10. Below 8/10 means the brace slip is structural, which favors small inserts. [Hypothesis]
- **P with simpler notation:** name-keyed anchors, separator-free payloads. P won hash-only c2 (4/5) and had the shortest replies, so the fault may be the notation, not the idea. [Evidence: Round 4 c2] [Hypothesis]
- **Discovery without a supplied inventory** (Independent reviewer's objection). [Hypothesis]
- **A second model, longer functions, and a human reviewer comparing S and P diffs.** [Opinion]

**Limits:** one 4B model, one fixture, first pass only; every lead is at most 3 samples. [Evidence: Round 4 limits]

**Strongest objection to my position:** S won at 5/10 on a short fixture with the inventory supplied. Zero drift may not hold on 80-line functions, where re-emitting the declaration is exactly the risk P avoids, and only P protected the concurrent edit under a bare hash.

> re-prompted: over word limit (664 > 600)

## Round 5 · Minimalist · claude/sonnet

**Which of my predictions failed**

- **S passes at least 7/10: failed.** S passed 5/10, and all five failures were one slip: the closing `}` missing from a rewritten function [Evidence: research/NOME-2/evidence/scores.md].
- **L passes at most 5/10: held.** L scored 4/10, mostly guard rejections rather than the stale shifts I predicted [Evidence: research/NOME-2/evidence/scores.md].
- **T at most S minus 2, at least 1.3× S's tokens: held.** T scored 2/10 and averaged 1.33× S's length [Evidence: research/NOME-2/discussion.md, Round 4].
- **S has at most 2/10 regressions: held.** c1 S had none, and c3 S showed no drift on a 12-arm `describe`. My own strongest objection did not show at that size. It did show under a stale view: a bare rejection made 4/5 S samples clobber the concurrent line.
- **S passes at least 9/10 after one repair round:** untested, because no repair round was run.

**What I now recommend** [Opinion]

1. **Formats.** Build S with two operations, `replace(symbol, rev, text)` and `delete(symbol, rev)`. Do not build L for agents, given its guard rejections, wrong lines and one silent regression. Do not build T (2/10, nodes outside the schema). P stays unbuilt, pending a retest.
2. **Guards.** Each call carries the symbol's hash. `publish` rechecks the caller and consumer sets against the current project and commits atomically. It lists any symbol whose text changed beyond the declared edit.
3. **Stale rejection.** It must carry the new hash and the symbol's current text: 4/5 with current text against 0/5 with the hash only [Evidence: research/NOME-2/discussion.md, Round 4, c2]. A bare rejection is worst because it hides the loss. [Hypothesis] The model rewrites from its old view.
4. **Payload check.** Parse every payload before publish and answer in Nome terms, for example `UNBALANCED: expected } to close fn book (opened line 1)`. This targets S's single observed failure class.
5. **Repair round.** One round, covering four classes: missing delimiter, stale hash with fresh text, unknown symbol with a suggestion, and non-exhaustive match with a stub. [Hypothesis] Each is fixable by a message.

**Caveats I accept**

- P kept the concurrent edit in c2 (4/5 with a bare rejection). Its c1 failures were notation: a leading comma, bad statement indexes and a miscopied hash [Evidence: research/NOME-2/discussion.md, Round 4]. [Hypothesis] Notation is fixable, while surviving a stale view is structural. So P is not dead on this evidence.
- The evidence is one 4B model, one fixture and 5–10 first-pass samples [Evidence: research/NOME-2/discussion.md, Round 4]. Nothing here separates S from P in ordinary use.

**What still needs testing**

- S with the payload check and one repair round, c1 at 10 samples. It confirms the recommendation if at least 9/10 pass.
- S-FRESH at 10 samples, plus P with fresh text under a stale view.
- P with notation fixes, to see whether its 2/10 was notation or the format.
- A body of 50 or more lines, for S drift.
- A second model.
- Human reviewability of S diffs against P diffs, which nobody has measured.

**Strongest objection to my position:** S failed 5/10 on one repeated slip, which suggests gemma emits whole functions unreliably. A payload check plus repair may only turn a format that fails half the time into one that needs a second round trip on half its edits. P's local inserts avoid that cost, and its failures were fixable notation.

## Round 5 · Model-behavior critic · claude/opus

**Which predictions failed**
- **S at 8/10 or better: failed.** S scored 5/10. All five failures were a missing final `}` inside JSON-escaped payloads (S-2 drops it in three declarations). The drift I warned about never appeared. [Evidence: research/NOME-2/evidence/scores.md] [Evidence: research/NOME-2/evidence/c1/laptop_gemma4_e4b-it-qat/S-2.md]
- **T at most 5/10: held, with the right cause.** T scored 2/10, mostly from off-schema nodes and invalid JSON. **T at 1.5× S's tokens: failed**, at 1.33×. [Evidence: research/NOME-2/discussion.md, round 4]
- **L at most 5/10: held, with the wrong cause.** L scored 4/10. The base snapshot removed line shifts, so the failures were miscopied `expect` text and off-by-one ranges. One off-by-one was a silent regression. [Evidence: research/NOME-2/discussion.md, round 4]
- **C2: held.** With fresh text, S scored 4/5; with a bare rejection, 0/5. In 4 of the bare samples the model silently erased the concurrent line, which is worse than I predicted. [Evidence: research/NOME-2/evidence/scores.md]
- **C3: held.** S had 0 regressions at 12 arms, but 1/5 failed on a missing brace. [Evidence: research/NOME-2/evidence/scores.md]
- **H was not run.** The stub-fill variant is still untested. [Evidence: research/NOME-2/evidence/scores.md]

**Recommendation**
- **S stays the main format.** Its failures are one mechanical class, which a parser detects exactly and can name: `describe: payload ends inside a block; 1 closing } missing`. [Hypothesis] P's and L's failures are spread across several notations. P's 2/10 came from path syntax, not Nome text. [Evidence: research/NOME-2/discussion.md, round 4]
- **The tool must not auto-insert braces.** It should reject with that message. Guessing repairs is how silent regressions start. [Opinion]
- **P for single inserts only, as a candidate.** P scored 4/5 in C2 and C3, both single-operation tasks, against 2/10 on the multi-operation C1 batch. [Evidence: research/NOME-2/evidence/scores.md] Whether P is reliable for single-arm additions is [Hypothesis].
- **Drop typed payloads, and drop L as an agent format.** [Evidence: research/NOME-2/evidence/scores.md] [Opinion]
- **Guards:**
  - a per-symbol hash;
  - a publish-time recheck of the caller and consumer sets (Edit-protocol engineer, round 2) [Opinion];
  - an explicit `delete` that refuses while references remain [Opinion].
- **What a stale rejection must carry:** the new hash plus the symbol's current text. A bare rejection under S produced silent clobbering. [Evidence: research/NOME-2/evidence/scores.md]
- **A clobber check at publish.** Publish should flag any line that is present in the current text but missing from both the agent's base view and its payload. That is exactly the S-BARE failure, and a hash cannot see it. [Hypothesis]
- **What one repair round should cover:** brace balance, a wrong or stale hash, an unknown path or index, and a missed caller. Every C1 failure class is a tool-detectable rejection. [Evidence: research/NOME-2/discussion.md, round 4]

**What still needs testing**
1. **Repair round on the C1 failures.** I predict S reaches at least 9/10 after one round with the brace message, and P at most 7/10. [Hypothesis]
2. **Payload encoding.** S with raw fenced text blocks versus JSON strings with `\n`. I predict the escaped form causes most of the missing braces. [Hypothesis]
3. **Unnamed callers and consumers.** The inventory was supplied, so discovery is untested (Independent reviewer, round 3). [Opinion]
4. **The clobber check:** its recall on S-BARE-style replies. [Hypothesis]
5. **H, stub fill.**
6. **A second model, and a longer `book`.** All the evidence comes from one 4B model and one fixture. [Evidence: research/NOME-2/discussion.md, round 4]

**Strongest objection to my position:** S won no head-to-head comparison: 5/10 against L's 4/10 is noise at this sample size. My recommendation rests on S's failures looking easier to repair, and the repair round has not been run.

## Round 5 · Edit-protocol engineer · codex/default

[Evidence: research/NOME-2/discussion.md, Rounds 3–4] Both parts of my prediction failed. I predicted typed-node T would pass at least 4/5 and beat guarded lines by at least one. In the ten-sample run, T passed 2/10 and L passed 4/10. Five T replies used nodes outside the schema. Whole-declaration S led at 5/10, with all five failures caused by missing closing braces. Node-path text P also passed 2/10. S preserved every existing arm in the 12-arm check.

[Opinion] Implement guarded **S** first. Use qualified declaration addresses, Nome text replacements, and an explicit deletion operation that reports remaining references. Keep L, P, and T as bench variants. Stage the batch against one read snapshot and guard each edited declaration with its read hash. At publish, re-resolve callers and consumers against the current project, validate the entire candidate, and commit atomically against the revision just validated. A caller added in another file must be caught even if every edited declaration still matches its hash.

[Evidence: research/NOME-2/evidence/scores.md] With fresh `book` text and a new hash, S repaired the stale edit 4/5 times. With the hash alone, S passed 0/5 and erased the concurrent audit line in four samples. P passed 4/5 with the hash alone on that insertion task. [Opinion] A stale rejection must return the affected address, expected and current guards, current declaration text, and any changed caller or consumer inventory relevant to the batch. Reject the batch before writing.

[Opinion] Give the agent one repair round with a Nome diagnostic tied to the failed operation or declaration. Cover malformed fragments, stale or ambiguous targets, unresolved calls, missing arms, and references blocking deletion. For the observed S failure, identify the unclosed block in the replacement. Return affected call sites and expected signatures. Offer typed arm stubs in the draft and require all stubs to be resolved at publish.

[Opinion] Next, measure one-round repair on the first-pass failures, including whether a precise brace diagnostic recovers S and whether stub patches improve exhaustiveness repair. Test concurrent changes to caller and consumer sets across files. Repeat S versus P with larger declarations, undisclosed target inventories, and another local model. [Evidence: research/NOME-2/discussion.md, Round 4] The checker used a golden file in place of sum-type parsing, and the booking comparison supplied the target inventory.

**Strongest objection to my position:** [Hypothesis] Whole-declaration replacement may cost more and overwrite more concurrent work on larger edits, where node-local insertion could justify its addressing overhead.

## Round 6 · Orchestrator · claude/correction

The judge found errors in my Round 4 turn. Corrections:

1. **c2 did not use the model's own first batch.** The prompt showed a correct batch that I wrote ("You sent this batch:"), the same for every sample. c2 therefore measures updating a shown correct answer after a stale rejection, not repairing the model's own work. This inflates every c2 pass rate and likely explains P's 4/5 in c2 against 2/10 in c1. [Evidence: evidence/prompts/c2/]
2. **The S-BARE variant gave the model no way to see the concurrent change:** no `read` operation, and the new line was not shown. Its 0/5, with 4 silent clobbers, shows that a hash-only rejection without a re-read path is unsafe for S. It does not show that gemma ignores information it has. "Worse than predicted" in Round 4 overstated the model-behavior reading. [Evidence: evidence/prompts/c2/S-BARE.md]
3. **The token line was imprecise.** These are characters, not tokens. The critic's prediction (T at least 1.5× S) failed at 1.33×; the Minimalist's (at least 1.3× S) held; the JVM pragmatist's (T at least 1.5× P) held at 2.95×. I omitted the Edit-protocol engineer's prediction (T at least 4/5), which failed, and "below every prediction" for S overstated: the engineer gave no S number. [Evidence: evidence/c1/laptop_gemma4_e4b-it-qat/]
4. **Failure counts are first error only.** For example, S-2 also drops the `}` in four declarations, and P-6 also omits `after`. [Evidence: evidence/scores.json]
5. **The scorer's strictness set some outcomes.** It rejected a leading separator in P payloads. Re-scoring c1 P with a parser that strips a leading `,` or `|` (judge's E3 step 1, no new samples) gives **4/10** instead of 2/10: P-6, P-8 and P-10 still fail on a missing statement index, and P-8 also on `describe/body` and missing callers. S stays at 5/10. [Evidence: evidence/c1/laptop_gemma4_e4b-it-qat/P-*.md]
6. **c1 tested transcription, not composition or discovery.** Every prompt supplied the exact text of each new construct and the full caller and consumer inventory. It used 10 samples rather than the protocol's 5, at the debaters' request, and was scored by script, not by reading.
7. **Transcript layout.** Each `> note` line sits above the turn it describes. The note above Round 2 · Type-safety designer belongs to that turn, which was appended at 607 words after two attempts.

## Round 6 · Orchestrator · claude/correction

Erratum to item 5 above. With leading separators stripped, c1 P passes 4/10: P-2, P-3, P-9 and P-10. The six failures are:
- P-1, P-5 and P-6: missing statement index;
- P-4: `describe/body` with index 3;
- P-7: `book`'s hash on `schedule`;
- P-8: applies but skips the callers and puts its arms after the switch.
P-10 passes; it does not fail on a missing index as item 5 said. [Evidence: evidence/c1/laptop_gemma4_e4b-it-qat/P-*.md]
