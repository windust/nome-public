package nome.grammar;

import java.util.List;
import java.util.Optional;
import nome.ast.Diagnostic;
import nome.ast.Module;

/** The outcome of parsing: a module when there are no errors, otherwise the syntax errors. */
public record ParseResult(Optional<Module> module, List<Diagnostic> errors) {

    public ParseResult {
        errors = List.copyOf(errors);
    }

    public static ParseResult success(Module module) {
        return new ParseResult(Optional.of(module), List.of());
    }

    public static ParseResult failure(List<Diagnostic> errors) {
        return new ParseResult(Optional.empty(), errors);
    }
}
