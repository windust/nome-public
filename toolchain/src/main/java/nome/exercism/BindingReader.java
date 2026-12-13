package nome.exercism;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import nome.ast.Param;
import nome.ast.TypeRef;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/**
 * Loads the hand-written binding for an exercise from the classpath resource
 * {@code exercism/bindings/<exercise>.json}. The file is also what the experiment harness reads
 * to tell an agent which signatures to write.
 */
public final class BindingReader {

    private BindingReader() {
    }

    /** The binding, or empty when the exercise is not bound (it is then {@code unsupported}). */
    public static Optional<Binding> forExercise(String exercise) {
        try (InputStream in = BindingReader.class.getResourceAsStream("/exercism/bindings/" + exercise + ".json")) {
            if (in == null) {
                return Optional.empty();
            }
            return Optional.of(toBinding(exercise, JsonMapper.shared().readTree(in)));
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    private static Binding toBinding(String exercise, JsonNode root) {
        Map<String, FunctionBinding> functions = new LinkedHashMap<>();
        for (Map.Entry<String, JsonNode> entry : root.get("functions").properties()) {
            List<Param> params = entry.getValue().get("params").values().stream()
                    .map(p -> new Param(p.get("name").asString(), parseType(p.get("type").asString())))
                    .toList();
            TypeRef returns = parseType(entry.getValue().get("returns").asString());
            functions.put(entry.getKey(), new FunctionBinding(entry.getKey(), params, returns));
        }
        List<String> excluded = root.has("excludedScenarios")
                ? root.get("excludedScenarios").values().stream().map(JsonNode::asString).toList()
                : List.of();
        return new Binding(exercise, root.get("module").asString(), functions, excluded);
    }

    /** Parses a Nome type as written in a binding: {@code Int}, {@code List<String>}, ... */
    static TypeRef parseType(String text) {
        String type = text.strip();
        if (type.startsWith("List<") && type.endsWith(">")) {
            return new TypeRef.ListType(parseType(type.substring("List<".length(), type.length() - 1)));
        }
        return new TypeRef.NamedType(type);
    }
}
