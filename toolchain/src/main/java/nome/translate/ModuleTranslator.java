package nome.translate;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;
import nome.ast.Diagnostic;
import nome.ast.Expr;
import nome.ast.FunctionDecl;
import nome.ast.Module;
import nome.ast.Param;
import nome.ast.RecordDecl;
import nome.ast.SourceSpan;
import nome.ast.Stmt;
import nome.ast.TypeDecl;
import nome.ast.TypeRef;

/**
 * Translates one module. Holds the per-translation state: the output being written, the
 * source map, and the diagnostics found so far. Each Nome statement is written on one Java
 * line, and that line is mapped to the statement's span.
 *
 * <p>The translator infers just enough types to choose the right Java form: {@code ==} on
 * Strings and records becomes {@code Objects.equals}, {@code s[i]} on a String becomes
 * {@code charAt}, and {@code String + Int} is rejected. Everything else is left to javac.
 *
 * <p>Revision 1 forms: a sum type becomes a sealed interface with one nested record per variant; a
 * {@code match} becomes a Java switch expression, after the translator has checked it is exhaustive
 * with no catch-all; named construction passes the fields in declaration order (which is also the
 * order they are evaluated in); {@code r.with(f = v)} calls a static helper, emitted at the end of
 * the class, that copies every other field.
 */
final class ModuleTranslator {

    private static final TypeRef INT = new TypeRef.NamedType("Int");
    private static final TypeRef BOOL = new TypeRef.NamedType("Bool");
    private static final TypeRef STRING = new TypeRef.NamedType("String");
    private static final String INDENT = "    ";

    // Java precedence levels, loosest to tightest; ATOM never needs parentheses.
    private static final int OR = 0;
    private static final int AND = 1;
    private static final int EQUALITY = 2;
    private static final int RELATIONAL = 3;
    private static final int ADDITIVE = 4;
    private static final int MULTIPLICATIVE = 5;
    private static final int UNARY = 6;
    private static final int ATOM = 7;
    private static final Map<String, Integer> PRECEDENCE = Map.ofEntries(
            Map.entry("||", OR), Map.entry("&&", AND),
            Map.entry("==", EQUALITY), Map.entry("!=", EQUALITY),
            Map.entry("<", RELATIONAL), Map.entry("<=", RELATIONAL),
            Map.entry(">", RELATIONAL), Map.entry(">=", RELATIONAL),
            Map.entry("+", ADDITIVE), Map.entry("-", ADDITIVE),
            Map.entry("*", MULTIPLICATIVE), Map.entry("/", MULTIPLICATIVE), Map.entry("%", MULTIPLICATIVE));

    private record VariantOf(TypeDecl type, TypeDecl.Variant variant) {
    }

    /** A copy-with helper: {@code record} with {@code updated} (in declaration order) replaced. */
    private record WithHelper(RecordDecl record, List<Param> updated) {
    }

    /** A translated expression: its Java text, its Nome type (null if unknown), its precedence. */
    private record Typed(String java, TypeRef type, int precedence) {
    }

    private final Module module;
    private final Map<String, RecordDecl> records;
    private final Map<String, FunctionDecl> functions;
    private final Map<String, TypeDecl> types;
    /** Each variant by name, with the sum type it belongs to. */
    private final Map<String, VariantOf> variants;
    /** The {@code with} helpers used so far, by Java method name. Emitted after the functions. */
    private final Map<String, WithHelper> withHelpers = new LinkedHashMap<>();
    private final StringBuilder out = new StringBuilder();
    private final Map<Long, SourceSpan> sourceMap = new HashMap<>();
    private final List<Diagnostic> diagnostics = new ArrayList<>();
    private long javaLine = 0;

    ModuleTranslator(Module module) {
        this.module = module;
        this.records = module.records().stream()
                .collect(Collectors.toMap(RecordDecl::name, Function.identity(), (first, second) -> first));
        this.functions = module.functions().stream()
                .collect(Collectors.toMap(FunctionDecl::name, Function.identity(), (first, second) -> first));
        this.types = module.types().stream()
                .collect(Collectors.toMap(TypeDecl::name, Function.identity(), (first, second) -> first));
        this.variants = new HashMap<>();
        for (TypeDecl type : module.types()) {
            type.variants().forEach(v -> variants.putIfAbsent(v.name(), new VariantOf(type, v)));
        }
    }

    Translation translate() {
        String className = module.name();
        line(0, "import nome.runtime.*;", null);
        line(0, "", null);
        line(0, "public final class " + className + " {", null);
        line(1, "private " + className + "() {}", null);
        for (RecordDecl record : module.records()) {
            line(0, "", null);
            line(1, "public record " + record.name() + "(" + params(record.fields()) + ") {}", record.span());
        }
        for (TypeDecl type : module.types()) {
            line(0, "", null);
            line(1, "public sealed interface " + type.name() + " {}", type.span());
            for (TypeDecl.Variant variant : type.variants()) {
                line(1, "public record " + variant.name() + "(" + params(variant.fields()) + ") implements "
                        + type.name() + " {}", variant.span());
            }
        }
        checkTypeNamesUnique();
        for (FunctionDecl function : module.functions()) {
            line(0, "", null);
            function(function);
        }
        for (Map.Entry<String, WithHelper> helper : withHelpers.entrySet()) {
            line(0, "", null);
            withHelper(helper.getKey(), helper.getValue());
        }
        line(0, "}", null);
        if (!diagnostics.isEmpty()) {
            throw new TranslateException(diagnostics);
        }
        return new Translation(className, out.toString(), new SourceMap(module.span().file(), sourceMap));
    }

    /** Records, sum types and variants all become nested Java types, so their names must differ. */
    private void checkTypeNamesUnique() {
        Set<String> seen = new LinkedHashSet<>();
        seen.add(module.name());
        for (RecordDecl record : module.records()) {
            unique(seen, record.name(), record.span());
        }
        for (TypeDecl type : module.types()) {
            unique(seen, type.name(), type.span());
            type.variants().forEach(v -> unique(seen, v.name(), v.span()));
        }
    }

    private void unique(Set<String> seen, String name, SourceSpan span) {
        if (!seen.add(name)) {
            diagnostics.add(Diagnostic.at(span, name + " is declared twice: records, types, variants and the module"
                    + " need different names"));
        }
    }

    private void withHelper(String javaName, WithHelper helper) {
        RecordDecl record = helper.record();
        Set<String> updated = helper.updated().stream().map(Param::name).collect(Collectors.toSet());
        String args = record.fields().stream()
                .map(f -> updated.contains(f.name()) ? JavaNames.identifier(f.name()) : "self$." + JavaNames.identifier(f.name()) + "()")
                .collect(Collectors.joining(", "));
        line(1, "private static " + record.name() + " " + javaName + "(" + record.name() + " self$"
                + (updated.isEmpty() ? "" : ", " + params(helper.updated())) + ") {", null);
        line(2, "return new " + record.name() + "(" + args + ");", null);
        line(1, "}", null);
    }

    private void function(FunctionDecl function) {
        line(1, "public static " + javaType(function.returnType()) + " " + JavaNames.identifier(function.name())
                + "(" + params(function.params()) + ") {", function.span());
        Map<String, TypeRef> scope = new HashMap<>();
        function.params().forEach(p -> scope.put(p.name(), p.type()));
        block(function.body(), scope, 2);
        line(1, "}", null);
    }

    private String params(List<Param> params) {
        return params.stream().map(p -> javaType(p.type()) + " " + JavaNames.identifier(p.name())).collect(Collectors.joining(", "));
    }

    // ---- statements ----

    /** Writes a block's statements; {@code outerScope} is copied so block locals stay local. */
    private void block(List<Stmt> stmts, Map<String, TypeRef> outerScope, int indent) {
        Map<String, TypeRef> scope = new HashMap<>(outerScope);
        for (Stmt stmt : stmts) {
            stmt(stmt, scope, indent);
        }
    }

    private void stmt(Stmt stmt, Map<String, TypeRef> scope, int indent) {
        switch (stmt) {
            case Stmt.Let let -> {
                Typed value = expr(let.value(), scope);
                TypeRef type = let.type().orElse(value.type());
                if (type == null) {
                    diagnostics.add(Diagnostic.at(let.span(), "cannot infer the type of " + let.name()
                            + ": write " + let.name() + ": <Type> = ..."));
                }
                scope.put(let.name(), type);
                line(indent, (let.mutable() ? "" : "final ") + (type == null ? "var" : javaType(type)) + " "
                        + JavaNames.identifier(let.name())
                        + " = " + value.java() + ";", let.span());
            }
            case Stmt.Assign assign ->
                    line(indent, JavaNames.identifier(assign.name()) + " = " + expr(assign.value(), scope).java() + ";", assign.span());
            case Stmt.If ifStmt -> ifChain(ifStmt, scope, indent, "");
            case Stmt.While loop -> {
                line(indent, "while (" + expr(loop.cond(), scope).java() + ") {", loop.span());
                block(loop.body(), scope, indent + 1);
                line(indent, "}", null);
            }
            case Stmt.Return ret -> line(indent, "return " + expr(ret.value(), scope).java() + ";", ret.span());
            case Stmt.ExprStmt exprStmt -> {
                if (isFailCall(exprStmt.expr())) {
                    // A throw statement, so javac knows the code after it is unreachable.
                    line(indent, "throw new NomeError(" + args(((Expr.Call) exprStmt.expr()).args(), scope) + ");",
                            exprStmt.span());
                } else {
                    line(indent, expr(exprStmt.expr(), scope).java() + ";", exprStmt.span());
                }
            }
        }
    }

    /** Writes {@code if}, flattening a nested If in the else branch into {@code } else if}. */
    private void ifChain(Stmt.If ifStmt, Map<String, TypeRef> scope, int indent, String prefix) {
        line(indent, prefix + "if (" + expr(ifStmt.cond(), scope).java() + ") {", ifStmt.span());
        block(ifStmt.then(), scope, indent + 1);
        List<Stmt> otherwise = ifStmt.otherwise();
        if (otherwise.isEmpty()) {
            line(indent, "}", null);
        } else if (otherwise.size() == 1 && otherwise.get(0) instanceof Stmt.If elseIf) {
            ifChain(elseIf, scope, indent, "} else ");
        } else {
            line(indent, "} else {", null);
            block(otherwise, scope, indent + 1);
            line(indent, "}", null);
        }
    }

    private boolean isFailCall(Expr expr) {
        return expr instanceof Expr.Call call && call.callee().equals("fail") && !functions.containsKey("fail");
    }

    // ---- expressions ----

    private Typed expr(Expr expr, Map<String, TypeRef> scope) {
        return switch (expr) {
            case Expr.IntLit literal -> atom(literal.value() + "L", INT);
            case Expr.BoolLit literal -> atom(String.valueOf(literal.value()), BOOL);
            case Expr.StringLit literal -> atom(JavaLiterals.string(literal.value()), STRING);
            case Expr.ListLit list -> {
                TypeRef element = list.elements().isEmpty() ? null : expr(list.elements().get(0), scope).type();
                yield atom("java.util.List.of(" + args(list.elements(), scope) + ")", new TypeRef.ListType(element));
            }
            case Expr.Name name -> name(name, scope);
            case Expr.Construct construct -> construct(construct, scope);
            case Expr.With with -> with(with, scope);
            case Expr.Match match -> match(match, scope);
            case Expr.Unary unary -> {
                String operand = wrap(expr(unary.operand(), scope), UNARY, false);
                if (operand.startsWith("-")) {
                    operand = "(" + operand + ")"; // avoid emitting "--x"
                }
                yield new Typed(unary.op() + operand, unary.op().equals("!") ? BOOL : INT, UNARY);
            }
            case Expr.Binary binary -> binary(binary, scope);
            case Expr.Call call -> call(call, scope);
            case Expr.Field field -> {
                Typed target = expr(field.target(), scope);
                yield atom(wrap(target, ATOM, false) + "." + JavaNames.identifier(field.name()) + "()", fieldType(target.type(), field.name()));
            }
            case Expr.Index index -> {
                Typed target = expr(index.target(), scope);
                String args = wrap(target, ATOM, false) + ", " + expr(index.index(), scope).java();
                if (STRING.equals(target.type())) {
                    yield atom("NomeRuntime.charAt(" + args + ")", STRING);
                }
                TypeRef element = target.type() instanceof TypeRef.ListType list ? list.element() : null;
                yield atom("NomeRuntime.at(" + args + ")", element);
            }
        };
    }

    private Typed binary(Expr.Binary binary, Map<String, TypeRef> scope) {
        String op = binary.op();
        int precedence = PRECEDENCE.get(op);
        Typed left = expr(binary.left(), scope);
        Typed right = expr(binary.right(), scope);
        String java = wrap(left, precedence, false) + " " + op + " " + wrap(right, precedence, true);
        return switch (op) {
            case "+" -> new Typed(java, plusType(binary, left.type(), right.type()), precedence);
            case "-", "*", "/", "%" -> new Typed(java, INT, precedence);
            case "==", "!=" -> {
                if (comparesByValue(left.type()) || comparesByValue(right.type())) {
                    String equals = "java.util.Objects.equals(" + left.java() + ", " + right.java() + ")";
                    yield op.equals("==") ? atom(equals, BOOL) : new Typed("!" + equals, BOOL, UNARY);
                }
                yield new Typed(java, BOOL, precedence);
            }
            default -> new Typed(java, BOOL, precedence); // relational, && and ||
        };
    }

    /** {@code +} adds two Ints or concatenates two Strings; mixing them needs {@code str(n)}. */
    private TypeRef plusType(Expr.Binary binary, TypeRef left, TypeRef right) {
        boolean leftString = STRING.equals(left);
        boolean rightString = STRING.equals(right);
        if (leftString != rightString && left != null && right != null) {
            diagnostics.add(Diagnostic.at(binary.span(),
                    "cannot add " + left + " and " + right + ": use str(n) to turn an Int into a String"));
        }
        return leftString || rightString ? STRING : INT;
    }

    /** Primitives compare with {@code ==}; Strings, records, lists, and unknowns by value. */
    private static boolean comparesByValue(TypeRef type) {
        return !INT.equals(type) && !BOOL.equals(type);
    }

    private Typed call(Expr.Call call, Map<String, TypeRef> scope) {
        String name = call.callee();
        String args = args(call.args(), scope);
        if (functions.containsKey(name)) {
            return atom(JavaNames.identifier(name) + "(" + args + ")", functions.get(name).returnType());
        }
        if (records.containsKey(name)) {
            return atom("new " + name + "(" + args + ")", new TypeRef.NamedType(name));
        }
        if (variants.containsKey(name)) {
            return atom("new " + name + "(" + args + ")", new TypeRef.NamedType(variants.get(name).type().name()));
        }
        return switch (name) {
            case "len" -> atom("NomeRuntime.len(" + args + ")", INT);
            case "str" -> atom("NomeRuntime.str(" + args + ")", STRING);
            case "fail" -> atom("NomeRuntime.fail(" + args + ")", null);
            default -> {
                diagnostics.add(Diagnostic.at(call.span(), "unknown function " + name
                        + ": sketch 0 has the built-ins len, str, fail and this module's functions and records"));
                yield atom(name + "(" + args + ")", null);
            }
        };
    }

    /** A local, or a variant with no fields used as a value ({@code Cancelled}). */
    private Typed name(Expr.Name name, Map<String, TypeRef> scope) {
        if (!scope.containsKey(name.name()) && variants.containsKey(name.name())) {
            VariantOf variant = variants.get(name.name());
            if (!variant.variant().fields().isEmpty()) {
                diagnostics.add(Diagnostic.at(name.span(), name.name() + " has fields: build it with "
                        + stub(variant.variant(), " = ...")));
            }
            return atom("new " + name.name() + "()", new TypeRef.NamedType(variant.type().name()));
        }
        return atom(JavaNames.identifier(name.name()), scope.get(name.name()));
    }

    /** {@code Point(x = 1, y = 2)}: arguments go to the Java constructor in declaration order. */
    private Typed construct(Expr.Construct construct, Map<String, TypeRef> scope) {
        String name = construct.type();
        List<Param> fields;
        TypeRef type;
        if (records.containsKey(name)) {
            fields = records.get(name).fields();
            type = new TypeRef.NamedType(name);
        } else if (variants.containsKey(name)) {
            fields = variants.get(name).variant().fields();
            type = new TypeRef.NamedType(variants.get(name).type().name());
        } else {
            diagnostics.add(Diagnostic.at(construct.span(), functions.containsKey(name)
                    ? name + " is a function: pass its arguments by position, " + name + "(a, b)"
                    : "unknown record or variant " + name));
            return atom("null", null);
        }
        Map<String, String> given = namedArgs(name, fields, construct.fields(), scope);
        List<String> missing = fields.stream().map(Param::name).filter(f -> !given.containsKey(f)).toList();
        if (!missing.isEmpty()) {
            diagnostics.add(Diagnostic.at(construct.span(), name + " is missing " + String.join(", ", missing) + ": add "
                    + missing.stream().map(f -> f + " = ...").collect(Collectors.joining(", "))));
        }
        String args = fields.stream().map(f -> given.getOrDefault(f.name(), "null")).collect(Collectors.joining(", "));
        return atom("new " + name + "(" + args + ")", type);
    }

    /**
     * Translates {@code name = value} arguments against {@code fields}, reporting unknown and repeated
     * names. Returns the Java text of each value by field name.
     */
    private Map<String, String> namedArgs(String owner, List<Param> fields, List<Expr.NamedArg> args,
            Map<String, TypeRef> scope) {
        Set<String> known = fields.stream().map(Param::name).collect(Collectors.toSet());
        Map<String, String> given = new HashMap<>();
        for (Expr.NamedArg arg : args) {
            String java = expr(arg.value(), scope).java();
            if (!known.contains(arg.name())) {
                diagnostics.add(Diagnostic.at(arg.span(), owner + " has no field " + arg.name() + "; its fields are "
                        + (fields.isEmpty() ? "none" : fields.stream().map(Param::name).collect(Collectors.joining(", ")))));
            } else if (given.putIfAbsent(arg.name(), java) != null) {
                diagnostics.add(Diagnostic.at(arg.span(), arg.name() + " is given twice"));
            }
        }
        return given;
    }

    /** {@code r.with(f = v)}: a new record equal to {@code r} except for the named fields. */
    private Typed with(Expr.With with, Map<String, TypeRef> scope) {
        Typed target = expr(with.target(), scope);
        if (!with.method().equals("with")) {
            diagnostics.add(Diagnostic.at(with.span(), "Nome has no method " + with.method()
                    + ": the only call after a dot is .with(field = value, ...)"));
            return atom("null", null);
        }
        RecordDecl record = target.type() instanceof TypeRef.NamedType named ? records.get(named.name()) : null;
        if (record == null) {
            String why = target.type() == null
                    ? "cannot tell the type of the value before .with: give it a typed let first"
                    : types.containsKey(target.type().toString())
                            ? target.type() + " is a closed type, so .with does not apply: match on it first"
                            : ".with works on records, not on " + target.type();
            diagnostics.add(Diagnostic.at(with.span(), why));
            return atom("null", null);
        }
        if (with.fields().isEmpty()) {
            diagnostics.add(Diagnostic.at(with.span(), ".with needs at least one field = value"));
        }
        Map<String, String> given = namedArgs(record.name(), record.fields(), with.fields(), scope);
        List<Param> updated = record.fields().stream().filter(f -> given.containsKey(f.name())).toList();
        String helper = "with$" + record.name() + updated.stream().map(f -> "$" + f.name()).collect(Collectors.joining());
        withHelpers.putIfAbsent(helper, new WithHelper(record, updated));
        String args = updated.stream().map(f -> ", " + given.get(f.name())).collect(Collectors.joining());
        return atom(helper + "(" + target.java() + args + ")", target.type());
    }

    /** {@code match}: exhaustive over a sum type, with no catch-all (P-3), as a Java switch expression. */
    private Typed match(Expr.Match match, Map<String, TypeRef> scope) {
        Typed subject = expr(match.subject(), scope);
        TypeDecl type = subject.type() instanceof TypeRef.NamedType named ? types.get(named.name()) : null;
        if (type == null) {
            diagnostics.add(Diagnostic.at(match.span(), subject.type() == null
                    ? "cannot tell the type of the match subject: give it a typed let first"
                    : "match works on a closed type (type T = A | B), and " + subject.type() + " is not one"));
            return atom("null", null);
        }
        Map<String, TypeDecl.Variant> byName = new LinkedHashMap<>();
        type.variants().forEach(v -> byName.put(v.name(), v));
        Set<String> covered = new LinkedHashSet<>();
        boolean catchAll = false;
        TypeRef resultType = null;
        List<String> cases = new ArrayList<>();
        for (Expr.Arm arm : match.arms()) {
            TypeDecl.Variant variant = byName.get(arm.variant());
            if (arm.variant().equals("_")) {
                catchAll = true;
                diagnostics.add(Diagnostic.at(arm.span(), "match on " + type.name() + " cannot have a catch-all _:"
                        + " write one arm per variant, so adding a variant later shows every match to update"));
                continue;
            }
            if (variant == null) {
                diagnostics.add(Diagnostic.at(arm.span(), variants.containsKey(arm.variant())
                        ? arm.variant() + " is a variant of " + variants.get(arm.variant()).type().name() + ", not of " + type.name()
                        : type.name() + " has no variant " + arm.variant() + "; its variants are " + String.join(", ", byName.keySet())));
                continue;
            }
            if (!covered.add(variant.name())) {
                diagnostics.add(Diagnostic.at(arm.span(), variant.name() + " is matched twice"));
                continue;
            }
            Map<String, TypeRef> armScope = new HashMap<>(scope);
            String pattern = variant.name() + " _";
            if (arm.binders().isPresent()) {
                List<String> binders = arm.binders().get();
                if (binders.size() != variant.fields().size()) {
                    diagnostics.add(Diagnostic.at(arm.span(), variant.name() + " has " + variant.fields().size()
                            + " field(s): write " + stub(variant, "") + ", one name per field, or " + variant.name()
                            + " => to ignore them"));
                    continue;
                }
                for (int i = 0; i < binders.size(); i++) {
                    if (!binders.get(i).equals("_")) {
                        armScope.put(binders.get(i), variant.fields().get(i).type());
                    }
                }
                pattern = variant.name() + "(" + binders.stream()
                        .map(b -> b.equals("_") ? "var _" : "var " + JavaNames.identifier(b))
                        .collect(Collectors.joining(", ")) + ")";
            }
            if (isFailCall(arm.body())) {
                cases.add("case " + pattern + " -> throw new NomeError(" + args(((Expr.Call) arm.body()).args(), armScope) + ");");
            } else {
                Typed body = expr(arm.body(), armScope);
                resultType = resultType == null ? body.type() : resultType;
                cases.add("case " + pattern + " -> " + body.java() + ";");
            }
        }
        List<TypeDecl.Variant> missing = type.variants().stream().filter(v -> !covered.contains(v.name())).toList();
        if (!missing.isEmpty() && !catchAll) {
            diagnostics.add(Diagnostic.at(match.span(), "match on " + type.name() + " misses "
                    + missing.stream().map(TypeDecl.Variant::name).collect(Collectors.joining(", ")) + ": add "
                    + missing.stream().map(v -> stub(v, "") + " => ...").collect(Collectors.joining(" and "))));
        }
        return atom("(switch (" + subject.java() + ") { " + String.join(" ", cases) + " })", resultType);
    }

    /** {@code Conflict(booking<suffix>)}, or just the name for a variant without fields. */
    private static String stub(TypeDecl.Variant variant, String suffix) {
        if (variant.fields().isEmpty()) {
            return variant.name();
        }
        return variant.name() + "(" + variant.fields().stream().map(f -> f.name() + suffix)
                .collect(Collectors.joining(", ")) + ")";
    }

    private String args(List<Expr> args, Map<String, TypeRef> scope) {
        return args.stream().map(a -> expr(a, scope).java()).collect(Collectors.joining(", "));
    }

    private TypeRef fieldType(TypeRef recordType, String field) {
        if (recordType instanceof TypeRef.NamedType named && records.containsKey(named.name())) {
            return records.get(named.name()).fields().stream()
                    .filter(f -> f.name().equals(field))
                    .map(Param::type)
                    .findFirst()
                    .orElse(null);
        }
        return null;
    }

    private static Typed atom(String java, TypeRef type) {
        return new Typed(java, type, ATOM);
    }

    /** Parenthesizes an operand that binds looser than its parent (or equally, on the right). */
    private static String wrap(Typed operand, int parentPrecedence, boolean rightOperand) {
        boolean needsParens = operand.precedence() < parentPrecedence
                || (rightOperand && operand.precedence() == parentPrecedence);
        return needsParens ? "(" + operand.java() + ")" : operand.java();
    }

    // ---- types ----

    private static String javaType(TypeRef type) {
        return switch (type) {
            case TypeRef.ListType list -> "java.util.List<" + boxedType(list.element()) + ">";
            case TypeRef.NamedType named -> switch (named.name()) {
                case "Int" -> "long";
                case "Bool" -> "boolean";
                default -> named.name(); // String, or a record name
            };
        };
    }

    private static String boxedType(TypeRef type) {
        if (INT.equals(type)) {
            return "Long";
        }
        if (BOOL.equals(type)) {
            return "Boolean";
        }
        return javaType(type);
    }

    // ---- output ----

    /** Appends one Java line and, when {@code span} is given, maps it to that Nome span. */
    private void line(int indent, String text, SourceSpan span) {
        javaLine++;
        if (span != null) {
            sourceMap.put(javaLine, span);
        }
        out.append(text.isEmpty() ? "" : INDENT.repeat(indent) + text).append('\n');
    }
}
