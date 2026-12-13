package nome.translate;

import java.util.Set;

/** Maps Nome identifiers to legal Java identifiers. Nome names that are Java reserved words get a trailing underscore. */
final class JavaNames {

    private static final Set<String> RESERVED = Set.of(
            "abstract", "assert", "boolean", "break", "byte", "case", "catch", "char", "class", "const",
            "continue", "default", "do", "double", "else", "enum", "extends", "final", "finally", "float",
            "for", "goto", "if", "implements", "import", "instanceof", "int", "interface", "long", "native",
            "new", "package", "private", "protected", "public", "return", "short", "static", "strictfp",
            "super", "switch", "synchronized", "this", "throw", "throws", "transient", "try", "void",
            "volatile", "while", "true", "false", "null", "_", "var", "yield", "record", "sealed", "permits",
            "non-sealed", "when");

    private JavaNames() {
    }

    static String identifier(String nomeName) {
        return RESERVED.contains(nomeName) ? nomeName + "_" : nomeName;
    }
}
