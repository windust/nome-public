package nome.exercism;

/** One graded canonical case. {@code outcome} is {@code passed}, {@code failed} or {@code timeout}. */
public record CaseResult(String uuid, String description, String outcome, String message) {
}
