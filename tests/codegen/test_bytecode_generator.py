"""Gerador de bytecode: expansão da RI, resolução dos saltos e os campos do artefato (seção F)"""

import pytest

from minilang.bytecode import opcodes
from minilang.bytecode.artifact import Artifact
from minilang.compiler.codegen.bytecode_generator import OPCODE_BY_OPERATOR

from tests.support import generate_bytecode


def listing(source: str) -> list:
    return generate_bytecode(source).listing().split("\n")


def test_assignment_example_3_7():
    artifact = generate_bytecode("int x;\nx = 2 + 3 * 4;\nprint(x);\n")

    assert artifact.listing().split("\n") == [
        "PUSH_INT 0", "STORE 0",
        "PUSH_INT 3", "PUSH_INT 4", "MUL", "STORE 1",
        "PUSH_INT 2", "LOAD 1", "ADD", "STORE 2",
        "LOAD 2", "STORE 0",
        "LOAD 0", "PRINT",
        "HALT",
    ]
    assert artifact.memory_types == ["int", "int", "int"]       # s0, t1 e t2


PROGRAMS = [
    # fonte vazio tambem termina em HALT
    ("", ["HALT"]),
    ("// so comentario", ["HALT"]),
    ("print(true);", ["PUSH_BOOL true", "PRINT", "HALT"]),
    ("bool b;", ["PUSH_BOOL false", "STORE 0", "HALT"]),

    # o rotulo do fim do if aponta pra instrucao seguinte, aqui o HALT
    ("if (true) { print(1); }", ["PUSH_BOOL true", "JMP_FALSE 4", "PUSH_INT 1", "PRINT", "HALT"]),
    ("if (1 < 2) { print(1); } else { print(2); }",
     ["PUSH_INT 1", "PUSH_INT 2", "LT", "STORE 0", "LOAD 0", "JMP_FALSE 9",
      "PUSH_INT 1", "PRINT", "JMP 11",
      "PUSH_INT 2", "PRINT",
      "HALT"]),

    # rotulos seguidos dividem o mesmo indice
    ("if (true) { if (false) { } }", ["PUSH_BOOL true", "JMP_FALSE 4", "PUSH_BOOL false", "JMP_FALSE 4", "HALT"]),

    # o JMP do fim do laço volta pro calculo da condicao (indice 2)
    ("int n; while (n < 2) { n = n + 1; }",
     ["PUSH_INT 0", "STORE 0",
      "LOAD 0", "PUSH_INT 2", "LT", "STORE 1", "LOAD 1", "JMP_FALSE 15",
      "LOAD 0", "PUSH_INT 1", "ADD", "STORE 2", "LOAD 2", "STORE 0",
      "JMP 2",
      "HALT"]),

    ("for (;;) { }", ["JMP 0", "HALT"]),
]


@pytest.mark.parametrize("source, expected", PROGRAMS)
def test_listing(source, expected):
    assert listing(source) == expected


@pytest.mark.parametrize("operator, opcode", list(OPCODE_BY_OPERATOR.items()))
def test_every_operator_has_its_opcode(operator, opcode):
    if opcode in opcodes.LOGICAL:
        source = f"print(true {operator} false);"
    else:
        source = f"print(8 {operator} 2);"

    # empilha esquerda, empilha direita, opera: a VM tira primeiro o operando direito
    assert listing(source)[:3] in (["PUSH_INT 8", "PUSH_INT 2", opcode], ["PUSH_BOOL true", "PUSH_BOOL false", opcode])
    assert opcode in opcodes.BINARY


SOURCES = [source for source, _ in PROGRAMS] + [
    "int x;\nx = 2 + 3 * 4;\nprint(x);\n",
    "int n; bool ativo; n = 2; ativo = true; while (ativo AND (n > 0)) { print(n); n = n - 1; } print(n == 0);",
    "int x; x = 7; { print(x); bool x; x = true; print(x); } print(x);",
    "int i; while (i < 2) { int k; k = k + 1; print(k); i = i + 1; }",
    "int a; while (a < 3) { if (a == 1) { print(a); } else { while (false) { } } a = a + 1; }",
    "for (int i; i < 3; i = i + 1) { print(i); }",
]


@pytest.mark.parametrize("source", SOURCES)
def test_every_jump_is_resolved_to_a_valid_index(source):
    artifact = generate_bytecode(source)

    for instruction in artifact.instructions:
        if instruction.opcode in opcodes.JUMPS:
            assert type(instruction.argument) is int
            assert 0 <= instruction.argument < len(artifact.instructions)


@pytest.mark.parametrize("source", SOURCES)
def test_artifact_fields_are_consistent(source):
    artifact = generate_bytecode(source)

    assert artifact.instructions[-1].opcode == opcodes.HALT
    assert len(artifact.source_map) == len(artifact.instructions)
    assert all(instruction.opcode in opcodes.ALL for instruction in artifact.instructions)

    for instruction in artifact.instructions:
        if instruction.opcode in (opcodes.LOAD, opcodes.STORE):
            assert 0 <= instruction.argument < len(artifact.memory_types)

    assert Artifact.from_json(artifact.to_json()) == artifact


STACK_EFFECT = {opcodes.PUSH_INT: 1, opcodes.PUSH_BOOL: 1, opcodes.LOAD: 1, opcodes.STORE: -1,
                opcodes.JMP: 0, opcodes.JMP_FALSE: -1, opcodes.PRINT: -1, opcodes.HALT: 0}


@pytest.mark.parametrize("source", SOURCES)
def test_each_record_leaves_the_stack_as_it_found(source):
    """Como cada trecho devolve a pilha na altura inicial, a soma em ordem nunca fica negativa e termina em zero"""
    height = 0
    for instruction in generate_bytecode(source).instructions:
        height += STACK_EFFECT.get(instruction.opcode, -1)      # as binarias tiram dois e poem um
        assert height >= 0
    assert height == 0


def test_one_memory_position_per_symbol_and_temporary():
    artifact = generate_bytecode("int x; bool b; b = x < 1; { int x; x = 5; }")

    # s0 int, s1 bool, t1 bool, s2 int (o x de dentro é outro simbolo)
    assert artifact.memory_types == ["int", "bool", "bool", "int"]


def test_source_map_points_to_the_operator_of_a_division():
    artifact = generate_bytecode("print(1 / 0);")
    division = [i for i, instruction in enumerate(artifact.instructions) if instruction.opcode == opcodes.DIV][0]

    assert artifact.source_map[division] == (1, 9)
    assert artifact.source_map[-1] is None          # o HALT nao vem de nenhum trecho do fonte
