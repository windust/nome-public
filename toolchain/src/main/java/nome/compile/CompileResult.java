package nome.compile;

import java.util.List;
import java.util.Map;
import nome.ast.Diagnostic;

/** Class bytes by binary class name (e.g. {@code Geo$Point}), and the compile errors. */
public record CompileResult(boolean success, Map<String, byte[]> classes, List<Diagnostic> diagnostics) {

    public CompileResult {
        classes = Map.copyOf(classes);
        diagnostics = List.copyOf(diagnostics);
    }
}
