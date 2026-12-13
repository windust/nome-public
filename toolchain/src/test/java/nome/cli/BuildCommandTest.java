package nome.cli;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import javax.tools.ToolProvider;
import nome.compile.InMemoryCompiler;
import nome.grammar.Grammars;
import nome.translate.Translator;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import picocli.CommandLine;

class BuildCommandTest {

    private static final Path SOLUTIONS = Path.of("src/test/resources/solutions");

    @TempDir
    Path temp;

    private final StringWriter out = new StringWriter();
    private final StringWriter err = new StringWriter();
    private CommandLine cli;

    @BeforeEach
    void setUp() {
        cli = NomeCommand.commandLine(Grammars.builtIn(), new Translator(),
                new InMemoryCompiler(ToolProvider.getSystemJavaCompiler()));
        cli.setOut(new PrintWriter(out, true));
        cli.setErr(new PrintWriter(err, true));
    }

    @Test
    void buildWritesClassFiles() throws IOException {
        Path src = Files.createDirectories(temp.resolve("src/nested"));
        Files.copy(SOLUTIONS.resolve("hamming.nome"), src.resolve("hamming.nome"));
        Path outDir = temp.resolve("out");

        int exitCode = cli.execute("build", temp.resolve("src").toString(), "-o", outDir.toString());

        assertEquals(0, exitCode, err.toString());
        assertTrue(Files.exists(outDir.resolve("Hamming.class")));
    }

    @Test
    void buildReportsNomeLineOnError() throws IOException {
        Path src = Files.createDirectories(temp.resolve("src"));
        Files.copy(SOLUTIONS.resolve("hamming.nome"), src.resolve("hamming.nome"));
        Files.copy(SOLUTIONS.resolve("broken/leap-type-error.nome"), src.resolve("leap.nome"));
        Path outDir = temp.resolve("out");

        int exitCode = cli.execute("build", src.toString(), "-o", outDir.toString());

        assertEquals(1, exitCode);
        assertTrue(Pattern.compile("leap\\.nome:4:\\d+: .*").matcher(err.toString()).find(), err.toString());
        assertTrue(isEmptyOrMissing(outDir), "nothing is written on error");
    }

    @Test
    void translatePrintsJava() {
        int exitCode = cli.execute("translate", SOLUTIONS.resolve("hamming.nome").toString());

        assertEquals(0, exitCode, err.toString());
        assertTrue(out.toString().contains("public final class Hamming"), out.toString());
    }

    @Test
    void translateReportsParseErrorWithLineAndColumn() {
        int exitCode = cli.execute("translate", SOLUTIONS.resolve("broken/leap-syntax-error.nome").toString());

        assertEquals(1, exitCode);
        assertTrue(Pattern.compile("leap-syntax-error\\.nome:4:\\d+: .*").matcher(err.toString()).find(),
                err.toString());
    }

    private static boolean isEmptyOrMissing(Path dir) throws IOException {
        if (!Files.exists(dir)) {
            return true;
        }
        try (Stream<Path> files = Files.list(dir)) {
            return files.findAny().isEmpty();
        }
    }
}
