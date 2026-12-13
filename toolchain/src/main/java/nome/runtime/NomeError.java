package nome.runtime;

/** Thrown by Nome's built-in {@code fail(message)}. Unchecked, like every Nome error. */
public final class NomeError extends RuntimeException {

    public NomeError(String message) {
        super(message);
    }
}
