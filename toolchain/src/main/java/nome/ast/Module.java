package nome.ast;

import java.util.List;

/** The AST root: one Nome file declares exactly one module. */
public record Module(String name, List<RecordDecl> records, List<TypeDecl> types, List<FunctionDecl> functions,
        SourceSpan span) {

    public Module {
        records = List.copyOf(records);
        types = List.copyOf(types);
        functions = List.copyOf(functions);
    }
}
