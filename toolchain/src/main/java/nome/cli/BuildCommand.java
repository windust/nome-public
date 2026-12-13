package nome.cli;

import java.io.IOException;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.Callable;
import java.util.stream.Stream;
import nome.compile.CompileResult;
import nome.compile.InMemoryCompiler;
import nome.compile.JavaUnit;
import nome.grammar.Grammar;
import nome.grammar.Grammars;
import nome.grammar.SourceFile;
import nome.translate.Translation;
import nome.translate.Translator;
import picocli.CommandLine.Command;
import picocli.CommandLine.Model.CommandSpec;
import picocli.CommandLine.Option;
import picocli.CommandLine.Parameters;
import picocli.CommandLine.Spec;

/**
 * {@code nome build <src-dir> -o <out-dir>}: translates and compiles every {@code .nome} file
 * under {@code src-dir}. Class files are written only if every file compiles.
 */
@Command(name = "build", mixinStandardHelpOptions = true, description = "Compile Nome files to class files.")
final class BuildCommand implements Callable<Integer> {

    private final Grammars grammars;
    private final Translator translator;
    private final InMemoryCompiler compiler;

    // picocli fills the fields below from the command line before call().
    @Spec
    private CommandSpec spec;

    @Parameters(index = "0", paramLabel = "<src-dir>")
    private Path srcDir;

    @Option(names = {"-o", "--out"}, required = true, paramLabel = "<out-dir>")
    private Path outDir;

    @Option(names = "--grammar", defaultValue = "rev1", description = "Grammar variant (default: ${DEFAULT-VALUE}).")
    private String grammar;

    BuildCommand(Grammars grammars, Translator translator, InMemoryCompiler compiler) {
        this.grammars = grammars;
        this.translator = translator;
        this.compiler = compiler;
    }

    @Override
    public Integer call() throws IOException {
        Grammar variant = grammars.byName(grammar);
        PrintWriter err = spec.commandLine().getErr();
        Map<String, byte[]> classes = new HashMap<>();
        boolean failed = false;
        for (Path path : nomeFiles()) {
            SourceFile source = Frontend.read(path, srcDir.relativize(path).toString());
            Frontend.Outcome outcome = Frontend.translate(variant, translator, source);
            if (outcome.translation().isEmpty()) {
                Frontend.report(err, source.name(), outcome.errors());
                failed = true;
                continue;
            }
            // Each module compiles on its own, so every javac error maps to one Nome file.
            Translation translation = outcome.translation().get();
            CompileResult compiled = compiler.compile(List.of(new JavaUnit(
                    translation.className(), translation.javaSource(), Optional.of(translation.sourceMap()))));
            if (!compiled.success()) {
                Frontend.report(err, source.name(), compiled.diagnostics());
                failed = true;
                continue;
            }
            classes.putAll(compiled.classes());
        }
        err.flush();
        if (failed) {
            return 1;
        }
        writeClasses(classes);
        return 0;
    }

    private List<Path> nomeFiles() throws IOException {
        try (Stream<Path> paths = Files.walk(srcDir)) {
            return paths.filter(p -> p.toString().endsWith(".nome")).sorted().toList();
        }
    }

    private void writeClasses(Map<String, byte[]> classes) throws IOException {
        for (Map.Entry<String, byte[]> entry : classes.entrySet()) {
            Path target = outDir.resolve(entry.getKey().replace('.', '/') + ".class");
            Files.createDirectories(target.getParent());
            Files.write(target, entry.getValue());
        }
    }
}
