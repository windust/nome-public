// Sketch 0: the placeholder Nome syntax. Deliberately plain and Java-like.
// Statements are separated by layout only (no semicolons).
// This grammar parses the union of revision 0 and revision 1. Each grammar variant
// (Sketch0Grammar) rejects the forms its revision does not have, after parsing.
grammar Sketch0;

file         : 'module' NAME decl* EOF ;
decl         : recordDecl | typeDecl | functionDecl ;
recordDecl   : 'record' NAME '(' params? ')' ;
typeDecl     : 'type' NAME '=' variant ('|' variant)* ;   // revision 1
variant      : NAME ('(' params? ')')? ;
functionDecl : 'fn' NAME '(' params? ')' ':' type block ;
params       : param (',' param)* ;
param        : NAME ':' type ;

type
    : 'List' '<' type '>'    # listType
    | NAME                   # namedType
    ;

block : '{' stmt* '}' ;

stmt
    : kind=('let' | 'var') NAME (':' type)? '=' expr # letStmt
    | NAME '=' expr                                  # assignStmt
    | ifStmt                                         # ifStatement
    | 'while' '(' expr ')' block                     # whileStmt
    | 'return' expr                                  # returnStmt
    | expr                                           # exprStmt
    ;

ifStmt : 'if' '(' expr ')' block ('else' (ifStmt | block))? ;

// Alternatives are listed from tightest to loosest binding, matching Java precedence.
expr
    : expr '.' NAME '(' namedArgs? ')'               # method      // revision 1: only .with(...)
    | expr '.' NAME                                  # field
    | expr '[' expr ']'                              # index
    | op=('!' | '-') expr                            # unary
    | expr op=('*' | '/' | '%') expr                 # binary
    | expr op=('+' | '-') expr                       # binary
    | expr op=('<' | '<=' | '>' | '>=') expr         # binary
    | expr op=('==' | '!=') expr                     # binary
    | expr op='&&' expr                              # binary
    | expr op='||' expr                              # binary
    | 'match' '(' expr ')' '{' arm* '}'              # match       // revision 1
    | NAME '(' namedArgs ')'                         # construct   // revision 1
    | NAME '(' args? ')'                             # call
    | NAME                                           # name
    | INT                                            # intLit
    | value=('true' | 'false')                       # boolLit
    | STRING                                         # stringLit
    | '[' args? ']'                                  # listLit
    | '(' expr ')'                                   # paren
    ;

args : expr (',' expr)* ;
namedArgs : namedArg (',' namedArg)* ;
namedArg  : NAME '=' expr ;
arm       : NAME ('(' binders? ')')? '=>' expr ;     // a NAME of "_" is a catch-all, rejected later
binders   : NAME (',' NAME)* ;

INT     : [0-9]+ ;
STRING  : '"' ( '\\' [\\"n] | ~[\\"\r\n] )* '"' ;
// Matches only when STRING cannot (no closing quote on the line, or a bad escape), so the
// error listener can report "unterminated string" at the opening quote.
UNTERMINATED_STRING : '"' ( '\\' [\\"n] | ~[\\"\r\n] )* ;
NAME    : [a-zA-Z_] [a-zA-Z_0-9]* ;
COMMENT : '//' ~[\r\n]* -> skip ;
WS      : [ \t\r\n]+ -> skip ;
