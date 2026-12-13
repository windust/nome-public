package nome.exercism;

import static org.junit.platform.engine.discovery.DiscoverySelectors.selectClass;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import nome.ast.Diagnostic;
import nome.ast.Module;
import nome.compile.ByteClassLoader;
import nome.compile.CompileResult;
import nome.compile.InMemoryCompiler;
import nome.compile.JavaUnit;
import nome.grammar.Grammars;
import nome.grammar.ParseResult;
import nome.grammar.SourceFile;
import nome.translate.TranslateException;
import nome.translate.Translation;
import nome.translate.Translator;
import org.junit.platform.engine.TestExecutionResult;
import org.junit.platform.launcher.Launcher;
import org.junit.platform.launcher.LauncherDiscoveryRequest;
import org.junit.platform.launcher.TestExecutionListener;
import org.junit.platform.launcher.TestIdentifier;
import org.junit.platform.launcher.core.LauncherDiscoveryRequestBuilder;
import org.junit.platform.launcher.core.LauncherFactory;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Grades one Nome solution against an exercise's canonical data. The checks run in order,
 * and the first that fails decides the status: parse, binding present, signature, translate,
 * compile, then the generated JUnit tests, in-process through the JUnit Platform launcher.
 */
public final class ExercismRunner {

    private static final Logger log = LoggerFactory.getLogger(ExercismRunner.class);
    // JUnit's assertTimeoutPreemptively fails with this message when a case runs too long.
    private static final String TIMEOUT_MESSAGE = "execution timed out after";

    private final Grammars grammars;
    private final Translator translator;
    private final InMemoryCompiler compiler;
    private final Path specsDir;

    public ExercismRunner(Grammars grammars, Translator translator, InMemoryCompiler compiler, Path specsDir) {
        this.grammars = grammars;
        this.translator = translator;
        this.compiler = compiler;
        this.specsDir = specsDir;
    }

    public RunResult run(String exercise, Path solution, String grammar, Duration timeout) {
        ParseResult parsed = grammars.byName(grammar).parse(read(solution));
        if (parsed.module().isEmpty()) {
            return RunResult.withoutCases(exercise, grammar, "parse_error", parsed.errors());
        }
        Module module = parsed.module().get();

        Optional<Binding> binding = BindingReader.forExercise(exercise);
        if (binding.isEmpty()) {
            return unsupported(exercise, grammar, "no binding for exercise " + exercise);
        }
        List<Diagnostic> signatureErrors = SignatureCheck.check(module, binding.get());
        if (!signatureErrors.isEmpty()) {
            return RunResult.withoutCases(exercise, grammar, "compile_error", signatureErrors);
        }

        Translation translation;
        try {
            translation = translator.translate(module);
        } catch (TranslateException e) {
            return RunResult.withoutCases(exercise, grammar, "compile_error", e.diagnostics());
        }

        List<CanonicalCase> cases = readCases(exercise).stream().filter(binding.get()::includes).toList();
        JavaUnit tests;
        try {
            tests = TestGenerator.generate(binding.get(), cases, timeout);
        } catch (IllegalArgumentException e) {
            return unsupported(exercise, grammar, e.getMessage());
        }
        if (cases.isEmpty()) {
            return unsupported(exercise, grammar, "no gradable cases for exercise " + exercise);
        }

        JavaUnit solutionUnit = new JavaUnit(translation.className(), translation.javaSource(),
                Optional.of(translation.sourceMap()));
        CompileResult compiled = compiler.compile(List.of(solutionUnit, tests));
        if (!compiled.success()) {
            return RunResult.withoutCases(exercise, grammar, "compile_error", compiled.diagnostics());
        }

        List<CaseResult> results = runTests(compiled, tests.className(), cases);
        boolean allPassed = results.stream().allMatch(r -> r.outcome().equals("passed"));
        return new RunResult(exercise, grammar, allPassed ? "passed" : "failed", results, List.of());
    }

    private static RunResult unsupported(String exercise, String grammar, String reason) {
        // Line 0: the reason concerns the exercise, not a line of the solution.
        return RunResult.withoutCases(exercise, grammar, "unsupported", List.of(new Diagnostic(0, 0, reason)));
    }

    private static SourceFile read(Path solution) {
        try {
            return new SourceFile(solution.getFileName().toString(), Files.readString(solution));
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private List<CanonicalCase> readCases(String exercise) {
        try {
            return CanonicalDataReader.read(specsDir.resolve(exercise));
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    /** Runs the generated test class; returns one result per case, in canonical order. */
    private List<CaseResult> runTests(CompileResult compiled, String testClassName, List<CanonicalCase> cases) {
        Class<?> testClass;
        try {
            testClass = new ByteClassLoader(compiled.classes(), getClass().getClassLoader()).loadClass(testClassName);
        } catch (ClassNotFoundException e) {
            throw new IllegalStateException("generated test class was not compiled: " + testClassName, e);
        }
        log.debug("running {} cases of {}", cases.size(), testClassName);

        Map<String, TestExecutionResult> resultsByUuid = new ConcurrentHashMap<>();
        TestExecutionListener listener = new TestExecutionListener() {
            @Override
            public void executionFinished(TestIdentifier test, TestExecutionResult result) {
                if (test.isTest()) {
                    resultsByUuid.put(test.getDisplayName(), result); // the display name is the uuid
                }
            }
        };
        LauncherDiscoveryRequest request = LauncherDiscoveryRequestBuilder.request()
                .selectors(selectClass(testClass))
                .build();
        Launcher launcher = LauncherFactory.create();
        launcher.execute(request, listener);

        List<CaseResult> results = new ArrayList<>();
        for (CanonicalCase canonicalCase : cases) {
            TestExecutionResult result = resultsByUuid.get(canonicalCase.uuid());
            results.add(toCaseResult(canonicalCase, result));
        }
        return results;
    }

    private static CaseResult toCaseResult(CanonicalCase canonicalCase, TestExecutionResult result) {
        if (result == null) {
            return new CaseResult(canonicalCase.uuid(), canonicalCase.description(), "failed", "case did not run");
        }
        if (result.getStatus() == TestExecutionResult.Status.SUCCESSFUL) {
            return new CaseResult(canonicalCase.uuid(), canonicalCase.description(), "passed", null);
        }
        Throwable failure = result.getThrowable().orElse(null);
        String message = failure == null ? result.getStatus().toString() : describe(failure);
        String outcome = message.contains(TIMEOUT_MESSAGE) ? "timeout" : "failed";
        return new CaseResult(canonicalCase.uuid(), canonicalCase.description(), outcome, message);
    }

    /** Assertion failures carry their own message; anything else is named by its type. */
    private static String describe(Throwable failure) {
        if (failure instanceof AssertionError && failure.getMessage() != null) {
            return failure.getMessage();
        }
        return failure.toString();
    }
}
