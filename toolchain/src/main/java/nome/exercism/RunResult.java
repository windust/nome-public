package nome.exercism;

import java.util.List;
import nome.ast.Diagnostic;
import tools.jackson.databind.json.JsonMapper;

/**
 * The output contract of {@code nome exercism run}. {@code status} is one of {@code passed},
 * {@code failed}, {@code compile_error}, {@code parse_error}, {@code unsupported}.
 */
public record RunResult(String exercise, String grammar, String status, List<CaseResult> cases,
        List<Diagnostic> diagnostics) {

    public RunResult {
        cases = List.copyOf(cases);
        diagnostics = List.copyOf(diagnostics);
    }

    static RunResult withoutCases(String exercise, String grammar, String status, List<Diagnostic> diagnostics) {
        return new RunResult(exercise, grammar, status, List.of(), diagnostics);
    }

    public boolean passed() {
        return status.equals("passed");
    }

    /** One JSON object; Jackson 3 serializes records by their components, in order. */
    public String toJson() {
        return JsonMapper.shared().writeValueAsString(this);
    }
}
