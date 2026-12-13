package nome.ast;

import java.util.List;

public record FunctionDecl(String name, List<Param> params, TypeRef returnType, List<Stmt> body, SourceSpan span) {

    public FunctionDecl {
        params = List.copyOf(params);
        body = List.copyOf(body);
    }
}
