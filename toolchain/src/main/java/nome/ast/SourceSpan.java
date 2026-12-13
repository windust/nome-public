package nome.ast;

/** A position in a Nome source file. Lines and columns are 1-based. */
public record SourceSpan(String file, int line, int column) {
}
