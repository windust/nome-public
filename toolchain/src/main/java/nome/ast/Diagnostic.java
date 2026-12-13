package nome.ast;

/** An error reported against a Nome source line. Lines and columns are 1-based. */
public record Diagnostic(int line, int column, String message) {

    public static Diagnostic at(SourceSpan span, String message) {
        return new Diagnostic(span.line(), span.column(), message);
    }
}
