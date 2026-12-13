package nome;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.List;
import java.util.Optional;
import javax.tools.ToolProvider;
import nome.ast.Diagnostic;
import nome.compile.ByteClassLoader;
import nome.compile.CompileResult;
import nome.compile.InMemoryCompiler;
import nome.compile.JavaUnit;
import nome.grammar.Grammar;
import nome.grammar.Grammars;
import nome.grammar.ParseResult;
import nome.grammar.SourceFile;
import nome.runtime.NomeError;
import nome.translate.TranslateException;
import nome.translate.Translation;
import nome.translate.Translator;
import org.junit.jupiter.api.Test;

/**
 * Revision 1 (NOME-16): sum types (P-2), exhaustive {@code match} (P-3, P-4), named construction
 * (P-5), copy-with (P-7) and non-chaining comparisons (P-16), end to end: parse, translate, compile,
 * run. Also checks that {@code sketch0} stays revision 0.
 */
class Revision1Test {

    private static final String BOOKINGS = """
            module Bookings

            record Slot(start: Int, end: Int)
            record Booking(id: Int, slot: Slot, status: Status)

            type Status = Active | Cancelled
            type Reason = InvalidSlot | Conflict(booking: Int, other: Int)

            fn book(id: Int, start: Int, end: Int): Booking {
              return Booking(status = Active, slot = Slot(start = start, end = end), id = id)
            }

            fn cancel(b: Booking): Booking {
              return b.with(status = Cancelled)
            }

            fn isCancelled(b: Booking): Bool {
              return b.status == Cancelled
            }

            fn moved(id: Int): Int {
              let b: Booking = book(id, 1, 2).with(slot = Slot(start = 5, end = 9)).with(id = id + 1)
              return b.id * 100 + b.slot.start * 10 + b.slot.end
            }

            fn httpStatus(r: Reason): Int {
              return match (r) {
                InvalidSlot => 400
                Conflict(id, _) => 409 + id - id
              }
            }

            fn conflictWith(id: Int): Reason {
              return Conflict(booking = id, other = 0)
            }

            fn otherOf(r: Reason): Int {
              return match (r) {
                Conflict(_, other) => other
                InvalidSlot => fail("no other booking")
              }
            }

            fn describe(b: Booking): String {
              let label: String = match (b.status) {
                Active => "active"
                Cancelled => "cancelled"
              }
              return label + " " + str(b.id)
            }
            """;

    private final Grammars grammars = Grammars.builtIn();
    private final Grammar rev1 = grammars.byName("rev1");
    private final Grammar sketch0 = grammars.byName("sketch0");
    private final Translator translator = new Translator();
    private final InMemoryCompiler compiler = new InMemoryCompiler(ToolProvider.getSystemJavaCompiler());

    // ---- running revision 1 programs ----

    @Test
    void namedConstructionAndWithRun() throws Exception {
        Class<?> bookings = load(BOOKINGS);
        Object booked = call(bookings, "book", 7L, 1L, 2L);

        assertEquals(false, call(bookings, "isCancelled", booked));
        assertEquals(true, call(bookings, "isCancelled", call(bookings, "cancel", booked)));
        assertEquals("cancelled 7", call(bookings, "describe", call(bookings, "cancel", booked)));
        assertEquals(859L, call(bookings, "moved", 7L));
    }

    @Test
    void withLeavesTheOriginalUnchanged() throws Exception {
        Class<?> bookings = load(BOOKINGS);
        Object booked = call(bookings, "book", 7L, 1L, 2L);
        call(bookings, "cancel", booked);

        assertEquals("active 7", call(bookings, "describe", booked));
    }

    @Test
    void matchSelectsTheArmAndBindsFields() throws Exception {
        Class<?> bookings = load(BOOKINGS);

        assertEquals(409L, call(bookings, "httpStatus", call(bookings, "conflictWith", 3L)));
        assertEquals(0L, call(bookings, "otherOf", call(bookings, "conflictWith", 3L)));
    }

    @Test
    void failInAMatchArmStopsWithItsMessage() throws Exception {
        Class<?> bookings = load(BOOKINGS.replace("fn conflictWith", "fn invalid(): Reason {\n  return InvalidSlot\n}\n\nfn conflictWith"));
        Object invalid = call(bookings, "invalid");

        assertEquals(400L, call(bookings, "httpStatus", invalid));
        InvocationTargetException thrown = assertThrows(InvocationTargetException.class,
                () -> call(bookings, "otherOf", invalid));
        assertEquals(NomeError.class, thrown.getCause().getClass());
        assertEquals("no other booking", thrown.getCause().getMessage());
    }

    @Test
    void recordWithoutFieldsIsBuiltWithEmptyParentheses() throws Exception {
        Class<?> module = load("""
                module M
                record Empty()
                fn same(): Bool {
                  return Empty() == Empty()
                }
                """);

        assertEquals(true, call(module, "same"));
    }

    // ---- revision 1 rules, checked by the rev1 grammar ----

    @Test
    void positionalConstructionIsRejectedWithTheNamedForm() {
        assertEquals(List.of("4:10: build Slot by field name: Slot(start = ..., end = ...)"),
                parseErrors(rev1, "record Slot(start: Int, end: Int)\nfn f(): Slot {\n  return Slot(1, 2)\n}\n"));
    }

    @Test
    void comparisonsDoNotChain() {
        assertEquals(List.of("3:16: comparisons do not chain: write a < b && b < c, not a < b < c"),
                parseErrors(rev1, "fn f(a: Int, b: Int, c: Int): Bool {\n  return a < b < c\n}\n"));
    }

    @Test
    void localTypesAreStillRequired() {
        assertEquals(List.of("3:3: let n needs a type: write let n: <Type> = ..."),
                parseErrors(rev1, "fn f(): Int {\n  let n = 1\n  return n\n}\n"));
    }

    // ---- revision 1 rules, checked by the translator ----

    @Test
    void missingArmIsReportedWithAStubToPaste() {
        assertEquals(List.of("6:10: match on Reason misses Conflict: add Conflict(booking, other) => ..."),
                translateErrors("""
                        fn f(r: Reason): Int {
                          return match (r) {
                            InvalidSlot => 400
                          }
                        }
                        """));
    }

    @Test
    void catchAllArmIsRejected() {
        assertEquals(List.of("8:5: match on Reason cannot have a catch-all _: write one arm per variant,"
                        + " so adding a variant later shows every match to update"),
                translateErrors("""
                        fn f(r: Reason): Int {
                          return match (r) {
                            InvalidSlot => 400
                            _ => 409
                          }
                        }
                        """));
    }

    @Test
    void armsAreCheckedAgainstTheSubjectType() {
        assertEquals(List.of(
                        "8:5: Active is a variant of Status, not of Reason",
                        "9:5: Reason has no variant Oops; its variants are InvalidSlot, Conflict",
                        "10:5: InvalidSlot is matched twice",
                        // The malformed Conflict arm still counts as covering Conflict, so no "misses" error.
                        "11:5: Conflict has 2 field(s): write Conflict(booking, other), one name per field,"
                                + " or Conflict => to ignore them"),
                translateErrors("""
                        fn f(r: Reason): Int {
                          return match (r) {
                            InvalidSlot => 400
                            Active => 1
                            Oops => 2
                            InvalidSlot => 3
                            Conflict(id) => 409
                          }
                        }
                        """));
    }

    @Test
    void matchNeedsAClosedType() {
        assertEquals(List.of("6:10: match works on a closed type (type T = A | B), and Int is not one"),
                translateErrors("fn f(n: Int): Int {\n  return match (n) {\n    InvalidSlot => 1\n  }\n}\n"));
    }

    @Test
    void namedConstructionChecksItsFields() {
        assertEquals(List.of(
                        "6:26: Slot has no field stop; its fields are start, end",
                        "6:10: Slot is missing end: add end = ..."),
                translateErrors("fn f(): Slot {\n  return Slot(start = 1, stop = 2)\n}\n"));
        assertEquals(List.of("6:35: start is given twice"),
                translateErrors("fn f(): Slot {\n  return Slot(start = 1, end = 2, start = 3)\n}\n"));
        assertEquals(List.of("9:10: g is a function: pass its arguments by position, g(a, b)"),
                translateErrors("fn g(n: Int): Int {\n  return n\n}\nfn f(): Int {\n  return g(n = 1)\n}\n"));
    }

    @Test
    void variantWithFieldsNeedsThem() {
        assertEquals(List.of("6:10: Conflict has fields: build it with Conflict(booking = ..., other = ...)"),
                translateErrors("fn f(): Reason {\n  return Conflict\n}\n"));
    }

    @Test
    void withIsTheOnlyMethodAndNeedsARecord() {
        assertEquals(List.of("6:12: Nome has no method copy: the only call after a dot is .with(field = value, ...)"),
                translateErrors("fn f(s: Slot): Slot {\n  return s.copy(start = 1)\n}\n"));
        assertEquals(List.of("6:12: Reason is a closed type, so .with does not apply: match on it first"),
                translateErrors("fn f(r: Reason): Reason {\n  return r.with(booking = 1)\n}\n"));
        assertEquals(List.of("6:17: Slot has no field stop; its fields are start, end"),
                translateErrors("fn f(s: Slot): Slot {\n  return s.with(stop = 1)\n}\n"));
    }

    @Test
    void typeNamesMustDiffer() {
        assertEquals(List.of("5:1: Slot is declared twice: records, types, variants and the module need different names"),
                translateErrors("type Slot = A | B\n"));
    }

    // ---- sketch0 stays revision 0 ----

    @Test
    void sketch0RejectsRevision1Forms() {
        assertEquals(List.of(
                        "2:1: a type declaration is revision 1 syntax, which sketch0 does not have (use --grammar rev1)",
                        "4:10: match is revision 1 syntax, which sketch0 does not have (use --grammar rev1)"),
                parseErrors(sketch0, "type T = A | B\nfn f(t: T): Int {\n  return match (t) {\n    A => 1\n    B => 2\n  }\n}\n"));
        assertEquals(List.of(
                        "4:10: .with(...) is revision 1 syntax, which sketch0 does not have (use --grammar rev1)",
                        "4:10: construction by field name is revision 1 syntax, which sketch0 does not have (use --grammar rev1)"),
                parseErrors(sketch0, "record P(x: Int)\nfn f(): P {\n  return P(x = 1).with(x = 2)\n}\n"));
    }

    @Test
    void sketch0KeepsPositionalConstructionAndChainedComparisons() {
        assertEquals(List.of(), parseErrors(sketch0,
                "record P(x: Int)\nfn f(): P {\n  return P(1)\n}\nfn g(a: Int): Bool {\n  return (a < 1) == true\n}\n"));
        assertEquals(List.of(), parseErrors(sketch0, "fn f(a: Int, b: Int, c: Int): Bool {\n  return a < b < c\n}\n"));
    }

    // ---- helpers ----

    /** Parses {@code body} after a module header, so its first line is line 2. */
    private static List<String> parseErrors(Grammar grammar, String body) {
        ParseResult result = grammar.parse(new SourceFile("t.nome", "module M\n" + body));
        return messages(result.errors());
    }

    /** Translates {@code body} after a module line and three declarations, so its first line is line 5. */
    private List<String> translateErrors(String body) {
        String source = "module M\nrecord Slot(start: Int, end: Int)\ntype Status = Active | Cancelled\n"
                + "type Reason = InvalidSlot | Conflict(booking: Int, other: Int)\n" + body;
        ParseResult parsed = rev1.parse(new SourceFile("t.nome", source));
        assertEquals(List.of(), messages(parsed.errors()));
        TranslateException thrown = assertThrows(TranslateException.class,
                () -> translator.translate(parsed.module().orElseThrow()));
        return messages(thrown.diagnostics());
    }

    private static List<String> messages(List<Diagnostic> diagnostics) {
        return diagnostics.stream().map(d -> d.line() + ":" + d.column() + ": " + d.message()).toList();
    }

    private Class<?> load(String source) throws ClassNotFoundException {
        ParseResult parsed = rev1.parse(new SourceFile("t.nome", source));
        assertEquals(List.of(), messages(parsed.errors()));
        Translation translation = translator.translate(parsed.module().orElseThrow());
        CompileResult compiled = compiler.compile(List.of(new JavaUnit(
                translation.className(), translation.javaSource(), Optional.of(translation.sourceMap()))));
        assertTrue(compiled.success(), compiled.diagnostics() + "\n" + translation.javaSource());
        return new ByteClassLoader(compiled.classes(), getClass().getClassLoader()).loadClass(translation.className());
    }

    private static Object call(Class<?> module, String function, Object... args) throws Exception {
        for (Method method : module.getMethods()) {
            if (method.getName().equals(function) && method.getParameterCount() == args.length) {
                return method.invoke(null, args);
            }
        }
        throw new NoSuchMethodException(function);
    }
}
