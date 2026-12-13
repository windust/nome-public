package nome.ast;

import java.util.Optional;

import java.util.List;

/** Statements. Sketch 0 has no void functions, so {@link Return} always carries a value. */
public sealed interface Stmt {

    SourceSpan span();

    /**
     * {@code let} (immutable) or {@code var} (mutable) declaration. {@code type} is empty when the
     * grammar variant lets the type be inferred from the value.
     */
    record Let(String name, Optional<TypeRef> type, Expr value, boolean mutable, SourceSpan span) implements Stmt {
    }

    record Assign(String name, Expr value, SourceSpan span) implements Stmt {
    }

    /** {@code otherwise} is empty when there is no else; an else-if is a nested {@code If}. */
    record If(Expr cond, List<Stmt> then, List<Stmt> otherwise, SourceSpan span) implements Stmt {
        public If {
            then = List.copyOf(then);
            otherwise = List.copyOf(otherwise);
        }
    }

    record While(Expr cond, List<Stmt> body, SourceSpan span) implements Stmt {
        public While {
            body = List.copyOf(body);
        }
    }

    record Return(Expr value, SourceSpan span) implements Stmt {
    }

    record ExprStmt(Expr expr, SourceSpan span) implements Stmt {
    }
}
