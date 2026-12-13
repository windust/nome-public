package nome.grammar;

import java.util.List;
import java.util.stream.Collectors;
import nome.grammar.sketch0.Sketch0Grammar;

/** The registry of grammar variants. Variants are built in: add one to {@link #builtIn()}. */
public final class Grammars {

    private final List<Grammar> grammars;

    public Grammars(List<Grammar> grammars) {
        this.grammars = List.copyOf(grammars);
    }

    /** The fixed list of variants compiled into the CLI. */
    public static Grammars builtIn() {
        return new Grammars(List.of(new Sketch0Grammar(), Sketch0Grammar.withInferredLocals(), Sketch0Grammar.revision1()));
    }

    public Grammar byName(String name) {
        return grammars.stream()
                .filter(g -> g.name().equals(name))
                .findFirst()
                .orElseThrow(() -> new IllegalArgumentException(
                        "unknown grammar: " + name + "; known: " + names()));
    }

    private String names() {
        return grammars.stream().map(Grammar::name).collect(Collectors.joining(", "));
    }
}
