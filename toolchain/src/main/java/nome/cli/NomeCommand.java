package nome.cli;

import javax.tools.ToolProvider;
import nome.compile.InMemoryCompiler;
import nome.grammar.Grammars;
import nome.translate.Translator;
import picocli.CommandLine;
import picocli.CommandLine.Command;
import picocli.CommandLine.Model.CommandSpec;
import picocli.CommandLine.Spec;

/** Entry point of the {@code nome} CLI. Without a subcommand it prints usage. */
@Command(name = "nome", mixinStandardHelpOptions = true, version = "nome 0.1.0",
        description = "Translates Nome to Java, compiles it, and grades Exercism solutions.")
public final class NomeCommand implements Runnable {

    // picocli injects the command's own model here, so run() can print usage.
    @Spec
    private CommandSpec spec;

    @Override
    public void run() {
        spec.commandLine().usage(spec.commandLine().getOut());
    }

    /**
     * Wires the command tree. Subcommands are added here rather than through
     * {@code @Command(subcommands = ...)} because they receive their collaborators in their
     * constructors, which picocli's annotation route cannot do.
     */
    public static CommandLine commandLine(Grammars grammars, Translator translator, InMemoryCompiler compiler) {
        return new CommandLine(new NomeCommand())
                .addSubcommand(new TranslateCommand(grammars, translator))
                .addSubcommand(new BuildCommand(grammars, translator, compiler))
                .addSubcommand(new CommandLine(new ExercismCommand())
                        .addSubcommand(new ExercismCommand.Run(grammars, translator, compiler)))
                // Unreadable files and unknown grammars: one line on stderr, not a stack trace.
                .setExecutionExceptionHandler((e, commandLine, parseResult) -> {
                    commandLine.getErr().println("nome: " + e.getClass().getSimpleName() + ": " + e.getMessage());
                    return 1;
                });
    }

    public static void main(String[] args) {
        InMemoryCompiler compiler = new InMemoryCompiler(ToolProvider.getSystemJavaCompiler());
        System.exit(commandLine(Grammars.builtIn(), new Translator(), compiler).execute(args));
    }
}
