package nome.compile;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.reflect.Method;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import javax.tools.ToolProvider;
import nome.ast.Diagnostic;
import nome.ast.SourceSpan;
import nome.grammar.Grammars;
import nome.grammar.ParseResult;
import nome.grammar.SourceFile;
import nome.grammar.sketch0.Sketch0Grammar;
import nome.translate.SourceMap;
import nome.translate.Translation;
import nome.translate.Translator;
import org.junit.jupiter.api.Test;

class InMemoryCompilerTest {

    private static final String HAMMING = """
            module Hamming

            fn distance(strand1: String, strand2: String): Int {
              if (len(strand1) != len(strand2)) { fail("strands must be of equal length") }
              var count: Int = 0
              var i: Int = 0
              while (i < len(strand1)) {
                if (strand1[i] != strand2[i]) { count = count + 1 }
                i = i + 1
              }
              return count
            }
            """;

    private static final String LEAP_TYPE_ERROR = """
            module Leap

            fn leapYear(year: Int): Bool {
              return year % 4
            }
            """;

    private final InMemoryCompiler compiler = new InMemoryCompiler(ToolProvider.getSystemJavaCompiler());

    private static JavaUnit translate(String nome) {
        ParseResult parsed = new Sketch0Grammar().parse(new SourceFile("test.nome", nome));
        Translation translation = new Translator().translate(parsed.module().orElseThrow());
        return new JavaUnit(translation.className(), translation.javaSource(), Optional.of(translation.sourceMap()));
    }

    @Test
    void compilesTranslatedHamming() throws Exception {
        CompileResult result = compiler.compile(List.of(translate(HAMMING)));

        assertTrue(result.success(), result.diagnostics().toString());
        assertTrue(result.classes().containsKey("Hamming"));
        Class<?> hamming = new ByteClassLoader(result.classes(), getClass().getClassLoader()).loadClass("Hamming");
        Method distance = hamming.getMethod("distance", String.class, String.class);
        assertEquals(1L, distance.invoke(null, "GA", "GT"));
    }

    @Test
    void javaKeywordsAreValidNomeNames() throws Exception {
        String nome = """
                module Keywords

                record Pair(int: Int, char: String)

                fn reverse(value: String): String {
                  var result: String = ""
                  var i: Int = len(value) - 1
                  while (i >= 0) {
                    let char: String = value[i]
                    result = result + char
                    i = i - 1
                  }
                  return result
                }

                fn first(class: Pair): String {
                  return class.char + str(class.int)
                }
                """;
        CompileResult result = compiler.compile(List.of(translate(nome)));

        assertTrue(result.success(), result.diagnostics().toString());
        Class<?> keywords = new ByteClassLoader(result.classes(), getClass().getClassLoader()).loadClass("Keywords");
        assertEquals("cba", keywords.getMethod("reverse", String.class).invoke(null, "abc"));
    }

    @Test
    void inferredLocalsTakeTheValueType() throws Exception {
        String nome = """
                module Infer

                record Point(x: Int, y: Int)

                fn describe(s: String): String {
                  let n = len(s)
                  var out = ""
                  let p = Point(n, 2)
                  let ok = p.x > 1
                  if (ok) { out = s + str(p.x + p.y) }
                  return out
                }
                """;
        ParseResult parsed = Grammars.builtIn().byName("sketch0-infer").parse(new SourceFile("t.nome", nome));
        Translation translation = new Translator().translate(parsed.module().orElseThrow());
        CompileResult result = compiler.compile(List.of(new JavaUnit(translation.className(),
                translation.javaSource(), Optional.of(translation.sourceMap()))));

        assertTrue(result.success(), result.diagnostics() + "\n" + translation.javaSource());
        Class<?> infer = new ByteClassLoader(result.classes(), getClass().getClassLoader()).loadClass("Infer");
        assertEquals("abc5", infer.getMethod("describe", String.class).invoke(null, "abc"));
    }

    @Test
    void typeErrorMapsToNomeLine() {
        CompileResult result = compiler.compile(List.of(translate(LEAP_TYPE_ERROR)));

        assertFalse(result.success());
        assertEquals(4, result.diagnostics().get(0).line(), result.diagnostics().toString());
    }

    @Test
    void unmappedDiagnosticFallsBackToLineOne() {
        String java = """
                public final class Bad {
                    private Bad() {
                        int x = "not an int";
                    }
                    public static long f() {
                        return 1L;
                    }
                }
                """;
        SourceMap map = new SourceMap("bad.nome", Map.of(5L, new SourceSpan("bad.nome", 3, 1)));

        CompileResult result = compiler.compile(List.of(new JavaUnit("Bad", java, Optional.of(map))));

        assertFalse(result.success());
        Diagnostic diagnostic = result.diagnostics().get(0);
        assertEquals(1, diagnostic.line());
        assertTrue(diagnostic.message().contains("incompatible types"), diagnostic.message());
    }

    @Test
    void generatedUnitKeepsJavaLineWithPrefix() {
        String java = """
                public final class GeneratedTest {
                    long x = "not a long";
                }
                """;

        CompileResult result = compiler.compile(List.of(new JavaUnit("GeneratedTest", java, Optional.empty())));

        assertFalse(result.success());
        Diagnostic diagnostic = result.diagnostics().get(0);
        assertEquals(2, diagnostic.line());
        assertTrue(diagnostic.message().startsWith("generated GeneratedTest.java:"), diagnostic.message());
    }
}
