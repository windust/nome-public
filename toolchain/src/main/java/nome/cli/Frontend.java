package nome.cli;

import java.io.IOException;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Optional;
import nome.ast.Diagnostic;
import nome.grammar.Grammar;
import nome.grammar.ParseResult;
import nome.grammar.SourceFile;
import nome.translate.TranslateException;
import nome.translate.Translation;
import nome.translate.Translator;

/** The steps {@code translate} and {@code build} share: read, parse, translate, report errors. */
final class Frontend {

    /** A translation, or the errors that prevented it. */
    record Outcome(Optional<Translation> translation, List<Diagnostic> errors) {
        Outcome {
            errors = List.copyOf(errors);
        }
    }

    private Frontend() {
    }

    static SourceFile read(Path path, String displayName) throws IOException {
        return new SourceFile(displayName, Files.readString(path));
    }

    static Outcome translate(Grammar grammar, Translator translator, SourceFile file) {
        ParseResult parsed = grammar.parse(file);
        if (parsed.module().isEmpty()) {
            return new Outcome(Optional.empty(), parsed.errors());
        }
        try {
            return new Outcome(Optional.of(translator.translate(parsed.module().get())), List.of());
        } catch (TranslateException e) {
            return new Outcome(Optional.empty(), e.diagnostics());
        }
    }

    /** Prints {@code <file>:<line>:<col>: <message>}, one per line. */
    static void report(PrintWriter err, String fileName, List<Diagnostic> diagnostics) {
        for (Diagnostic d : diagnostics) {
            err.println(fileName + ":" + d.line() + ":" + d.column() + ": " + d.message());
        }
    }
}
