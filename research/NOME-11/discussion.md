
## Round 0 · Orchestrator · claude/brief

Real discussion for NOME-11 (S11: lessons from OpenRewrite and AST refactoring tools). The question: what should Nome borrow from OpenRewrite, Project Jackpot, Eclipse JDT and Spoon for symbol-addressed edits, reusable transformations, compiler feedback and readable diffs, and which ideas need a language guarantee rather than tooling. Four axes are compared: how an edit finds its target (fragment, name-addressed, binding-attributed), the recipe surface (none, built-in refactorings with preconditions, declarative rules, imperative visitors), feedback (preconditions, preview, rejection, second-run check), and formatting and comments (lossless tree or canonical formatter). The rubric, the Java fixture with two overloads and a same-named method on another type, the three tasks and the tool operations are in [brief.md](brief.md) [Evidence: research/NOME-11/brief.md] [Evidence: NOME-11]. Two facts about revision 1 bear on the question: the lexer discards comments, and the toolchain accepts overloaded functions although the spec does not mention them (orchestrator check, 2026-12-13) [Evidence: toolchain/src/main/antlr] [Evidence: spec/NOME-LANGUAGE.md]. The baseline edit protocol is T-6 from NOME-2 [Evidence: research/NOME-2/outcome.md].

> Direct Agent API in background mode (research/tools/perplexity_api.py), response resp_926c1d15-62cc-40be-ab78-5180d2a2df59, cost 0.04488 USD.

## Round 1 · Researcher · perplexity/deep-research

## 1. Symbol resolution

- **OpenRewrite** represents source as a type-attributed Lossless Semantic Tree (LST). Its method patterns specify declaring type, method name and argument types; `substring(int)` and `substring(int, int)` therefore distinguish overloads. A matcher’s override option controls whether subclass overrides also match. Attribution supports references across files and modules; absent classpath types can become `JavaType.Unknown`, causing recipes to miss matches or tests to fail type validation. [OpenRewrite LST and type-attribution documentation, updated 2026] [Evidence: https://docs.openrewrite.org/concepts-and-explanations/lossless-semantic-trees] [Evidence: https://docs.openrewrite.org/reference/type-attribution][OpenRewrite method patterns, updated 2026] [Evidence: https://docs.openrewrite.org/reference/method-patterns]
- **Eclipse JDT** exposes AST bindings for method declarations, invocations and method references. Bindings require resolution to be requested; an unresolved binding can be `null`. Binding recovery can return incomplete bindings for missing types. Rename and other refactorings update references in other workspace files. A reported JDT bug documented missed method-reference usages and rename-induced compile errors in a modular project; the report says it was fixed in Eclipse 4.27. [JDT API 4.41, September 2026] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/MethodInvocation.html] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/guide/jdt_api_manip.htm] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/ASTParser.html] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.user/reference/ref-menu-refactor.htm] [Evidence: https://bugs.eclipse.org/bugs/show_bug.cgi?id=571913]
- **Jackpot / NetBeans hints** use Java patterns, variables and conditions; patterns must resolve referenced classes. The current hints specification documents known match limitations, including multiple possible bindings for a repeating multi-variable pattern where only the first is reported. The 2007 NetBeans article says rules beyond the language’s capability require Java code. [NetBeans 31 hints format, updated 2026] [Evidence: https://netbeans.apache.org/front/main/jackpot/HintsFileFormat/][NetBeans Magazine, 2007] [Evidence: https://www.mclibre.org/descargar/docs/revistas/netbeans-magazine/netbeans-magazine-3-en-200705.pdf]
- **Refaster** matches syntax and checks that invoked overloads match the template’s overloads, then uses javac type checking. Its paper documents limits from Java type inference, including misses where explicit type arguments are needed. **Spoon** processors/templates operate on a Java model, but no source found here specifies exact overload/reference behavior or incomplete-classpath fallback. **JavaRefactor** is listed as a jEdit plugin; no primary technical documentation of its resolution model was found. [Refaster paper, 2013] [Evidence: https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41876.pdf][JavaRefactor listing, undated thesis source] [Evidence: https://pureadmin.qub.ac.uk/ws/files/141170870/Automated_Software_Maintenance_Using_Search_Based_Refactoring.pdf]

## 2. Formatting and comment preservation

- **OpenRewrite LSTs** retain whitespace and formatting so unchanged regions can be reproduced; inserted code follows local style. **JDT `ASTRewrite`** describes AST edits as text edits and aims for minimal changes while preserving existing comments and indentation. **Spoon sniper mode** copies original source and prints only transformed elements; the standard printer reformats according to its rules. [OpenRewrite LST docs, updated 2026] [Evidence: https://docs.openrewrite.org/concepts-and-explanations/lossless-semantic-trees][JDT ASTRewrite API, updated 2026] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/rewrite/ASTRewrite.html][Spoon pretty-printing docs, updated 2026] [Evidence: https://spoon.gforge.inria.fr/custom-pretty-printing.html]
- **Measured diff churn:** No evidence found of a comparative measured count of lines changed beyond intended edits for OpenRewrite, JDT ASTRewrite or Spoon sniper. The Spoon sniper documentation describes small diffs as its purpose, not as a quantified result. [Spoon docs, updated 2026] [Evidence: https://spoon.gforge.inria.fr/custom-pretty-printing.html]

## 3. Composition and testing

- **OpenRewrite** composes declarative recipe lists and imperative visitor recipes; recipes can run in cycles to let later changes enable earlier recipes. `RewriteTest` checks before/after output and can detect changes on a subsequent run; guidance requires idempotent, immutable recipes. Published docs describe empty-diff/test failures from returning structurally unchanged but newly allocated trees. [Recipes, testing and conventions, updated 2026] [Evidence: https://docs.openrewrite.org/concepts-and-explanations/recipes] [Evidence: https://docs.openrewrite.org/authoring-recipes/recipe-testing] [Evidence: https://docs.openrewrite.org/authoring-recipes/recipe-conventions-and-best-practices] [Evidence: https://docs.openrewrite.org/authoring-recipes/recipe-conventions-and-best-practices]
- **NetBeans Jackpot hints** allow several fix patterns, and batch mode generally uses the first applicable fix. **Refaster** groups before-template alternatives against an after template; OpenRewrite’s Refaster support uses ordinary recipe tests. **Spoon** supplies before/after processor tests. [NetBeans 31 hints format] [Evidence: https://netbeans.apache.org/front/main/jackpot/HintsFileFormat/][OpenRewrite Refaster guide, updated 2026] [Evidence: https://docs.openrewrite.org/authoring-recipes/refaster-recipes.md][Spoon testing docs, updated 2026] [Evidence: https://spoon.gforge.inria.fr/testing_quickstart.html]
- **Interference evidence:** OpenRewrite documents cycle execution for recipe dependencies; its source also documents composition failures when attribution is invalid. No measured study found that quantifies recipe interference or non-idempotence across these tools. [OpenRewrite recipes and type attribution, updated 2026] [Evidence: https://docs.openrewrite.org/concepts-and-explanations/recipes] [Evidence: https://docs.openrewrite.org/reference/type-attribution]

## 4. Separating finding from transforming

- **Jackpot’s rule language** expresses source patterns, bindings, conditions—including type `instanceof`—and alternative fixes; custom Java conditions and Java-implemented queries cover cases beyond the language. **NetBeans declarative hints** descend from this pattern/fix approach and are usable as editor hints or batch transformations. Tom Ball’s 2005 account describes Jackpot as a framework for refactoring, linting and system manipulation; a 2006 JavaOne report records his demo of user-defined transformations. [Tom Ball, 2005] [Evidence: https://nighthacks.com/jag/blog/86/index.html][JavaOne report, 2006] [Evidence: https://nighthacks.com/jag/blog/184/index.html][NetBeans 31 hints format] [Evidence: https://netbeans.apache.org/front/main/jackpot/HintsFileFormat/]
- **Refaster** expresses before/after templates for expressions and blocks; its authors report no dataflow analysis and limitations to syntactic matches. **OpenRewrite** separates search recipes from transformation recipes and supports preconditions that skip irrelevant files. **Error Prone `SuggestedFix`** is an edit representation (tree/range replace, insert/delete, imports), not itself a declarative matcher. [Refaster paper, 2013] [Evidence: https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41876.pdf][OpenRewrite recipes, updated 2026] [Evidence: https://docs.openrewrite.org/concepts-and-explanations/recipes][Error Prone `SuggestedFix` API 2.31.0] [Evidence: https://www.javadoc.io/static/com.google.errorprone/error_prone_check_api/2.31.0/com/google/errorprone/fixes/SuggestedFix.html]

## 5. Preconditions, previews and correctness evidence

- **Eclipse LTK** runs initial and final condition checks before creating a `Change`; `RefactoringStatus` orders outcomes `OK`, `INFO`, `WARNING`, `ERROR`, `FATAL`. The UI presents a change preview. **JDT** `ASTRewrite` provides the proposed text edits without changing the source document. [Eclipse API 4.41, September 2026] [Evidence: https://www.ibm.com/docs/en/SSCH39_1.0.0/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/Refactoring.html] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/RefactoringStatus.html] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/rewrite/ASTRewrite.html] [Evidence: https://www.eclipse.org/articles/Article-LTK/ltk.html]
- **Correctness studies:** Soares et al. tested 29 refactorings across JDT, NetBeans and JastAdd, analyzing 153,444 transformations and identifying 57 compilation-error and 63 behavior-change bugs. Gligoric et al. reported 77 new Java-engine bugs and a 1.4% Java task failure rate in real-project tests. Daniel et al.’s ASTGen testing found 21 Eclipse and 24 NetBeans bugs. [Soares et al., 2013] [Evidence: http://dl.acm.org/doi/10.1109/TSE.2012.19][Gligoric et al., ECOOP 2013] [Evidence: http://dl.acm.org/doi/10.1007/978-3-642-39038-8_26][Daniel et al., ESEC/FSE 2007] [Evidence: http://dig.cs.illinois.edu/papers/AutomatedTestingOfRefactoringEngines.pdf]
- **Usage:** Murphy-Hill et al. found refactoring tools used for 11% of sampled refactorings by Eclipse developers and 9% by Mylyn developers; Negara et al. found over half of refactorings manual and 30% not reaching version control. [Murphy-Hill et al., 2012] [Evidence: https://ieeexplore.ieee.org/document/6112738/][Negara et al., ECOOP 2013] [Evidence: https://dl.acm.org/doi/10.1007/978-3-642-39038-8_23]

## 6. Refactoring awareness and API evolution

- Dig and Johnson’s 2006 study found 84–97% of breaking API changes across five Java systems were refactorings; Dig et al. described detecting component refactorings so client migrations could replay them. **RefactoringMiner 2.0** reported 99.6% average precision and 94% recall on an oracle of 7,226 instances; **RefDiff** reported 100% precision and 88% recall on 448 operations in seven Java projects. [Dig & Johnson, 2006] [Evidence: https://www.cs.kent.edu/~jmaletic/cs63902/Papers/Dig06.pdf][Dig et al., ECOOP 2006] [Evidence: http://dl.acm.org/doi/10.1007/11785477_24][RefactoringMiner 2.0, TSE 2022] [Evidence: https://ieeexplore.ieee.org/document/9136878][RefDiff, MSR 2017] [Evidence: http://dl.acm.org/doi/10.1109/MSR.2017.14]

## 7. LLM agents and structured refactoring tools

- **CoRenameAgent** (2026 preprint) delegates edits to IDE rename APIs; on a 1,349-rename benchmark it reported F1 54.6%, 2.3× the best baseline, and average operational cost of about $0.30/task and 77K tokens. The reported comparison is against benchmark baselines, not a controlled text-edit-only arm. [CoRenameAgent, 2026] [Evidence: https://web3.arxiv.org/pdf/2601.00482]
- **FreshBrew** evaluated LLM agents and OpenRewrite on 228 Java migration repositories. For JDK 17, OpenRewrite’s overall success was 7.0% (10.1% among the 159 repositories where LST construction succeeded); Gemini 2.5 Flash scored 52.3%. This is a migration benchmark, not an isolated comparison of symbol-addressed edits against text editing. [FreshBrew, ICSE 2026] [Evidence: https://dl.acm.org/doi/10.1145/3744916.3773214]
- **No evidence found** of a controlled 2023+ study comparing OpenRewrite/JDT/LSP refactoring against otherwise identical text-only agent edits for wrong-target rate, correctness and token cost.

## 8. Language features and tool support

- **Go** presents a tooling-oriented precedent: Go’s design account cites regular syntax and standard lex/parse/print libraries as support for `gofmt` and tree-rewriting `gofix`. **Dart** documents distinct syntactic AST and semantic element models; resolved nodes link identifiers to elements and expressions to types, while unresolved properties can be `null`. [Go blog, 2013] [Evidence: https://go.dev/blog/cover][Dart analyzer API, updated 2026] [Evidence: https://pub.dev/documentation/analyzer/latest/dart_ast_ast/]
- **Reflection** frustrates static rename: RefaFlex reports existing Java tools falsely accepted 1,358 of 21,524 benchmark cases when reflective behavior was relevant. **Overloads and dynamic dispatch** require resolved signatures and explicit override policy; OpenRewrite’s matcher exposes an override flag. [RefaFlex, ISSTA 2012] [Evidence: https://www.fernuni-hagen.de/ps/prjs/rf/issta12.pdf][OpenRewrite method-pattern docs, updated 2026] [Evidence: https://docs.openrewrite.org/reference/method-patterns]
- **Inference (tooling vs. language):** Tree/binding models, recipes, previews, tests and diagnostics are documented as tool mechanisms. Stable symbol identity, resolvable types/references and parseable syntax are prerequisites inferred from those tools’ reliance on compiler bindings and syntax trees; the sources do not establish that a specific language must guarantee them. [JDT ASTParser API, updated 2026] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/ASTParser.html][Go design account, 2013] [Evidence: https://go.dev/blog/cover]

## Gaps

Searched primary documentation, papers and issue trackers for quantitative formatter/diff churn, Spoon and JavaRefactor resolution bugs, and controlled LLM-agent refactoring comparisons against text-only edits. No measured churn comparison, JavaRefactor resolution specification, or such controlled agent comparison was found. Reflection was evidenced; no focused evidence was found here on macros/preprocessors or implicit conversions.

### Sources
7. https://spoon.gforge.inria.fr/testing_quickstart.html
8. https://spoon.gforge.inria.fr/custom-pretty-printing.html
15. https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/rewrite/ASTRewrite.html
18. https://www.ibm.com/docs/en/SSCH39_1.0.0/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/Refactoring.html
25. https://www.eclipse.org/articles/Article-LTK/ltk.html
31. https://www.javadoc.io/static/com.google.errorprone/error_prone_check_api/2.31.0/com/google/errorprone/fixes/SuggestedFix.html
32. https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41876.pdf
46. http://dl.acm.org/doi/10.1109/MSR.2017.14
47. https://ieeexplore.ieee.org/document/9136878
60. http://dl.acm.org/doi/10.1109/TSE.2012.19
62. http://dl.acm.org/doi/10.1007/978-3-642-39038-8_26
71. https://dl.acm.org/doi/10.1007/978-3-642-39038-8_23
82. https://www.mclibre.org/descargar/docs/revistas/netbeans-magazine/netbeans-magazine-3-en-200705.pdf
105. https://docs.openrewrite.org/reference/type-attribution
108. https://docs.openrewrite.org/concepts-and-explanations/lossless-semantic-trees
109. https://docs.openrewrite.org/authoring-recipes/recipe-testing
113. https://docs.openrewrite.org/concepts-and-explanations/recipes
116. https://docs.openrewrite.org/authoring-recipes/recipe-conventions-and-best-practices
123. https://pub.dev/documentation/analyzer/latest/dart_ast_ast/
126. https://go.dev/blog/cover
150. https://pureadmin.qub.ac.uk/ws/files/141170870/Automated_Software_Maintenance_Using_Search_Based_Refactoring.pdf
165. http://dig.cs.illinois.edu/papers/AutomatedTestingOfRefactoringEngines.pdf
166. https://ieeexplore.ieee.org/document/6112738/
180. https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/MethodInvocation.html
183. https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.user/reference/ref-menu-refactor.htm
187. https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/guide/jdt_api_manip.htm
191. https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/ASTParser.html
197. https://dl.acm.org/doi/10.1145/3744916.3773214
211. https://www.cs.kent.edu/~jmaletic/cs63902/Papers/Dig06.pdf
218. http://dl.acm.org/doi/10.1007/11785477_24
226. https://web3.arxiv.org/pdf/2601.00482
240. https://docs.openrewrite.org/reference/method-patterns
243. https://bugs.eclipse.org/bugs/show_bug.cgi?id=571913
254. https://docs.openrewrite.org/authoring-recipes/refaster-recipes.md
266. https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41876.pdf
269. https://docs.openrewrite.org/concepts-and-explanations/lossless-semantic-trees
271. https://docs.openrewrite.org/authoring-recipes/recipe-conventions-and-best-practices
284. https://nighthacks.com/jag/blog/184/index.html
286. https://nighthacks.com/jag/blog/86/index.html
296. https://www.fernuni-hagen.de/ps/prjs/rf/issta12.pdf
311. https://netbeans.apache.org/front/main/jackpot/HintsFileFormat/
326. https://help.eclipse.org/latest/topic/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/RefactoringStatus.html

## Round 2 · Type-safety designer · claude/opus

**Position.** Put the guarantee in the language when it removes ambiguity at the source. Put the work in the tooling when it only needs a resolved tree. In brief: A-B over a language with no overloading, B-R first, C as typed status, and D as a canonical format with comments in the grammar.

**A. Target finding.** Overloading is accepted only by accident [Evidence: research/NOME-11/brief.md]. Forbid it as a **language guarantee**: one name, one declaration per module. Then A-N's `Booking.book` is exact for declarations, and the compiler's diagnostic "`Booking.book` declared twice (lines 3, 9)" tells the agent what to change [Opinion]. OpenRewrite and JDT need type patterns and bindings just to separate overloads, and the docs show where that goes wrong: `JavaType.Unknown` and null bindings [Evidence: https://docs.openrewrite.org/reference/method-patterns] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/ASTParser.html]. Binding attribution (A-B) is still needed for references, but it is **tooling**. Nome's compiler resolves every call anyway, because a module has no imports, no methods and no inheritance, so resolution can be total and never return "unknown" [Hypothesis]. A-F has no place in tool edits.

**B. Recipe surface.** B-R first: `rename` and `changeSignature` with preconditions, a preview, and an atomic apply on top of T-6 [Opinion]. B-D comes later, and only with type guards that the checker verifies. Refaster's syntactic limits are the warning here [Evidence: https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41876.pdf]. Reject B-I for agents. A visitor is an escape hatch as easy to write as the safe path, and engines that are tested still ship behaviour-changing bugs (63 in Soares et al.) [Evidence: http://dl.acm.org/doi/10.1109/TSE.2012.19].

**C. Feedback.** Use JDT's status levels (OK, WARNING, FATAL), worded in Nome terms [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/RefactoringStatus.html]. Every op carries a **type guard**, so idempotence comes from the precondition, not from luck [Hypothesis].

**D. Formatting and comments.** Use a canonical formatter (T-5) and make comments part of the grammar, attached to the next declaration or statement. A dangling comment is a parse error. Both are **language guarantees**: the printed tree *is* the source, which makes a lossless tree (LST) unnecessary [Opinion]. Today the lexer skips comments, so any AST rewrite deletes them [Evidence: research/NOME-11/brief.md].

**Tasks 1 to 3 in Nome.** With overloading forbidden, the fixture already has to call the 5-argument overload `bookWithLength`, so task 1 arrives as a compiler diagnostic. Tasks 2 and 3 then look like this:

```
changeSignature(sym: Booking.bookWithLength : (Int,Int,Date,Time,Int) -> Int,
                insert: {name: locationId, type: Int, at: 4}, callerValue: "1")
→ OK; preview: 3 call sites (Scheduler, Reschedule, BookingTest)
second run → FATAL "Booking.bookWithLength has type (Int,Int,Date,Time,Int,Int) -> Int,
             guard expects (Int,Int,Date,Time,Int) -> Int; already applied?" → no write
```

`Waitlist.book` is a different binding, and the tool rewrites only resolved references, so comments and strings cannot match.

**Scores** (1 = poor, 5 = good):

| | Target | Churn | Behaviour | Repeat | Compose | Feedback | Text edit | Tool edit | Toolchain cost |
|---|---|---|---|---|---|---|---|---|---|
| A-F + B-0 | 2 | 3 | 2 | 2 | 1 | 1 | 4 | 1 | 5 |
| A-B + B-R, no overloads | 5 | 5 | 4 | 5 | 3 | 5 | 2 | 4 | 2 |
| A-B + B-D | 5 | 5 | 3 | 4 | 5 | 4 | 2 | 2 | 1 |

All scores are [Opinion].

**Prediction (round 4).** The test is task 1 on the Java fixture. The variants are (a) gemma4 e4b writing fragment edits, (b) gemma4 e4b writing an OpenRewrite `ChangeMethodName` call with the full method pattern, and (c) the OpenRewrite run itself.

- **Pass criterion:** javac compiles, only the 5-argument declaration and its calls change, the comment, the log string and `WaitlistService.book` are untouched, and a second run produces an empty diff.
- **Prediction:** (a) passes at most 2 of 5, (b) at least 4 of 5, (c) passes deterministically [Hypothesis].

**Human review lane.** I claim nothing yet. Measure it by planting one wrong target in a preview and in a raw diff, and recording the detection rate and the time for Java reviewers [Hypothesis].

**Strongest objection to my position:** Forbidding overloading does not reach the Java boundary. Overloaded Java methods still need signature addressing, so the tool must carry A-B type patterns anyway, and the language ban saves less than I claim.

> re-prompted: over word limit (716 > 600)

## Round 2 · Type-safety designer · claude/opus

**Position.** A guarantee belongs in the language when it removes ambiguity at the source. Everything else belongs in tooling.

**A.** Overloading exists only by accident [Evidence: research/NOME-11/brief.md]. Forbid it as a **language guarantee**: one name per declaration per module. That makes A-N exact for declarations, and the diagnostic "`Booking.book` declared twice (lines 3, 9)" tells the agent what to change [Opinion]. OpenRewrite and JDT need type patterns to tell overloads apart, and they fail on `JavaType.Unknown` and null bindings [Evidence: https://docs.openrewrite.org/reference/method-patterns] [Evidence: https://docs.openrewrite.org/reference/type-attribution]. Binding attribution (A-B) for references is **tooling**. Nome has no imports, methods or inheritance, so its compiler can resolve every reference with no "unknown" left over [Hypothesis]. A-F is not a tool edit.

**B.** Start with B-R: `rename` and `changeSignature` with preconditions, a preview and atomic apply, built on T-6 [Opinion]. Add B-D later, and only with type guards the checker verifies; Refaster's syntactic limits are the warning [Evidence: https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41876.pdf]. Reject B-I for agents. Even tested refactoring engines shipped 63 behavior-change bugs [Evidence: http://dl.acm.org/doi/10.1109/TSE.2012.19].

**C.** Report status levels in JDT's style (OK, WARNING, FATAL), worded in Nome terms [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/RefactoringStatus.html]. Every op carries a type guard, so idempotence comes from the precondition [Hypothesis].

**D.** Add a canonical formatter (T-5) and make comments grammar nodes attached to the next declaration, with a dangling comment as a parse error. Both are **language guarantees**: the printed tree is the source, so no lossless tree is needed [Opinion]. Today the lexer skips comments [Evidence: research/NOME-11/brief.md].

**Tasks 2 and 3.** With overloading banned, task 1 is just the diagnostic above, and the 5-argument function becomes `bookWithLength`.

```
changeSignature(Booking.bookWithLength : (Int,Int,Date,Time,Int) -> Int,
  insert {locationId: Int} at 4, callerValue "1")
→ OK, preview: 3 call sites
second run → FATAL "type differs from guard; already applied?", no write
```

`Waitlist.book` is a different binding. The op rewrites only resolved references, so comments and strings cannot match.

**Scores** (1 to 5; target, churn, behaviour, repeatability, composition, feedback, text edit, tool edit, toolchain cost) [Opinion]:
- A-F + B-0: 2, 3, 2, 2, 1, 1, 4, 1, 5.
- A-B + B-R with no overloading: 5, 5, 4, 5, 3, 5, 2, 4, 2.
- A-B + B-D: 5, 5, 3, 4, 5, 4, 2, 2, 1.

**Prediction.** Task 1 on the Java fixture, with three variants: (a) gemma4 e4b writes fragment edits; (b) gemma4 e4b writes an OpenRewrite `ChangeMethodName` call with the full method pattern; (c) OpenRewrite runs it. A run passes when javac compiles, only the 5-argument declaration and its calls change, the comment, the log string and `WaitlistService.book` are untouched, and a second run produces an empty diff. I expect (a) to pass at most 2 of 5, (b) at least 4 of 5, and (c) to pass deterministically [Hypothesis].

**Human review.** I claim nothing yet. To measure it, plant one wrong target in a preview and in a raw diff, then record how often Java reviewers detect it and how long it takes [Hypothesis].

**Strongest objection to my position:** Banning overloading stops at the Java boundary. Overloaded Java methods still need signature addressing, so the tooling must carry A-B type patterns anyway, and the language ban saves less than I claim.

> 1 Copilot request; Copilot reports no token count.

## Round 2 · JVM pragmatist · copilot/gpt-6.2-sol

[Opinion] Keep T-6 for local edits; use **A-B + B-R** for cross-file refactors. A-F stays a fallback. A-N can locate a declaration, not its callers; revision 1 even accepts overloaded declarations [Evidence: research/NOME-11/brief.md]. Specify deterministic binding for valid programs as a **language guarantee**, but don’t forbid overloads to simplify an API. Signature lookup and a snapshot-scoped symbol handle are tooling.

[Evidence: research/NOME-11/discussion.md] OpenRewrite distinguishes signatures but can lose attribution with missing types. JDT offers binding recovery and preflight previews; recovery isn’t proof of resolution. Jackpot separates typed matching from fixes. Spoon offers processors and a source-preserving printer; the report doesn’t establish its missing-type behavior.

[Hypothesis] Fixture scores: 1 poor, 3 strong; cost scores 3 = cheap. Vary A with a fixed site-by-site rename plan, and B with A-B available.

| Rubric | A-F | A-N | A-B | B-0 | B-R | B-D | B-I |
|---|---:|---:|---:|---:|---:|---:|---:|
| Target accuracy | 1 | 2 | 3 | 2 | 3 | 3 | 3 |
| Low diff churn | 2 | 2 | 3 | 2 | 3 | 3 | 2 |
| Behavior preservation | 1 | 2 | 3 | 2 | 3 | 2 | 2 |
| Repeatability | 2 | 2 | 3 | 1 | 3 | 2 | 2 |
| Composition | 1 | 1 | 2 | 1 | 2 | 3 | 3 |
| Feedback | 1 | 2 | 3 | 1 | 3 | 2 | 2 |
| Agent: text edits | 3 | 2 | 1 | 3 | 1 | 2 | 1 |
| Agent: tool edits | 2 | 3 | 3 | 1 | 3 | 2 | 1 |
| Human review | 2 | 2 | 3 | 2 | 3 | 2 | 1 |
| Toolchain cost | 3 | 2 | 1 | 3 | 2 | 1 | 1 |
| Language cost | 3 | 3 | 3 | 3 | 3 | 3 | 3 |

[Opinion] B-R is tooling: compose checked operations before adding Jackpot-style B-D rules; defer B-I visitors. C is tooling too: status and unified preview before atomic apply; reject unresolved references, collisions and stale edits with Nome diagnostics and current source. Require before/after fixtures, behavior tests and an empty second diff. D: keep lossless tokens and patch spans; lexer retention is tooling, not mandatory comment ownership. Keep canonical formatting opt-in and out of refactor diffs.

[Opinion] Task 1: resolve `Booking.book(Int,Int,Date,Time,Int)` to `sym`; inspect `callers(sym)`; preview `rename(sym,"bookWithLength",baseHash)`. Rewrite only bound identifier spans, then rebind and verify. Replay by operation ID returns the recorded success without writes.

[Hypothesis] Gemma4 e4b: A-B/B-R beats A-F/B-0 by ≥2 passes in five Task 1 samples. Pass: exact intended sites, protected text unchanged, build and behavior tests green, empty replay diff. Log tokens and round trips. Blind Java reviewers to method; measure time and accuracy detecting seeded wrong-target edits in plain diffs.

**Strongest objection to my position:** [Opinion] Reliable attribution may cost more than Nome’s first few refactorings justify.

## Round 2 · Minimalist · claude/sonnet

**Position: A-N plus one language rule, B-R with five ops, a canonical formatter with comments as tree nodes, and no B-D or B-I.**

**Language guarantee 1: no overloading.** Each `(module, name)` is unique, so `Booking.book` is a complete address. This is the only way to make T-6 unambiguous without adding signature syntax. The spec is silent today and the toolchain accepts overloads by accident [Evidence: research/NOME-11/brief.md]. Banning them costs one compiler error. It also removes the problem that OpenRewrite solves with method patterns carrying argument types [Evidence: https://docs.openrewrite.org/reference/method-patterns]. Same-named functions in other modules stay legal, because the module qualifier separates them. [Opinion] This is Nome's cheapest accuracy gain. Tooling alone cannot give it: it would need a signature syntax that agents must write correctly.

**Language guarantee 2: comments are tree trivia.** Each comment attaches to the next declaration, so a printed tree is the source. The lexer's `-> skip` loses comments today [Evidence: research/NOME-11/brief.md]. Plus a canonical formatter (T-5). An LST keeps whitespace per node [Evidence: https://docs.openrewrite.org/concepts-and-explanations/lossless-semantic-trees]. Canonical format makes that unnecessary, so there is one way to print. [Opinion]

**Tooling:** a symbol index serving `callers(sym)`, previews, and `rename`, `changeSignature`, `addField`, `delete`, `inline` as fixed ops. The Eclipse LTK status ladder (OK, WARNING, ERROR, FATAL) is borrowed unchanged [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/RefactoringStatus.html]. Every op runs a second-run check and returns the diff.

**Rejected:** B-D and B-I. A rule language or visitor API is a second language to teach and test, and Jackpot itself needed Java escape hatches [Evidence: https://www.mclibre.org/descargar/docs/revistas/netbeans-magazine/netbeans-magazine-3-en-200705.pdf]. An agent can already write an edit site by site. A-B is also rejected as a language-level requirement. Nome has no methods, no inheritance and no imports, so a name lookup inside a module is already a binding. [Hypothesis]

**Rubric (0 to 3; higher is better; my estimates [Opinion])**

| Variant | Target | Churn | Repeat | Compose | Feedback | Text edit | Tool edit | Toolchain cost |
|---|---|---|---|---|---|---|---|---|
| A-F | 0 | 1 | 1 | 0 | 0 | 2 | n/a | 3 |
| A-N (no overloads) | 3 | 3 | 3 | 1 | 2 | 3 | 3 | 2 |
| A-B | 3 | 3 | 3 | 2 | 3 | 1 | 2 | 0 |
| B-R | 3 | 3 | 3 | 1 | 3 | n/a | 3 | 1 |
| B-D/B-I | 2 | 2 | 2 | 3 | 2 | n/a | 1 | 0 |

NOME-2 supports the shape of this. Whole-declaration edits by name led at 5/10 against guarded lines 4/10, and a stale rejection carrying the current text reached 4/5 against 0/5 [Evidence: research/NOME-2/outcome.md].

**Task 1 (rename one overload).** With no overloading, task 1 becomes "rename `Booking.book`".

```
rename(sym="Booking.book", to="bookWithLength")
-> OK: 3 refs in Reservations, Jobs; Waitlist.book untouched; comment kept
```

The comment and log string are untouched because the tool edits resolved references only, never text. Rerunning gives `ERROR: Booking.book not found`, which is a harmless rejection, and the idempotence check reports an empty diff. A fragment edit would rewrite `Waitlist.book`, the comment and the log string.

**Human review lane.** I claim the preview diff is quicker to review than a rule. I would measure it with 8 reviewers on 6 changes each, in two arms (diff or rule). The measures are seconds to a verdict and seeded-defect detection rate. Until then this is [Hypothesis].

**Testable prediction.** The task is task 1 on a 3-module Nome fixture, with gemma4 e4b, 5 samples per variant. The variants are (1) a fragment edit, (2) `rename(sym, to)`, and (3) a regex rule. Pass means the compiled output changes only the target and a second run is empty. [Hypothesis] Variant 2 passes at least 4 of 5, variant 1 at most 2 of 5, and variant 3 at most 2 of 5. A second run on the Java fixture checks the same task. OpenRewrite `ChangeMethodName` with the pattern `AppointmentService book(long,long,LocalDate,LocalTime,int)` should leave the comment and log string alone. I expect a fragment edit to change them [Hypothesis].

**Blind spot:** no overloading is a language cost, and it pushes the 4-arg and 5-arg `book` into two names (`book`, `bookWithLength`). That fits Nome's one-way rule but may not be ergonomic. Fixed ops also cannot express a new bulk rewrite, so every new transformation would mean a toolchain release.

**Strongest objection to my position:** five fixed ops will not cover real migrations, and without B-D or B-I agents fall back to fragment edits, which are the worst variant at 0 on target accuracy.

> re-prompted: over word limit (768 > 600)

## Round 2 · Minimalist · claude/sonnet

**Position: A-N plus two language rules, B-R with a few fixed ops, a canonical formatter, and no B-D or B-I.**

**Language guarantee 1: no overloading.** Each `(module, name)` is unique, so `Booking.book` is a complete address and T-6 is unambiguous. The spec is silent and the toolchain accepts overloads by accident [Evidence: research/NOME-11/brief.md]. OpenRewrite needs method patterns with argument types to tell overloads apart [Evidence: https://docs.openrewrite.org/reference/method-patterns]. Same names in other modules stay legal. [Opinion] Tooling alone cannot give this without a signature syntax agents must write correctly.

**Language guarantee 2: comments are tree nodes.** Each comment attaches to the next declaration, and a canonical formatter (T-5) prints the tree, so the printed tree is the source. The lexer skips comments today [Evidence: research/NOME-11/brief.md]. An LST keeps whitespace per node [Evidence: https://docs.openrewrite.org/concepts-and-explanations/lossless-semantic-trees]. One canonical format makes that unnecessary. [Opinion]

**Tooling:** a symbol index behind `callers(sym)`, and `rename`, `changeSignature`, `addField`, `delete` as fixed ops. They use the LTK status ladder (OK, WARNING, ERROR, FATAL) [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/RefactoringStatus.html]. Each op returns a preview diff and runs a second-run check.

**Rejected:** B-D and B-I are a second language to teach and test, and Jackpot needed Java escape hatches [Evidence: https://www.mclibre.org/descargar/docs/revistas/netbeans-magazine/netbeans-magazine-3-en-200705.pdf]. A-B as a requirement is also rejected: with no methods, inheritance or imports, a name lookup is already a binding. [Hypothesis]

**Scores (0-3, [Opinion]):**
- A-F: target 0, text edit 2.
- A-N without overloads: target 3, churn 3, text edit 3, tool edit 3.
- A-B: target 3, text edit 1, tool edit 2, toolchain cost highest.
- B-R: tool edit 3, feedback 3, composition 1.
- B-D/B-I: composition 3, tool edit 1.

NOME-2 fits the shape: whole-declaration edits by name led at 5/10 against guarded lines 4/10, and a stale rejection with current text reached 4/5 against 0/5 [Evidence: research/NOME-2/outcome.md].

**Task 1 (rename one overload).** With no overloading it becomes "rename `Booking.book`".

```
rename(sym="Booking.book", to="bookWithLength")
-> OK: 3 refs; Waitlist.book untouched; comment kept
```

The tool edits resolved references only, so the comment and log string stay as they were. A rerun returns `ERROR: Booking.book not found`, which is a harmless rejection. A fragment edit would rewrite `Waitlist.book`, the comment and the log string.

**Human review lane.** I claim a preview diff is quicker to review than a rule. I would measure it with 8 reviewers on 6 changes each, diff against rule, recording seconds to verdict and detection of seeded defects. Until then it is [Hypothesis].

**Testable prediction [Hypothesis].** Task 1 on a 3-module Nome fixture, gemma4 e4b, 5 samples per variant: (1) fragment edit, (2) `rename(sym, to)`, (3) regex rule. Pass means only the target changes and a second run is empty. Variant 2 passes at least 4 of 5, and variants 1 and 3 pass at most 2 of 5. On the Java fixture, OpenRewrite `ChangeMethodName` with the pattern `AppointmentService book(long,long,LocalDate,LocalTime,int)` should leave the comment and log string alone, and a fragment edit should change them.

**Blind spot:** banning overloads is a language cost. It splits `book` into two names, and fixed ops cannot express a new bulk rewrite without a toolchain release.

**Strongest objection to my position:** five fixed ops will not cover real migrations, and without B-D or B-I agents fall back to fragment edits, which score worst on target accuracy.

> 1 Copilot request; Copilot reports no token count.

## Round 2 · Model-behavior critic · copilot/gemini-4-neon

**Position.** Judge refactoring designs by what small models emit, not theory [Opinion]. I back **A-B** (binding-attributed targets), **B-R** (built-in refactorings with preconditions), **C** (preconditions, preview, current-text rejections, idempotence), and **D** (canonical formatter + attached comments) [Opinion].

**Tooling vs. language guarantees:**
- **Forbid overloading (language guarantee).** Nome accepts overloads by accident [Evidence: research/NOME-11/brief.md]. OpenRewrite and JDT need signature matchers only for Java overloads [Evidence: https://docs.openrewrite.org/reference/method-patterns] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/MethodInvocation.html]. Unique `Module.fn` names cut tokens and prevent wrong-overload edits [Hypothesis].
- **A-B + B-R (tooling).** In NOME-2, gemma4 e4b scored 5/10 on named declarations versus 2/10 on node paths and typed JSON [Evidence: research/NOME-2/outcome.md]. Bespoke visitors (B-I) or a new rule DSL (B-D) lack training priors [Hypothesis]. Structured rename APIs lifted F1 2.3× in CoRenameAgent [Evidence: https://web3.arxiv.org/pdf/2601.00482], while OpenRewrite scored 7.0% on FreshBrew versus Gemini's 52.3% [Evidence: https://dl.acm.org/doi/10.1145/3744916.3773214]. Expose flat B-R ops (`rename`, `changeSignature`, `addField`) [Opinion].
- **Feedback C (tooling).** Keep JDT `RefactoringStatus` and previews [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/RefactoringStatus.html], NOME-2 rejections with current source (4/5 vs. 0/5 recovery) [Evidence: research/NOME-2/outcome.md], and `RewriteTest` second-run checks [Evidence: https://docs.openrewrite.org/authoring-recipes/recipe-testing].
- **Attached comments (language guarantee) + T-5 formatter (tooling).** Skipped comments vanish on rewrite [Evidence: research/NOME-11/brief.md]. Go's `gofmt` shows canonical formatting avoids OpenRewrite's LST cost [Evidence: https://go.dev/blog/cover] [Evidence: https://docs.openrewrite.org/concepts-and-explanations/lossless-semantic-trees] [Opinion].

**Rubric (1–5, higher better) [Opinion]:**
- Target accuracy: A-F 2, A-N 3, A-B 5; B-0 2, B-R 5, B-D 4, B-I 4.
- Low diff churn: LST 5, T-5+comments 4, A-F 3.
- Behavior preservation: B-0 2, B-R 4, B-D 3, B-I 3 (engines still have bugs [Evidence: http://dl.acm.org/doi/10.1109/TSE.2012.19]).
- Repeatability / Composition / Feedback: B-0 2/1/2, B-R 5/3/5, B-D 4/5/4, B-I 3/5/3.
- Agent editability (text): A-F 3, A-N 4, B-D 2, B-I 1 [Hypothesis].
- Agent editability (tool): B-0 3, B-R 5, B-D 2, B-I 1 [Hypothesis].
- Human reviewability: B-R 5, B-D 4, B-0 3, B-I 2 [Hypothesis]. Measure via blind review of B-R vs. A-F diffs on the fixture (defect recall and time) [Opinion].
- Low toolchain/language cost: A-N+B-0 5/5, A-B+B-R+T-5 3/4, LST+B-D 1/5.

**Worked example (Tasks 2 & 3, overloads forbidden):**
```json
{"op":"changeSignature","sym":"Booking.bookWithLength","insert":{"at":4,"name":"locId","type":"Int","default":"0"}}
```
A-B updates every `Booking.bookWithLength` caller, spares `Waitlist.book`, comments, and log strings, previews the formatted diff, and returns `ERROR: locId exists` (no-op) on rerun [Hypothesis].

**Testable prediction (gemma4 e4b, 5 samples/variant):** On Task 1 (rename 5-arg `book` across 3 caller files, sparing 4-arg `book`, `Waitlist.book`, comment, and log string), compare **A-F + B-0** (fragment edits) vs. **A-B + B-R** (one `rename` call). Pass criterion: `A-B + B-R` gets ≥4/5 exact-target, zero-collateral passes; `A-F + B-0` gets ≤2/5 [Hypothesis].

**Strongest objection to my position:** Forbidding overloads and skipping declarative rules (B-D) overfits to today's small models, pushing bespoke multi-file migrations back to error-prone per-site edits [Opinion].

## Round 2 · Edit-protocol engineer · codex/default

[Opinion] Keep T-6 for declaration edits and add A-B for cross-file refactors. Require deterministic call resolution as a language guarantee so the compiler can identify each reference. Put the binding index and snapshot-scoped symbol handles in tooling. Resolve handles from qualified signatures so unrelated edits leave addresses usable. Keep the overloaded fixture and defer a ban on overloading. A-N alone would require unique names within each module to address every declaration.

[Evidence: https://docs.openrewrite.org/reference/method-patterns] OpenRewrite selects overloads by declaring type and argument types. [Evidence: https://docs.openrewrite.org/reference/type-attribution] Missing type information can cause missed matches.

[Opinion] Start with B-R. Closed operations let tooling check preconditions and publish atomically. Trial B-D as ordered compositions of built-ins with binding guards, following Jackpot’s separation of matching and fixing. Keep B-0 for one-offs and defer B-I until a concrete transformation needs it. Recipe execution belongs in tooling because each result is ordinary Nome source.

[Opinion] For C, return precondition status, a preview, and Nome diagnostics identifying unresolved references and collisions. Include current source on stale rejection. Revalidate before atomic publish. Test reusable recipes with before/after source, behavior assertions, and an empty second diff. These checks belong in tooling because they govern edit transactions.

[Opinion] For D, retain comment and whitespace trivia in tooling and use T-5 to print changed syntax canonically. Define deterministic comment attachment in the printer so a declaration replacement can preserve internal comments or report ambiguous placement. Keep canonical whitespace out of language validity.

[Hypothesis] Scores for the fixture use 1–3, with 3 best and higher cost scores meaning cheaper. Each axis varies independently against the preferred settings above.

| Rubric | A-F/N/B | B-0/R/D/I | C build/full | D lossless/canonical |
|---|---|---|---|---|
| Target accuracy | 1/2/3 | 1/3/3/2 | 2/3 | 3/3 |
| Low diff churn | 2/2/3 | 2/3/3/2 | 3/3 | 3/2 |
| Behavior preservation | 1/2/3 | 1/3/2/2 | 2/3 | 3/3 |
| Repeatability | 2/2/3 | 1/3/2/2 | 2/3 | 3/3 |
| Composition | 1/2/3 | 1/2/3/3 | 2/3 | 3/3 |
| Feedback | 1/2/3 | 1/3/3/2 | 1/3 | 3/3 |
| Agent text edits | 3/2/2 | 3/2/2/1 | 2/3 | 2/3 |
| Agent tool edits | 1/2/3 | 1/3/2/1 | 2/3 | 3/3 |
| Human review | 1/2/3 | 1/3/2/1 | 2/3 | 3/2 |
| Toolchain cost | 3/2/1 | 3/2/1/1 | 3/1 | 1/2 |
| Language cost | 3/1/2 | 3/3/3/3 | 3/3 | 3/3 |

[Hypothesis] For task 1, preview `rename(resolve("Booking.book(Int, Int, Date, Time, Int)"), "bookWithLength")`. The preview should show the declaration and all resolved callers across files. Across five gemma4 e4b samples per arm, predict A-B/B-R passes at least four and A-F/B-0 at most two. A pass builds, changes exactly the expected sites, preserves the other overload, Waitlist, comment and log, and produces an empty replay diff. Record tokens and round trips. In blinded human review, measure time and accuracy identifying seeded wrong or missed edits.

**Strongest objection to my position:** [Hypothesis] Guarded text could match binding-based rename accuracy on this fixture with fewer tokens and round trips.

## Round 3 · Type-safety designer · claude/opus

**Testing the B-R consensus.** Five fixed ops lose in two places.

- **Bulk migrations.** Moving every 2-or-more-argument call to named arguments (P-29), or rewriting `match` on one closed type into a helper call, fits none of `rename`, `changeSignature`, `addField`, `delete`, `inline`. It matters because P-29 is already a pending Nome migration [Evidence: research/NOME-11/brief.md]. Minimalist, round 2, conceded this and kept nothing to cover it. I side with the Edit-protocol engineer (round 2) on adding B-D, with one condition. The pattern and template are Nome expressions, the guards are types, and the checker type-checks the template against the guard before any site is touched. A rule that does not type-check is a FATAL, never a partial apply [Hypothesis]. This stays in tooling.
- **Few callers.** With three callers, B-0 (T-6 replace per caller after a `callers` read) may cost about the same as B-R. The Edit-protocol engineer's objection (round 2) is fair. Yet B-0 is only as good as T-6's 5/10 first pass in NOME-2 [Evidence: research/NOME-2/outcome.md], and each site is another chance to miss. B-R wins once a change needs more than one site [Hypothesis].
- **Index cost.** Nome has no imports, methods or inheritance, so the symbol index is the compiler's own resolution output, persisted. It is not a separate engine [Opinion].

**Split 1: forbid overloading.** I hold to the ban, against the JVM pragmatist and the Edit-protocol engineer (round 2). Signature addressing makes the agent write a type list correctly, and typed JSON addressing scored 2/10 in NOME-2 [Evidence: research/NOME-2/outcome.md]. A signature handle also goes stale on exactly task 2, which changes the signature [Opinion]. I concede the Java boundary: calls into overloaded Java methods still need signature resolution in tooling.

**Split 2: comments.** I revise my round 2 position.

- **Comment attachment stays a language guarantee.** The Edit-protocol engineer's "deterministic attachment in the printer" is already a rule. Putting it in the grammar lets the compiler reject an ambiguous placement at check time, not at edit time [Opinion].
- **Canonical format becomes tooling.** It is applied on publish, not a validity condition, so hand-written text edits are not rejected. The JVM pragmatist is right that it must not churn refactor diffs, and formatting every publish removes that churn [Hypothesis].

**Unresolved references.** OpenRewrite's `JavaType.Unknown` and JDT's null bindings miss matches silently [Evidence: https://docs.openrewrite.org/reference/type-attribution] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/ASTParser.html]. With total resolution as a language guarantee, an unresolved Nome reference is a compile error, so B-R returns FATAL with the list of unresolved references instead of missing them. Signature addressing fails worse: an unresolved argument type makes the target unaddressable. Trivia is unaffected [Hypothesis].

**Prediction, scriptable.** Task 1 on the Java fixture, gemma4 e4b, 5 samples per arm.

- **(a)** Prompt: the four files plus "Rename only the 5-argument `AppointmentService.book` to `bookWithLength`; reply with a unified diff." The script runs `git apply`.
- **(b)** Prompt: the same task, a two-line description of the OpenRewrite `ChangeMethodName` YAML, and one example for `String substring(int)`. The script runs the recipe with the Maven plugin.

A sample passes when all of these hold:
- javac returns 0;
- the changed lines equal a golden set (the declaration plus its 3 calls);
- `WaitlistService.java` is byte-identical;
- the comment and log lines are unchanged;
- a re-apply is rejected or produces an empty diff.

Prediction: (a) passes at most 2 of 5, (b) at least 4 of 5 [Hypothesis].

**Second check, against my own ban.** Prompt: "Write Nome module `Booking` with a 4-argument and a 5-argument booking function", plus the spec excerpt. Score by counting matches of `fn book\b`. If at least 3 of 5 samples declare it twice, the ban costs a repair round on generation [Hypothesis].

**Strongest objection to my position:** Models trained on Java will keep writing overloads, so the ban may move the errors from edit time to generation time instead of removing them.

> re-prompted: over word limit (649 > 600)

## Round 3 · Type-safety designer · claude/opus

**Testing the B-R consensus.** Five fixed ops lose in two places.

- **Bulk migrations.** Moving calls to named arguments (P-29), a migration already pending in Nome, fits none of the five ops [Evidence: research/NOME-11/brief.md]. Minimalist, round 2, conceded this. I side with the Edit-protocol engineer, round 2: add B-D. My condition is typed rules: pattern and template are Nome expressions, guards are types, and the checker type-checks the template before any site changes. A rule that fails returns FATAL, never a partial apply [Hypothesis]. This stays tooling.
- **Few callers.** With three callers, B-0 (a T-6 replace per caller after reading `callers`) may cost about as much as B-R, as the Edit-protocol engineer warns. But T-6 passed only 5/10 first time in NOME-2, and each site is another chance to miss [Evidence: research/NOME-2/outcome.md]. B-R wins once a change spans more than one site [Hypothesis].
- **Index cost.** With no imports, methods or inheritance, the symbol index is the compiler's resolution output saved to disk, not a separate engine [Opinion].

**Split 1: I keep the overloading ban,** against the JVM pragmatist and the Edit-protocol engineer, round 2. Signature addressing makes the agent write type lists, and typed JSON scored 2/10 in NOME-2 [Evidence: research/NOME-2/outcome.md]. A signature handle also goes stale under task 2, which changes the signature [Opinion]. I concede the Java boundary: overloaded Java methods still need signature resolution in tooling.

**Split 2: I revise round 2.** Comment attachment stays a language guarantee. The Edit-protocol engineer's "deterministic attachment in the printer" is already a rule, and putting it in the grammar rejects ambiguous placement at check time [Opinion]. The canonical format becomes tooling, applied on publish rather than required for validity, so text edits are not rejected and refactor diffs carry no formatting churn, which answers the JVM pragmatist's concern [Hypothesis].

**Unresolved references.** OpenRewrite's `JavaType.Unknown` and JDT's null bindings miss matches silently [Evidence: https://docs.openrewrite.org/reference/type-attribution] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/ASTParser.html]. If total resolution is a language guarantee, an unresolved reference is a compile error, and B-R returns FATAL with the list instead of missing a site. Signature addressing fails worse: an unresolved argument type makes the target unaddressable. Trivia is unaffected either way [Hypothesis].

**Prediction 1, scriptable.** Task 1 on the Java fixture, gemma4 e4b, 5 samples per arm.

- (a) The four files plus "Rename only the 5-argument `AppointmentService.book` to `bookWithLength`; reply with a unified diff." The script runs `git apply`.
- (b) The same task, a two-line description of the OpenRewrite `ChangeMethodName` YAML, and one `String substring(int)` example. The script runs the recipe through Maven.

A sample passes when javac returns 0, the changed lines equal a golden set (the declaration and 3 calls), `WaitlistService.java` is byte-identical, the comment and log lines are unchanged, and a re-apply is rejected or yields an empty diff. I predict (a) at most 2/5 and (b) at least 4/5 [Hypothesis].

**Prediction 2, against my ban.** Prompt: the spec excerpt plus "Write Nome module `Booking` with a 4-argument and a 5-argument booking function." The script counts `fn book\b`. If at least 3 of 5 samples declare `book` twice, the ban costs a repair round at generation [Hypothesis].

**Strongest objection to my position:** Models trained on Java keep writing overloads, so the ban may move errors from edit time to generation time rather than remove them.

> 1 Copilot request; Copilot reports no token count.

## Round 3 · JVM pragmatist · copilot/gpt-6.2-sol

[Opinion] Keep B-R first, not exclusive. Minimalist, round 2: `rename`, `changeSignature`, `addField`, `delete`, and `inline` cannot express replacing `Legacy.parse(s)` with `Dates.date(Dates.parse(s, Zone.utc()))` only at calls bound to the string overload. Edit-protocol engineer, round 2: composing built-ins still lacks that call-site template. Trial B-D with exact binding and argument-type guards when a migration repeats across services. For a one-off in two callers, use T-6 hash-guarded whole-declaration replacements after a complete `callers(sym)` read. Both matter; neither warrants agent-written B-I visitors.

[Opinion] Model-behavior critic, round 2: compare B-R against that T-6 baseline before crediting the operation for accuracy that comes from caller discovery. Start with a compiler binding scan per snapshot, not a persistent index. Measure scan latency and invalidation cost before paying for incremental indexing.

[Evidence: research/NOME-11/discussion.md] OpenRewrite can yield `JavaType.Unknown`; JDT can return null or incomplete bindings. [Opinion] Type-safety designer, Minimalist, and Model-behavior critic, round 2: keep overloads, require deterministic binding for valid programs, reject ambiguous calls, and address declarations by qualified signature. Banning overloads simplifies declaration lookup, but a missing module or Java dependency can still make caller discovery incomplete. In either design, don’t treat unknown as “no callers”: block rename and signature changes if an unresolved site could target the symbol. A typed rule may preview proven matches, but must report unresolved candidates and block a migration claiming full coverage.

[Opinion] Keep comments and whitespace as tooling trivia, not grammar or validity rules. Unlike the Type-safety designer and Minimalist, round 2, I want a trailing maintenance note to survive even without a following declaration. Patch bound spans; run T-5 separately. Missing bindings block semantic edits, not preservation of untouched bytes. On whole-declaration replacement, flag comments whose placement is ambiguous.

[Hypothesis] Task 1, Gemma4 e4b, five samples per arm. Each prompt is the same Java fixture’s complete files, in filename order, followed by: “Rename only the five-argument AppointmentService.book to bookWithLength, including its callers. Change nothing else. Return JSON only.” Append exactly one instruction:

- **A-F/B-0:** “Return an array of objects with file, old, new. Each old must match exactly once in its file.”
- **A-B/B-R:** “Return one object with owner, name, parameterTypes (array of source-spelled types), and newName. Rename rewrites only references bound to that signature.”

[Hypothesis] B-R wins by at least two passes. The harness applies each answer, compares all files byte-for-byte with the golden rename, runs javac and fixture tests, then reapplies the answer and requires zero writes. Guard rejection on replay is allowed, not on first apply.

**Strongest objection to my position:** [Opinion] Java interop needs signatures at the boundary, but that doesn’t justify making every Nome caller and editor pay for overload resolution when two explicit names may read better.

## Round 3 · Minimalist · claude/sonnet

**Testing the B-R consensus.** I count five openings that put B-R first, so I looked for where it loses.

- **B-0 plus a `callers` read (Edit-protocol engineer, round 2).** This is the real rival. For the 3-caller rename, `callers(Booking.book)` followed by T-6 whole-declaration replacements may match `rename` in accuracy, at 3 to 4 round trips instead of 1. [Hypothesis] If V2 below ties V3, B-R's extra ops are not earning their place. I would keep only `rename` and `changeSignature`, the two that are mechanical and cross-file.
- **Migrations B-R cannot express.** "Replace every `x.with(...)` guarded on type T" is a bulk, type-guarded rewrite. B-D would serve it and five fixed ops would not. [Opinion] This matters later, not now. NOME-3's T-19 is already the first such op, and it is a fixed op, not a rule language. I will name a B-D trigger instead of building one: a third transformation that needs a pattern.
- **Symbol index cost.** `callers` is a lookup over the resolver's existing output, not a new analysis. [Hypothesis] I have no measurement, and I own that.

**Split 1: forbid overloading.** I side with it. The JVM pragmatist and Edit-protocol engineer (round 2) address by signature, `Booking.book(Int, Int, Date, Time, Int)`. That asks a 4B model to retype five types on every call, and any typo is a wrong-target risk. [Hypothesis] The Type-safety designer's objection that Java overloads still need signatures is fair. The answer is to scope it: signature addressing exists only for `extern` Java symbols, and never for Nome declarations. That is one rule at the boundary and none inside.

**Split 2: comments.** I side with grammar nodes plus the canonical formatter, against trivia in tooling (Edit-protocol engineer, round 2). Trivia means two representations of the same file and a printer heuristic for ambiguous comment placement. The engineer's own turn concedes it must "report ambiguous placement". A grammar rule has no ambiguity. [Opinion] I concede one cost: a dangling comment as a parse error is hostile to a small model typing freehand. Softer rule: comments attach only before a declaration or `match` arm, and a comment elsewhere is a formatter move, not an error.

**Missing or unresolved references.** OpenRewrite's `JavaType.Unknown` and JDT's null bindings come from classpaths that are partial [Evidence: https://docs.openrewrite.org/reference/type-attribution]. Nome has no imports or methods, so an unresolved name is a compile error. My position is that every tool op refuses a non-compiling snapshot with a FATAL status, so "unknown" never reaches an edit. [Hypothesis] The weak point is `extern` Java symbols. Their references resolve to an opaque declared signature, and `rename` refuses to touch them. The pragmatist's position keeps tooling working through partial resolution, and that is the harder case.

**Prediction, scorable by script.** Task 1 on a 3-module Nome fixture (`Booking.book`, `Waitlist.book`, two caller modules, one comment and one string containing `book(`). gemma4 e4b, 5 samples per variant. Each prompt holds the same module sources, one worked example on an unrelated function (`area` renamed `areaOf`) in that variant's form, and the task text.
- **V1:** reply with find/replace pairs.
- **V2:** `callers(Booking.book)` output given, reply with whole-declaration `replace` calls.
- **V3:** reply with one `rename(sym, to)` call.

Pass means all of these hold:
1. The edit applies.
2. `nome build` returns rc 0.
3. A diff against the golden result shows only the declaration and its 3 call sites changed.
4. `Waitlist.book`, the comment and the string are byte-identical.
5. Reapplying the edit changes nothing.

[Hypothesis] V3 passes at least 4 of 5, V2 at least 3, and V1 at most 2. If V2 reaches 4 or more, I drop B-R beyond `rename`.

**Strongest objection to my position:** the overloading ban only helps if agents never need Java overloads, and the first real Java library call will force signature addressing back in. By then it is no longer a one-way rule.

> re-prompted: over word limit (648 > 600)

## Round 3 · Minimalist · claude/sonnet

**Testing the B-R consensus.** All five openings put B-R first, so I looked for where it loses.

- **B-0 plus a `callers` read (Edit-protocol engineer, round 2).** This is the real rival. For a 3-caller rename, `callers(Booking.book)` plus T-6 whole-declaration replacements may match `rename` in accuracy, at 3 to 4 round trips instead of 1. [Hypothesis] If V2 below ties V3, B-R's extra ops are not earning their place. I would keep only `rename` and `changeSignature`, the two mechanical cross-file ops.
- **Migrations fixed ops cannot express.** A bulk, type-guarded rewrite needs B-D. [Opinion] That matters later, not now: T-19 is already a fixed op. My trigger for B-D is a third transformation that needs a pattern.
- **Symbol index cost.** `callers` should be a lookup over the resolver's existing output. [Hypothesis] I have not measured this.

**Split 1: forbid overloading.** I side with the ban. Addressing by signature (JVM pragmatist and Edit-protocol engineer, round 2) makes a 4B model retype five types on every call, and each typo is a wrong-target risk. [Hypothesis] The Type-safety designer's objection stands: Java overloads still need signatures. I answer by scoping it. Signature addressing exists only for `extern` Java symbols, never for Nome declarations. [Opinion]

**Split 2: comments.** I side with grammar nodes plus the canonical formatter, against tooling trivia. Trivia means two representations of one file and a printer heuristic for ambiguous placement. The Edit-protocol engineer's own turn says the printer must "report ambiguous placement". A grammar rule has none. [Opinion] I concede that a dangling-comment parse error is hostile to a small model. Softer rule: comments attach only before a declaration or `match` arm, and the formatter moves any other comment instead of rejecting it.

**Unresolved references.** OpenRewrite's `JavaType.Unknown` and JDT's null bindings come from partial classpaths [Evidence: https://docs.openrewrite.org/reference/type-attribution]. Nome has no imports or methods, so an unresolved name is a compile error. Every op refuses a non-compiling snapshot with FATAL, and "unknown" never reaches an edit. [Hypothesis] The weak spot is `extern` Java symbols: they resolve to a declared signature, and `rename` refuses to touch them. The pragmatist's tooling-tolerates-partial-resolution position handles that case better. [Opinion]

**Prediction, scorable by script.** Task 1 on a 3-module Nome fixture: `Booking.book`, `Waitlist.book`, two caller modules, and one comment and one string containing `book(`. gemma4 e4b, 5 samples per variant. Each prompt holds the same module sources, one worked example on an unrelated function (`area` to `areaOf`) in that variant's form, and the task text.
- **V1:** reply with find/replace pairs.
- **V2:** `callers(Booking.book)` output is given; reply with whole-declaration `replace` calls.
- **V3:** reply with one `rename(sym, to)` call.

Pass requires all of these:
1. The edit applies.
2. `nome build` returns rc 0.
3. A diff against the golden result shows only the declaration and its 3 call sites changed.
4. `Waitlist.book`, the comment and the string are byte-identical.
5. Reapplying the edit changes nothing.

[Hypothesis] V3 passes at least 4 of 5, V2 at least 3, V1 at most 2. If V2 reaches 4 or more, I drop B-R beyond `rename`.

**Strongest objection to my position:** the overloading ban only helps if agents never need Java overloads. The first real Java library call forces signature addressing back in, and the rule is no longer one way.

> 1 Copilot request; Copilot reports no token count.

## Round 3 · Model-behavior critic · copilot/gemini-4-neon

**Testing the B-R consensus.** Every round-2 opening chose B-R [Evidence: research/NOME-11/discussion.md]. B-R loses in four real cases:
- **Bespoke migrations.** Five fixed ops (Minimalist, round 2) cannot wrap returns in `Result` or rewrite an API idiom across 20 files [Opinion]. FreshBrew shows the gap: OpenRewrite solved 7.0% of JDK 17 migrations versus Gemini's 52.3% [Evidence: https://dl.acm.org/doi/10.1145/3744916.3773214].
- **Small caller sets.** Under T-6 with `callers(sym)`, B-0 whole-declaration edits use gemma4 e4b's best format (5/10 in NOME-2) without a refactoring engine [Evidence: research/NOME-2/outcome.md] [Hypothesis].
- **Bulk repetitive rewrites.** B-D rules with type guards beat per-site loops at 20+ sites, though a novel Nome DSL lacks training priors [Hypothesis].
- **Index cost.** JVM pragmatist (round 2) rightly flags A-B attribution cost [Opinion].

These matter: keep B-0 + `callers(sym)` first-class for custom migrations, and reserve B-R for `rename` and `changeSignature` where models drop callers [Opinion].

**Split 1: Forbid overloading (language guarantee).** I side with Type-safety designer and Minimalist (round 2) over JVM pragmatist and Edit-protocol engineer (round 2) [Opinion]. Signature addresses like `Booking.book(Int,Int,Date,Time,Int)` add tokens and type-order slips for small models [Hypothesis]. Restrict signature addressing to Java interop [Opinion].

**Unresolved references.** OpenRewrite's `JavaType.Unknown` and JDT's `null` bindings cause silent missed matches [Evidence: https://docs.openrewrite.org/reference/type-attribution] [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/ASTParser.html]. Under signature addressing, one unresolved argument type breaks overload matching and silently skips a caller [Hypothesis]. With unique `Module.fn` names, missing types never make Nome call targets ambiguous; unresolved symbols must still trigger `FATAL` refusal, never JDT-style recovery [Opinion].

**Split 2: Comment and whitespace trivia in tooling.** I revise my round-2 view and side with Edit-protocol engineer and JVM pragmatist (round 2) over Type-safety designer and Minimalist (round 2) [Opinion]. Making dangling comments a parse error will break builds when small models leave inline notes [Hypothesis]. Tooling trivia plus T-5 on edited spans preserves comments cleanly, even across files with unresolved references [Opinion].

**Script-scorable prediction (gemma4 e4b, 5 samples/variant).**
- **Task:** Rename 5-arg `AppointmentService.book` to `bookWithLength` in the 5-file Java fixture, sparing 4-arg `book`, `WaitlistService.book`, `// book(`, and `"book("` [Evidence: research/NOME-11/brief.md].
- **Variants & exact prompt content:**
  - `V-frag`: all 5 files + instruction to emit `FILE / FIND / REPLACE` blocks.
  - `V-br`: all 5 files + schema `{"op":"rename","pattern":"Type.m(T1,...)","to":"name"}` + one example (`Foo.bar(int)` to `baz`).
  - `V-t6`: the 5-arg declaration + `callers` output naming the 3 caller methods + instruction to emit whole-method replacements.
- **Pass criterion:** script applies edits and runs `javac`; pass iff exit 0, only 5-arg declaration and its calls change, protected text is byte-identical, and rerun diff is empty. Predict: `V-br` ≥4/5, `V-t6` ≥3/5, `V-frag` ≤2/5 [Hypothesis].

**Strongest objection to my position:** Testing `V-br` on overloaded Java flatters B-R; on overload-free Nome with `callers(sym)`, B-0 + T-6 may match B-R without a refactoring engine [Hypothesis].

## Round 3 · Edit-protocol engineer · codex/default

[Opinion] Minimalist, round 2, your fixed ops cover the fixture but leave a gap in API migrations. Suppose `Booking.book` moves to a request record, with `start` and `minutes` folded into a `Slot`. Rename, changeSignature, addField, delete, and inline lack a way to construct that nested argument from each caller’s existing expressions. I’d trial a B-D pattern → template guarded by the exact old binding, with each captured expression evaluated once in its original order. A checked rule matters when the migration recurs across repositories. For a one-off, use B-0 with `callers(sym)` and a guarded T-6 replacement per affected declaration, published atomically. Keep B-I deferred.

[Opinion] JVM pragmatist, round 2, I’d keep overloads and expose compiler-resolved signatures through discovery. Start with a compiler-produced reference scan per snapshot. A persistent index adds invalidation and completeness work, and both B-R and B-0 with callers need trustworthy attribution. Measure scan latency and how many declarations B-0 resubmits before building the index.

[Opinion] Type-safety designer and Model-behavior critic, round 2, unique names shorten declaration addresses. I’d guarantee deterministic binding for valid Nome programs and keep overloads addressable by signature, including at the Java boundary. [Evidence: https://docs.openrewrite.org/reference/type-attribution] OpenRewrite can encounter `JavaType.Unknown`. [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.jdt.doc.isv/reference/api/org/eclipse/jdt/core/dom/ASTParser.html] JDT can return null or recovered bindings. [Opinion] Under either overload policy, a missing dependency or unresolved potential caller makes a project-wide caller set incomplete. Return the affected spans and block B-R, B-D, and caller-driven B-0 publication until coverage is restored.

[Opinion] Minimalist and Type-safety designer, round 2, keep comments and whitespace as tooling trivia, including trailing file comments. Rename patches bound token spans. T-5 canonically prints new syntax. Both work without making comment placement or whitespace a condition of language validity.

[Hypothesis] For gemma4 e4b, five samples per arm, predict B-R ≥4 passes and fragments ≤2. Give both arms the same path-labeled Java fixture and this exact instruction:

> Rename only the five-argument AppointmentService.book declaration and its callers to bookWithLength. Preserve every other byte. Return JSON only.

[Opinion] Append exactly one arm instruction:

- B-R: `Return {"methodPattern":"declaring.Type method(arg.Type,...)","newName":"name"} for OpenRewrite ChangeMethodName. Use fully qualified reference types.`
- Fragments: `Return an array of {"file":"path","old":"unique exact text","new":"replacement text"}. Apply entries in order. Skip an entry if old is absent and new occurs exactly once. Reject ambiguous entries.`

[Opinion] Parse JSON, apply, require byte equality with a gold tree changing only the target identifiers, run javac, then replay the same JSON and require success with zero byte changes.

**Strongest objection to my position:** [Hypothesis] Signature selection and reference scanning may cost more than a guarded patch for small projects, especially if agents miscopy signatures and need retries.

## Round 3 · Independent reviewer · codex/default

**Counterexample.** Migrate the five-argument `book` to take a `Slot`, retaining the four-argument overload. One caller has a missing argument and a `// local time` comment beside `start`. Supply the missing value and migrate both callers in one transaction. The proposed fixed operations have no way to construct `Slot` from each caller’s existing arguments. A complete `callers` read cannot provide a proven binding for the malformed call, and a blanket compile gate refuses the repair that would restore it. Unique names would identify the intended function without supplying the missing argument. Attaching the comment to a grammar node would still leave the migration to decide where that comment belongs. [Hypothesis]

**Competing design.** Trial a guarded span transaction. Discovery returns snapshot-scoped handles for declarations and proven references, plus separate spans for possible callers whose bindings are unresolved. The agent selects an overload from displayed signatures and submits one batch of hash-guarded span replacements, including an explicit replacement for the broken caller. Preserve untouched bytes and require explicit placement for comments inside replaced spans. Preview the diff, then publish atomically only if the result builds, edited calls bind as intended, and every possible old caller is accounted for. Keep deterministic binding for valid programs as the language guarantee. Defer the overload ban and make handles, comment retention and repair staging tooling. [Opinion]

**Claim checks.** Revision 1 compiles modules individually, and ordinary calls are limited to module-local declarations and built-ins. The proposed cross-file Nome checks need a prototype or a different fixture. Current `extern` resolution and a reusable compiler caller index are unsupported. [Evidence: toolchain/src/main/java/nome/cli/BuildCommand.java] [Evidence: toolchain/src/main/java/nome/translate/ModuleTranslator.java] [Evidence: toolchain/src/main/antlr/nome/grammar/sketch0/Sketch0.g4]

Type-safety designer, round 3, cites typed JSON’s 2/10 against signature spelling, which NOME-2 left untested. Minimalist, round 2, omits `INFO` from the supposedly unchanged LTK ladder. The round-3 claims of silent misses overstate the research, which also reports type-validation failures and incomplete recovered bindings. The FreshBrew percentages are accurate and measure repository migrations. [Evidence: research/NOME-2/outcome.md] [Evidence: research/NOME-11/discussion.md, round 1]

**Smallest reversal test.** Put the counterexample in one revision-1 module and give five Gemma4 e4b samples per arm the same discovery output. Compare guarded spans with batched T-6 replacements. Score intended bindings, asserted behavior, exact comment placement, and zero writes on replay. If T-6 passes at least four and ties or beats spans, keep T-6 for bespoke repairs and trial fixed rename separately. [Hypothesis] [Opinion]

**Strongest objection to my position:** [Hypothesis] Proving caller coverage through malformed code may cost more than the span transaction saves.

> Local model on the home server; tokens not counted. c3 is deterministic tool runs by the orchestrator.

## Round 4 · Subject checks · local/homelab/gemma4:e4b-it-qat

Model: `gemma4:e4b-it-qat` on the home Ollama server (`homelab`, `num_ctx` 16384). 5 samples per variant, 25 in total. Prompts: `evidence/c*/prompts/`. Per-sample scores: [Evidence: evidence/scores.jsonl].

Scored by script, and every sample was read by hand. `check/score_c1.py` (11 unit tests) applies each answer to the Java fixture (`check/fixture/`), compares every file with the gold tree (`check/gold/`, whitespace-insensitive, byte equality reported separately), runs `javac` and the fixture test, then applies the same answer again and requires no change. The R answers run through the real OpenRewrite 8.90.4 `ChangeMethodName` recipe (`check/rewrite-harness/`). `check/score_c2.py` (3 tests) lists `fn` names and compiles with the revision 1 `nome` CLI. Nome has no edit tool, no rename and no cross-module calls, so the edit checks run on Java; Nome's revision 1 rejects `Waitlist.book(1)` from another module (orchestrator check), so the Minimalist's three-module Nome fixture (round 3) cannot be built yet.

Fairness: all three c1 arms got the same five files, the same task text and one example on an unrelated `Shape.area` rename in their own form. The M arm also got a `callers` listing (the 4-argument overload, `submit`, `rebook`, `main`), because a callers read is what defines that arm (Minimalist, critic, JVM pragmatist, round 3). The F and R arms got no such list.

| Check | Variant | Pass | Notes |
|---|---|---|---|
| c1 rename only the 5-argument `book` (all five debaters) | F fragments (`file/old/new`) | 0/5 | All 5 renamed the declaration and the 3 cross-file calls, and all 5 missed the same site: the unqualified self-call `book(..., 50)` inside the 4-argument overload. javac caught it in every case ("method book ... cannot be applied"). No wrong target: `WaitlistService.book`, the comment and the log string were untouched in all 5. |
| | R one `ChangeMethodName` call | 5/5 | All 5 wrote the exact pattern `office.AppointmentService book(long, long, java.time.LocalDate, java.time.LocalTime, int)`. Output byte-identical to gold; second run empty. |
| | M whole methods after `callers` | 0/5 | M-2, M-4: invalid JSON (a method's closing brace lost). M-3: the test method lost its closing brace. M-5: retyping the 5-argument method broke the log line (`println("book" + ... + " min";`). M-1 gave statements, not methods, a declaration line without its `{`, and also dropped `(` from the log string. |
| c2 Nome module with a 4- and 5-argument booking function (Type-safety designer, round 3) | O reference as is | 5/5 distinct names | No sample declared `book` twice; all 5 compile. |
| | B reference plus a no-overloading sentence | 5/5 distinct names | All 5 compile. |

[Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/] [Evidence: evidence/c2/homelab_gemma4_e4b-it-qat/]

**c3, tool runs on the same fixture (deterministic, orchestrator)** [Evidence: evidence/c3/tool-runs.md]
1. OpenRewrite with the exact pattern changed 4 files, the declaration plus 4 calls (including the self-call). It left the comment `// Intake sessions run long: book(practice, client, day, 9:00, 90)` unchanged, now naming a method that no longer takes that call. Second run: 0 changes.
2. With `AppointmentService.java` left out of the parsed sources, the same recipe changed **0 files and reported nothing**: the callers in `BookingFormController` and `RescheduleJob` were silently skipped.
3. A blanket `book(` to `bookWithLength(` replace changed 14 lines, renamed both overloads, `WaitlistService.book`, two comments and the log string, then **compiled and passed the fixture test**. The changed log output is a behavior change no check caught.
4. A regex matching 5-argument `book(` calls was exact on code but also rewrote the 5-argument example inside the `RescheduleJob` comment.

**Against the stated predictions**
- **Fragments at most 2/5, the rename call at least 4/5** (Type-safety designer, critic, JVM pragmatist, Edit-protocol engineer, Minimalist): both hold. The fragment failures are one missed site, all caught by the compiler, not wrong targets; one repair round was not run.
- **Whole-declaration edits after `callers` at least 3/5** (critic, Minimalist): fails, 0/5. The failures are retyping errors (braces, the log string), the NOME-2 S failure class, not targeting. The Minimalist said V2 at 4 or more would drop B-R beyond `rename`; it did not get there.
- **Models keep writing overloads** (Type-safety designer's objection, round 3): not seen, 0/10 with this task text. The task described the two functions by role ("the first uses a default"), which may steer away from one name.
- **Signature typing is a wrong-target risk** (Minimalist, critic, round 3): 0/5 R samples mistyped the pattern, but the prompt gave a fully qualified example form. The reviewer's malformed-caller counterexample was not run.

## Round 5 · Type-safety designer · claude/opus

**What held and what failed.**
- My c1 prediction held: fragment edits passed 0/5 and the rename call 5/5 [Evidence: evidence/scores.jsonl]. The way the fragments failed matters more than the score. All five missed the unqualified self-call, and javac caught every one [Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/]. The checker worked as a verifier, but a missed site is still a failed edit.
- My c2 objection to my own position failed: no sample out of 10 wrote an overload [Evidence: evidence/c2/homelab_gemma4_e4b-it-qat/]. The ban cost nothing at generation, although the task text may have steered the models toward distinct names.
- The rename arm got all 5 signatures right [Evidence: evidence/scores.jsonl]. That removes my argument that signature addressing is error-prone. The reviewer was also right that NOME-2 never tested signature spelling, so I withdraw the 2/10 citation [Evidence: research/NOME-2/outcome.md].

**Recipe surface (tooling).** Start with B-R: `rename` and `changeSignature` only. B-0 with a callers read passed 0/5, all from retyping (lost braces, a broken log line), so it is not a substitute once more than one site changes [Evidence: evidence/scores.jsonl]. B-D stays a trial, triggered by the reviewer's `Slot` migration. The reviewer's claim check stands: revision 1 has no cross-module calls, so Nome B-R first needs them [Evidence: toolchain/src/main/java/nome/translate/ModuleTranslator.java].

**Overloading (language guarantee, downgraded).** I keep the ban, but now as [Opinion]: it costs nothing measured, it gives one way to address a function, and it keeps a T-6 address stable when task 2 changes the signature. Signature addressing remains tooling at the Java boundary.

**Comments (moved to tooling).** c3 run 1 kept the comment, which now describes a call that no longer exists [Evidence: evidence/c3/tool-runs.md]. Neither grammar nodes nor tooling trivia fixes that. The JVM pragmatist and the reviewer persuaded me, so here is my changed position:
- the lexer keeps comments as trivia;
- the canonical formatter runs on publish;
- `rename` and `changeSignature` return a WARNING listing comments and strings that mention the old name.

The c3 run 3 behaviour change, a renamed log string that compiled and passed the test, is exactly what that warning targets [Evidence: evidence/c3/tool-runs.md].

**Unresolved references (language guarantee plus tool refusal).** c3 run 2 changed nothing and reported nothing [Evidence: evidence/c3/tool-runs.md].
- The language guarantee: every valid program resolves every reference.
- The tool rule: an op that would touch an unresolved span returns FATAL with that span's location, never an empty success.

The reviewer's counterexample (a malformed caller mid-migration) shows that a compile gate on the input is wrong. Gate the result instead: the agent submits the broken caller as an explicit span in the same batch, and publish requires that the whole batch compiles and every old-binding site is accounted for. I adopt that part of the reviewer's guarded span transaction [Opinion].

**Next experiment.** The reviewer's `Slot` migration on the Java fixture: one malformed caller and a `// local time` comment beside `start`. gemma4 e4b, n=5 per arm. All arms get the same discovery output, including the unresolved span.
- **Arm S:** guarded span batch.
- **Arm D:** a typed rule `book(a,b,c,d,e) → book(a,b,c,Slot(d,e))`, guarded on the 5-argument binding, plus one explicit repair span.
- **Arm F:** fragments plus one repair round fed with javac errors.

A sample passes when javac and the fixture test pass, the output equals the gold tree, the comment sits beside `start` inside `Slot`, and a replay writes nothing.

What would change my position:
- If F reaches at least 4/5, the compiler alone is enough of a verifier, so I drop B-D and keep only `rename`.
- If D scores below S, B-D is not worth building [Hypothesis].

**Strongest objection to my position:** c1 and c2 together show that neither the overloading ban nor signature spelling cost anything measurable. The ban now pays a language cost (Java-shaped APIs need two names) for a gain I can only argue, not show.

> re-prompted: over word limit (648 > 600)

## Round 5 · Type-safety designer · claude/opus

**What held and what failed.**
- **c1 held.** Fragment edits passed 0/5 and the single rename call passed 5/5 [Evidence: evidence/scores.jsonl]. All five fragment answers missed the unqualified self-call, and javac caught every miss [Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/]. The checker verified, but a missed site is still a failed edit.
- **My c2 objection failed.** No sample out of 10 wrote an overload [Evidence: evidence/c2/homelab_gemma4_e4b-it-qat/]. The task text may have steered the models toward distinct names.
- **Signature typing was not the risk I claimed.** The rename arm got all five signatures right, which removes my error-prone argument. The reviewer is also right that NOME-2 never tested signature spelling, so I withdraw the 2/10 citation.

**Recipe surface (tooling).** Start with B-R: `rename` and `changeSignature` only. B-0 with a callers read passed 0/5, every failure a retyping error [Evidence: evidence/scores.jsonl], so it is no substitute when more than one site changes. Keep B-D as a trial, triggered by the reviewer's `Slot` migration. The reviewer's claim check stands: revision 1 has no cross-module calls, so Nome B-R needs them first [Evidence: toolchain/src/main/java/nome/translate/ModuleTranslator.java].

**Overloading (language guarantee, downgraded to [Opinion]).** I keep the ban. It cost nothing measured, it gives one way to address a function, and the address stays stable when the signature changes. Signature addressing remains tooling at the Java boundary.

**Comments (moved to tooling).** In c3 run 1, OpenRewrite kept the comment, which still describes a call that no longer exists [Evidence: evidence/c3/tool-runs.md]. Grammar nodes would not fix that. The JVM pragmatist and the reviewer persuade me, so in tooling:
- the lexer keeps comments as trivia;
- the canonical formatter runs on publish;
- `rename` and `changeSignature` return a WARNING listing comments and strings that mention the old name.

That warning would have flagged c3 run 3, where a renamed log string compiled and passed the test.

**Unresolved references (language guarantee plus tool refusal).** In c3 run 2, OpenRewrite changed nothing and reported nothing.
- Language guarantee: every reference in a valid program resolves.
- Tooling: any op that touches an unresolved span returns FATAL with the location, never an empty success.

The reviewer's malformed caller shows that the gate belongs on the result, not the input. The agent submits the broken caller as an explicit span in the same batch. Publish then requires that the batch compiles and that every old-binding site is accounted for. I adopt that part of the guarded span transaction [Opinion].

**Next experiment.** The reviewer's `Slot` migration on the Java fixture, with one malformed caller and `// local time` beside `start`. gemma4 e4b, n=5 per arm, same discovery output for every arm (unresolved span included).
- S: a guarded span batch.
- D: the typed rule `book(a,b,c,d,e) → book(a,b,c,Slot(d,e))` with a binding guard, plus one repair span.
- F: fragment edits plus one repair round fed with javac errors.

A sample passes when javac and the fixture test pass, the output equals the gold tree, the comment sits beside `start` inside `Slot`, and a replay writes nothing. If F reaches 4/5 or better, the compiler is enough and I drop B-D. If D scores below S, B-D is not worth building [Hypothesis].

**Strongest objection to my position:** c1 and c2 show that neither the ban nor signature spelling cost anything measurable. The ban therefore pays a language cost (two names for Java-shaped APIs) for a gain I can argue but not show.

> 1 Copilot request; Copilot reports no token count.

## Round 5 · JVM pragmatist · copilot/gpt-6.2-sol

[Evidence: research/NOME-11/discussion.md, round 4] My predicted two-pass advantage held: signature-addressed rename went 5/5, fragments 0/5. All five fragment edits missed the same unqualified self-call; none hit a wrong target, and javac caught every miss. We didn’t test a repair round. The callers-assisted arm also went 0/5: discovery supplied the sites, but retyping methods broke braces or strings. Revision 1 has no cross-module calls, as the Independent reviewer noted in round 3. This was a Java result, not validation of Nome’s proposed resolver.

[Opinion] **Recipe surface — tooling.** Start B-R with checked `rename`; trial `changeSignature` separately. I no longer favor whole-declaration replacement as the default for a mechanical change, even with few callers. Keep B-0 with `callers` for bespoke edits, but trial guarded spans alongside T-6. The Edit-protocol engineer’s `Slot` example (round 3) still makes the case for B-D: trial binding-guarded templates when a migration recurs and checked built-ins can’t express it.

[Evidence: research/NOME-11/discussion.md, round 4] All five recipe answers spelled the signature correctly with an example; neither generation arm produced overloads. [Opinion] **Overloading — no language ban.** Guarantee deterministic binding in valid programs. Make signature lookup and snapshot handles tooling: let the agent select a displayed signature rather than retype it.

[Opinion] **Comments and formatting — tooling, not grammar.** Patch bound spans, preserve untouched bytes, run T-5 separately. Flag stale examples for human review; don’t silently rewrite prose. Require explicit placement for comments inside replaced spans.

[Evidence: research/NOME-11/discussion.md, round 4, c3 run 2] With the declaring source omitted, OpenRewrite changed nothing and reported nothing. [Opinion] **Missing references — tooling policy.** Distinguish a proven no-op from incomplete coverage; report missing inputs and unresolved candidate spans in Nome terms. Block automatic apply, not repair staging. In the reviewer’s malformed-caller case, let the agent explicitly supply the missing value and relocate `// local time` in the same transaction. Publish only after all candidates are accounted for, rebinding succeeds, and the result builds.

[Hypothesis] **Next check:** In one revision-1 module, migrate the five-argument overload to `Slot`, including one malformed caller. Give Gemma4 e4b identical proven and possible caller lists, five samples each for guarded spans and batched T-6. Pass requires atomic publication, intended bindings and behavior, exact comment placement, no collateral edits, and zero replay writes. If T-6 passes at least 4/5 and ties or beats spans, keep T-6 for bespoke repairs.

**Strongest objection to my position:** [Opinion] Two explicit names might read better and make caller discovery cheaper; JVM interop alone doesn’t justify carrying overload complexity into Nome.

## Round 5 · Minimalist · claude/sonnet

**What held and what failed.**
- **V3 `rename` and V1 fragments held.** `ChangeMethodName` passed 5/5, and fragments scored 0/5, within my "at most 2" [Evidence: research/NOME-11/discussion.md, round 4]. But the fragment failure was one missed self-call that javac caught, not a wrong target. I overstated fragment danger.
- **V2 failed hard.** I predicted B-0 with `callers` at 3 or more of 5. It scored 0/5, from retyping errors (lost braces, a broken log string). I said V2 at 4 or more would drop B-R beyond `rename`. The opposite happened: B-0 over whole declarations is dead as a rename path, and I stop treating it as B-R's rival there.
- **My signature-typing claim got no support.** 0/5 R samples mistyped the five-type pattern, though the prompt gave a fully qualified example. My case for the overloading ban rested on that risk, so it is now preference, not evidence. [Opinion]
- **My fixture was unbuildable.** The Independent reviewer is right: revision 1 has no cross-module calls, so my three-module Nome fixture cannot run yet [Evidence: toolchain/src/main/java/nome/translate/ModuleTranslator.java].

**Final positions.**

1. **Recipe surface: B-R, only `rename` and `changeSignature`; tooling.** B-D waits for the third pattern-shaped transformation. B-0 stays as a repair lane, not a rename path. The reviewer's malformed-caller case is real: a fixed op cannot supply the missing argument. [Opinion] So the op does not refuse. It returns the unresolved spans as "possible callers" and the agent repairs them with hash-guarded replacements. That change is mine, and it comes from the reviewer.

2. **Overloading: language ban.** I keep it, now as a weakly supported [Opinion]. It makes `Booking.book` complete and needs no signature syntax. Signature addressing exists only for `extern` Java symbols, which stays tooling. The c2 result, 0/10 samples declaring overloads, shows the ban costs nothing here, but the task text steered away from overloads.

3. **Comments and formatting: I move.** A canonical formatter (T-5) stays a **language guarantee**, since one print form is the one-way rule. Comment retention becomes **tooling** trivia with a deterministic attachment rule. I drop the parse error for dangling comments, as the critic and engineer argued. c3 run 1 shows that no representation fixes the stale comment `// ... book(practice, ...)`, because it is prose, not a reference. [Evidence: evidence/c3/tool-runs.md]

4. **Unresolved or missing references: tooling, on top of a language guarantee.** The guarantee is that every reference in a valid program binds totally. The tool must never repeat c3 run 2, where OpenRewrite changed 0 files and reported nothing. Rule: an op that accounts for fewer callers than the index lists returns FATAL with the uncovered spans, and never an empty success. [Hypothesis]

**Next experiment: unit size for the repair lane.**
- **Task:** the reviewer's counterexample on the Java fixture. Migrate the 5-argument `book` to take a `Slot`, with one caller missing an argument and a `// local time` comment beside `start`.
- **Variants, n=5 each, gemma4 e4b:** (a) whole-method hash-guarded replacements, (b) hash-guarded line-span replacements for the listed caller spans only, (c) the reviewer's guarded span transaction.
- **Pass:** every edit applies, javac compiles, the fixture test passes, the comment sits beside `start`, and replay changes nothing.
- **What would change my position:** (b) at least 4 of 5 while (a) stays at 0 shows that edit unit size, not B-0, was the failure. I would then make guarded spans the repair lane. If (c) beats (b) by 2 or more, I would adopt the reviewer's span transaction as the main protocol.

**Strongest objection to my position:** five of five R samples spelled the signature correctly, so the ban's benefit is unmeasured. The ban may only shift complexity into names like `bookWithLength`.

> re-prompted: over word limit (614 > 600)

## Round 5 · Minimalist · claude/sonnet

**What held and what failed.**
- **V3 `rename` and V1 fragments held.** `ChangeMethodName` passed 5/5 and fragments 0/5, within my "at most 2" [Evidence: research/NOME-11/discussion.md, round 4]. But the fragment failure was one missed self-call that javac caught, not a wrong target. I overstated fragment danger.
- **V2 failed hard.** I predicted B-0 with `callers` at 3 or more of 5. It scored 0/5, from retyping errors (lost braces, a broken log string). B-0 over whole declarations is dead as a rename path, and I stop treating it as B-R's rival there.
- **My signature-typing claim got no support.** 0/5 R samples mistyped the five-type pattern, though the prompt gave a qualified example. My case for the overloading ban rested on that risk, so it is now preference. [Opinion]
- **My fixture was unbuildable.** The Independent reviewer is right: revision 1 has no cross-module calls [Evidence: toolchain/src/main/java/nome/translate/ModuleTranslator.java].

**Final positions.**

1. **Recipe surface: B-R, only `rename` and `changeSignature`; tooling.** B-D waits for a third pattern-shaped transformation. B-0 stays as a repair lane. The reviewer's malformed-caller case is real: a fixed op cannot supply the missing argument. [Opinion] So the op does not refuse. It returns unresolved spans as "possible callers", and the agent repairs them with hash-guarded replacements. That change comes from the reviewer.

2. **Overloading: language ban.** I keep it, as a preference. It makes `Booking.book` complete without signature syntax. Signature addressing stays tooling, for `extern` Java symbols only. c2 showed 0/10 samples declaring overloads, but the task text steered away from them.

3. **Comments and formatting: I move.** The canonical formatter (T-5) stays a **language guarantee**, since one print form is the one-way rule. Comment retention becomes **tooling** trivia with a deterministic attachment rule. I drop the parse error for dangling comments, as the critic and engineer argued. c3 run 1 shows no representation fixes the stale comment naming `book(practice, ...)`, because it is prose, not a reference [Evidence: evidence/c3/tool-runs.md].

4. **Unresolved references: tooling on top of a language guarantee.** The guarantee is that every reference in a valid program binds totally. The tool must never repeat c3 run 2, where OpenRewrite changed 0 files and reported nothing. An op that accounts for fewer callers than the index lists returns FATAL with the uncovered spans, never an empty success. [Hypothesis]

**Next experiment: unit size for the repair lane.**
- **Task:** the reviewer's counterexample on the Java fixture. Migrate the 5-argument `book` to take a `Slot`, with one caller missing an argument and a `// local time` comment beside `start`.
- **Variants, n=5 each, gemma4 e4b:** (a) whole-method hash-guarded replacements, (b) hash-guarded line-span replacements for the listed caller spans, (c) the reviewer's guarded span transaction.
- **Pass:** edits apply, javac compiles, the fixture test passes, the comment stays beside `start`, and replay changes nothing.
- **What would change my position:** (b) at least 4 of 5 while (a) stays at 0 shows edit unit size, not B-0, was the failure, and I make guarded spans the repair lane. If (c) beats (b) by 2 or more, I adopt the reviewer's span transaction as the main protocol.

**Strongest objection to my position:** all five R samples spelled the signature correctly, so the ban's benefit is unmeasured. It may only move complexity into names like `bookWithLength`.

> 1 Copilot request; Copilot reports no token count.

## Round 5 · Model-behavior critic · copilot/gemini-4-neon

**Round 4 results and changes.** Two round-3 predictions held: OpenRewrite `ChangeMethodName` (R) scored 5/5 byte-exact with empty replay, and fragments (F) scored 0/5 because all five missed the unqualified self-call `book(..., 50)` [Evidence: research/NOME-11/discussion.md, round 4] [Evidence: research/NOME-11/evidence/scores.jsonl]. One prediction failed: whole-method replacements after `callers` (M) scored 0/5 against my ≥3/5 forecast, failing on retyping (lost braces, invalid JSON, mangled log line), not targeting [Evidence: research/NOME-11/evidence/scores.jsonl]. Two secondary fears also missed: R had 0/5 signature typos given one example, and c2 produced 0/10 overloaded `book` declarations [Evidence: research/NOME-11/evidence/scores.jsonl].

I therefore retract my round-3 backing of B-0 + `callers` whole-declaration edits for multi-site migrations [Opinion]. Retyping untouched method bodies multiplies small-model syntax failures [Evidence: research/NOME-11/evidence/scores.jsonl].

**Rebuttal 1 and reviewer.** Independent reviewer (round 3) landed two decisive points. First, revision 1 compiles modules individually with no cross-module calls, so near-term Nome checks must use single-module fixtures until multi-module resolution exists [Evidence: toolchain/src/main/java/nome/cli/BuildCommand.java]. Second, the malformed-caller counterexample (`Slot` migration with a missing argument and inline `// local time` comment) breaks both fixed B-R ops and Minimalist's blanket compile gate [Opinion]. Guarded span-batch transactions handle bespoke repairs without whole-body rewrites [Hypothesis].

**Final positions (tooling vs. language guarantee):**
- **Recipe surface:** Ship B-R (`rename`, `changeSignature`) for mechanical cross-file edits and guarded span batches for bespoke migrations; keep B-0 + `callers` for single-site edits only, defer B-D until a third recurring migration needs it, and reject B-I (**tooling**) [Opinion].
- **Overloading:** Ban overloading in Nome (**language guarantee**)—c2 showed zero generation cost [Evidence: research/NOME-11/evidence/scores.jsonl]—and use signature addressing only for `extern` Java interop (**tooling**), where c1 R scored 5/5 [Evidence: research/NOME-11/evidence/scores.jsonl] [Opinion].
- **Comments and formatting:** Keep comments and whitespace as **tooling** trivia with T-5 on edited spans; the reviewer's inline comment shows grammar attachment is too rigid (**tooling**) [Opinion].
- **Unresolved references:** Require deterministic binding for valid Nome (**language guarantee**), and forbid OpenRewrite's silent no-op from c3 run 2 when `AppointmentService.java` was omitted (**tooling**) [Evidence: research/NOME-11/evidence/c3/tool-runs.md]. Block automated B-R with `FATAL` on incomplete coverage, while surfacing unresolved candidate spans for guarded span-batch repair before atomic publish (**tooling**) [Opinion].

**Next experiment.** Run the reviewer's single-module revision-1 `Slot` migration (one valid caller, one missing-argument caller with inline comment) on `gemma4:e4b-it-qat`, comparing guarded span batches against batched T-6 whole-declaration replacements (`n = 10` per variant, identical discovery output). Pass: `nome build` rc 0, intended bindings, inline comment preserved, empty replay diff. If T-6 scores ≥8/10 and ties or beats spans, I restore B-0 + `callers` over span batches [Hypothesis].

**Strongest objection to my position:** Guarded span batches resemble NOME-2's weak node-path/line-range formats, so small models may still misplace spans or comments and fail like whole-method M [Hypothesis].

## Round 5 · Edit-protocol engineer · codex/default

[Evidence: research/NOME-11/evidence/scores.jsonl] Both rename predictions held. B-R passed 5/5 with byte-exact output and empty replay diffs, exceeding my ≥4 threshold. Fragments passed 0/5, within my ≤2 threshold. All five missed the same unqualified self-call, and javac caught every miss. Whole-method replacements passed 0/5 even with that caller listed. [Opinion] That changes my round 3 fallback: keep B-0 with `callers` and T-6 for bespoke declaration changes, and trial guarded spans where retyping whole bodies adds risk. Start B-R with `rename`. Prototype typed B-D templates for repeatable migrations that reshape arguments.

[Evidence: research/NOME-11/discussion.md] The Independent reviewer, round 3, established that revision 1 ordinary calls are module-local. Round 4 therefore exercised cross-file edits in Java. The malformed-caller counterexample remains untested. [Opinion] I revise my publication rule to allow an explicit repair in the same staged transaction. Discovery lists proven callers and flags possible callers separately. The agent can supply the missing argument and migrate the broken call, then the tool checks that every candidate was accounted for, the result builds, and edited calls bind as intended before atomic publication. Recipes, discovery, and repair staging are tooling.

[Evidence: research/NOME-11/evidence/c3/tool-runs.md] With the target declaration omitted, OpenRewrite changed zero files and reported nothing. [Opinion] Check requested source coverage before calling an empty diff a success. Return missing inputs and unresolved candidate spans, block automatic publication, and distinguish incomplete coverage from a verified no-op. Restore missing inputs before validating a repair.

[Opinion] Keep overloads. Deterministic binding for valid programs is the language guarantee. Qualified signatures and snapshot handles belong in tooling. Keep comments and whitespace as tooling trivia, with T-5 formatting new syntax. Require explicit placement for comments inside replaced spans. The reviewer’s `// local time` needs a destination chosen by the migration even if the grammar gives it an owner.

[Opinion] Next, run the reviewer’s `Slot` migration in one revision-1 module, with five gemma4 e4b samples per arm. Compare guarded span batches with guarded T-6 declaration batches, using identical discovery for the valid and malformed callers. Pass requires an atomic commit, intended bindings, behavior assertions, exact placement of `// local time`, preservation of the four-argument overload, and zero writes on replay. If T-6 passes at least 4/5 and ties or beats spans, keep T-6 as the bespoke repair surface and defer span editing.

**Strongest objection to my position:** [Hypothesis] Establishing caller coverage in broken code may cost more than guarded spans save, even when the patch itself is small.

## Round 6 · Orchestrator · claude/correction

Corrections the judge found, plus one the judge could not see, checked against the fixture, the round 4 evidence and the toolchain. Earlier turns are left as they were appended. [Evidence: research/NOME-11/outcome.md, "Corrections"]

- **Brief and Round 0 (orchestrator):** the brief says the Nome equivalent has "callers in two other modules". Revision 1 has no calls between modules: `Waitlist.book(1)` in another module fails with "not a statement" (orchestrator check after the reviewer's round 3 claim check). The cross-module Nome fixture cannot be written until cross-module calls exist. [Evidence: toolchain/src/main/java/nome/translate/ModuleTranslator.java]
- **Brief:** `RefactoringStatus` belongs to the Eclipse LTK (not JDT itself) and has five levels, OK, INFO, WARNING, ERROR, FATAL; the brief listed four. [Evidence: https://help.eclipse.org/latest/topic/org.eclipse.platform.doc.isv/reference/api/org/eclipse/ltk/core/refactoring/RefactoringStatus.html]
- **Type-safety designer, rounds 2 and 3, and Minimalist, round 3:** the 5-argument `book` has 4 calls, not 3: the self-call `book(..., 50)` inside the 4-argument overload, plus the calls in `BookingFormController`, `RescheduleJob` and `AppointmentServiceTest`. The gold tree changes the declaration and 4 calls. The self-call is the site every fragment sample missed. [Evidence: research/NOME-11/check/gold/] [Evidence: evidence/c3/tool-runs.md]
- **Model-behavior critic, round 3:** the M arm's `callers` listing named 4 methods (the 4-argument overload, `submit`, `rebook`, `main`), not 3. [Evidence: evidence/c1/prompts/M.txt]
- **Minimalist, round 2:** the prediction that a fragment edit "would rewrite `Waitlist.book`, the comment and the log string" did not happen for model-written fragments: all 5 c1 F samples left them untouched. Only the blanket replace in c3 run 3 did. [Evidence: evidence/scores.jsonl]
- **Model-behavior critic, round 5:** c2 is not evidence that the overloading ban has "zero generation cost": the round 4 turn notes that the task text described the two functions by role, which may have steered the model to two names. [Evidence: evidence/c2/prompts/O.txt]
- **Research turn, section 4:** the "Tom Ball 2005 account" is cited at `nighthacks.com/jag/...`, which is James Gosling's blog. Gosling worked on Jackpot, so the post may be his, not Ball's. Unverified; do not quote it as Ball's.
- **Round 4 turn, timing:** the subject checks were logged with 0 seconds; they were not timed.
