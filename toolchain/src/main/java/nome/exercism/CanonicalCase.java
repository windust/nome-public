package nome.exercism;

import java.util.List;
import tools.jackson.databind.JsonNode;

/**
 * One test case from an exercise's {@code canonical-data.json}. {@code expected} is either a
 * value or {@code {"error": "message"}}. {@code scenarios} tags optional cases (e.g. "unicode").
 */
public record CanonicalCase(String uuid, String description, String property, JsonNode input, JsonNode expected,
        List<String> scenarios) {

    public CanonicalCase {
        scenarios = List.copyOf(scenarios);
    }

    public boolean expectsError() {
        return expected.isObject() && expected.has("error");
    }
}
