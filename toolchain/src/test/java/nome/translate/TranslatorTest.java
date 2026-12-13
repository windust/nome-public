package nome.translate;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.List;
import nome.ast.Module;
import nome.grammar.ParseResult;
import nome.grammar.SourceFile;
import nome.grammar.sketch0.Sketch0Grammar;
import org.junit.jupiter.api.Test;

class TranslatorTest {

    /** The plan's sketch 0 sample without comments; {@code return count} is on line 10. */
    static final String HAMMING = """
            module Hamming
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

    private final Translator translator = new Translator();

    static Module parse(String text) {
        ParseResult result = new Sketch0Grammar().parse(new SourceFile("test.nome", text));
        assertTrue(result.errors().isEmpty(), result.errors().toString());
        return result.module().orElseThrow();
    }

    private String translateFunctionBody(String signature, String body) {
        return translator.translate(parse("module M\nfn " + signature + " {\n" + body + "\n}\n")).javaSource();
    }

    private static String golden(String name) throws IOException {
        try (InputStream in = TranslatorTest.class.getResourceAsStream("/golden/" + name)) {
            return new String(in.readAllBytes(), StandardCharsets.UTF_8);
        }
    }

    private static String normalize(String text) {
        return text.replace("\r\n", "\n");
    }

    @Test
    void hammingMatchesGolden() throws IOException {
        Translation translation = translator.translate(parse(HAMMING));

        assertEquals("Hamming", translation.className());
        assertEquals(normalize(golden("Hamming.java")), normalize(translation.javaSource()));
    }

    @Test
    void stringEqualityUsesObjectsEquals() {
        String java = translateFunctionBody("f(a: String, b: String): Bool", "  return a == b");

        assertTrue(java.contains("return java.util.Objects.equals(a, b);"), java);
    }

    @Test
    void intEqualityUsesOperator() {
        String java = translateFunctionBody("f(a: Int, b: Int): Bool", "  return a == b");

        assertTrue(java.contains("return a == b;"), java);
    }

    @Test
    void listLiteralIsListOf() {
        String java = translateFunctionBody("f(): List<Int>", "  return [1, 2]");

        assertTrue(java.contains("java.util.List.of(1L, 2L)"), java);
        assertTrue(java.contains("public static java.util.List<Long> f()"), java);
    }

    @Test
    void recordsBecomeNestedRecords() {
        Translation translation = translator.translate(parse("""
                module Geo
                record Point(x: Int, y: Int)
                fn sumOf(p: Point): Int {
                  let q: Point = Point(p.x, 2)
                  return q.x + q.y
                }
                """));

        String java = translation.javaSource();
        assertTrue(java.contains("public record Point(long x, long y) {}"), java);
        assertTrue(java.contains("final Point q = new Point(p.x(), 2L);"), java);
        assertTrue(java.contains("return q.x() + q.y();"), java);
    }

    @Test
    void precedenceIsPreservedWithParentheses() {
        String java = translateFunctionBody("f(a: Int, b: Int): Int", "  return (a + b) * (a - (b - 1))");

        assertTrue(java.contains("return (a + b) * (a - (b - 1L));"), java);
    }

    @Test
    void stringPlusIntIsTranslateError() {
        Module module = parse("module M\nfn f(n: Int): String {\n  let s: String = \"x\"\n  return s + n\n}\n");

        TranslateException e = assertThrows(TranslateException.class, () -> translator.translate(module));

        assertEquals(1, e.diagnostics().size());
        assertEquals(4, e.diagnostics().get(0).line());
        assertTrue(e.diagnostics().get(0).message().contains("use str(n)"), e.getMessage());
        assertTrue(e.getMessage().contains("4:"), e.getMessage());
    }

    @Test
    void unknownFunctionIsTranslateError() {
        Module module = parse("module M\nfn f(): Int {\n  return sqrt(4)\n}\n");

        TranslateException e = assertThrows(TranslateException.class, () -> translator.translate(module));

        assertEquals(3, e.diagnostics().get(0).line());
        assertTrue(e.diagnostics().get(0).message().contains("sqrt"), e.getMessage());
    }

    @Test
    void sourceMapPointsAtNomeStatement() {
        Translation translation = translator.translate(parse(HAMMING));

        List<String> javaLines = translation.javaSource().lines().toList();
        long returnLine = javaLines.indexOf("        return count;") + 1;
        assertEquals(10, translation.sourceMap().nomeSpanFor(returnLine).line());
        assertEquals(1, translation.sourceMap().nomeSpanFor(1).line());
        assertEquals("test.nome", translation.sourceMap().nomeSpanFor(1).file());
    }
}
