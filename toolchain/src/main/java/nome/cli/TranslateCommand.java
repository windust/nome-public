package nome.cli;

import java.io.IOException;
import java.nio.file.Path;
import java.util.concurrent.Callable;
import nome.grammar.Grammars;
import nome.grammar.SourceFile;
import nome.translate.Translator;
import picocli.CommandLine.Command;
import picocli.CommandLine.Model.CommandSpec;
import picocli.CommandLine.Option;
import picocli.CommandLine.Parameters;
import picocli.CommandLine.Spec;

/** {@code nome translate <file.nome>}: prints the generated Java. */
@Command(name = "translate", mixinStandardHelpOptions = true, description = "Print the Java a Nome file becomes.")
final class TranslateCommand implements Callable<Integer> {

    private final Grammars grammars;
    private final Translator translator;

    // picocli fills the fields below from the command line before call().
    @Spec
    private CommandSpec spec;

    @Parameters(index = "0", paramLabel = "<file.nome>")
    private Path file;

    @Option(names = "--grammar", defaultValue = "rev1", description = "Grammar variant (default: ${DEFAULT-VALUE}).")
    private String grammar;

    TranslateCommand(Grammars grammars, Translator translator) {
        this.grammars = grammars;
        this.translator = translator;
    }

    @Override
    public Integer call() throws IOException {
        SourceFile source = Frontend.read(file, file.toString());
        Frontend.Outcome outcome = Frontend.translate(grammars.byName(grammar), translator, source);
        if (outcome.translation().isEmpty()) {
            Frontend.report(spec.commandLine().getErr(), source.name(), outcome.errors());
            return 1;
        }
        spec.commandLine().getOut().print(outcome.translation().get().javaSource());
        spec.commandLine().getOut().flush();
        return 0;
    }
}
