package nome.ast;

import java.util.List;

/**
 * A closed sum type, {@code type Reason = InvalidSlot | Conflict(booking: BookingId)} (revision 1).
 * It lowers to a sealed Java interface with one record per variant.
 */
public record TypeDecl(String name, List<Variant> variants, SourceSpan span) {

    public TypeDecl {
        variants = List.copyOf(variants);
    }

    /** One case of a sum type. A variant without fields may be written with or without {@code ()}. */
    public record Variant(String name, List<Param> fields, SourceSpan span) {

        public Variant {
            fields = List.copyOf(fields);
        }
    }
}
