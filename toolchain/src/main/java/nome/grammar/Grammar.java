package nome.grammar;

/**
 * A Nome syntax variant. Each variant parses its own syntax into the shared AST in
 * {@code nome.ast}; everything after parsing is variant-agnostic.
 */
public interface Grammar {

    String name();

    ParseResult parse(SourceFile file);
}
