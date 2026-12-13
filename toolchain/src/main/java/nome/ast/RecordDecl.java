package nome.ast;

import java.util.List;

public record RecordDecl(String name, List<Param> fields, SourceSpan span) {

    public RecordDecl {
        fields = List.copyOf(fields);
    }
}
