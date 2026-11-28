"""Testes do parser. As árvores são comparadas em uma linha: o rótulo do nó e, entre colchetes, os filhos"""

import pytest

from minilang.compiler.syntax.parser import ParseError, Parser
from minilang.compiler.lexical.tokens import TokenType

from tests.support import compact, parse, tokenize


def test_cursor():
    parser = Parser(tokenize("x;"))
    assert not parser.match(TokenType.PLUS)
    assert parser.match(TokenType.IDENT)

    with pytest.raises(ParseError) as raised:
        parser.expect(TokenType.IDENT, "identificador")
    assert str(raised.value.diagnostic) == "1:2: esperado identificador, encontrado ';'"

    parser.advance()
    assert parser.advance().type is TokenType.EOF       # advance nunca passa do EOF
    assert parser.at_end()


EXPRESSIONS = [
    # Trabalho 02, slide 6
    ("2 + 3 * 4", "Binaria(+)[Inteiro(2), Binaria(*)[Inteiro(3), Inteiro(4)]]"),
    ("(2 + 3) * 4", "Binaria(*)[Binaria(+)[Inteiro(2), Inteiro(3)], Inteiro(4)]"),
    ("10 - 3 - 2", "Binaria(-)[Binaria(-)[Inteiro(10), Inteiro(3)], Inteiro(2)]"),
    ("((x))", "Variavel(x)"),
    # Comparação e operadores lógicos
    ("x + 1 < 10", "Relacional(<)[Binaria(+)[Variavel(x), Inteiro(1)], Inteiro(10)]"),
    ("a OR b AND c", "Binaria(OR)[Variavel(a), Binaria(AND)[Variavel(b), Variavel(c)]]"),
    ("ativo AND x < 10", "Binaria(AND)[Variavel(ativo), Relacional(<)[Variavel(x), Inteiro(10)]]"),
    ("a OR b OR c", "Binaria(OR)[Binaria(OR)[Variavel(a), Variavel(b)], Variavel(c)]"),
    ("(true OR false) AND false", "Binaria(AND)[Binaria(OR)[Booleano(true), Booleano(false)], Booleano(false)]"),
    ("8 / 4 / 2", "Binaria(/)[Binaria(/)[Inteiro(8), Inteiro(4)], Inteiro(2)]"),
    # igualdade fica abaixo da relacional: uma de cada por nivel
    ("1 < 2 == true", "Relacional(==)[Relacional(<)[Inteiro(1), Inteiro(2)], Booleano(true)]"),
    ("(1 < 2) == true", "Relacional(==)[Relacional(<)[Inteiro(1), Inteiro(2)], Booleano(true)]"),
    ("1 == 2 < 3", "Relacional(==)[Inteiro(1), Relacional(<)[Inteiro(2), Inteiro(3)]]"),
    ("a != b AND c >= d", "Binaria(AND)[Relacional(!=)[Variavel(a), Variavel(b)], Relacional(>=)[Variavel(c), Variavel(d)]]"),
]


@pytest.mark.parametrize("source, expected", EXPRESSIONS)
def test_expression(source, expected):
    parser = Parser(tokenize(source))
    node = parser.expression()
    assert parser.at_end()
    assert compact(node) == expected


PROGRAMS = [
    ("", "Programa"),
    ("print(y);", "Programa[Saida[Variavel(y)]]"),
    ("int x;\nx = 2 + 3 * 4;\nprint(x);",
     "Programa[Declaracao(int x), Atribuicao(x)[Binaria(+)[Inteiro(2), Binaria(*)[Inteiro(3), Inteiro(4)]]], "
     "Saida[Variavel(x)]]"),
    ("bool b; b = true;", "Programa[Declaracao(bool b), Atribuicao(b)[Booleano(true)]]"),
    ("{ int y; { } }", "Programa[Bloco[Declaracao(int y), Bloco]]"),
    ("if (1 < 2) {} else {}", "Programa[If[Relacional(<)[Inteiro(1), Inteiro(2)], Bloco, Bloco]]"),
    ("while (x > 0) { }", "Programa[While[Relacional(>)[Variavel(x), Inteiro(0)], Bloco]]"),
    ("for (;;) { }", "Programa[For[Bloco]]"),
    ("for (int i; i < 3; i = i + 1) { }",
     "Programa[For[Declaracao(int i), Relacional(<)[Variavel(i), Inteiro(3)], "
     "Atribuicao(i)[Binaria(+)[Variavel(i), Inteiro(1)]], Bloco]]"),
    # programa e blocos vazios sao validos
    ("// so um comentario", "Programa"),
    ("{ }", "Programa[Bloco]"),
    ("if (true) { } else { }", "Programa[If[Booleano(true), Bloco, Bloco]]"),
    ("while (false) { }", "Programa[While[Booleano(false), Bloco]]"),
    # declaracao pode vir depois de comando
    ("print(1); int x; x = 2;", "Programa[Saida[Inteiro(1)], Declaracao(int x), Atribuicao(x)[Inteiro(2)]]"),
    # para encadear um if, ele vai dentro do bloco do else
    ("if (a) { } else { if (b) { } }", "Programa[If[Variavel(a), Bloco, Bloco[If[Variavel(b), Bloco]]]]"),
]


@pytest.mark.parametrize("source, expected", PROGRAMS)
def test_program(source, expected):
    program, diagnostics = parse(source)
    assert diagnostics == []
    assert compact(program) == expected


SYNTAX_ERRORS = [
    ("print(2 + );", "1:11: esperado numero, 'true', 'false', identificador ou '(', encontrado ')'"),
    ("print(-2);", "1:7: esperado numero, 'true', 'false', identificador ou '(', encontrado '-'"),
    ("x = 1 < 2 < 3;", "1:11: esperado ';', encontrado '<'"),
    ("print((2 + 3);", "1:14: esperado ')', encontrado ';'"),
    ("print(x)", "1:9: esperado ';', encontrado fim da entrada"),
    ("int x = 10;", "1:7: esperado ';', encontrado '='"),
    ("5 = x;", "1:1: esperado comando ('int', 'bool', 'print', 'if', 'while', 'for', '{' ou identificador), "
               "encontrado '5'"),
    ("}", "1:1: esperado fim da entrada, encontrado '}'"),
    ("{ int x;", "1:9: esperado '}', encontrado fim da entrada"),
    ("if (1 < 2) print(1);", "1:12: esperado '{', encontrado 'print'"),
    ("for (int i; i < 3) { }", "1:18: esperado ';', encontrado ')'"),
    # casos invalidos da seção G do trabalho final
    ("if (true) print(1);", "1:11: esperado '{', encontrado 'print'"),
    ("int x = 2;", "1:7: esperado ';', encontrado '='"),
    ("print(-7);", "1:7: esperado numero, 'true', 'false', identificador ou '(', encontrado '-'"),
    ("print(1 < 2 < 3);", "1:13: esperado ')', encontrado '<'"),
    ("print(true == false == false);", "1:21: esperado ')', encontrado '=='"),
    ("while (x) print(1);", "1:11: esperado '{', encontrado 'print'"),
    ("if (true) { } else print(1);", "1:20: esperado '{', encontrado 'print'"),
    ("else { }", "1:1: esperado comando ('int', 'bool', 'print', 'if', 'while', 'for', '{' ou identificador), "
                 "encontrado 'else'"),
    # dois erros: a análise para no primeiro
    ("print(2 + ); x = ;", "1:11: esperado numero, 'true', 'false', identificador ou '(', encontrado ')'"),
]


@pytest.mark.parametrize("source, message", SYNTAX_ERRORS)
def test_syntax_error(source, message):
    program, diagnostics = parse(source)
    assert program is None
    assert len(diagnostics) == 1
    assert str(diagnostics[0]) == message


def test_deep_nesting_becomes_a_diagnostic():
    program, diagnostics = parse("print(" + "(" * 1000 + "1" + ")" * 1000 + ");")
    assert program is None
    assert diagnostics[0].message == "expressao aninhada demais"


# Aula 07, slide 57: os oito casos da atividade
SLIDE_57 = [
    ("print(2 + 3 * 4);", True),
    ("print((2 + 3) * 4);", True),
    ("print(10 - 3 - 2);", True),
    ("print(2 + );", False),
    ("if (1 < 2) {}", True),
    ("if (1 < 2) {} else {}", True),
    ("if (1 < 2) print(1);", False),
    ("if (1 < 2) { if (2 < 3) {} } else {}", True),
]


@pytest.mark.parametrize("source, valid", SLIDE_57)
def test_slide_57(source, valid):
    program, _ = parse(source)
    assert (program is not None) == valid
