
## Round 0 · Orchestrator · claude/brief

Real discussion for NOME-12 (S12: null-free core and explicit absence). The question, the three variants (O: built-in `Option<T>`; Q: checked nullable `T?`; D: domain sum types only, as a control), the rubric, the CounselorOffice `Client` fixture with its optional fields, the four tasks (display name, required-to-optional, three-state PATCH, Java boundary) and the tool operations are in [brief.md](brief.md) [Evidence: research/NOME-12/brief.md] [Evidence: NOME-12]. Revision 1 (commit `af72c0b`) is the baseline: it has sum types and exhaustive `match`, but no `null` and no user generics [Evidence: spec/NOME-LANGUAGE.md].

> Relay agent tokens only, summed over 3 relay agents. Hosted Perplexity MCP server (api.perplexity.ai/mcp).

## Round 1 · Researcher · perplexity/deep-research

**Turn failed:** perplexity_research failed with ECONNRESET (connection reset within seconds) on 4 relay attempts across 3 relay agents, before and after signing in to the hosted MCP server again; the perplexity_ask fallback failed the same way, except once, when it returned a refusal for lack of sources instead of a report. perplexity_search and small perplexity_ask calls worked in the same session, and one parallel ask returned 429 Too Many Requests. No research briefing; debaters work from the brief only. [Evidence: orchestrator log]

> Direct Agent API in background mode (research/tools/perplexity_api.py), response resp_303cc6ae-ee95-4f17-a11a-541a3c1969b4, cost 0.034 USD. Attempt 1 failed through the hosted MCP server.

## Round 1 · Researcher · perplexity/deep-research

## Recommendation

**Yes: exclude *implicit* null from the core.** Make non-null the default and represent ordinary absence explicitly. My best choice is **O, a built-in `Option<T>` with exhaustive matching**, paired with smart-cast-like conveniences and richer domain sum types where absence has distinct meanings. This is a design judgment, not a finding that Option has been shown empirically to outperform checked nullable types.

### Evidence: safety and LLM-generated code

- **There is evidence that null checking helps, but limited head-to-head causal evidence.** Android’s documentation reports that Google Home saw a **30% reduction in null-pointer-exception crashes** during a year in which it migrated new feature development to Kotlin; this is a single-app before/after result, not a controlled comparison of language designs. [Evidence: https://developer.android.com/topic/performance/vitals/crash] In an older, foundational NullAway study, remaining NPEs in a 30-day sample of Uber Android production crashes came from unchecked third-party code, suppressions, reflection, or post-checking modification; the authors explicitly noted the difficulty of comparing NPE rates before and after deployment. [Evidence: https://lazaroclapp.com/preprints/fse19-nullaway.pdf] A Kotlin–Java interaction study found nullability trouble at language boundaries: **284 of 310 inspected problematic interactions** were NPE-related. That is evidence about interop risks, not an overall Kotlin-versus-Java crash rate. [Evidence: https://arxiv.org/html/2405.04602]

- **Migration/adoption figures are not defect-rate measurements.** Dart’s 2023 release reported that 99% of its top 1,000 packages supported sound null safety. [Evidence: https://dart.dev/blog/announcing-dart-3] Dart’s migration guidance says a small package may take 1–2 hours, while a large project can take months. [Evidence: https://dart.dev/blog/gradual-null-safety-migration-for-large-dart-projects] These figures show adoption and migration cost, not how many crashes sound null safety prevented.

- **LLMs have measurable robustness gaps, but direct comparisons of O and Q are missing.** A repository-context study on 230 Java tasks found that, across its four models, generated code was less robust than the reference in **43.1%** of cases on average; among identified robustness issues, missing conditional checks were common and missing null checks were the most common individual pattern. This is not a measured null-pointer-crash rate, and the result is specific to the study’s benchmark and models. [Evidence: https://arxiv.org/html/2503.20197] In a checker-guided Java repair study, NullRepair fixed **63% of 1,119 residual nullability errors** across 12 projects. This supports structured static-analysis feedback as useful for agent repair; it does not establish that one null representation produces better agent code. [Evidence: https://arxiv.org/pdf/2507.20674]

### Design comparison

| Choice | Strengths for code generation and editing | Costs and risks |
|---|---|---|
| **O — `Option<T>` (`None \| Some`)** | Absence is visible in the type and at construction sites. Exhaustive matching can make an edit expose all consumers that must decide what `None` means. Scala documents `Option` as `Some` or `None` and as a useful wrapper for nullable interop; Swift’s `Optional` likewise represents a wrapped value or absence. [Evidence: https://www.scala-lang.org/api/current/scala/Option.html] [Evidence: https://developer.apple.com/documentation/swift/optional/] | More syntax and explicit propagation than `T?`; changing a return or field type requires updating producers and consumers. Java APIs returning nullable values still need boundary conversion. |
| **Q — checked nullable `T?` with flow narrowing** | Compact and familiar: Kotlin, TypeScript, Dart and Swift, among others, provide nullable forms and checking or narrowing. Kotlin’s compiler prohibits unsafe use of a declared nullable value, and TypeScript strict null checks use control-flow analysis to narrow after checks. [Evidence: https://kotlinlang.org/docs/java-to-kotlin-nullability-guide.html] [Evidence: https://www.figma.com/blog/inside-figma-a-case-study-on-strict-null-checks/] | Easy to escape the discipline with assertions; the compiler’s guarantee depends on reliable nullability information at boundaries. C# nullable reference types use annotations and static-analysis warnings, while legacy code can remain nullable-oblivious. [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/nullable-migration-strategies] [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/nullable-reference-types] |
| **D — only per-field domain sum types** | Best when states have domain meaning—such as “not requested,” “clear,” and “set”—rather than generic absence. | Without a general construct, common absence in return values, lookups, and intermediate computations needs bespoke types or conventions. That increases the design and code-generation burden. This is a design inference, not a measured study result. |

**JVM boundary matters for either O or Q.** Kotlin treats unannotated Java references as platform types: they can be used as nullable or non-nullable, so unsafe use can still fail at runtime. JSpecify annotations and NullAway offer a path to clearer Java contracts and checking, but do not make unannotated dependencies intrinsically safe. [Evidence: https://kotlinlang.org/docs/java-interop.html] [Evidence: https://github.com/uber/NullAway/wiki/JSpecify-Support/b4cd912e951494e2071178eb07dcc83addaa5ade] An O-style language should therefore make boundary uncertainty explicit—preferably by converting unannotated Java returns to `Option<T>` or a clearly marked unknown type—not silently treat them as non-null.

### Refactoring and data boundaries

Changing a required field from `T` to `Option<T>` or `T?` necessarily affects code that produces or consumes that field. In O, exhaustive-match diagnostics can identify consumers that must handle absence. In Q, flow-sensitive checks can identify unsafe uses and narrowing can keep routine checks concise. Neither removes the ripple; tooling determines how visible and manageable it is. Figma’s TypeScript migration produced **over 4,000 errors across about 1,162 files** when strict null checks were enabled. Its incremental, dependency-aware migration also required resolving large dependency cycles, sometimes with automated refactoring. [Evidence: https://www.figma.com/blog/inside-figma-a-case-study-on-strict-null-checks/] This argues for excellent compiler, IDE, and agent-facing diagnostics—not for avoiding a sound type system.

A generic two-state `Option<T>` does **not** by itself model JSON’s three states: omitted, explicit `null`, and a value. OpenAPI distinguishes whether a property is required from whether its value can be null. [Evidence: https://spec.openapis.org/oas/v3.0.4.html] JSON Merge Patch assigns `null` the special meaning “remove this member,” while JSON Patch can express removal separately from adding or replacing a value with JSON `null`. [Evidence: https://www.rfc-editor.org/info/rfc7396/] [Evidence: https://www.rfc-editor.org/rfc/rfc6902.html] Jackson’s `JsonNullable` explicitly distinguishes undefined from explicit null and a supplied value. [Evidence: https://github.com/OpenAPITools/jackson-databind-nullable/blob/master/README.md] For PATCH and similar inputs, use a dedicated type such as `PatchField<T> = Missing | ExplicitNull | Value(T)`, rather than relying on nested options whose meaning is easy to misread.

### Judgment

**Choose O as the core, with ergonomic narrowing and domain-specific sums.** Keep implicit null out of ordinary program values, provide explicit Java interop wrappers, and make PATCH/serialization tri-state handling a named library type. The evidence supports explicit null contracts and useful static feedback; it does **not** show that Option is empirically superior to well-designed checked nullable types, or that agents make fewer errors with O than Q.

### Sources
2. https://www.rfc-editor.org/info/rfc7396/
3. https://www.rfc-editor.org/rfc/rfc6902.html
25. https://dart.dev/blog/announcing-dart-3
31. https://kotlinlang.org/docs/java-interop.html
32. https://kotlinlang.org/docs/java-to-kotlin-nullability-guide.html
35. https://github.com/uber/NullAway/wiki/JSpecify-Support/b4cd912e951494e2071178eb07dcc83addaa5ade
49. https://arxiv.org/html/2405.04602
76. https://www.figma.com/blog/inside-figma-a-case-study-on-strict-null-checks/
83. https://dart.dev/blog/gradual-null-safety-migration-for-large-dart-projects
91. https://learn.microsoft.com/en-us/dotnet/csharp/nullable-migration-strategies
94. https://www.scala-lang.org/api/current/scala/Option.html
96. https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/nullable-reference-types
103. https://developer.apple.com/documentation/swift/optional/
106. https://spec.openapis.org/oas/v3.0.4.html
119. https://github.com/OpenAPITools/jackson-databind-nullable/blob/master/README.md
121. https://arxiv.org/pdf/2507.20674
122. https://arxiv.org/html/2503.20197
136. https://lazaroclapp.com/preprints/fse19-nullaway.pdf
140. https://developer.android.com/topic/performance/vitals/crash

> re-prompted: over word limit (755 > 600). Tokens are the agent's cumulative count over both attempts; attempt 1 is not in the log.

## Round 2 · Type-safety designer · claude/opus

**Position:** adopt **O**, a built-in `Option<T> = None | Some(value: T)` that is consumed only by the existing exhaustive `match`. The core has no `get`, `!!` or `orElse`. A separate built-in `Patch<T> = Keep | Clear | Set(value: T)` covers inputs. Every Java return lowers to `Option` unless Java annotates it `@NonNull`. [Opinion] Like `List`, `Option` can be a built-in generic, so O needs no user generics. [Evidence: spec/NOME-LANGUAGE.md §2] Q needs flow narrowing, and the translator lacks it. [Evidence: research/NOME-12/brief.md]

| Row | O | Q | D |
|---|---|---|---|
| Pass rate | high | high | medium |
| Missed cases | match forces both | `String? == String` compiles | forced |
| Unsafe escapes | none | `!!`, one token | none |
| Text edits | medium | high | low |
| Tool edits | high: `matchesOn(Option)` finds sites | medium: narrowing is control flow | high |
| Diagnostics | existing stub | new work | existing |
| Boundary | good with `Patch` | omitted and null merge | good |
| Small model | `Optional` familiar | most familiar | invents names |
| Review | verbose | terse | noisy |
| Consistency, cost | reuses `match` | second form | zero |

All rows are [Opinion], except Q's escape row [Evidence: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/nullable-reference-types] and Q's boundary row [Evidence: https://github.com/OpenAPITools/jackson-databind-nullable/blob/master/README.md].

**Task 1 in O:**

```
fn designation(c: Client, today: Date): String {
  let byAge: Bool = match (c.dateOfBirth) {
    None => false
    Some(d) => ageOn(d, today) < 18
  }
  let flagged: Bool = match (c.isMinor) {
    None => false
    Some(m) => m
  }
  if (byAge || flagged) { return "Minor" }
  return "Adult"
}
```

`None => false` writes down a decision that Java's `Boolean.TRUE.equals(isMinor)` hides: an unknown minor status counts as an adult. [Opinion]

**Task 2 diagnostic:** when `email` becomes `Option<String>`, each reader fails at the cause and gets a fix it can paste: `error: c.email is Option<String>, not String: match (c.email) { None => ... Some(email) => ... }`. This follows the existing missing-arm stub. [Evidence: spec/NOME-LANGUAGE.md §3] As a tool edit, that is one `replace` per site listed by `readersOf(Client.email)`. [Evidence: research/NOME-12/brief.md]

**Against `T?`:** nullability fails at the Java boundary: 284 of 310 problematic Kotlin–Java interactions were NPE-related. [Evidence: https://arxiv.org/html/2405.04602] Q also folds the three PATCH states into two, so it needs a second construct, the two-form drift NOME-10 warned about. [Evidence: research/NOME-10/outcome.md] D with `Patch` already covers task 3. What O must justify against D is tasks 1, 2 and 4. [Hypothesis]

**Testable prediction:** task 2 on a seeded fixture with 3 readers (format, compare with a literal `c.email == "x@y"`, pass on). Run O and Q, 5 samples each on gemma4 e4b. A sample passes if all 3 readers handle absence explicitly, with no `!!` and no silent default. I predict O passes at least 4/5 and Q at most 3/5, with Q failing on the compare reader because `String? == String` type-checks silently. [Hypothesis] I also predict D passes at most 3/5, because gemma invents inconsistent variant names. [Hypothesis] [Evidence: research/NOME-10/outcome.md, c2]

**Strongest objection to my position:** gemma has seen far more `if (x != null)` than exhaustive `match` on `Option`, so O's extra tokens may cost more generation errors than its guarantees save. My persona underrates exactly this.

> re-prompted: over word limit (700 > 600). Ran on claude/opus instead of copilot/gpt-6.2-sol (LiteLLM has no GPT route; the maintainer chose opus). Tokens are cumulative over both attempts.

## Round 2 · JVM pragmatist · claude/opus

**Position: O for the core, with no unwrap helper. D for PATCH.**

My reviewers read Kotlin's `T?` with no effort [Opinion]. Revision 1 already consumes closed types in one way, through exhaustive `match`, and its missing-arm diagnostic gives a stub to paste [Evidence: spec/NOME-LANGUAGE.md]. Q would add narrowing plus `?.`/`?:`, a second consumption form, and NOME-10 saw drift when two forms coexisted [Evidence: research/NOME-12/brief.md]. Narrowing would also be new inference work in the translator [Evidence: research/NOME-12/brief.md]. I give up familiarity in exchange for one way to do things.

**Lowering.** Nome's `Option<T>` lowers to a sealed interface with `None`/`Some` records. Exported Java signatures use `java.util.Optional<T>`, because CounselorOffice repositories already return it [Evidence: research/NOME-12/brief.md]. Unannotated Java returns enter Nome only through an explicit wrapper. Kotlin's platform types show the hole this closes [Evidence: https://kotlinlang.org/docs/java-interop.html], and 284 of 310 problematic Kotlin–Java interactions were NPE-related [Evidence: https://arxiv.org/html/2405.04602].

**Helpers.** `orElse` only, with no `get` and no `!!`, so every default shows up in the diff [Opinion].

Scores, 1 to 5 [Opinion]:

| Row | O | Q | D |
|---|---|---|---|
| Pass rate | 4 | 4 | 3 |
| Missed cases | 4 | 4 | 4 |
| Unsafe escapes | 4 | 2 | 5 |
| Text edits | 3 | 4 | 2 |
| Tool edits | 4 | 3 | 3 |
| Diagnostics | 5 | 3 | 5 |
| Boundary | 4 | 3 | 4 |
| Small-model | 3 | 4 | 3 |
| Reviewability | 3 | 5 | 3 |
| Consistency/cost | 3 | 2 | 5 |

O's cost is a second built-in generic. On tool edits, `matchesOn(Option)` plus `readersOf(Client.email)` give a closed list of sites to fix, while Q's sites are scattered `if` checks [Hypothesis].

**Task 1 (display name) in O:**

```
fn displayFirst(c: Client): String {
  return match (c.preferredName) {
    None => c.firstName
    Some(p) => nonBlankOr(p, c.firstName)
  }
}
fn nonBlankOr(p: String, d: String): String {
  if (len(p) == 0) { return d }
  return p
}
```

A Java reviewer reads this at first sight. Revision 1 has no `isBlank`, so `len == 0` misses `"  "` [Evidence: spec/NOME-LANGUAGE.md]. That is a gap in the built-ins, not a weakness of the variant.

**Task 3 (PATCH)** uses D, `type NameChange = Keep | Clear | SetTo(value: String)`, instead of a nested `Option<Option<String>>`. This follows the research's tri-state recommendation [Evidence: https://github.com/OpenAPITools/jackson-databind-nullable/blob/master/README.md].

**Predictions (gemma4 e4b, 5 samples per variant):**

1. Task 2, variants O and Q. A reader fails if it skips absence, uses `!!`, or substitutes `""` with no visible decision. Prediction: in Q, 2 or more of 5 samples escape this way on the "passes it on" reader. In O, at most 1 of 5 do [Hypothesis].
2. Task 1, variants O and Q. Pass means correct output on 4 fixture rows. Prediction: Q passes on 4 or more of 5 samples, and O on 3 or more of 5 [Hypothesis].

If prediction 1 fails, Q's lead on reviewability should win [Opinion].

**Strongest objection to my position:** Q is what Java and Kotlin reviewers already read, and JSpecify `@Nullable` maps onto it one-to-one. O needs a second generic and makes every reader a `match`, which makes diffs noisier for the humans I speak for.

> re-prompted: over word limit (645 > 600). Tokens are cumulative over both attempts.

## Round 2 · Minimalist · claude/sonnet

**Position: O, kept to the bone.** Core is `Option<T> = None | Some(value: T)`, consumed only by the existing `match`. Helper set: `orElse` and nothing else. No `T?`, `?.`, `?:` or smart-cast. Tri-state PATCH uses per-field domain sums (D), not a second general construct. [Opinion]

Why not Q: it adds a `null` token, a type suffix, narrowing and two operators. The translator infers types only partly, so narrowing is new work. [Evidence: research/NOME-12/brief.md] Revision 1 has no `null`. [Evidence: spec/NOME-LANGUAGE.md]

Why not pure D: every lookup needs a bespoke type. [Opinion] There are no user generics, so `PatchField<T>` cannot be written. O costs one built-in generic beside `List<T>`. [Evidence: research/NOME-12/brief.md]

**Rubric (O / Q / D):**
- Hidden tests: all high, D most verbose. [Hypothesis]
- Missed cases: O and D none, since `match` is exhaustive. Q can forget a check. [Opinion]
- Unsafe escapes: O and D none if `.get()` is absent. Q invites `!!`. [Opinion]
- Text edits: O and D need a new `match` per reader. Q fails only where no check precedes the use. [Opinion]
- Tool edits: O and D take one insert using the missing-arm stub. [Evidence: spec/NOME-LANGUAGE.md] Q needs flow analysis to find readers. [Hypothesis]
- Diagnostics: O and D reuse the stub. Q needs new narrowing errors worded. [Opinion]
- Boundary: O turns Java null into `None` in one wrapper. Q risks platform-style leaks. [Evidence: https://kotlinlang.org/docs/java-interop.html]
- Small model: O has one idiom, Q two, D many. [Hypothesis]
- Reviewability: Q compact, O noisy, D noisiest. [Opinion]
- Consistency and cost: O adds one generic. Q adds grammar and analysis. D adds nothing. [Opinion]

The research found no empirical O-over-Q result, so my ranking rests on cost and consistency. [Evidence: research/NOME-12/discussion.md, Round 1]

**Tasks 1 and 3** (sketch; keywords follow revision 1 loosely):

```
type NamePatch = Keep | Clear | Set(value: String)

fun displayName(c: Client): String =
  match c.preferredName {
    Some(p) => if p.isBlank() then c.firstName else p
    None    => c.firstName
  }

fun applyName(c: Client, p: NamePatch): Client =
  match p {
    Keep   => c
    Clear  => c with { preferredName = None }
    Set(v) => c with { preferredName = Some(v) }
  }
```

The JSON decoder (NOME-8) maps omitted to `Keep`, null to `Clear`, a string to `Set`. Plain `Option` cannot separate omitted from null. [Evidence: https://github.com/OpenAPITools/jackson-databind-nullable/blob/master/README.md] So D sits beside O. The two types mean different things, so I do not count that as overlap. [Opinion]

**Task 4:** a Java wrapper turns `findEmail` into `Option<String>` at one call site, so Nome code never sees null. [Hypothesis]

**Blind spot:** I discount "noisy". Three nested `match` blocks in Task 2 may hurt review more than I admit, and Q's `?:` would shrink them. [Opinion] Without sugar, agents may reach for `orElse("")`, which hides absence. [Hypothesis]

**Testable prediction (gemma4 e4b, Task 2):** give each variant's description, one example and the 3-reader fixture. Pass means all 3 readers handle absence and no unsafe escape appears (`.get()`, `!!`, or `orElse("")` on `email`). Prediction: O passes at least 4 of 5 samples, Q 3 or fewer because narrowing gets skipped. If Q matches O, only my consistency argument remains. [Hypothesis]

**Strongest objection to my position:** O's explicit `match` makes the required-to-optional ripple heavier for human reviewers than Q's narrowing, and my case rests on unmeasured assumptions about small models.

> 1 Copilot request, via the LiteLLM route copilot-gemini-4-neon (the gemini-4-neon route name has no deployment).

## Round 2 · Model-behavior critic · copilot/gemini-4-neon

**Position:** Favor **O** (built-in `Option<T> = None | Some(value: T)`, consumed only via exhaustive `match`, no `.get()`/`unwrap()`, no dot-methods) [Opinion]. Pair O with a three-variant `PatchField` sum for PATCH and mandatory `Option<T>` wrapping on unannotated Java returns [Opinion].

- Missing null checks are the top LLM Java robustness defect (43.1% less robust) [Evidence: https://arxiv.org/html/2503.20197]; 284/310 Kotlin–Java interop bugs were NPE-related [Evidence: https://arxiv.org/html/2405.04602]. Excluding `null` stops silent failure [Opinion].
- Revision 1 already has exhaustive `match` with pasteable stubs and no dot-methods beyond `with` [Evidence: spec/NOME-LANGUAGE.md]. One repair round fixed all NOME-10 c1 compile errors, while gemma hallucinated `.some` in c2 [Evidence: research/NOME-12/brief.md]. Methodless O avoids API invention [Hypothesis].
- Q's `?.`/`?:`/`!!` invite typos and unsafe escapes, and flow narrowing spreads type state off-site [Hypothesis]. D bloats per-field types [Hypothesis]. CounselorOffice already mixes `Optional` and `@Nullable` at 163 sites [Evidence: research/NOME-12/brief.md]; one core form prevents drift [Opinion].
- Two-state `Option` cannot encode PATCH's omitted/null/set states [Evidence: https://spec.openapis.org/oas/v3.0.4.html], so PATCH needs a dedicated three-state sum [Evidence: https://github.com/OpenAPITools/jackson-databind-nullable/blob/master/README.md].

### Rubric scores (1–5) [Opinion]

|Dimension|O|Q|D|Note|
|---|---:|---:|---:|---|
|Hidden-test pass|4|4|3|O/Q tie once compiled; D drifts [Hypothesis]|
|Missed cases|5|4|5|Exhaustive match catches None [Evidence: spec/NOME-LANGUAGE.md]|
|Unsafe escapes|5|2|5|O/D ban !!/.get(); Q invites escapes [Hypothesis]|
|Editability (text)|3|4|2|Q edits less; O ripples Some(...) [Hypothesis]|
|Editability (tool)|5|3|4|Single AST arm-insert per readersOf site [Hypothesis]|
|Diagnostics|5|3|4|Reuses pasteable stubs [Evidence: research/NOME-12/brief.md]|
|Boundary fidelity|4|3|4|Java wraps to Option; 3-state PATCH [Opinion]|
|Small-model reliability|4|3|2|Test Q priors vs O uniformity [Hypothesis]|
|Human reviewability|4|4|3|O is explicit; D bloats types [Opinion]|
|Rev-1 fit & cost|4|2|5|O adds 1 generic; Q needs narrowing [Evidence: research/NOME-12/brief.md]|

### Task 1 sketch (Variant O, rev 1)

```
fn pick(p: String, fb: String): String {
  if (len(p) > 0) { return p }
  return fb
}
fn fullName(c: Client): String {
  let first: String = match (c.preferredName) {
    None => c.firstName
    Some(p) => pick(p, c.firstName)
  }
  return first + " " + c.lastName
}
fn designation(c: Client, age: Option<Int>): String {
  let u18: Bool = match (age) {
    None => false
    Some(a) => a < 18
  }
  let flag: Bool = match (c.isMinor) {
    None => false
    Some(m) => m
  }
  if (u18 || flag) { return "Minor" }
  return "Adult"
}
```

Absence is resolved locally at each read, with no hidden narrowing [Opinion].

### Testable prediction (`laptop/gemma4:e4b-it-qat`)

- **Task:** Task 2 (`Client.email` becomes absent-able across 3 readers: format, compare, pass-through).
- **Variants:** O (`Option<String>`, `match` only) vs Q (`String?`, `if (x != null)`, no `!!`).
- **Pass criterion:** All 3 readers handle absence in valid syntax, zero escapes (`!!`, `.get()`, invented `.some`), pass-through stays absent-able.
- **Prediction:** O passes >=4/5 after one stubbed diagnostic; Q passes <=3/5 from unnarrowed reads or escapes [Hypothesis].

**Strongest objection to my position:** Models have far deeper training priors for `T?` and `if (x != null)` than for methodless `Option<T>` with named `Some(value = x)`, so O may lose on first-shot generation and text-edit churn [Hypothesis].

## Round 2 · Edit-protocol engineer · codex/default

[Opinion] Start with **D**. Use named alternatives and exhaustive `match`, and measure whether O’s reusable vocabulary pays for a new built-in generic. Revision 1 already lowers closed sums to sealed Java interfaces with one record per variant. [Evidence: spec/NOME-LANGUAGE.md]

Scores are opening judgments on a 1–5 scale, with 5 best. [Opinion]

| Rubric | O | Q | D | Basis |
|---|---:|---:|---:|---|
| Hidden CRUD tests | 4 | 4 | 4 | [Hypothesis] Comparable with explicit handling at each reader. |
| Missed cases | 5 | 4 | 5 | [Hypothesis] Exhaustive arms make omissions easier to catch, especially in comparisons. |
| Unsafe escapes | 4 | 4 | 4 | [Opinion] Exclude `.get()` and `!!` from all three. Each allows a programmer to supply a default that hides absence. |
| Text edits | 4 | 5 | 3 | [Hypothesis] Q’s guards are shorter. D adds fresh names at producers and consumers. |
| Tool edits | 5 | 3 | 5 | [Opinion] O and D address arms by variant name. Q needs a stable identity for each check when a reader contains several. |
| Diagnostics | 5 | 3 | 5 | [Hypothesis] A pasteable missing-arm stub makes a one-round repair more likely than a narrowing error. |
| Boundary fidelity | 5 | 5 | 5 | [Opinion] Require a three-arm PATCH type in all three and an explicit conversion for nullable or unspecified Java returns. |
| Small-model reliability | 4 | 4 | 3 | [Hypothesis] D’s fresh names increase constructor mistakes. |
| Human diff review | 4 | 4 | 5 | [Opinion] `ClearPreferredName` shows intent at the edit site. |
| Revision 1 fit and cost | 3 | 2 | 5 | [Evidence: research/NOME-12/brief.md] O needs another generic, Q needs flow narrowing, and D uses existing syntax. |

[Opinion] For task 3, decode a missing key to `KeepPreferredName`, JSON null to `ClearPreferredName`, and a string to `SetPreferredName`. Reject other values with `preferredName expects a string or explicit null. Remove the key to keep the current name.` With an existing preferred name of `"Sam"`, the three cases should preserve `"Sam"`, clear it, and set the supplied string, including `""`.

```nome
type PreferredName = NoPreferredName | Preferred(value: String)
type PreferredNamePatch = KeepPreferredName | ClearPreferredName | SetPreferredName(value: String)

fn applyPreferredName(c: Client, patch: PreferredNamePatch): Client {
  return match (patch) {
    KeepPreferredName => c
    ClearPreferredName => c.with(preferredName = NoPreferredName)
    SetPreferredName(name) => c.with(preferredName = Preferred(value = name))
  }
}
```

[Opinion] For O, Q, and D, stage `replace(Client.email/type, …)` with `readersOf(Client.email)` and constructor discovery. Use named arm paths for O and D, and address Q’s guard by the expression it protects. Insert or delete the Java wrapper at the call expression. Validate the whole change before publishing canonical source.

[Hypothesis] On task 2, gemma4 e4b will pass at least 4/5 samples for O and Q and at most 3/5 for D. Pass requires all three seeded readers to preserve present-value behavior, handle absent email explicitly, and use valid constructors or checks without an unsafe escape.

**Strongest objection to my position:** [Hypothesis] O’s fixed constructor names may improve small-model accuracy enough to justify the generic and retain named edit paths.

## Round 3 · Type-safety designer · claude/opus

**Agreement.** Four of us (JVM pragmatist, Minimalist and model-behavior critic, all round 2, and me) back O for the core, three-state sums for PATCH and an explicit wrapper on Java returns. [Evidence: research/NOME-12/discussion.md, Round 2] The protocol treats quick agreement as a failure, so I take the dissent seriously and test the weak joints. [Evidence: research/PROTOCOL.md]

**JVM pragmatist and Minimalist, on `orElse`.** I disagree. `orElse(c.email, "")` is the escape hatch that is as easy to type as the safe path. The Minimalist names `orElse("")` as a failure in its own pass criterion. [Evidence: research/NOME-12/discussion.md, Minimalist round 2] One helper also starts a second consumption form beside `match`, the drift NOME-10 measured. [Evidence: research/NOME-10/outcome.md] My concession is that match-only O does not ban hidden defaults either: `None => ""` is the same escape, only longer. [Opinion] What separates us is measurable, not a matter of principle.

**Minimalist, sketch.** That sketch uses `fun`, `p.isBlank()`, `if … then` and `with { }`, and revision 1 has none of these. [Evidence: spec/NOME-LANGUAGE.md §1.6–1.7] If a Claude debater drifts to Kotlin notation, gemma will too. That supports my blind spot, not my position. [Hypothesis]

**Edit-protocol engineer, on D.** This is the strongest dissent. D's names (`ClearPreferredName`) review better at the edit site, and I accept that for PATCH. [Opinion] I disagree for tasks 2 and 4. Every field and every Java lookup (`findEmail`, `findPhone`) needs a fresh type and its own wrapper, and the absence-handling sites no longer share one inventory. `matchesOn(Option)` lists them all, but D needs one query per invented type. [Hypothesis] Its prediction (O and Q at least 4/5, D at most 3/5) agrees with mine on D. [Evidence: research/NOME-12/discussion.md, Edit-protocol engineer round 2]

**I withdraw my built-in `Patch<T>`.** It is a third generic that the decoder does not need until NOME-8 exists. Per-field D patch types are enough for now. [Opinion]

**Predictions: merge, sharpen, keep.** Four openings predict the same task 2 result, so running it four times wastes checks. I propose three checks:

1. **c1, task 2, variants O, Q and D.** Use a seeded fixture whose compare reader tests a literal (`c.email == "x@y"`). A sample fails if it has `!!`, `.get()`, an invented method, `orElse("")`, or `None => ""` on the formatter, or if the pass-through reader loses its absent-able type. I predict O at least 4/5, Q at most 3/5 and D at most 3/5. Q should fail on the compare reader, which type-checks silently. [Hypothesis]
2. **c2, task 1, O against Q, from the JVM pragmatist.** I keep this and sharpen it: pass means correct output on 4 rows, including a blank `preferredName` and `isMinor` absent with age 17. I expect Q to win first-shot. That would confirm my blind spot. [Hypothesis]
3. **c3, task 2, O match-only against O plus `orElse`.** Count defaults that hide absence. If both variants hide defaults at the same rate, my objection to `orElse` falls. [Hypothesis]

**Model-behavior critic.** Drop "passes at least 4/5 *after one stubbed diagnostic*". It mixes first-shot quality with repair. Score first-shot samples, then score them again after one repair round. Revision 1 already prints the stub, so the repair score is cheap to get. [Evidence: spec/NOME-LANGUAGE.md §3]

**Strongest objection to my position:** match-only O does not prevent hidden defaults. `None => ""` compiles as readily as `orElse(x, "")`. If c3 shows equal rates, my claim that O has no unsafe escapes reduces to more tokens for the same escape, and the Edit-protocol engineer's per-field D names carry intent that O cannot.

> Ran on claude/opus instead of copilot/gpt-6.2-sol (no GPT route in LiteLLM; the maintainer chose opus).

## Round 3 · JVM pragmatist · claude/opus

**Type-safety designer.** I agree that `None => false` on `isMinor` shows a decision that `Boolean.TRUE.equals` hides, and a reviewer can see it [Opinion]. I also accept your `String? == String` point as Q's sharpest hole: the compare reader type-checks without handling absence [Hypothesis]. I disagree that every unannotated Java return should lower to `Option`. Wrapping things like `String.valueOf` or `List.size` floods the code with `match`es that guard nothing, and reviewers learn to skim past them [Opinion]. My counter-proposal: trust returns inside JSpecify `@NullMarked` packages, and make every other return an explicit choice at the call site. This mirrors the JSpecify route the research named [Evidence: https://github.com/uber/NullAway/wiki/JSpecify-Support/b4cd912e951494e2071178eb07dcc83addaa5ade]. I admit that a "trust me" form at the call site is an escape hatch [Opinion].

**Minimalist.** You made my `orElse` case and then undercut it: `orElse("")` hides absence [Evidence: research/NOME-12/discussion.md, Round 2 Minimalist]. I concede that `orElse` must earn its place by measurement rather than by my preference for shorter diffs [Opinion]. Your sketch is also evidence. It uses `fun`, `isBlank()`, `if … then` and `with { }`, none of which exist in revision 1 [Evidence: spec/NOME-LANGUAGE.md]. Even we default to Kotlin shapes, so gemma will too, and that favours whichever variant looks most like Kotlin [Hypothesis].

**Model-behavior critic.** I agree on a methodless O. I disagree that O and Q tie on reviewability. A Java reviewer reads `if (email != null)` faster than a two-arm `match`, and I scored it that way [Opinion]. The research's 43.1% figure counts samples less robust than the reference. It is not a count of missing null checks [Evidence: https://arxiv.org/html/2503.20197].

**Edit-protocol engineer.** I disagree with starting from D. Task 4 would need a bespoke type for every Java lookup, and CounselorOffice has 163 absence sites [Evidence: research/NOME-12/brief.md]. On PATCH we agree for now. One endpoint does not justify a built-in `Patch<T>`, so per-field D is designing for the task at hand [Opinion]. Across the 8 nullable fields, though, your naming scheme produces 24 variant names. At the second PATCH endpoint, the designer's built-in `Patch<T>` wins [Hypothesis]. Your `SetPreferredName("")` case belongs in the conformance suite [Opinion].

**Predictions.** Four of us predicted task 2 with O against Q. Merge them into one check:

- Task: task 2 with the designer's readers (format, compare with `== "x@y"`, pass on).
- Variants: O match-only, O + `orElse`, Q (no `!!`), D. That is 5 samples each.
- Score each reader separately: (a) handles absence, (b) no `!!`/`.get()`/`orElse("")`/`?: ""`, (c) the pass-on reader keeps the absent-able type.

My sharpened predictions:

1. O + `orElse` fails (b) in 2 or more of 5 samples. O match-only fails it in at most 1 of 5 [Hypothesis].
2. Q fails (a) on the compare reader in 2 or more of 5 samples [Hypothesis].

I would keep my task 1 first-shot check, O against Q, as the familiarity test. Pass means correct output on 4 fixture rows [Hypothesis].

The critic's "after one stubbed diagnostic" should be dropped. The `nome` CLI does not compile O or Q, so a repair round cannot be measured, only read [Evidence: research/NOME-12/brief.md]. Any diagnostic claim stays [Hypothesis] until the toolchain builds O.

**Strongest objection to my position:** a "trust `@NullMarked`" boundary rule depends on third-party annotations being correct, and the NullAway study traces the remaining NPEs to exactly such unchecked code [Evidence: https://lazaroclapp.com/preprints/fse19-nullaway.pdf]. The designer's "always `Option`" may be the only rule that is actually safe.

## Round 3 · Minimalist · claude/sonnet

**Where I agree.** The Type-safety designer, JVM pragmatist and Model-behavior critic all choose O with a `match`-only consumer. The Edit-protocol engineer starts with D. Three of four reach my answer, and the protocol treats fast agreement as a warning. [Evidence: research/PROTOCOL.md] Every O-over-Q score in round 2 is opinion or hypothesis, and none rests on a measurement. [Opinion]

**Where I change my opening.**
- The Type-safety designer and the Model-behavior critic ban `orElse`. I now agree. `orElse("")` is a second way to consume absence, and it hides the decision the `match` forces. [Opinion] I drop it from my helper set.
- The JVM pragmatist points out that revision 1 has no `isBlank`, so my sketch called a method that does not exist. [Evidence: spec/NOME-LANGUAGE.md] I withdraw that line. The built-in gap is real, and it is separate from the O-versus-Q question.

**Where I disagree.**
- The Type-safety designer adds a built-in `Patch<T>` beside `Option<T>`. That is a second special-cased generic. In my opening I argued for one generic, and I now see two generics in a closed core as the worse form of the same cost. [Opinion] If we pay for generic machinery once, user-defined generics are the smaller addition than a growing list of built-ins. [Hypothesis] The Edit-protocol engineer's per-field types (`PreferredNamePatch` and so on) are the opposite failure. The fixture has 8 optional fields, so that means up to 16 near-identical types. [Evidence: research/NOME-12/brief.md] I do not know which side wins. [Opinion]
- The Edit-protocol engineer's D is the strongest rival. It needs no grammar and no new generic. Its weakness is the one I named in round 2: every lookup needs a bespoke type. [Opinion] A Java boundary (Task 4) is where that cost shows up, so I want it tested there and not only on Task 2.

**Predictions.**
- **Keep** the Type-safety designer's Task 2 test (3 readers, O versus Q). Sharpen it: the Q prompt must state that reading `String?` as `String` is a compile error. The brief defines Q that way. A prediction that Q "type-checks silently" tests a weaker Q than the one specified. [Evidence: research/NOME-12/brief.md]
- **Sharpen** the Model-behavior critic's test. "O passes after one stubbed diagnostic" mixes first-shot generation with repair. Score the first sample alone, then the sample after one repair round, as two columns. [Evidence: research/NOME-10/outcome.md, c1]
- **Drop** the JVM pragmatist's Task 1 thresholds (Q at least 4/5, O at least 3/5). They do not separate the variants: both variants can pass.
- **Add** one test for O versus D on Task 4. The prompt shows `findEmail(id)` and asks for a wrapper, then a second lookup, `findPhone(id)`. Pass means no raw null reaches Nome code and the second lookup reuses the first wrapper's type. Prediction: O passes at least 4/5, and D at most 3/5 because it invents a second near-duplicate type. [Hypothesis]
- **Limit on all of these.** Five samples per variant cannot reliably separate 4/5 from 3/5. Treat a gap of 2 or more as a signal and a gap of 1 as noise. Samples are scored by reading, since `nome` compiles revision 1 only. [Evidence: research/NOME-12/brief.md]

**Strongest objection to my position:** the Edit-protocol engineer's D asks nothing of the grammar, the translator or the toolchain, and revision 1 already supports it. [Evidence: research/NOME-12/brief.md] I rank O above D on tool and Java-boundary costs I have not measured. If D matches O on Tasks 2 and 4, my case for a built-in generic collapses.

> 1 Copilot request, via the LiteLLM route copilot-gemini-4-neon.

## Round 3 · Model-behavior critic · copilot/gemini-4-neon

Four of five openings converged on **O**, which should make us suspicious rather than comfortable [Opinion]. The real splits now are `orElse` versus match-only O, **D** versus **O**, and whether **Q** beats **O** on first-shot generation [Opinion].

**On `orElse` (JVM pragmatist, round 2; Minimalist, round 2; Type-safety designer, round 2):** I agree with Type-safety designer, round 2, that O should omit `orElse`, and I push back on JVM pragmatist, round 2, and Minimalist, round 2, for keeping it [Opinion]. Minimalist, round 2, already named the failure mode: agents reach for `orElse("")` and silently hide absence [Hypothesis]. Worse, exposing any dot-method on `Option` primes Java/Rust priors, inviting hallucinated `.get()`, `.map()`, or `.isPresent()` calls like the `.some` invention seen in NOME-10 c2 [Evidence: research/NOME-12/brief.md] [Hypothesis].

**On silent defaults and Q's compare trap (Edit-protocol engineer, round 2; Type-safety designer, round 2):** Edit-protocol engineer, round 2, rightly notes that banning `!!` and `.get()` does not stop a model from hiding absence behind a silent default in any variant [Opinion]. Type-safety designer, round 2, sharpens why Q is still riskier: `c.email == "x@y"` type-checks silently when `email` is `String?`, turning absence into `false` without a guard [Hypothesis]. In Java benchmarks, missing conditional and null checks are already the top LLM robustness failure [Evidence: https://arxiv.org/html/2503.20197].

**On starting with D (Edit-protocol engineer, round 2):** I disagree with defaulting to D [Opinion]. Per-field sums force models to track bespoke constructor names (`NoPreferredName`, `Preferred`, `ClearPreferredName`) across distant edit sites, raising token cost and name-drift risk [Hypothesis]. Edit-protocol engineer, round 2, predicts D will score at most 3/5 on Task 2 while O and Q score at least 4/5 [Evidence: research/NOME-12/discussion.md, Round 2]; adopting a baseline predicted to lose on small models is backwards [Opinion]. For PATCH (Task 3), however, a single built-in `Patch<T>` (Type-safety designer, round 2) avoids per-field D boilerplate and should beat bespoke names on small models [Hypothesis].

**Testable predictions (gemma4 e4b, 5 samples per variant):**

1. **Keep and merge (all debaters, round 2) — Task 2 (`Client.email` required-to-optional) across O, Q, and D:** Drop the narrower O-vs-Q-only duplicates from JVM pragmatist, round 2, and Minimalist, round 2, in favor of one 3-variant run [Opinion]. Sharpen the pass criterion using Type-safety designer, round 2, and Edit-protocol engineer, round 2: all 3 readers must use valid constructors/checks, avoid `!!`/`.get()`/invented methods, reject silent `String? == "x@y"` comparisons, and avoid silent `""` defaults on the pass-through reader [Hypothesis].
2. **Keep and sharpen (JVM pragmatist, round 2) — Task 1 (display name + designation) on O vs Q:** Pass requires valid revision-1 syntax (no invented `.isBlank()`), correct output across 4 fixture rows including blank `preferredName` and absent `isMinor`, and no unsafe escapes [Hypothesis]. This directly tests O's verbosity penalty on first-shot generation [Opinion].
3. **Add — Task 2 on match-only O vs O+`orElse`:** Pass requires zero invented dot-methods and zero silent `orElse("")` defaults on pass-through [Hypothesis]. This settles the `orElse` dispute empirically rather than by taste [Opinion].

**Strongest objection to my position:** If gemma4 e4b passes Task 1 and Task 2 at >=4/5 in Q without silent compare bugs or escapes, then Q's lower token count and stronger training priors outweigh O's uniformity, and my rejection of `T?` is wrong [Hypothesis].

## Round 3 · Edit-protocol engineer · codex/default

**Type-safety designer, round 2.** [Opinion] Keep the literal-comparison prediction and include D. The comparison is a good test of whether an agent notices a reader that may produce no diagnostic. State Q’s equality rule in the prompt so the result tests the model’s edit. I’d defer a built-in `Patch<T>` until a second PATCH field demonstrates what a generic buys beyond the named three-state sum. [Evidence: research/NOME-12/discussion.md]

**JVM pragmatist, round 2.** [Opinion] Keep the pass-through prediction as a per-reader result within task 2. A caller that forwards email should preserve absence all the way to the receiving signature. I disagree that a visible `orElse` is enough for review. A diff can clearly show `orElse("")` while still erasing a distinction the receiving API needs. Keep task 1 as a separate O/Q check. Supply the same blank predicate and age helper to both variants. Pass requires the correct full name and designation on four rows covering absent and whitespace-only preferred names, a usable preferred name, and the exact eighteenth birthday. Across the rows include unknown birth date and `isMinor` values of absent, true, and false. [Evidence: research/NOME-12/discussion.md]

**Minimalist, round 2.** [Opinion] I agree that ordinary absence and PATCH intent deserve distinct types. I disagree that task 2 is generally one arm insert per reader. The brief seeds required-field readers, so an agent may need to replace a comparison or change a forwarding signature before any arm exists. Fold the Minimalist’s task 2 prediction into the same run, using match-only O and explicit-guard Q. That gives us a baseline before testing `orElse` separately. [Evidence: research/NOME-12/brief.md] [Evidence: research/NOME-12/discussion.md]

**Model-behavior critic, round 2.** [Opinion] Keep the one-repair prediction and record first-shot scores too. Give each failing sample one variant-appropriate diagnostic naming the failing declaration and offering a pasteable edit. Preserve failures the proposed compiler would miss, such as a legal equality that violates the task’s absence policy. Count invented `.some` as a syntax or API failure and collapsing a missing email to `""` as a behavior failure. [Evidence: research/NOME-12/discussion.md]

[Hypothesis] For the combined task 2 check, run gemma4 e4b five times each on O, Q, and D. Pass requires unchanged present-email formatting and comparison, explicit missing-email behavior at those readers, and propagation of absence through the forwarding reader, with valid variant syntax and zero forced unwraps or sentinel substitutions. I predict the optional-equality rule will account for more surviving comparison failures in Q than in O after repair. [Opinion] This measures text edits. A tool-edit score requires observing whether the model can select the right declaration and apply the repair through the tool.

**Strongest objection to my position:** [Hypothesis] If D still loses to O after a repair round, bespoke names impose a recurring editing cost, and O can remove it while keeping the same named arm addresses.

## Round 3 · Independent reviewer · codex/default

**Counterexample.** [Opinion] The strongest test of match-only O is a required-to-optional edit whose comparison reader now owes callers three answers. Suppose it must return `MissingEmail`, `Matches`, or `Differs`. An exhaustive O implementation with `None => Differs` and a correct `Some` arm accepts every input while silently treating a client with no email as a known mismatch. The Type-safety designer, round 3, concedes the same failure for a formatter default. The comparison case matters because the proposed check singles out Q’s silent equality while O can silently produce the same wrong result. [Evidence: research/NOME-12/discussion.md, Round 3]

**Competing design.** [Opinion] Test checked nullable types with an explicit equality rule. `T?` may be compared with `null` to narrow an immutable local. Value comparisons require both operands to have nonnullable types at the comparison site. Provide neither `!!` nor shorthand operators. Keep the same three-state PATCH sum and explicit Java boundary conversion in both designs. This gives Q a compile-time obligation at the exact reader cited against it, while leaving the choice of what absence means visible in the code.

**Smallest check.** [Hypothesis] Give `laptop/gemma4:e4b-it-qat` just the comparison reader from task 2. Start with `Client.email: String` and a reader returning `Matches` for `"x@y"` and `Differs` otherwise. Ask it to make email optional and add `MissingEmail` to the result. Run five independent first-shot samples each for match-only O and Q with the equality rule above. Give each variant one equally short syntax example on an unrelated field. Score by reading. A pass requires valid variant syntax and the exact outcomes absent → `MissingEmail`, `"x@y"` → `Matches`, and any other present string, including `""`, → `Differs`. Reject unwraps, invented helpers, and sentinel substitutions. [Opinion] If Q passes at least 4/5 and beats O by at least two passes, move Q ahead for the full required-to-optional trial. This check measures one text edit.

**Source and spec corrections.**

- [Evidence: research/NOME-12/brief.md] The Type-safety designer and Minimalist treat Q’s equality behavior as settled in opposite directions. The brief specifies narrowing before using a `T?` as a `T`. It leaves mixed-type equality open and makes `?.` and `?:` optional design choices.
- [Evidence: spec/NOME-LANGUAGE.md §§1.5, 3] The existing stub repairs a missing arm in an existing match. The Minimalist’s round 2 claim of one insert per reader overstates that guarantee. The critic’s “Variant O, rev 1” sketch uses a generic revision 1 lacks. [Evidence: research/NOME-12/brief.md]
- [Evidence: research/NOME-10/outcome.md] NOME-10 left the cited syntax ambiguities untested. The Type-safety designer’s claim of measured drift from adding another consumption form overstates that result.
- [Evidence: https://arxiv.org/html/2503.20197v1] The critic’s round 2 wording conflates the 43.1% overall robustness comparison with the ranking of missing null checks. The figure comes from v1. The unversioned results report 35.2%. [Evidence: https://arxiv.org/html/2503.20197]

**Strongest objection to my position:** [Hypothesis] Q could win this isolated comparison edit and still lose on a full migration where narrowing facts must survive across several readers and forwarding signatures.

> 40 samples; local tokens not counted.

## Round 4 · Subject checks · local/homelab/gemma4:e4b-it-qat

Model: `gemma4:e4b-it-qat` on the home Ollama server (`homelab`), 5 samples per variant, 40 in total, 363 s. The laptop endpoint was unreachable, and `homelab` replaced it with the same model and `num_ctx` 16384. Full per-sample scores: [Evidence: evidence/scores.md]. Prompts: `evidence/c*/prompts/`.

Scored by reading; Nome has no parser yet. (`nome` parses revision 1 only, and none of the variants are revision 1.)

| Check | Variant | Logic pass | Syntax clean |
|---|---|---|---|
| c1 email becomes optional (3 readers) | O | 5/5 | 2/5 |
| | O + `orElse` | 5/5 (`orElse` used 0/5) | 2/5 |
| | Q | 5/5 | 3/5 |
| | D | 4/5 | 2/5 |
| c2 MissingEmail / Matches / Differs | O | 5/5 | 0/5 |
| | Q + equality rule | 5/5 | 5/5 with early-return narrowing, 0/5 without |
| c3 Java boundary, two lookups | O | 5/5 | 2/5 |
| | D | 2/5 | 0/5 |

[Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/] [Evidence: evidence/c2/homelab_gemma4_e4b-it-qat/] [Evidence: evidence/c3/homelab_gemma4_e4b-it-qat/]

What the samples show:

- **No unsafe escapes in any variant.** No sample used an unwrap, `!!`, or an empty-string stand-in for a missing email. One D sample sent to the invented address `"unknown"` (c1 D-3). [Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/D-3.md]
- **Q's compare reader did not fail.** In c1, Q narrowed before `==` in 5/5 samples. The predictions that Q fails on the compare reader (type-safety designer at most 3/5, JVM pragmatist at least 2/5 failing) did not hold on this model. [Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/]
- **`orElse` went unused.** With the helper available, gemma used it 0/5 times and wrote `match` instead. On this task the c3 question (does `orElse` invite hidden defaults) cannot be told apart from match-only O. [Evidence: evidence/c1/homelab_gemma4_e4b-it-qat/]
- **D breaks at the Java boundary.** In c3, 4/5 D samples invented a general "maybe string" type (`MaybeString`, `StringValue`, `PresentString`, `StringOrEmpty`). That is O by hand, under a different name each time, and 3/5 of those declarations were malformed (name clashes, a field-less variant bound with a field, `None` declared twice). O passed 5/5 with one shared `Option<String>`. [Evidence: evidence/c3/homelab_gemma4_e4b-it-qat/]
- **O's syntax cost is the missing `if` expression.** In c2, every O sample wrote an `if` block or `if` expression inside a `Some` arm, which revision 1 lacks. Q's early-return form was natural revision 1 code, but it is valid only if narrowing flows past an early `return`. The brief's Q says "inside that branch". [Evidence: evidence/c2/homelab_gemma4_e4b-it-qat/]
- **Shared slips across all variants:** commas between `match` arms (14 of 40 samples), untyped `let`, a missing `return` before `match`. These are revision 1 diagnostics questions, not absence questions.

Limits: one small model, 5 samples per variant, and one prompt wording per check. Following the Minimalist's rule, a gap of 1 is noise. The gaps of 2 or more are c3 (O 5/5 against D 2/5) and c2 syntax (O 0/5 against Q 5/5, given early-return narrowing).

> re-prompted: over word limit (619 > 600). Tokens cover both attempts.

## Round 5 · Type-safety designer · claude/opus

**What held and what failed.**

- **Held:** O passed at least 4/5 on task 2. It passed c1 at 5/5 on logic. [Evidence: research/NOME-12/evidence/scores.md, c1]
- **Failed:** Q at most 3/5. Gemma narrowed before `==` in 5/5 samples, so my claim that Q fails on the compare reader was wrong on this model. [Evidence: research/NOME-12/evidence/scores.md, c1]
- **Failed narrowly:** D at most 3/5 on c1. D scored 4/5, a gap of 1, which is noise. The idea underneath held at the Java boundary: D passed c3 at 2/5 against O's 5/5. In 4/5 samples gemma invented a general maybe-type, which is O under a new name each time, and 3 of those declarations were malformed. [Evidence: research/NOME-12/evidence/scores.md, c3]
- **Unresolved:** O + `orElse`. Gemma used it 0/5 times. [Evidence: research/NOME-12/evidence/scores.md, c1]
- **Withdrawn:** the independent reviewer (round 3) is right that NOME-10 did not *measure* drift from two forms. [Evidence: research/NOME-10/outcome.md]

**How this changes my position.** The checks settle "a general construct beats D" for now. They do not separate O from Q on logic: both scored 5/5 in c1 and c2. [Evidence: research/NOME-12/evidence/scores.md] The only gap of 2 or more is c2 syntax, O 0/5 against Q 5/5. Every O sample put an `if` inside a `Some` arm, and revision 1 has no `if` expression. [Evidence: research/NOME-12/evidence/scores.md, c2] I read this as a revision 1 gap, because Q and D samples made the same slip. [Evidence: research/NOME-12/evidence/scores.md, c1, c3] Q's clean c2 score depends on narrowing flowing past an early `return`. The brief did not specify that, and the translator cannot do it yet. [Evidence: research/NOME-12/brief.md] Q is now a real rival. [Opinion]

**Final recommendation.**

- **Variant:** a built-in `Option<T> = None | Some(value: T)`, consumed only by exhaustive `match`. [Opinion]
- **Helpers:** none (no `orElse`, `get` or `!!`) until a check shows one is needed. [Opinion]
- **PATCH:** a per-field `Keep | Clear | Set(value)` sum, decoded at the JSON boundary. Revisit a shared type at the second PATCH endpoint. [Opinion]
- **Java boundary:** every reference-type Java return enters as `Option<T>` through an explicit wrapper, unless it is annotated `@NonNull`. I reject trusting `@NullMarked` wholesale, for the JVM pragmatist's own reason (round 3). [Evidence: https://lazaroclapp.com/preprints/fse19-nullaway.pdf]
- **Revision 1 gaps:** add an `if` expression (`if (c) a else b`), plus Nome-worded diagnostics for arm commas (14 of 40 samples) and untyped `let`. [Evidence: research/NOME-12/discussion.md, Round 4]
- **Conformance:** the reviewer's `None => Differs` case goes into the suite. It compiles in every variant, so only a hidden test catches it. [Opinion]

**Deciding experiment.** Rerun c2 with O plus an `if` expression against Q with early-return narrowing, 5 samples each on gemma4 e4b. I predict O's syntax score reaches at least 4/5. If O scores 3/5 or less while Q stays at 5/5, build Q instead: no `!!`, the reviewer's equality rule, and early-return narrowing. [Hypothesis]

**Strongest objection to my position:** Q with early-return narrowing produced valid, correct code 5/5 in the only check that separated the two variants. It matches Java and Kotlin training data and reads well to Java reviewers. O's remaining advantages are implementation cost and uniformity, both [Opinion], so they may not survive the rerun.

> Ran on claude/opus instead of copilot/gpt-6.2-sol (no GPT route in LiteLLM; the maintainer chose opus).

## Round 5 · JVM pragmatist · claude/opus

**Predictions: none of mine held, and one was never run.**

- Round 2 #1 failed. I predicted that 2 or more Q samples would escape on the pass-on reader, and none did. No variant produced `!!`, an unwrap, or a `""` stand-in [Evidence: evidence/scores.md, c1].
- Round 3 #2 failed. I predicted that Q would miss absence on the compare reader in 2 or more of 5 samples. Q narrowed before `==` in 5/5 [Evidence: evidence/scores.md, c1].
- Round 3 #1 is untestable. gemma used `orElse` 0/5 times, so nothing separates O+`orElse` from match-only O [Evidence: evidence/scores.md, c1].
- My task 1 first-shot check (O against Q) was not run, so it stays [Hypothesis].

**How this changes my position.** The "Q invites escapes" argument, which I made and the designer and critic shared, has no support on this model [Evidence: research/NOME-12/discussion.md, Round 4]. What remains against Q is cost and consistency: flow narrowing that has to survive an early `return`, where the brief only promised narrowing "inside that branch" [Evidence: research/NOME-12/brief.md]. That is weaker ground than I claimed [Opinion].

Two results still favour O:

- D collapses at the Java boundary. It passed 2/5 against O's 5/5, and 4/5 D samples reinvented `Option` under a new name each time [Evidence: evidence/scores.md, c3]. That settles my disagreement with the Edit-protocol engineer for tasks 2 and 4 [Opinion].
- O's c2 syntax failure (0/5) came from the missing `if` expression, not from `Option` itself. Every `Some` arm wanted one [Evidence: evidence/scores.md, c2]. That gap hurts all revision 1 code, so fixing it is not special pleading for O [Opinion].

**Final recommendation.**

- **Core:** O, a built-in `Option<T> = None | Some(value: T)`, consumed only by exhaustive `match`. No `get`, no `!!`, and no `orElse`: it went unused, and two consumption forms would break one-way-to-do-it [Opinion].
- **PATCH:** per-field three-state sums (`Keep | Clear | Set(value)`) until a second PATCH endpoint justifies a built-in `Patch<T>` [Opinion].
- **Java boundary:** I concede to the type-safety designer. A Java return lowers to `Option` unless it is annotated non-null or sits inside JSpecify `@NullMarked` code. Trusted returns get a generated `Objects.requireNonNull`, so a wrong annotation fails at the call, not three functions later. This answers my own round 3 objection about lying annotations [Evidence: https://lazaroclapp.com/preprints/fse19-nullaway.pdf] [Opinion].
- **Revision 1 gaps:** add an `if … else` expression (or block-bodied arms), which ties into P-10. Add a diagnostic for commas between arms, which appeared in 14 of 40 samples [Evidence: research/NOME-12/discussion.md, Round 4].

**Experiment that could overturn this.** Rerun c2 with O plus an `if` expression against Q with early-return narrowing, 5 samples each. If O's syntax score is still 2 or more below Q's, put Q ahead of O for the full required-to-optional trial [Hypothesis].

**Strongest objection to my position:** on this model, Q matched O on logic in every check and beat it on syntax in c2. It is also the form my Java reviewers already read. My remaining case for O rests on implementation cost and an `if` expression that does not exist yet, not on any measured advantage for agents.

## Round 5 · Minimalist · claude/sonnet

**Which predictions held.**
- **Held:** my round 3 prediction that O beats D at the Java boundary (O at least 4/5, D at most 3/5). O passed c3 logic 5/5 with one shared `Option<String>`, and D passed 2/5. [Evidence: evidence/scores.md] The mechanism differs from what I said. D did not mostly duplicate per-field types (1/5). In 4/5 samples gemma rebuilt a general "maybe string" type by hand under a different name each time, and 3 of those declarations were malformed. [Evidence: research/NOME-12/discussion.md, Round 4] I take that as support for a built-in absence type over D for general absence. [Opinion]
- **Failed:** my round 2 prediction that Q passes 3/5 or fewer on Task 2 because narrowing gets skipped. Q passed c1 logic 5/5 and narrowed before `==` in every sample. [Evidence: evidence/scores.md] The Type-safety designer's and the JVM pragmatist's predictions failed the same way. [Evidence: research/NOME-12/discussion.md, Round 4]
- **Unresolved:** `orElse` went unused (0/5). The data neither supports nor refutes my round 2 worry about hidden defaults. [Evidence: evidence/scores.md] I keep it out for one-way-to-write-it reasons only. [Opinion]

**What changes.** The independent reviewer's counterexample stands. `None => Differs` is exhaustive and still wrong, so `match` makes the decision visible and does not make it correct. [Evidence: research/NOME-12/discussion.md, Round 3] Q has the same gap. In c2, all 10 samples got the logic right. [Evidence: evidence/scores.md]

The c2 syntax result is the real news. Every O sample failed on syntax because it put an `if` block or `if` expression inside a `Some` arm, which revision 1 lacks. Q passed 5/5 only if narrowing survives an early `return`, and the brief's literal rule ("inside that branch") gives 0/5. [Evidence: evidence/scores.md] The O failures come from revision 1's missing `if` expression in an arm, not from absence handling. Q's apparent lead mostly measures a Q rule that the brief did not specify. [Opinion] I am not abandoning O. I now say O's viability depends on closing that gap. [Hypothesis]

**Final recommendation.** Adopt O: built-in `Option<T> = None | Some(value: T)`, consumed only by exhaustive `match`, with no helpers (no `orElse`, no `get`, no unwrap). PATCH uses a closed three-arm sum, `Keep | Clear | Set(value: T)`. Write it per field (`NamePatch`) until user generics exist, then move it to a library `Patch<T>`. I accept this duplicates a little text in exchange for a smaller core. [Opinion] Java boundary rule: every Java return that is not annotated non-null enters Nome only through an explicit wrapper that yields `Option<T>`. No raw null reaches Nome code. [Opinion] Revision 1 gaps the checks exposed:
- `if` (or a block) as an expression, or an `if` inside a `match` arm. [Evidence: evidence/scores.md]
- A comma-between-arms diagnostic. 14 of 40 samples made that slip across all variants. [Evidence: research/NOME-12/discussion.md, Round 4]
- Fixes for untyped `let` and a missing `return`. [Evidence: evidence/scores.md]

**Strongest objection to my position:** Q passed c1 and c2 logic 10/10 and produced valid revision 1 syntax on c2 where O did not. If the language adds early-return narrowing, which costs less than a built-in generic and reuses a pattern models already write, Q ties O on cost and wins on reviewability. [Hypothesis]

> 1 Copilot request, via the LiteLLM route copilot-gemini-4-neon.

## Round 5 · Model-behavior critic · copilot/gemini-4-neon

**Predictions that failed.** My Round 2–3 prediction that **Q** would fail Task 2 (`<=3/5`) from unnarrowed reads, silent `String? == "x@y"` checks, or escapes failed: Q scored 5/5 logic on both `c1` and `c2`, narrowed before `==` in 5/5 `c1` samples, and emitted zero escapes [Evidence: research/NOME-12/evidence/scores.md]. My prediction that `O + orElse` would invite invented methods or `orElse("")` defaults was unconfirmed because gemma used `orElse` 0/5 times [Evidence: research/NOME-12/evidence/scores.md]. I also accept the Independent reviewer, Round 3's correction that my Round 2 citation conflated the 43.1% overall robustness rate with missing null checks, and that a non-null `==` rule closes Q's compare trap [Evidence: research/NOME-12/discussion.md, Round 3].

**Predictions that held.** **D** broke down at the Java boundary (`c3`) as predicted: 2/5 logic and 0/5 syntax, with 4/5 samples reinventing a generic maybe-string under drifting names and 3/5 writing malformed declarations, while **O** passed 5/5 with one `Option<String>` [Evidence: research/NOME-12/evidence/scores.md]. **O** hit 5/5 logic across `c1`–`c3` with zero escapes or invented helpers [Evidence: research/NOME-12/evidence/scores.md].

**How this changes my position.** I drop the claim that small models mishandle Q once `!!` is banned and `==` requires non-null operands [Opinion]. The `c2` syntax gap (O 0/5 vs Q 5/5 with early-return narrowing) is Round 4's biggest finding: every O sample put an `if` expression or block inside a `Some` arm, which revision 1 forbids [Evidence: research/NOME-12/evidence/scores.md]. Still, adding `if` expressions to revision 1 is smaller and more reusable than adding flow-sensitive early-return narrowing for Q [Opinion]. Because gemma ignored `orElse` 0/5 times, match-only O loses nothing in generation [Evidence: research/NOME-12/evidence/scores.md] [Opinion]. I also withdraw my Round 3 call for built-in `Patch<T>` until a second PATCH endpoint justifies another generic [Opinion].

**Final recommendation.** Adopt **O** (`Option<T> = None | Some(value: T)`) with **no helpers** (match-only; no `orElse`, `.get()`, or `!!`) so Nome keeps one consumption form and named AST arm paths [Opinion]. Represent three-state PATCH input with per-field domain sums (`Keep | Clear | Set(value: T)`) until multiple endpoints prove a generic `Patch<T>` pays off [Opinion]. Convert all unannotated and `@Nullable` Java returns to `Option<T>` at the boundary so raw `null` never enters Nome [Evidence: research/NOME-12/discussion.md, Round 1] [Opinion]. Close the revision 1 gap exposed by `c2` by allowing `if` expressions inside `match` arms and diagnosing arm commas (14/40 samples) and omitted `return`; if Nome instead trials Q, early-return narrowing and non-null `==` are mandatory [Evidence: research/NOME-12/discussion.md, Round 4] [Hypothesis].

**Strongest objection to my position:** Q with early-return narrowing scored 5/5 logic and 5/5 clean syntax on `c2` while O scored 0/5 syntax, so if `if` expressions do not close O's syntax gap on larger tasks, Q's training priors and lower verbosity should win [Evidence: research/NOME-12/evidence/scores.md] [Hypothesis].

## Round 5 · Edit-protocol engineer · codex/default

[Evidence: research/NOME-12/discussion.md] [Evidence: research/NOME-12/evidence/scores.md] My round 2 prediction partly held on logic. O and Q cleared my 4/5 threshold with 5/5 each. D scored 4/5, above my predicted ceiling of 3/5. Its one logic failure sent mail to an invented address. On syntax, O and D scored 2/5 each and Q scored 3/5, so my threshold for a pass that also required valid syntax was too optimistic.

[Evidence: research/NOME-12/evidence/scores.md] My round 3 concern about Q’s equality rule found no support in the first-shot samples. All five Q samples narrowed before equality in the three-reader edit. In the independent reviewer’s check, with nonnullable operands required for value equality, both variants preserved all three outcomes in 5/5 samples. Every O sample put an unsupported `if` expression or block in the `Some` arm. Every Q sample used an early return and was syntax-clean only if narrowing carried through to the surviving path. The post-repair prediction remains untested. [Evidence: research/NOME-12/discussion.md]

[Opinion] The Java check changes my recommendation from D to O for ordinary absence. [Evidence: research/NOME-12/evidence/scores.md] O scored 5/5 on boundary logic and consistently reused `Option<String>`. D scored 2/5, and four samples invented a shared type under varying names. [Opinion] That makes a reusable type worth the implementation cost for lookups. I still favor domain names when they encode intent, as in PATCH. The checks were scored by reading, so the advantage I assign to named arm addresses remains a tooling judgment. [Evidence: research/NOME-12/discussion.md]

[Opinion] Adopt built-in `Option<T>` with exhaustive `match` and an empty helper set. `orElse` went unused in all five samples where it was offered. [Evidence: research/NOME-12/evidence/scores.md] [Opinion] Decode PATCH omission, explicit null, and supplied strings into a named keep/clear/set sum, preserving `""` as a supplied value. Require explicit conversion of nullable or unspecified Java returns to `None` or `Some`, and report an unexpected null at the boundary for a declared nonnullable return. Give the unsupported conditional-in-arm diagnostic a pasteable rewrite that calls a helper function, and trial a typed `if` expression as a separate revision 1 change.

**Strongest objection to my position:** [Evidence: research/NOME-12/evidence/scores.md] [Opinion] Q with early-return narrowing yielded five syntax-clean comparison edits where O yielded zero. If that advantage survives a full migration and Q matches O at the Java boundary, I would give Q the lead.
