package nome.exercism;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import nome.ast.Diagnostic;
import nome.ast.FunctionDecl;
import nome.ast.Module;
import nome.ast.Param;

/**
 * Checks a solution's AST against the binding before anything is compiled, so a wrong
 * signature is reported in Nome terms instead of as a javac error in the generated test.
 */
public final class SignatureCheck {

    private SignatureCheck() {
    }

    public static List<Diagnostic> check(Module module, Binding binding) {
        List<Diagnostic> diagnostics = new ArrayList<>();
        if (!module.name().equals(binding.module())) {
            diagnostics.add(Diagnostic.at(module.span(), "expected module " + binding.module()));
        }
        for (FunctionBinding expected : binding.functions().values()) {
            Optional<FunctionDecl> actual = module.functions().stream()
                    .filter(f -> f.name().equals(expected.name()))
                    .findFirst();
            String message = "expected " + expected.signature();
            if (actual.isEmpty()) {
                diagnostics.add(new Diagnostic(1, 1, message));
            } else if (!matches(actual.get(), expected)) {
                diagnostics.add(Diagnostic.at(actual.get().span(), message));
            }
        }
        return diagnostics;
    }

    /** Parameter names may differ: the generated test calls the function positionally. */
    private static boolean matches(FunctionDecl actual, FunctionBinding expected) {
        List<?> actualTypes = actual.params().stream().map(Param::type).toList();
        List<?> expectedTypes = expected.params().stream().map(Param::type).toList();
        return actualTypes.equals(expectedTypes) && actual.returnType().equals(expected.returns());
    }
}
