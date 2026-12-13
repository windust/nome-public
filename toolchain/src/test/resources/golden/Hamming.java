import nome.runtime.*;

public final class Hamming {
    private Hamming() {}

    public static long distance(String a, String b) {
        if (NomeRuntime.len(a) != NomeRuntime.len(b)) {
            throw new NomeError("strands must be of equal length");
        }
        long count = 0L;
        long i = 0L;
        while (i < NomeRuntime.len(a)) {
            if (!java.util.Objects.equals(NomeRuntime.charAt(a, i), NomeRuntime.charAt(b, i))) {
                count = count + 1L;
            }
            i = i + 1L;
        }
        return count;
    }
}
