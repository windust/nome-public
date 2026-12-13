package nome.grammar.sketch0;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import nome.ast.Expr;
import nome.ast.FunctionDecl;
import nome.ast.Module;
import nome.ast.Param;
import nome.ast.RecordDecl;
import nome.ast.Stmt;
import nome.ast.TypeRef;
import nome.grammar.Grammars;
import nome.grammar.ParseResult;
import nome.grammar.SourceFile;
import org.junit.jupiter.api.Test;

class Sketch0GrammarTest {

    static final String HAMMING = """
            module Hamming

            record Point(x: Int, y: Int)

            fn distance(a: String, b: String): Int {
              if (len(a) != len(b)) { fail("strands must be of equal length") }
              var count: Int = 0
              var i: Int = 0
              while (i < len(a)) {
                if (a[i] != b[i]) { count = count + 1 }
                i = i + 1
              }
              return count
            }
            """;

    private final Sketch0Grammar grammar = new Sketch0Grammar();

    private Module parse(String text) {
        ParseResult result = grammar.parse(new SourceFile("test.nome", text));
        assertTrue(result.errors().isEmpty(), result.errors().toString());
        return result.module().orElseThrow();
    }

    private Expr returnedExpr(String expression) {
        Module module = parse("module M\nfn f(): Int {\n  return " + expression + "\n}\n");
        Stmt.Return ret = assertInstanceOf(Stmt.Return.class, module.functions().get(0).body().get(0));
        return ret.value();
    }

    @Test
    void parsesHammingIntoModule() {
        Module module = parse(HAMMING);

        assertEquals("Hamming", module.name());
        assertEquals(1, module.functions().size());
        FunctionDecl distance = module.functions().get(0);
        assertEquals("distance", distance.name());
        assertEquals(List.of(new Param("a", new TypeRef.NamedType("String")),
                new Param("b", new TypeRef.NamedType("String"))), distance.params());
        assertEquals(new TypeRef.NamedType("Int"), distance.returnType());
        assertInstanceOf(Stmt.If.class, distance.body().get(0));
        assertEquals(5, distance.span().line());
    }

    @Test
    void letIsImmutableVarIsMutable() {
        Module module = parse("module M\nfn f(): Int {\n  let a: Int = 1\n  var b: Int = 2\n  return a + b\n}\n");

        List<Stmt> body = module.functions().get(0).body();
        assertFalse(assertInstanceOf(Stmt.Let.class, body.get(0)).mutable());
        assertTrue(assertInstanceOf(Stmt.Let.class, body.get(1)).mutable());
        assertEquals(4, body.get(1).span().line());
    }

    @Test
    void precedenceMultiplicationBindsTighter() {
        Expr.Binary plus = assertInstanceOf(Expr.Binary.class, returnedExpr("1 + 2 * 3"));

        assertEquals("+", plus.op());
        assertEquals(1L, assertInstanceOf(Expr.IntLit.class, plus.left()).value());
        Expr.Binary times = assertInstanceOf(Expr.Binary.class, plus.right());
        assertEquals("*", times.op());
        assertEquals(2L, assertInstanceOf(Expr.IntLit.class, times.left()).value());
        assertEquals(3L, assertInstanceOf(Expr.IntLit.class, times.right()).value());
    }

    @Test
    void stringIndexParses() {
        Expr.Index index = assertInstanceOf(Expr.Index.class, returnedExpr("s[i + 1]"));

        assertEquals("s", assertInstanceOf(Expr.Name.class, index.target()).name());
        assertInstanceOf(Expr.Binary.class, index.index());
    }

    @Test
    void stringLiteralEscapesAreDecoded() {
        Expr.StringLit literal = assertInstanceOf(Expr.StringLit.class, returnedExpr("\"a\\\"b\\\\c\\n\""));

        assertEquals("a\"b\\c\n", literal.value());
    }

    @Test
    void recordDeclParses() {
        Module module = parse(HAMMING);

        RecordDecl point = module.records().get(0);
        assertEquals("Point", point.name());
        assertEquals(List.of(new Param("x", new TypeRef.NamedType("Int")),
                new Param("y", new TypeRef.NamedType("Int"))), point.fields());
        assertEquals(3, point.span().line());
    }

    @Test
    void listTypeParses() {
        Module module = parse("module M\nfn f(xs: List<List<Int>>): Int {\n  return len(xs)\n}\n");

        assertEquals(new TypeRef.ListType(new TypeRef.ListType(new TypeRef.NamedType("Int"))),
                module.functions().get(0).params().get(0).type());
    }

    @Test
    void unterminatedStringReportsLineAndColumn() {
        ParseResult result = grammar.parse(new SourceFile("m.nome", "module M\nfn f(): String { return \"abc }"));

        assertTrue(result.module().isEmpty());
        assertFalse(result.errors().isEmpty());
        assertEquals(2, result.errors().get(0).line());
        assertEquals(25, result.errors().get(0).column());
        assertTrue(result.errors().get(0).message().contains("unterminated string"),
                result.errors().get(0).message());
    }

    @Test
    void missingBraceAtEndOfFileReportsLastLine() {
        ParseResult result = grammar.parse(new SourceFile("m.nome", "module M\nfn f(): Int {\n  return 1\n"));

        assertTrue(result.module().isEmpty());
        assertEquals(3, result.errors().get(0).line());
    }

    @Test
    void unknownGrammarNamesKnownOnes() {
        IllegalArgumentException e = assertThrows(IllegalArgumentException.class,
                () -> Grammars.builtIn().byName("x"));

        assertEquals("unknown grammar: x; known: sketch0, sketch0-infer, rev1", e.getMessage());
        assertEquals("sketch0", Grammars.builtIn().byName("sketch0").name());
    }

    @Test
    void sketch0RejectsUntypedLocalWithFixInMessage() {
        ParseResult result = new Sketch0Grammar().parse(
                new SourceFile("t.nome", "module M\nfn f(): Int {\n  let n = 1\n  return n\n}\n"));

        assertTrue(result.module().isEmpty());
        assertEquals(3, result.errors().get(0).line());
        assertEquals("let n needs a type: write let n: <Type> = ...", result.errors().get(0).message());
    }

    @Test
    void sketch0InferAcceptsUntypedLocal() {
        ParseResult result = Grammars.builtIn().byName("sketch0-infer").parse(
                new SourceFile("t.nome", "module M\nfn f(): Int {\n  let n = 1\n  return n\n}\n"));

        assertTrue(result.errors().isEmpty(), result.errors().toString());
        Stmt.Let let = assertInstanceOf(Stmt.Let.class, result.module().orElseThrow().functions().get(0).body().get(0));
        assertTrue(let.type().isEmpty());
    }
}
