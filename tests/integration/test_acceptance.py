"""Os testes públicos de referência (seção G do trabalho final), do código-fonte até a saída da VM"""

import pytest

from tests.support import compile_and_run

# (fonte, saida esperada)
OUTPUT = [
    ("print(2 + 3 * 4);", ["14"]),
    ("print((2 + 3) * 4);", ["20"]),
    ("print(10 - 3 - 2);", ["5"]),
    ("print((0 - 7) / 2);", ["-3"]),
    ("print(true OR false AND false);", ["true"]),
    ("print((true OR false) AND false);", ["false"]),
    ("print((1 < 2) == true);", ["true"]),
    ("print(1 < 2 == true);", ["true"]),
    ("int x; bool b; print(x); print(b);", ["0", "false"]),

    # programa vazio ou so com comentario termina sem saida
    ("", []),
    ("// so comentario", []),
    ("{ } if (true) { } else { } while (false) { }", []),

    # laço com zero, uma e varias voltas
    ("int n; n = 0; while (n > 0) { print(n); n = n - 1; }", []),
    ("int n; n = 1; while (n > 0) { print(n); n = n - 1; }", ["1"]),
    ("int n; n = 3; while (n > 0) { print(n); n = n - 1; }", ["3", "2", "1"]),

    # os dois ramos do if/else
    ("if (1 < 2) { print(1); } else { print(2); }", ["1"]),
    ("if (2 < 1) { print(1); } else { print(2); }", ["2"]),

    # sombreamento (seção C) e reinicializacao dentro do laço (seção D)
    ("int x; x = 7; { print(x); bool x; x = true; print(x); } print(x);", ["7", "true", "7"]),
    ("int i; i = 0; while (i < 2) { int k; k = k + 1; print(k); i = i + 1; }", ["1", "1"]),

    # declaracao depois de comando, prefixo reservado, CRLF e TAB
    ("print(1); int x; x = 2; print(x);", ["1", "2"]),
    ("int ANDx; bool trueValue; ANDx = 5; print(ANDx); print(trueValue);", ["5", "false"]),
    ("int x;\r\n\tx = 3;\r\n\tprint(x);\r\n", ["3"]),

    # a divisao esta num ramo que nao executa
    ("if (false) { print(1 / 0); }", []),
]


@pytest.mark.parametrize("source, expected", OUTPUT)
def test_program_output(source, expected):
    assert compile_and_run(source) == (expected, [])


# (fonte, fase, posicoes dos diagnosticos)
FAILURES = [
    ("@x", "lexica", [(1, 1)]),

    ("print(2 + );", "sintatica", [(1, 11)]),
    ("if (true) print(1);", "sintatica", [(1, 11)]),
    ("int x = 2;", "sintatica", [(1, 7)]),
    ("print(-7);", "sintatica", [(1, 7)]),
    ("print(1 < 2 < 3);", "sintatica", [(1, 13)]),
    ("print(true == false == false);", "sintatica", [(1, 21)]),

    ("print(y);", "semantica", [(1, 7)]),
    ("int x; bool x;", "semantica", [(1, 13)]),
    ("int x; x = true;", "semantica", [(1, 8)]),
    ("print(1 == true);", "semantica", [(1, 9)]),
    ("if (1) { print(7); }", "semantica", [(1, 1)]),
    ("if (false) { print(y); }", "semantica", [(1, 20)]),
    ("z = y + 1;", "semantica", [(1, 1), (1, 5)]),
    ("int x;\r\n\tx = y;\r\n", "semantica", [(2, 6)]),        # a posicao conta o CRLF e o TAB certo

    ("print(1 / 0);", "execucao", [(1, 9)]),
    ("print(false AND (1 / 0 > 0));", "execucao", [(1, 20)]),   # sem curto-circuito
]


@pytest.mark.parametrize("source, phase, positions", FAILURES)
def test_program_failure(source, phase, positions):
    output, errors = compile_and_run(source)

    assert output == []
    assert errors == [(phase, line, column) for line, column in positions]


def test_output_before_an_execution_failure_is_kept():
    assert compile_and_run("print(1); print(1 / 0); print(2);") == (["1"], [("execucao", 1, 19)])


def test_each_run_of_the_same_source_gives_the_same_result():
    source = "int n; n = 2; while (n > 0) { print(n); n = n - 1; }"
    assert compile_and_run(source) == compile_and_run(source) == (["2", "1"], [])
