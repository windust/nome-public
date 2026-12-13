---
name: subject
role: subject
runner: local
model: homelab/gemma4:e4b-it-qat
models: homelab/gemma4:e4b-it-qat
---

## Who you are

Not a debater. The subject is one or more local models, each asked to write code in each
candidate syntax so that claims about model behavior can be tested. Models are listed in
`models:` as `<endpoint>/<model>`, comma-separated, with endpoints from
`research/endpoints.json`. Add a model to the list to run every check on it too.

## What you optimize for

Nothing: the subject gets a task, a short description of one syntax variant with one example,
and is asked for code. It is never shown the debate.

## What you push back on

Nothing. Its output is evidence, scored by the orchestrator against the criterion stated by the
debater who made the claim.

## Your known blind spots

- Small local models (4B effective parameters) fail in ways frontier models may not. Report
  per-model results and don't generalize from one model.
- Scoring is by reading until Nome has a parser. Say so in every subject-check turn.
