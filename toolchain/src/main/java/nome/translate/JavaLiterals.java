package nome.translate;

/** Java source literals, shared by the translator and the Exercism test generator. */
public final class JavaLiterals {

    private JavaLiterals() {
    }

    /** A quoted Java string literal; non-ASCII characters become {@code \\uXXXX} escapes. */
    public static String string(String value) {
        StringBuilder java = new StringBuilder("\"");
        for (char c : value.toCharArray()) {
            switch (c) {
                case '"' -> java.append("\\\"");
                case '\\' -> java.append("\\\\");
                case '\n' -> java.append("\\n");
                case '\r' -> java.append("\\r");
                case '\t' -> java.append("\\t");
                default -> {
                    if (c < 0x20 || c > 0x7e) {
                        java.append(String.format("\\u%04x", (int) c));
                    } else {
                        java.append(c);
                    }
                }
            }
        }
        return java.append('"').toString();
    }
}
