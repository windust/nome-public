package nome;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Optional;
import java.util.stream.Stream;
import javax.tools.ToolProvider;
import nome.compile.CompileResult;
import nome.compile.InMemoryCompiler;
import nome.compile.JavaUnit;
import nome.grammar.Grammar;
import nome.grammar.Grammars;
import nome.grammar.ParseResult;
import nome.grammar.SourceFile;
import nome.translate.Translation;
import nome.translate.Translator;
import org.junit.jupiter.api.Test;

/** Every file in spec/examples must parse, translate and compile under the revision in force. */
class SpecExamplesTest {

    private static final Path EXAMPLES = Path.of("../spec/examples");

    private final Grammar grammar = Grammars.builtIn().byName("rev1");
    private final Translator translator = new Translator();
    private final InMemoryCompiler compiler = new InMemoryCompiler(ToolProvider.getSystemJavaCompiler());

    @Test
    void everyExampleParsesTranslatesAndCompiles() throws IOException {
        List<Path> examples;
        try (Stream<Path> files = Files.list(EXAMPLES)) {
            examples = files.filter(p -> p.toString().endsWith(".nome")).sorted().toList();
        }
        assertFalse(examples.isEmpty(), "no examples in " + EXAMPLES.toAbsolutePath());

        for (Path example : examples) {
            String name = example.getFileName().toString();
            ParseResult parsed = grammar.parse(new SourceFile(name, Files.readString(example)));
            assertTrue(parsed.errors().isEmpty(), name + ": " + parsed.errors());

            Translation translation = translator.translate(parsed.module().orElseThrow());
            CompileResult compiled = compiler.compile(List.of(new JavaUnit(
                    translation.className(), translation.javaSource(), Optional.of(translation.sourceMap()))));
            assertTrue(compiled.success(), name + ": " + compiled.diagnostics());
        }
    }
}
