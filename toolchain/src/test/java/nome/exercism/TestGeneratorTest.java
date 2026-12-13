package nome.exercism;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Path;
import java.time.Duration;
import java.util.List;
import nome.compile.JavaUnit;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.json.JsonMapper;

class TestGeneratorTest {

    private static final Path SPECS = Path.of("vendor/problem-specifications/exercises");

    @Test
    void generatesErrorCaseAssertion() throws IOException {
        Binding binding = BindingReader.forExercise("hamming").orElseThrow();

        JavaUnit unit = TestGenerator.generate(binding, CanonicalDataReader.read(SPECS.resolve("hamming")),
                Duration.ofSeconds(5));

        assertEquals("HammingTest", unit.className());
        assertTrue(unit.sourceMap().isEmpty());
        String java = unit.source();
        assertTrue(java.contains("assertThrows(NomeError.class"), java);
        assertTrue(java.contains("\"strands must be of equal length\""), java);
        assertTrue(java.contains("assertEquals(9L, Hamming.distance(\"GGACGGATTCTG\", \"AGGACGGATTCT\"))"), java);
        assertTrue(java.contains("@DisplayName(\"cd2273a5-c576-46c8-a52b-dee251c3e6e5\")"), java);
        assertTrue(java.contains("assertTimeoutPreemptively(TIMEOUT"), java);
        assertTrue(java.contains("Duration.ofMillis(5000)"), java);
    }

    @Test
    void nonAsciiStringsAreEscaped() throws IOException {
        Binding binding = BindingReader.forExercise("reverse-string").orElseThrow();
        CanonicalCase unicode = new CanonicalCase("u", "unicode", "reverse",
                JsonMapper.shared().readTree("{\"value\": \"子猫\"}"), JsonMapper.shared().readTree("\"猫子\""), List.of());

        String java = TestGenerator.generate(binding, List.of(unicode), Duration.ofSeconds(1)).source();

        assertTrue(java.contains("ReverseString.reverse(\"\\u5b50\\u732b\")"), java);
    }

    @Test
    void unboundPropertyIsRejected() throws IOException {
        Binding binding = BindingReader.forExercise("leap").orElseThrow();
        CanonicalCase other = new CanonicalCase("u", "other", "notLeap",
                JsonMapper.shared().readTree("{\"year\": 1}"), JsonMapper.shared().readTree("true"), List.of());

        assertThrows(IllegalArgumentException.class,
                () -> TestGenerator.generate(binding, List.of(other), Duration.ofSeconds(1)));
    }
}
