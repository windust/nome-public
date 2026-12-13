package nome.exercism;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

class CanonicalDataReaderTest {

    private static final Path SPECS = Path.of("vendor/problem-specifications/exercises");

    @Test
    void hammingDropsReimplementedCases() throws IOException {
        List<JsonNode> raw = new ArrayList<>();
        collectLeaves(JsonMapper.shared().readTree(Files.readString(SPECS.resolve("hamming/canonical-data.json")))
                .get("cases"), raw);
        Set<String> reimplemented = new HashSet<>();
        raw.stream().filter(c -> c.has("reimplements")).forEach(c -> reimplemented.add(c.get("reimplements").asString()));

        List<CanonicalCase> cases = CanonicalDataReader.read(SPECS.resolve("hamming"));

        assertEquals(6, reimplemented.size());
        assertEquals(raw.size() - reimplemented.size(), cases.size());
        assertFalse(cases.stream().anyMatch(c -> reimplemented.contains(c.uuid())));
    }

    @Test
    void nestedCasesAreFlattened() throws IOException {
        List<CanonicalCase> cases = CanonicalDataReader.read(Path.of("src/test/resources/exercism/nested"));

        assertEquals(List.of("00000000-0000-0000-0000-000000000001", "00000000-0000-0000-0000-000000000002",
                "00000000-0000-0000-0000-000000000004"), cases.stream().map(CanonicalCase::uuid).toList());
        CanonicalCase deep = cases.get(2);
        assertEquals("f", deep.property());
        assertEquals(3, deep.input().get("n").longValue());
        assertEquals(3, deep.expected().longValue());
        assertEquals(List.of("deep"), deep.scenarios());
    }

    private static void collectLeaves(JsonNode cases, List<JsonNode> leaves) {
        for (JsonNode c : cases.values()) {
            if (c.has("cases")) {
                collectLeaves(c.get("cases"), leaves);
            } else {
                leaves.add(c);
            }
        }
    }
}
