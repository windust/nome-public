package nome.exercism;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/**
 * Reads {@code canonical-data.json} following the problem-specifications conventions: cases
 * nested in groups are flattened, and a case named by another case's {@code reimplements} is
 * dropped (the newer case replaces it).
 */
public final class CanonicalDataReader {

    private CanonicalDataReader() {
    }

    public static List<CanonicalCase> read(Path exerciseDir) throws IOException {
        // JsonMapper.shared() is Jackson 3's immutable, thread-safe default mapper.
        JsonNode root = JsonMapper.shared().readTree(Files.readString(exerciseDir.resolve("canonical-data.json")));
        List<JsonNode> leaves = new ArrayList<>();
        collectLeaves(root.get("cases"), leaves);

        Set<String> reimplemented = new HashSet<>();
        for (JsonNode leaf : leaves) {
            if (leaf.has("reimplements")) {
                reimplemented.add(leaf.get("reimplements").asString());
            }
        }
        return leaves.stream()
                .filter(leaf -> !reimplemented.contains(leaf.get("uuid").asString()))
                .map(CanonicalDataReader::toCase)
                .toList();
    }

    private static void collectLeaves(JsonNode cases, List<JsonNode> leaves) {
        for (JsonNode node : cases.values()) {
            if (node.has("cases")) {
                collectLeaves(node.get("cases"), leaves);
            } else {
                leaves.add(node);
            }
        }
    }

    private static CanonicalCase toCase(JsonNode node) {
        List<String> scenarios = node.has("scenarios")
                ? node.get("scenarios").values().stream().map(JsonNode::asString).toList()
                : List.of();
        return new CanonicalCase(node.get("uuid").asString(), node.get("description").asString(),
                node.get("property").asString(), node.get("input"), node.get("expected"), scenarios);
    }
}
