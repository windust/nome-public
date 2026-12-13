package nome.translate;

import java.util.List;
import java.util.stream.Collectors;
import nome.ast.Diagnostic;

/** Sketch 0 rules the translator enforces itself (e.g. {@code String + Int}), at Nome lines. */
public final class TranslateException extends RuntimeException {

    private final List<Diagnostic> diagnostics;

    public TranslateException(List<Diagnostic> diagnostics) {
        super(diagnostics.stream()
                .map(d -> d.line() + ":" + d.column() + ": " + d.message())
                .collect(Collectors.joining("; ")));
        this.diagnostics = List.copyOf(diagnostics);
    }

    public List<Diagnostic> diagnostics() {
        return diagnostics;
    }
}
