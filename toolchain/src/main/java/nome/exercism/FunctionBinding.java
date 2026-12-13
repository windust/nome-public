package nome.exercism;

import java.util.List;
import java.util.stream.Collectors;
import nome.ast.Param;
import nome.ast.TypeRef;

/**
 * The Nome function a canonical {@code property} maps to. Canonical {@code input} values are
 * bound to {@code params} by name; the call itself is positional.
 */
public record FunctionBinding(String name, List<Param> params, TypeRef returns) {

    public FunctionBinding {
        params = List.copyOf(params);
    }

    /** The signature as shown to solution authors, e.g. {@code distance(String, String): Int}. */
    public String signature() {
        return name + "(" + params.stream().map(p -> p.type().toString()).collect(Collectors.joining(", "))
                + "): " + returns;
    }
}
