package nome.ast;

import java.util.List;
import java.util.Optional;

/** Expressions. Operators are kept as their source text ({@code "+"}, {@code "&&"}, ...). */
public sealed interface Expr {

    SourceSpan span();

    record IntLit(long value, SourceSpan span) implements Expr {
    }

    record BoolLit(boolean value, SourceSpan span) implements Expr {
    }

    /** {@code value} holds the decoded string (escapes already resolved). */
    record StringLit(String value, SourceSpan span) implements Expr {
    }

    record ListLit(List<Expr> elements, SourceSpan span) implements Expr {
        public ListLit {
            elements = List.copyOf(elements);
        }
    }

    record Name(String name, SourceSpan span) implements Expr {
    }

    record Binary(String op, Expr left, Expr right, SourceSpan span) implements Expr {
    }

    record Unary(String op, Expr operand, SourceSpan span) implements Expr {
    }

    /** A call to a module function, a built-in, or a record constructor. */
    record Call(String callee, List<Expr> args, SourceSpan span) implements Expr {
        public Call {
            args = List.copyOf(args);
        }
    }

    record Field(Expr target, String name, SourceSpan span) implements Expr {
    }

    record Index(Expr target, Expr index, SourceSpan span) implements Expr {
    }

    /** {@code name = value}, one field of a named construction or a {@code with} update. */
    record NamedArg(String name, Expr value, SourceSpan span) {
    }

    /** Named construction of a record or sum-type variant, {@code Point(x = 1, y = 2)} (revision 1). */
    record Construct(String type, List<NamedArg> fields, SourceSpan span) implements Expr {
        public Construct {
            fields = List.copyOf(fields);
        }
    }

    /**
     * The copy-with update {@code b.with(status = Cancelled)} (revision 1). {@code method} is the name
     * written after the dot; only {@code with} is valid, which the translator checks.
     */
    record With(Expr target, String method, List<NamedArg> fields, SourceSpan span) implements Expr {
        public With {
            fields = List.copyOf(fields);
        }
    }

    /** {@code match (subject) { arms }}, exhaustive over a sum type (revision 1). */
    record Match(Expr subject, List<Arm> arms, SourceSpan span) implements Expr {
        public Match {
            arms = List.copyOf(arms);
        }
    }

    /**
     * One match arm. {@code binders} is empty for {@code Variant =>}, which ignores the fields; it is
     * present (maybe empty) for {@code Variant(a, b) =>}. A {@code variant} of {@code "_"} is a
     * catch-all, which the translator rejects.
     */
    record Arm(String variant, Optional<List<String>> binders, Expr body, SourceSpan span) {
        public Arm {
            binders = binders.map(List::copyOf);
        }
    }
}
