# NOME-11 brief: lessons from OpenRewrite and AST refactoring tools

Source: [NOME-11](NOME-11), *S11, Lessons from
OpenRewrite and AST refactoring tools*. Context: *Introduction to Nome* (Confluence MN/7766017).
Related: NOME-2 (edit representation, T-6, T-7), NOME-1 (discovery tools T-8, T-10), NOME-10
(T-1, T-5), NOME-3 (T-19, the tool-only path update). Reference app: CounselorOffice booking
(`<private path>`, baseline `91f47d5`).

## Question

What should Nome borrow from mature Java refactoring tools for **symbol-addressed edits,
reusable transformations, compiler feedback and readable diffs**? For each idea: does it belong
in the **tooling** (the edit protocol and a recipe surface) or does it need a **language
guarantee** (something every valid Nome program must satisfy)?

The spike produces hypotheses and experiments, not a final decision.

## The tools to study (from the spike)

- **OpenRewrite:** type-attributed, format-preserving Lossless Semantic Trees (LST); composable
  recipes (declarative YAML and imperative visitors); recipe tests written as before/after
  source, which also check that a second run changes nothing.
  <https://docs.openrewrite.org/concepts-and-explanations/lossless-semantic-trees>,
  <https://docs.openrewrite.org/concepts-and-explanations/recipes>
- **Sun/NetBeans Project Jackpot** (Tom Ball, JavaOne 2005 and 2006): rules and
  transformations on the javac front end, minimal source changes, a rule language that separates
  finding candidates from transforming them.
- **Eclipse JDT and JavaRefactor:** AST bindings, refactoring precondition checks, edit
  previews, `ASTRewrite` turning AST changes into minimal text edits; Danny Dig's dissertation on
  refactoring-aware tools.
- **Spoon:** direct transformation of a Java AST through a library API (processors, templates).

## Where Nome stands today (revision 1, commit `af72c0b`)

- **Edit protocol (proposed, not built):** T-6, whole-declaration edits by qualified name with a
  per-declaration hash guard, explicit delete that refuses while references remain, and atomic
  publish that revalidates the whole project (NOME-2). Node-path edits (T-7) are deferred.
  Discovery reads `callers(sym)` (T-8) and `matchesOn(type)` (T-10) are proposed (NOME-1).
  T-19 (NOME-3) is the first proposed *transformation* op: a batch of resolved record-field paths
  emitted as ordinary `with`. No recipe surface exists.
- **Toolchain:** an ANTLR grammar, an AST with `SourceSpan(file, line, column)` per node, a
  translator to Java and `nome build|translate|exercism`. No edit tool, no symbol index, no
  formatter (T-5 is proposed).
- **Comments are discarded by the lexer** (`COMMENT : '//' ~[\r\n]* -> skip`, and whitespace
  likewise). A tool that rewrites from the AST today would drop every comment.
- **Overloading is accepted by accident.** The spec says nothing about it, and the toolchain
  compiles two `fn f` with different parameter types into two Java overloads (checked by the
  orchestrator on 2026-12-13, scratch build, rc 0). Addressing a function by qualified name
  (T-6) is ambiguous if this stays.
- **What makes Nome easier than Java to refactor:** one module per file, no imports, no
  methods (calls name a function directly; `with` is the only postfix form with arguments), no
  inheritance, no `null`, records built by field name, closed types with exhaustive `match`.
- Function calls are positional; named arguments for 2+ arguments are proposed (P-29, NOME-3).

## Variants to compare

Debaters may propose a variant if they specify it fully. The axes are independent.

**A. How an edit finds its target**
- **A-F fragment:** text match (find and replace, regex, guarded line ranges). What agents do
  in plain repositories.
- **A-N name-addressed:** a qualified declaration name (`Booking.book`), as in T-6. References
  inside bodies are not resolved by the tool.
- **A-B binding-attributed:** every reference in the tree carries the declaration it resolves to
  (OpenRewrite type attribution, JDT bindings). An edit can target "calls of *this*
  declaration" and overloads are told apart.

**B. Reusable transformations (the recipe surface)**
- **B-0 none:** the agent writes each edit itself, site by site.
- **B-R built-in refactorings with preconditions** (JDT and IntelliJ style): `rename`,
  `changeSignature`, `addField`, `inline`, exposed as tool operations that check preconditions,
  return a preview and apply atomically.
- **B-D declarative rules:** pattern → template with type guards (Jackpot rules, Refaster
  templates, OpenRewrite declarative YAML recipes composed from built-ins).
- **B-I imperative visitors** written by the agent (OpenRewrite Java recipes, Spoon processors).

**C. Feedback around a transformation:** precondition status before apply (JDT
`RefactoringStatus`: OK, warning, error, fatal), a preview diff, a rejected edit with reasons,
an idempotence check (a second run changes nothing), and before/after recipe tests.

**D. Formatting and comments:** a lossless tree that keeps whitespace and comments (LST), or a
canonical formatter (T-5) plus comments attached to tree nodes, so that a printed tree is the
source.

## What this discussion must produce

From NOME-11's completion criteria:
1. A capability comparison of the four tools: exact symbol resolution, missing type
   information, comment and format preservation, composition, preview and rejected edits.
2. Observed failures on a matched example: wrong targets, diff churn, behavior regressions, and
   changes on a second run where repeatability is expected.
3. Recommendations for Nome's AST edit protocol (on top of T-6) and its recipe surface.
4. For each idea, **tooling or language guarantee**, and why.
5. Experiments that would confirm or overturn it, runnable on the `nome` CLI, a small Java
   harness, or the bench.

## Rubric dimensions

- **Target accuracy:** wrong targets, including overloads and same-named members of other
  types, and missed targets across files.
- **Diff churn:** lines changed beyond the intended change (formatting, comments, reordering).
- **Behavior preservation:** regressions the compiler does not catch.
- **Repeatability:** a second run changes nothing; the same request gives the same edit.
- **Composition:** can transformations be combined and tested before/after?
- **Feedback:** preconditions, preview, and rejection messages in Nome terms (T-1).
- **Agent editability, scored twice: text edits and tool edits.** How a small model drives
  each form (a fragment, a named op, a rule, a visitor), and its cost in tokens and round trips.
- **Human reviewability** of the proposed change (rule or diff), scored separately.
- **Toolchain cost** for Nome (what must be built: symbol index, formatter, comment trivia,
  rule engine), and **language cost** (what a guarantee forbids).

## Shared example: overloads, a same-named method, callers across files

Java, derived from the CounselorOffice fixture (at `91f47d5`, `AppointmentService.book` has 8
positional parameters and one caller, `BookingFormController` line 77):

```java
// AppointmentService.java
long book(long practiceId, long clientId, LocalDate date, LocalTime start)
long book(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes)
// WaitlistService.java: same name, another type
long book(long clientId, LocalDate date)
// Callers in BookingFormController.java, RescheduleJob.java and AppointmentServiceTest.java
// call both overloads and WaitlistService.book; one comment and one log string say "book(".
```

Tasks, in plain words:
1. **Rename one overload.** Rename only the 5-argument `AppointmentService.book` to
   `bookWithLength`. The 4-argument overload, `WaitlistService.book`, the comment and the log
   string must not change.
2. **Change one signature.** Add a location id parameter before `minutes` to that overload, and
   update its callers with a given value.
3. **Run it twice.** Apply the same transformation again; nothing should change.

The Nome equivalent is a module `Booking` with `fn book` (and, today, an accidental overload),
a module `Waitlist` with its own `fn book`, and callers in two other modules.

## Tool operations

For each variant, how does an agent address the construct, and what are add, update and delete
as tool calls (read, insert, replace, delete, rename on an AST path)?
- Address a function when names repeat: `Booking.book` alone, `Booking.book(Int, Int, Date,
  Time, Int)` by signature, or a stable declaration id. What `callers(sym)` returns for each.
- Rename a function: one `rename` op that rewrites every resolved reference (B-R), or a
  `replace` per caller (T-6 with B-0). What it reports for a collision or a reference it cannot
  resolve.
- Change a signature: `changeSignature(sym, insert param at i, default value)` against
  per-caller `replace`; what the preview shows; how a missed caller is reported.
- Express a reusable rule (B-D): how a rule names its pattern and guard; how a rule is tested
  (before/after files, a second-run check); how rules compose.
- Comments: how a rewritten declaration keeps its comments when the tree has none today.

## Constraints (Nome's goals)

- Favor reliable LLM generation and editing over runtime performance.
- Keep source and diffs readable for humans; measure reviewability separately from agent
  correctness.
- Make behavior visible: immutable values, explicit effects, typed drafts, deliberate Java
  boundaries.
- Nome runs on the JVM. Errors are worded in Nome terms; raw javac text never reaches the agent.
- Measure each idea. One way to do a thing: two coexisting forms caused drift in NOME-10.

## Evidence already available

- **NOME-2 outcome** (`research/NOME-2/outcome.md`): whole-declaration edits by name (S) led at
  5/10 first pass against guarded lines 4/10, node paths 2/10 and typed JSON 2/10 on gemma4
  e4b; the stale rejection must carry the current text (4/5 against 0/5). `rename` and overload
  addressing were in the brief and never designed or tested.
- **NOME-1 outcome:** discovery reads (`callers`, `matchesOn`) proposed; whether a derived index
  beats authored links is open.
- **NOME-3 outcome:** T-19 is a transformation op (resolved paths, overlap rejection, emits
  ordinary `with`); its experiment X1 compares it with in-language path updates.
- **Measurable here:** Maven Central is reachable from this machine, so a round 4 check can run
  OpenRewrite (for example its method-rename recipe with a method pattern) and a fragment edit
  on the Java fixture, and diff the results, alongside model samples.

## Subject checks available

`homelab/gemma4:e4b-it-qat` (home Ollama server, `num_ctx` 16384) can be given a variant's
short description, one example and a task, and asked for an edit (a fragment edit, a named
tool call, or a rule). The `nome` CLI compiles revision 1, so Nome results can be compiled;
Java results can be compiled with javac. Five samples per variant per check.
