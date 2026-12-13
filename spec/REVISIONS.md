# Nome language revisions

A **revision** is the language the toolchain implements and tests. Each revision names the research
that drove it, so this file answers "what changed, and why". Decided-but-unbuilt items stay in
`spec/NOME-LANGUAGE.md` section 4 and get no row here.

| Rev | Language | Driven by | Commit | What it is |
|---|---|---|---|---|
| 0 | sketch 0 (required local types, `sketch0`) | The placeholder syntax; NOME-10 used it as the baseline it measured against | the commit that adds `spec/` (see `git log -- spec/REVISIONS.md`) | The first written spec. Everything in sections 1–3 of `NOME-LANGUAGE.md`. |
| 1 | revision 1 (`rev1`) | NOME-10 items P-2, P-3, P-4, P-5, P-7, P-16, accepted 2026-12-10; built in NOME-16 | the commit that implements NOME-16 (see `git log -- spec/REVISIONS.md`) | Closed sum types, exhaustive `match` with no catch-all, construction by field name only, copy-with `r.with(f = v)`, non-chaining comparisons. Breaks revision 0: `Point(1, 2)` is now an error. Revision 0 stays available as `--grammar sketch0`. |

`sketch0-infer` is an experimental grammar variant (NOME-10, item P-1), not a revision. It stays in
the toolchain for measurement and is not part of the language.

## How a revision is cut

1. A spike's judge writes its outcome. Its items go into `NOME-LANGUAGE.md` section 4 with the
   spike key and the status the judge gave.
2. The maintainer accepts the items he wants. Until he does, they stay in section 4. A judge's tag is a
   recommendation, not an acceptance.
3. The accepted items are implemented in the toolchain. Their tests pass, the examples in
   `spec/examples/` still compile, and each item moves from section 4 into sections 1–3.
4. Add a row to the table above: the next revision number, the spike key, and the commit. Then bump
   the revision in `NOME-LANGUAGE.md`'s header.

A spike that changes nothing in the language gets no row. A spike that changes the language, but
whose change is not built yet, is recorded in section 4 and waits.
