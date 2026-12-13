package nome.exercism;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * How an exercise's canonical data maps onto Nome: the module, the function per canonical
 * {@code property} (keys equal the Nome function names), and the scenarios left out because
 * the current grammar cannot express them.
 */
public record Binding(String exercise, String module, Map<String, FunctionBinding> functions,
        List<String> excludedScenarios) {

    public Binding {
        functions = Collections.unmodifiableMap(new LinkedHashMap<>(functions)); // keeps file order
        excludedScenarios = List.copyOf(excludedScenarios);
    }

    /** Whether a case is graded: none of its scenarios is excluded. */
    public boolean includes(CanonicalCase canonicalCase) {
        return canonicalCase.scenarios().stream().noneMatch(excludedScenarios::contains);
    }
}
