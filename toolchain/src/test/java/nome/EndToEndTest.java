package nome;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import javax.tools.ToolProvider;
import nome.compile.InMemoryCompiler;
import nome.exercism.CaseResult;
import nome.exercism.ExercismRunner;
import nome.exercism.RunResult;
import nome.grammar.Grammars;
import nome.translate.Translator;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

/** The NOME-14 guardrail: reference solutions pass, broken ones fail in the right way. */
class EndToEndTest {

    private static final Path SPECS = Path.of("vendor/problem-specifications/exercises");
    private static final Path SOLUTIONS = Path.of("src/test/resources/solutions");
    private static final Duration TIMEOUT = Duration.ofSeconds(5);

    private final ExercismRunner runner = new ExercismRunner(Grammars.builtIn(), new Translator(),
            new InMemoryCompiler(ToolProvider.getSystemJavaCompiler()), SPECS);

    @ParameterizedTest
    @ValueSource(strings = {"hello-world", "reverse-string", "leap", "raindrops",
        "difference-of-squares", "hamming"})
    void referenceSolutionPasses(String exercise) {
        RunResult result = runner.run(exercise, SOLUTIONS.resolve(exercise + ".nome"), "sketch0", TIMEOUT);

        assertEquals("passed", result.status(), result.toString());
        assertTrue(result.cases().size() > 0, result.toString());
        assertTrue(result.cases().stream().allMatch(c -> c.outcome().equals("passed")), result.toString());
    }

    @Test
    void wrongAnswerFails() {
        RunResult result = runner.run("hamming", SOLUTIONS.resolve("broken/hamming-wrong.nome"), "sketch0", TIMEOUT);

        assertEquals("failed", result.status(), result.toString());
        CaseResult failed = result.cases().stream()
                .filter(c -> c.outcome().equals("failed")).findFirst().orElseThrow();
        assertFalse(failed.message() == null || failed.message().isEmpty(), result.toString());
    }

    @Test
    void typeErrorIsCompileErrorAtNomeLine() {
        RunResult result = runner.run("leap", SOLUTIONS.resolve("broken/leap-type-error.nome"), "sketch0", TIMEOUT);

        assertEquals("compile_error", result.status(), result.toString());
        assertEquals(4, result.diagnostics().get(0).line(), result.toString());
    }

    @Test
    void syntaxErrorIsParseError() throws IOException {
        Path solution = SOLUTIONS.resolve("broken/leap-syntax-error.nome");
        int lastLine = Files.readAllLines(solution).size();

        RunResult result = runner.run("leap", solution, "sketch0", TIMEOUT);

        assertEquals("parse_error", result.status(), result.toString());
        assertEquals(lastLine, result.diagnostics().get(0).line(), result.toString());
    }
}
