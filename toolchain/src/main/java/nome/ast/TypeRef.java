package nome.ast;

/** A type as written in Nome source: {@code Int}, {@code Point}, {@code List<String>}. */
public sealed interface TypeRef {

    /** A built-in type ({@code Int}, {@code Bool}, {@code String}) or a record name. */
    record NamedType(String name) implements TypeRef {
        @Override
        public String toString() {
            return name;
        }
    }

    record ListType(TypeRef element) implements TypeRef {
        @Override
        public String toString() {
            return "List<" + element + ">";
        }
    }
}
