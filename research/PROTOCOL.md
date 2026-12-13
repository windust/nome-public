# Nome discussion protocol

Every participant in a Nome spike discussion follows these rules. The orchestrator (a Claude
Code session running `/nome-discussion <SPIKE>`) enforces them and is the only one who writes
the transcript.

## Purpose

A discussion turns a spike question into **hypotheses, the evidence for each, and the
experiments that would settle them**. It does not reach a final decision: Nome's spikes are
decided by measured evidence. Agreement reached too quickly counts as a failure, not a success.

## Rounds

0. **Brief.** The orchestrator writes `brief.md` from the Jira spike: question, rubric,
   constraints, shared examples, and a **Tool operations** section. That section asks, for
   every construct the spike adds or changes: how does an agent address it, and what do add,
   update and delete look like as tool calls (read, insert, replace, delete, rename on an AST
   path)? The rubric always splits agent editability into **text edits** and **tool edits**,
   scored separately.
1. **Research.** The researcher is Perplexity deep research, run through the Agent API in
   background mode (`research/tools/perplexity_api.py`) and recorded verbatim. If deep research
   fails, a relay asks Perplexity again with `perplexity_ask` (large search budget) and the turn
   header says `perplexity/ask-fallback`. A briefing written by Claude is never
   presented as the research turn. It writes a sourced briefing that reports evidence and ends with a
   **Gaps** section; it does not recommend a variant (`check_turn.py` rejects a recommendation,
   judgment or conclusion heading). Primary sources come first, each fact
   carries its URL, and facts are kept separate from search-engine summaries.
2. **Openings.** Each debater states a position against the rubric. Debaters see only the brief
   and the research, not each other's openings.
3. **Rebuttal 1.** Each debater answers the others and names the strongest point against its
   own position. The independent reviewer then gives the strongest counterexample, a competing
   design, and the smallest experiment that would change the recommendation.
4. **Subject checks.** A debater who claims "models will get X wrong" (or right) must state a
   **testable prediction**: the task, the syntax variants, and what counts as wrong, for
   example "fewer than 4 of 5 samples express the nested update correctly". The orchestrator
   runs up to 3 such checks on every subject model (5 samples per variant per model), scores
   the samples by reading them against the stated criterion, and appends one turn with a
   per-model score table and links to the samples. Claims that are not checked stay hypotheses.
5. **Rebuttal 2.** Debaters respond to the subject-check results and to rebuttal 1. This round
   is skipped when rebuttal 1 added no new argument and no checks were run.
6. **Judgment.** A fresh judge reads only `brief.md` and `discussion.md` and writes
   `outcome.md`.

## Turn rules

- The first line is the header, exactly: `## Round N · <Persona> · <runner/model>`.
- Every claim is tagged with one of:
  - `[Evidence: <source>]`: a URL, a file in this repo, or a subject-check result.
  - `[Hypothesis]`: testable, but not yet tested.
  - `[Opinion]`: a judgment call.
- Debaters and the reviewer end with one line that starts with
  `**Strongest objection to my position:**`.
- Length: at most 600 words for debaters and the reviewer, 1500 for the research briefing. Aim for
  about 450: the checker counts every whitespace-separated token, including tags and code.
- Refer to others by persona and round ("Minimalist, round 2"). Do not quote them at length.
- Write in plain Markdown. Code examples in fenced blocks count toward the word limit.
- Do not invent sources. If you cannot point to it, tag it `[Hypothesis]` or `[Opinion]`.

## Turns that break the rules

The orchestrator checks every turn (`research/tools/check_turn.py`) and logs its tokens from the
runner's completion report before appending it, never as a placeholder. A turn that breaks a rule
is sent back once with the specific violation. The transcript gets the second attempt plus a
note (`> re-prompted: missing claim tags`). If the second attempt also fails, it is appended as
is, with the same note. A participant that errors or times out gets a turn recording the
failure. Nothing is dropped and nothing is edited after it is appended.

## Cost

Every turn is logged in `sessions.json` with runner, model, tokens, and wall-clock seconds.
If a discussion passes 2,000,000 tokens, the orchestrator stops before the next round and
reports to the maintainer.
