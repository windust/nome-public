package nome.exercism;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import nome.ast.Diagnostic;
import nome.ast.Module;
import nome.ast.TypeRef;
import nome.grammar.ParseResult;
import nome.grammar.SourceFile;
import nome.grammar.sketch0.Sketch0Grammar;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class SignatureCheckTest {

    private static final List<String> STARTERS = List.of("hello-world", "reverse-string", "leap", "raindrops",
            "difference-of-squares", "hamming");

    private static Module parse(String text) {
        ParseResult result = new Sketch0Grammar().parse(new SourceFile("test.nome", text));
        assertTrue(result.errors().isEmpty(), result.errors().toString());
        return result.module().orElseThrow();
    }

    private static Binding hamming() {
        return BindingReader.forExercise("hamming").orElseThrow();
    }

    @Test
    void matchingSignatureHasNoDiagnostics() {
        Module module = parse("module Hamming\nfn distance(a: String, b: String): Int {\n  return 0\n}\n");

        assertEquals(List.of(), SignatureCheck.check(module, hamming()));
    }

    @Test
    void wrongParameterTypeIsCompileError() {
        Module module = parse("module Hamming\n\nfn distance(strand1: Int, strand2: String): Int {\n  return 0\n}\n");

        List<Diagnostic> diagnostics = SignatureCheck.check(module, hamming());

        assertEquals(1, diagnostics.size(), diagnostics.toString());
        assertEquals(3, diagnostics.get(0).line());
        assertEquals("expected distance(String, String): Int", diagnostics.get(0).message());
    }

    @Test
    void wrongReturnTypeIsReported() {
        Module module = parse("module Hamming\nfn distance(a: String, b: String): Bool {\n  return true\n}\n");

        assertEquals("expected distance(String, String): Int",
                SignatureCheck.check(module, hamming()).get(0).message());
    }

    @Test
    void missingFunctionReportsLineOne() {
        Module module = parse("module Hamming\n\nfn other(): Int {\n  return 0\n}\n");

        List<Diagnostic> diagnostics = SignatureCheck.check(module, hamming());

        assertEquals(1, diagnostics.size(), diagnostics.toString());
        assertEquals(1, diagnostics.get(0).line());
        assertEquals("expected distance(String, String): Int", diagnostics.get(0).message());
    }

    @Test
    void wrongModuleNameIsReported() {
        Module module = parse("module Hammer\nfn distance(a: String, b: String): Int {\n  return 0\n}\n");

        List<Diagnostic> diagnostics = SignatureCheck.check(module, hamming());

        assertEquals(1, diagnostics.size(), diagnostics.toString());
        assertEquals("expected module Hamming", diagnostics.get(0).message());
    }

    @ParameterizedTest
    @ValueSource(strings = {"hello-world", "reverse-string", "leap", "raindrops", "difference-of-squares",
        "hamming"})
    void allStarterBindingsLoad(String exercise) {
        Binding binding = BindingReader.forExercise(exercise).orElseThrow();

        assertTrue(STARTERS.contains(binding.exercise()));
        assertTrue(!binding.functions().isEmpty());
    }

    @Test
    void bindingTypesParse() {
        Binding binding = BindingReader.forExercise("difference-of-squares").orElseThrow();

        FunctionBinding squareOfSum = binding.functions().get("squareOfSum");
        assertEquals(new TypeRef.NamedType("Int"), squareOfSum.returns());
        assertEquals("number", squareOfSum.params().get(0).name());
        assertEquals(new TypeRef.ListType(new TypeRef.NamedType("Int")), BindingReader.parseType("List<Int>"));
    }

    @Test
    void unknownExerciseHasNoBinding() {
        assertTrue(BindingReader.forExercise("two-fer").isEmpty());
    }
}
