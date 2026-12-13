package nome.exercism;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.List;
import java.util.Set;
import javax.tools.ToolProvider;
import nome.ast.Diagnostic;
import nome.cli.NomeCommand;
import nome.compile.InMemoryCompiler;
import nome.grammar.Grammars;
import nome.translate.Translator;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import picocli.CommandLine;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

class ExercismRunnerTest {

    private static final Path SPECS = Path.of("vendor/problem-specifications/exercises");

    @TempDir
    Path temp;

    private final Grammars grammars = Grammars.builtIn();
    private final Translator translator = new Translator();
    private final InMemoryCompiler compiler = new InMemoryCompiler(ToolProvider.getSystemJavaCompiler());
    private final ExercismRunner runner = new ExercismRunner(grammars, translator, compiler, SPECS);

    @Test
    void infiniteLoopTimesOut() throws IOException {
        Path solution = Files.writeString(temp.resolve("leap.nome"), """
                module Leap

                fn leapYear(year: Int): Bool {
                  if (year == 1970) { while (true) { } }
                  return year % 4 == 0 && (year % 100 != 0 || year % 400 == 0)
                }
                """);
        long start = System.nanoTime();

        RunResult result = runner.run("leap", solution, "sketch0", Duration.ofSeconds(5));

        Duration elapsed = Duration.ofNanos(System.nanoTime() - start);
        assertTrue(elapsed.compareTo(Duration.ofSeconds(10)) < 0, "took " + elapsed);
        assertEquals("failed", result.status(), result.toString());
        assertEquals(9, result.cases().size(), result.toString());
        List<CaseResult> timedOut = result.cases().stream().filter(c -> c.outcome().equals("timeout")).toList();
        assertEquals(1, timedOut.size(), result.toString());
        assertEquals("year divisible by 2, not divisible by 4 in common year", timedOut.get(0).description());
        assertEquals(8, result.cases().stream().filter(c -> c.outcome().equals("passed")).count(), result.toString());
    }

    @Test
    void unboundExerciseIsUnsupported() throws IOException {
        Path solution = Files.writeString(temp.resolve("two-fer.nome"),
                "module TwoFer\nfn twoFer(name: String): String {\n  return name\n}\n");
        StringWriter out = new StringWriter();
        CommandLine cli = NomeCommand.commandLine(grammars, translator, compiler);
        cli.setOut(new PrintWriter(out, true));
        cli.setErr(new PrintWriter(new StringWriter(), true));

        int exitCode = cli.execute("exercism", "run", "two-fer", solution.toString(), "--specs", SPECS.toString());

        assertEquals(1, exitCode);
        assertEquals("unsupported", JsonMapper.shared().readTree(out.toString()).get("status").asString(),
                out.toString());
    }

    @Test
    void wrongSignatureIsCompileErrorNotJavacErrorInTest() throws IOException {
        Path solution = Files.writeString(temp.resolve("hamming.nome"),
                "module Hamming\n\nfn distance(strand1: Int, strand2: String): Int {\n  return 0\n}\n");

        RunResult result = runner.run("hamming", solution, "sketch0", Duration.ofSeconds(5));

        assertEquals("compile_error", result.status());
        assertEquals(List.of(new Diagnostic(3, 1, "expected distance(String, String): Int")), result.diagnostics());
    }

    @Test
    void passingRunPrintsJsonAndExitsZero() {
        StringWriter out = new StringWriter();
        CommandLine cli = NomeCommand.commandLine(grammars, translator, compiler);
        cli.setOut(new PrintWriter(out, true));

        int exitCode = cli.execute("exercism", "run", "leap", "src/test/resources/solutions/leap.nome",
                "--specs", SPECS.toString());

        assertEquals(0, exitCode, out.toString());
        assertEquals("passed", JsonMapper.shared().readTree(out.toString()).get("status").asString());
    }

    @Test
    void jsonShapeIsStable() {
        RunResult result = new RunResult("hamming", "sketch0", "failed",
                List.of(new CaseResult("u1", "d", "failed", "expected: <1> but was: <2>")),
                List.of(new Diagnostic(4, 3, "m")));

        JsonNode json = JsonMapper.shared().readTree(result.toJson());

        assertEquals(Set.of("exercise", "grammar", "status", "cases", "diagnostics"), Set.copyOf(json.propertyNames()));
        assertEquals(Set.of("uuid", "description", "outcome", "message"),
                Set.copyOf(json.get("cases").get(0).propertyNames()));
        assertEquals(Set.of("line", "column", "message"), Set.copyOf(json.get("diagnostics").get(0).propertyNames()));
    }
}
