package nome.runtime;

import java.util.List;

/** The fixed helper set that translated Nome code may call. Nothing else reaches Java. */
public final class NomeRuntime {

    private NomeRuntime() {
    }

    public static long len(String s) {
        return s.length();
    }

    public static long len(List<?> xs) {
        return xs.size();
    }

    public static String str(long n) {
        return Long.toString(n);
    }

    /** {@code s[i]}: the character at {@code i}, as a 1-character String. */
    public static String charAt(String s, long i) {
        return String.valueOf(s.charAt(Math.toIntExact(i)));
    }

    /** {@code xs[i]}. */
    public static <T> T at(List<T> xs, long i) {
        return xs.get(Math.toIntExact(i));
    }

    /**
     * {@code fail(message)}. The translator emits {@code throw new NomeError(...)} for a
     * {@code fail} statement so javac's flow analysis sees it; this method is the same
     * operation for code that calls the runtime directly.
     */
    public static void fail(String message) {
        throw new NomeError(message);
    }
}
