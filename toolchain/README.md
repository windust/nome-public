# Nome toolchain

Research tooling for Nome phase B (Jira NOME-14): the `nome` CLI translates Nome source to Java,
compiles it in-process with javac, and grades solutions against Exercism canonical data.
Design: `docs/superpowers/specs/2026-12-08-nome-translator-cli-design.md`.

## Build and run

Java 25 (Gradle toolchain; the wrapper finds the SDKMAN JDK 25), Gradle 9.9.2 wrapper.

```
git submodule update --init          # fetches problem-specifications at the pinned commit
cd toolchain
./gradlew test                       # all tests
./gradlew -q run --args="--help"     # run the CLI through Gradle
./gradlew -q installDist             # or install it, then:
build/install/nome/bin/nome --help
```

Commands:

- `nome translate <file.nome> [--grammar rev1]` prints the generated Java.
- `nome build <src-dir> -o <out-dir> [--grammar rev1]` writes `.class` files.
- `nome exercism run <exercise> <solution.nome> [--grammar rev1] [--timeout-seconds 5]
  [--specs vendor/problem-specifications/exercises]` prints a JSON result; exit 0 only for
  `passed`.

Grammar variants (`--grammar`, default `rev1`):

- `rev1`: revision 1, the language in force (`spec/NOME-LANGUAGE.md`). LLM reference:
  `docs/rev1-reference.md`.
- `sketch0`: revision 0, kept frozen as the NOME-10 baseline (positional construction, no
  `type`, `match` or `with`). LLM reference: `docs/sketch0-reference.md`.
- `sketch0-infer`: revision 0 with optional local types, a NOME-10 experiment.

All three share `Sketch0.g4`, which parses the union of both revisions; `Sketch0Grammar` then
rejects what its revision does not have.

## Pinned problem-specifications

`vendor/problem-specifications` is a git submodule of
https://github.com/exercism/problem-specifications pinned to commit
`81954f93026566a011560c8ae3a9a58f18c6b0fd` (2026-12-02, "Fix small mistakes in docs, comments
and metadata (#2714)"). Grading is repeatable only against this commit: move it deliberately.

## Library versions

ANTLR 4.13.2, picocli 4.7.7, Jackson 3.2.1 (`tools.jackson`), JUnit 5.13.4 (platform 1.13.4),
Mockito 5.24.0, SLF4J 2.0.17, Logback 1.5.38.

## Deviations from plan

- Task 2: `EndToEndTest` is excluded from test *compilation* (`sourceSets.test`) as well as from
  the `test` task until Task 8. Excluding it only from execution, as planned, would leave the
  test source set uncompilable for Tasks 3-7, because it references classes built in Task 8.
- Task 3: `Grammars` is an instance (`Grammars.builtIn().byName(...)`) rather than a static
  `byName`, because the CLI and `ExercismRunner` receive it as a collaborator (constructor
  parameter); a class with only static methods cannot be passed in or mocked.
- Task 3: the ANTLR package is set through the task's `packageName` property, not the
  `-package` argument, which Gradle 9.9 deprecates.
- Task 3: AST statement and expression variants are records nested in the sealed interfaces
  (`Stmt.Let`, `Expr.Binary`, `TypeRef.NamedType`) rather than one file each. Columns are
  1-based everywhere, like javac's.
- Task 4: a `fail(...)` statement translates to `throw new NomeError(...);` instead of a call to
  `NomeRuntime.fail`, so javac's flow analysis accepts a function that ends in `fail` (a call
  would give "missing return statement"). `NomeRuntime.fail` still exists, as planned.
- Task 4: the per-module translation state lives in a package-private `ModuleTranslator`;
  `Translator` itself stays stateless. The golden sample is the plan's Hamming sample without
  the `record Point` line, so that `return count` is Nome line 10 as the plan's test states;
  records have their own test.
- Task 6: subcommands are registered with `addSubcommand(...)` in `NomeCommand.commandLine(...)`
  instead of `@Command(subcommands = ...)`, because they receive `Grammars`, `Translator` and
  `InMemoryCompiler` through their constructors. `build` compiles each module on its own so
  every javac error is reported against its own `.nome` file.
- Task 7: no `CanonicalData` class: `CanonicalDataReader.read` returns `List<CanonicalCase>` as
  the plan's interface says, so a wrapper would be unused. `CanonicalCase` gains a `scenarios`
  field, and a binding may list `excludedScenarios`. `reverse-string` excludes `unicode`:
  those cases reverse grapheme clusters (combining marks), which sketch 0's char-based `s[i]`
  cannot express. The three excluded cases are not graded.
- Task 7: `CanonicalDataReader`, `BindingReader` and `SignatureCheck` are static functions (no
  state; the readers use Jackson 3's thread-safe `JsonMapper.shared()`), which keeps the
  planned four-argument `ExercismRunner` constructor.
- Task 8: `exercism run` without `--specs` looks for `vendor/problem-specifications/exercises`
  and then `toolchain/vendor/problem-specifications/exercises` under the working directory, so
  the plan's manual check (run from `toolchain/`) and runs from the repo root both work.
- Task 8: `unsupported` results carry one diagnostic with line 0 giving the reason (no binding,
  no gradable cases, or a case the binding cannot express). Case results are reported in
  canonical order; a case JUnit did not report gets outcome `failed`, "case did not run".
- Known limit: a timed-out case's thread cannot be stopped (JUnit abandons it), so it keeps
  spinning until the JVM exits. Harmless for the CLI (one process per run); in the test suite
  `infiniteLoopTimesOut` leaves one busy thread for the rest of the run.
