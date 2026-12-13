package nome.exercism;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;
import nome.ast.Param;
import nome.ast.TypeRef;
import nome.compile.JavaUnit;
import nome.translate.JavaLiterals;
import tools.jackson.databind.JsonNode;

/**
 * Generates one JUnit 5 test class per exercise from its canonical cases. Each case becomes a
 * test method whose display name is the case uuid, so the runner can map results back. The
 * same binding and cases give the same class for every grammar variant.
 */
public final class TestGenerator {

    private TestGenerator() {
    }

    /** @throws IllegalArgumentException when a case cannot be expressed through the binding. */
    public static JavaUnit generate(Binding binding, List<CanonicalCase> cases, Duration timeout) {
        String className = binding.module() + "Test";
        List<String> lines = new ArrayList<>(List.of(
                "import static org.junit.jupiter.api.Assertions.*;",
                "",
                "import java.time.Duration;",
                "import nome.runtime.NomeError;",
                "import org.junit.jupiter.api.DisplayName;",
                "import org.junit.jupiter.api.Test;",
                "",
                "public class " + className + " {",
                "    private static final Duration TIMEOUT = Duration.ofMillis(" + timeout.toMillis() + ");"));
        for (int i = 0; i < cases.size(); i++) {
            lines.add("");
            lines.addAll(testMethod(binding, cases.get(i), i + 1));
        }
        lines.add("}");
        return new JavaUnit(className, String.join("\n", lines) + "\n", Optional.empty());
    }

    private static List<String> testMethod(Binding binding, CanonicalCase canonicalCase, int number) {
        FunctionBinding function = binding.functions().get(canonicalCase.property());
        if (function == null) {
            throw new IllegalArgumentException("no binding for property " + canonicalCase.property());
        }
        String call = binding.module() + "." + function.name() + "(" + arguments(function, canonicalCase) + ")";
        List<String> body;
        if (canonicalCase.expectsError()) {
            body = List.of(
                    "NomeError e = assertThrows(NomeError.class, () -> " + call + ");",
                    "assertEquals(" + JavaLiterals.string(canonicalCase.expected().get("error").asString())
                            + ", e.getMessage());");
        } else {
            body = List.of("assertEquals(" + literal(canonicalCase.expected(), function.returns()) + ", " + call + ");");
        }
        List<String> method = new ArrayList<>(List.of(
                "    @Test",
                "    @DisplayName(" + JavaLiterals.string(canonicalCase.uuid()) + ")",
                "    void case" + number + "() {",
                "        // " + canonicalCase.description().replace("\n", " "),
                "        assertTimeoutPreemptively(TIMEOUT, () -> {"));
        body.forEach(line -> method.add("            " + line));
        method.add("        });");
        method.add("    }");
        return method;
    }

    private static String arguments(FunctionBinding function, CanonicalCase canonicalCase) {
        return function.params().stream()
                .map(p -> literal(input(canonicalCase, p), p.type()))
                .collect(Collectors.joining(", "));
    }

    private static JsonNode input(CanonicalCase canonicalCase, Param param) {
        JsonNode value = canonicalCase.input().get(param.name());
        if (value == null) {
            throw new IllegalArgumentException("case " + canonicalCase.uuid() + " has no input " + param.name());
        }
        return value;
    }

    /** Turns a JSON value into a Java literal of the Nome type's Java form. */
    private static String literal(JsonNode value, TypeRef type) {
        if (type instanceof TypeRef.ListType list && value.isArray()) {
            return "java.util.List.of(" + value.values().stream()
                    .map(element -> literal(element, list.element()))
                    .collect(Collectors.joining(", ")) + ")";
        }
        String name = type instanceof TypeRef.NamedType named ? named.name() : "";
        return switch (name) {
            case "Int" -> {
                require(value.isIntegralNumber(), value, type);
                yield value.longValue() + "L";
            }
            case "Bool" -> {
                require(value.isBoolean(), value, type);
                yield String.valueOf(value.booleanValue());
            }
            case "String" -> {
                require(value.isString(), value, type);
                yield JavaLiterals.string(value.asString());
            }
            default -> throw new IllegalArgumentException("cannot bind " + value + " to " + type);
        };
    }

    private static void require(boolean condition, JsonNode value, TypeRef type) {
        if (!condition) {
            throw new IllegalArgumentException("cannot bind " + value + " to " + type);
        }
    }
}
