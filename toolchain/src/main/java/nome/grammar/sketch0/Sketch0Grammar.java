package nome.grammar.sketch0;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;
import nome.ast.Diagnostic;
import nome.grammar.Grammar;
import nome.grammar.ParseResult;
import nome.grammar.SourceFile;
import org.antlr.v4.runtime.BaseErrorListener;
import org.antlr.v4.runtime.CharStreams;
import org.antlr.v4.runtime.CommonTokenStream;
import org.antlr.v4.runtime.Parser;
import org.antlr.v4.runtime.ParserRuleContext;
import org.antlr.v4.runtime.RecognitionException;
import org.antlr.v4.runtime.Recognizer;
import org.antlr.v4.runtime.Token;
import org.antlr.v4.runtime.tree.ParseTree;

/**
 * The grammar variants built on {@code Sketch0.g4}: an ANTLR parser plus {@link Sketch0AstBuilder},
 * then the rules of one language revision, checked on the parse tree.
 *
 * <ul>
 *   <li>{@code sketch0}: revision 0. Local types are required, records are built by position, and
 *       the revision 1 forms ({@code type}, {@code match}, named construction, {@code with}) are
 *       rejected. Kept frozen as the NOME-10 baseline.</li>
 *   <li>{@code sketch0-infer}: revision 0 with local types optional (a NOME-10 experiment).</li>
 *   <li>{@code rev1}: revision 1. Local types are required, records and variants are built by field
 *       name, and relational operators do not chain.</li>
 * </ul>
 */
public final class Sketch0Grammar implements Grammar {

    private static final Set<String> RELATIONAL = Set.of("<", "<=", ">", ">=");

    private final String name;
    private final boolean localTypesRequired;
    private final int revision;

    public Sketch0Grammar() {
        this("sketch0", true, 0);
    }

    private Sketch0Grammar(String name, boolean localTypesRequired, int revision) {
        this.name = name;
        this.localTypesRequired = localTypesRequired;
        this.revision = revision;
    }

    /** The {@code sketch0-infer} variant: local types may be omitted. */
    public static Sketch0Grammar withInferredLocals() {
        return new Sketch0Grammar("sketch0-infer", false, 0);
    }

    /** The {@code rev1} variant: revision 1 of the language. */
    public static Sketch0Grammar revision1() {
        return new Sketch0Grammar("rev1", true, 1);
    }

    @Override
    public String name() {
        return name;
    }

    @Override
    public ParseResult parse(SourceFile file) {
        DiagnosticCollector errors = new DiagnosticCollector();
        Sketch0Lexer lexer = new Sketch0Lexer(CharStreams.fromString(file.text(), file.name()));
        lexer.removeErrorListeners(); // the default listener prints to stderr
        lexer.addErrorListener(errors);
        Sketch0Parser parser = new Sketch0Parser(new CommonTokenStream(lexer));
        parser.removeErrorListeners();
        parser.addErrorListener(errors);

        Sketch0Parser.FileContext tree = parser.file();
        boolean syntaxOk = errors.diagnostics.isEmpty();
        if (localTypesRequired) {
            untypedLocals(tree, errors.diagnostics);
        }
        if (syntaxOk) { // the revision checks need a complete tree
            if (revision == 0) {
                revision1Forms(tree, errors.diagnostics);
            } else {
                revision1Rules(tree, constructorFields(tree), errors.diagnostics);
            }
        }
        if (!errors.diagnostics.isEmpty()) {
            return ParseResult.failure(errors.diagnostics);
        }
        return ParseResult.success(new Sketch0AstBuilder(file.name()).module(tree));
    }

    private static void untypedLocals(ParseTree node, List<Diagnostic> diagnostics) {
        if (node instanceof Sketch0Parser.LetStmtContext let && let.type() == null) {
            String local = let.NAME().getText();
            diagnostics.add(new Diagnostic(let.getStart().getLine(), let.getStart().getCharPositionInLine() + 1,
                    let.kind.getText() + " " + local + " needs a type: write " + let.kind.getText() + " " + local
                            + ": <Type> = ..."));
        }
        for (int i = 0; i < node.getChildCount(); i++) {
            untypedLocals(node.getChild(i), diagnostics);
        }
    }

    /** Revision 0 rejects the forms revision 1 added, naming the grammar that has them. */
    private void revision1Forms(ParseTree node, List<Diagnostic> diagnostics) {
        String form = switch (node) {
            case Sketch0Parser.TypeDeclContext ignored -> "a type declaration";
            case Sketch0Parser.MatchContext ignored -> "match";
            case Sketch0Parser.ConstructContext ignored -> "construction by field name";
            case Sketch0Parser.MethodContext m -> m.NAME().getText().equals("with") ? ".with(...)" : null;
            default -> null;
        };
        if (form != null) {
            diagnostics.add(at((ParserRuleContext) node, form + " is revision 1 syntax, which " + name
                    + " does not have (use --grammar rev1)"));
        }
        for (int i = 0; i < node.getChildCount(); i++) {
            revision1Forms(node.getChild(i), diagnostics);
        }
    }

    /** Field names of every record and sum-type variant the file declares, by constructor name. */
    private static Map<String, List<String>> constructorFields(Sketch0Parser.FileContext tree) {
        Map<String, List<String>> fields = new HashMap<>();
        for (Sketch0Parser.DeclContext decl : tree.decl()) {
            if (decl.recordDecl() != null) {
                fields.putIfAbsent(decl.recordDecl().NAME().getText(), fieldNames(decl.recordDecl().params()));
            } else if (decl.typeDecl() != null) {
                decl.typeDecl().variant().forEach(v -> fields.putIfAbsent(v.NAME().getText(), fieldNames(v.params())));
            }
        }
        return fields;
    }

    private static List<String> fieldNames(Sketch0Parser.ParamsContext params) {
        return params == null ? List.of() : params.param().stream().map(p -> p.NAME().getText()).toList();
    }

    /** Revision 1: build records and variants by field name (P-5); relational operators do not chain (P-16). */
    private static void revision1Rules(ParseTree node, Map<String, List<String>> constructors,
            List<Diagnostic> diagnostics) {
        if (node instanceof Sketch0Parser.CallContext call && call.args() != null
                && constructors.containsKey(call.NAME().getText())) {
            String type = call.NAME().getText();
            String named = constructors.get(type).stream().map(f -> f + " = ...").collect(Collectors.joining(", "));
            diagnostics.add(at(call, "build " + type + " by field name: " + type + "(" + named + ")"));
        }
        if (node instanceof Sketch0Parser.BinaryContext binary && RELATIONAL.contains(binary.op.getText())
                && (isRelational(binary.expr(0)) || isRelational(binary.expr(1)))) {
            diagnostics.add(new Diagnostic(binary.op.getLine(), binary.op.getCharPositionInLine() + 1,
                    "comparisons do not chain: write a < b && b < c, not a < b < c"));
        }
        for (int i = 0; i < node.getChildCount(); i++) {
            revision1Rules(node.getChild(i), constructors, diagnostics);
        }
    }

    private static boolean isRelational(Sketch0Parser.ExprContext expr) {
        return expr instanceof Sketch0Parser.BinaryContext binary && RELATIONAL.contains(binary.op.getText());
    }

    private static Diagnostic at(ParserRuleContext ctx, String message) {
        return new Diagnostic(ctx.getStart().getLine(), ctx.getStart().getCharPositionInLine() + 1, message);
    }

    /** Turns ANTLR's syntax errors into {@link Diagnostic}s with 1-based columns. */
    private static final class DiagnosticCollector extends BaseErrorListener {

        private final List<Diagnostic> diagnostics = new ArrayList<>();

        @Override
        public void syntaxError(Recognizer<?, ?> recognizer, Object offendingSymbol, int line,
                int charPositionInLine, String msg, RecognitionException e) {
            if (offendingSymbol instanceof Token token && token.getType() == Sketch0Lexer.UNTERMINATED_STRING) {
                diagnostics.add(new Diagnostic(line, charPositionInLine + 1,
                        "unterminated string literal (or an escape other than \\\" \\\\ \\n)"));
            } else if (offendingSymbol instanceof Token token && token.getType() == Token.EOF
                    && recognizer instanceof Parser parser) {
                // At end of file, point at the end of the last real token, not at an empty line.
                Token last = parser.getTokenStream().LT(-1);
                int lastLine = last == null ? line : last.getLine();
                int lastColumn = last == null ? 1 : last.getCharPositionInLine() + last.getText().length() + 1;
                diagnostics.add(new Diagnostic(lastLine, lastColumn, msg.replace("'<EOF>'", "end of file").replace("<EOF>", "end of file")));
            } else {
                diagnostics.add(new Diagnostic(line, charPositionInLine + 1, msg));
            }
        }
    }
}
