package nome.grammar.sketch0;

import java.util.List;
import java.util.Optional;
import nome.ast.Expr;
import nome.ast.FunctionDecl;
import nome.ast.Module;
import nome.ast.Param;
import nome.ast.RecordDecl;
import nome.ast.SourceSpan;
import nome.ast.Stmt;
import nome.ast.TypeDecl;
import nome.ast.TypeRef;
import org.antlr.v4.runtime.ParserRuleContext;
import org.antlr.v4.runtime.Token;

/**
 * Builds the shared AST from a sketch 0 parse tree. The generated base visitor handles
 * expressions (one {@code visitX} per labeled alternative); declarations, statements and types
 * are converted by plain methods.
 */
final class Sketch0AstBuilder extends Sketch0BaseVisitor<Expr> {

    private final String fileName;

    Sketch0AstBuilder(String fileName) {
        this.fileName = fileName;
    }

    Module module(Sketch0Parser.FileContext ctx) {
        List<RecordDecl> records = ctx.decl().stream()
                .filter(d -> d.recordDecl() != null)
                .map(d -> record(d.recordDecl()))
                .toList();
        List<TypeDecl> types = ctx.decl().stream()
                .filter(d -> d.typeDecl() != null)
                .map(d -> typeDecl(d.typeDecl()))
                .toList();
        List<FunctionDecl> functions = ctx.decl().stream()
                .filter(d -> d.functionDecl() != null)
                .map(d -> function(d.functionDecl()))
                .toList();
        return new Module(ctx.NAME().getText(), records, types, functions, span(ctx));
    }

    private RecordDecl record(Sketch0Parser.RecordDeclContext ctx) {
        return new RecordDecl(ctx.NAME().getText(), params(ctx.params()), span(ctx));
    }

    private TypeDecl typeDecl(Sketch0Parser.TypeDeclContext ctx) {
        List<TypeDecl.Variant> variants = ctx.variant().stream()
                .map(v -> new TypeDecl.Variant(v.NAME().getText(), params(v.params()), span(v)))
                .toList();
        return new TypeDecl(ctx.NAME().getText(), variants, span(ctx));
    }

    private FunctionDecl function(Sketch0Parser.FunctionDeclContext ctx) {
        return new FunctionDecl(ctx.NAME().getText(), params(ctx.params()), type(ctx.type()),
                block(ctx.block()), span(ctx));
    }

    private List<Param> params(Sketch0Parser.ParamsContext ctx) {
        if (ctx == null) {
            return List.of();
        }
        return ctx.param().stream().map(p -> new Param(p.NAME().getText(), type(p.type()))).toList();
    }

    private TypeRef type(Sketch0Parser.TypeContext ctx) {
        return switch (ctx) {
            case Sketch0Parser.ListTypeContext list -> new TypeRef.ListType(type(list.type()));
            case Sketch0Parser.NamedTypeContext named -> new TypeRef.NamedType(named.NAME().getText());
            default -> throw new IllegalStateException("unexpected type node: " + ctx.getText());
        };
    }

    private List<Stmt> block(Sketch0Parser.BlockContext ctx) {
        return ctx.stmt().stream().map(this::stmt).toList();
    }

    private Stmt stmt(Sketch0Parser.StmtContext ctx) {
        return switch (ctx) {
            case Sketch0Parser.LetStmtContext let -> new Stmt.Let(let.NAME().getText(),
                    let.type() == null ? Optional.empty() : Optional.of(type(let.type())),
                    visit(let.expr()), let.kind.getText().equals("var"), span(ctx));
            case Sketch0Parser.AssignStmtContext assign ->
                    new Stmt.Assign(assign.NAME().getText(), visit(assign.expr()), span(ctx));
            case Sketch0Parser.IfStatementContext ifStatement -> ifStmt(ifStatement.ifStmt());
            case Sketch0Parser.WhileStmtContext loop ->
                    new Stmt.While(visit(loop.expr()), block(loop.block()), span(ctx));
            case Sketch0Parser.ReturnStmtContext ret -> new Stmt.Return(visit(ret.expr()), span(ctx));
            case Sketch0Parser.ExprStmtContext expr -> new Stmt.ExprStmt(visit(expr.expr()), span(ctx));
            default -> throw new IllegalStateException("unexpected statement node: " + ctx.getText());
        };
    }

    private Stmt.If ifStmt(Sketch0Parser.IfStmtContext ctx) {
        List<Stmt> then = block(ctx.block(0));
        List<Stmt> otherwise;
        if (ctx.ifStmt() != null) {
            otherwise = List.of(ifStmt(ctx.ifStmt()));
        } else if (ctx.block().size() > 1) {
            otherwise = block(ctx.block(1));
        } else {
            otherwise = List.of();
        }
        return new Stmt.If(visit(ctx.expr()), then, otherwise, span(ctx));
    }

    @Override
    public Expr visitField(Sketch0Parser.FieldContext ctx) {
        return new Expr.Field(visit(ctx.expr()), ctx.NAME().getText(), span(ctx));
    }

    @Override
    public Expr visitMethod(Sketch0Parser.MethodContext ctx) {
        return new Expr.With(visit(ctx.expr()), ctx.NAME().getText(), namedArgs(ctx.namedArgs()), span(ctx.NAME().getSymbol()));
    }

    @Override
    public Expr visitConstruct(Sketch0Parser.ConstructContext ctx) {
        return new Expr.Construct(ctx.NAME().getText(), namedArgs(ctx.namedArgs()), span(ctx));
    }

    @Override
    public Expr visitMatch(Sketch0Parser.MatchContext ctx) {
        List<Expr.Arm> arms = ctx.arm().stream()
                .map(arm -> new Expr.Arm(arm.NAME().getText(), binders(arm), visit(arm.expr()), span(arm)))
                .toList();
        return new Expr.Match(visit(ctx.expr()), arms, span(ctx));
    }

    private static Optional<List<String>> binders(Sketch0Parser.ArmContext arm) {
        if (arm.getChildCount() == 3) { // NAME '=>' expr: no parentheses
            return Optional.empty();
        }
        if (arm.binders() == null) {
            return Optional.of(List.of());
        }
        return Optional.of(arm.binders().NAME().stream().map(n -> n.getText()).toList());
    }

    private List<Expr.NamedArg> namedArgs(Sketch0Parser.NamedArgsContext ctx) {
        if (ctx == null) {
            return List.of();
        }
        return ctx.namedArg().stream()
                .map(a -> new Expr.NamedArg(a.NAME().getText(), visit(a.expr()), span(a)))
                .toList();
    }

    @Override
    public Expr visitIndex(Sketch0Parser.IndexContext ctx) {
        return new Expr.Index(visit(ctx.expr(0)), visit(ctx.expr(1)), span(ctx));
    }

    @Override
    public Expr visitUnary(Sketch0Parser.UnaryContext ctx) {
        return new Expr.Unary(ctx.op.getText(), visit(ctx.expr()), span(ctx));
    }

    @Override
    public Expr visitBinary(Sketch0Parser.BinaryContext ctx) {
        return new Expr.Binary(ctx.op.getText(), visit(ctx.expr(0)), visit(ctx.expr(1)), span(ctx.op));
    }

    @Override
    public Expr visitCall(Sketch0Parser.CallContext ctx) {
        return new Expr.Call(ctx.NAME().getText(), args(ctx.args()), span(ctx));
    }

    @Override
    public Expr visitName(Sketch0Parser.NameContext ctx) {
        return new Expr.Name(ctx.NAME().getText(), span(ctx));
    }

    @Override
    public Expr visitIntLit(Sketch0Parser.IntLitContext ctx) {
        return new Expr.IntLit(Long.parseLong(ctx.INT().getText()), span(ctx));
    }

    @Override
    public Expr visitBoolLit(Sketch0Parser.BoolLitContext ctx) {
        return new Expr.BoolLit(ctx.value.getText().equals("true"), span(ctx));
    }

    @Override
    public Expr visitStringLit(Sketch0Parser.StringLitContext ctx) {
        return new Expr.StringLit(unescape(ctx.STRING().getText()), span(ctx));
    }

    @Override
    public Expr visitListLit(Sketch0Parser.ListLitContext ctx) {
        return new Expr.ListLit(args(ctx.args()), span(ctx));
    }

    @Override
    public Expr visitParen(Sketch0Parser.ParenContext ctx) {
        return visit(ctx.expr());
    }

    private List<Expr> args(Sketch0Parser.ArgsContext ctx) {
        if (ctx == null) {
            return List.of();
        }
        return ctx.expr().stream().map(this::visit).toList();
    }

    /** Strips the quotes and decodes the escapes sketch 0 allows: \" \\ \n. */
    private static String unescape(String quoted) {
        String body = quoted.substring(1, quoted.length() - 1);
        StringBuilder out = new StringBuilder(body.length());
        for (int i = 0; i < body.length(); i++) {
            char c = body.charAt(i);
            if (c == '\\') {
                i++;
                char escaped = body.charAt(i);
                out.append(escaped == 'n' ? '\n' : escaped);
            } else {
                out.append(c);
            }
        }
        return out.toString();
    }

    private SourceSpan span(ParserRuleContext ctx) {
        return span(ctx.getStart());
    }

    private SourceSpan span(Token token) {
        return new SourceSpan(fileName, token.getLine(), token.getCharPositionInLine() + 1);
    }
}
