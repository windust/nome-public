package nome.cli;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.Callable;
import nome.compile.InMemoryCompiler;
import nome.exercism.ExercismRunner;
import nome.exercism.RunResult;
import nome.grammar.Grammars;
import nome.translate.Translator;
import picocli.CommandLine.Command;
import picocli.CommandLine.Model.CommandSpec;
import picocli.CommandLine.Option;
import picocli.CommandLine.Parameters;
import picocli.CommandLine.Spec;

/** {@code nome exercism}: a group for Exercism commands. */
@Command(name = "exercism", mixinStandardHelpOptions = true, description = "Grade solutions against Exercism data.")
final class ExercismCommand implements Runnable {

    @Spec
    private CommandSpec spec;

    @Override
    public void run() {
        spec.commandLine().usage(spec.commandLine().getOut());
    }

    /**
     * {@code nome exercism run <exercise> <solution.nome>}: prints the {@link RunResult} as one
     * JSON object on stdout. The exit code is 0 only for {@code passed}.
     */
    @Command(name = "run", mixinStandardHelpOptions = true, description = "Grade one solution; prints JSON.")
    static final class Run implements Callable<Integer> {

        /** Where problem-specifications is looked for when --specs is not given. */
        private static final List<Path> DEFAULT_SPECS = List.of(
                Path.of("vendor/problem-specifications/exercises"),
                Path.of("toolchain/vendor/problem-specifications/exercises"));

        private final Grammars grammars;
        private final Translator translator;
        private final InMemoryCompiler compiler;

        // picocli fills the fields below from the command line before call().
        @Spec
        private CommandSpec spec;

        @Parameters(index = "0", paramLabel = "<exercise>")
        private String exercise;

        @Parameters(index = "1", paramLabel = "<solution.nome>")
        private Path solution;

        @Option(names = "--grammar", defaultValue = "rev1", description = "Grammar variant (default: ${DEFAULT-VALUE}).")
        private String grammar;

        @Option(names = "--timeout-seconds", defaultValue = "5", description = "Per-case limit (default: ${DEFAULT-VALUE}).")
        private long timeoutSeconds;

        @Option(names = "--specs", paramLabel = "<dir>",
                description = "problem-specifications/exercises (default: vendor/... or toolchain/vendor/... "
                        + "under the working directory).")
        private Path specs;

        Run(Grammars grammars, Translator translator, InMemoryCompiler compiler) {
            this.grammars = grammars;
            this.translator = translator;
            this.compiler = compiler;
        }

        @Override
        public Integer call() {
            ExercismRunner runner = new ExercismRunner(grammars, translator, compiler, specsDir());
            RunResult result = runner.run(exercise, solution, grammar, Duration.ofSeconds(timeoutSeconds));
            spec.commandLine().getOut().println(result.toJson());
            spec.commandLine().getOut().flush();
            return result.passed() ? 0 : 1;
        }

        private Path specsDir() {
            if (specs != null) {
                return specs;
            }
            return DEFAULT_SPECS.stream().filter(Files::isDirectory).findFirst().orElse(DEFAULT_SPECS.get(0));
        }
    }
}
