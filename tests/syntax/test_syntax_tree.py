"""Nós da AST: posição, valor dos literais, o visualizador e a ligação com o Visitor"""

import pytest

from minilang.compiler.common.diagnostics import Phase
from minilang.compiler.syntax.syntax_tree import Expression, Node
from minilang.compiler.syntax.tree_printer import format_tree
from minilang.compiler.syntax.visitor import Visitor

from tests.support import parse

EXAMPLE = "int x;\nx = 2 + 3 * 4;\nprint(x);\n"


def test_tree_of_the_assignment_example_3_3():
    program, _ = parse(EXAMPLE)
    assert format_tree(program).split("\n") == [
        "Programa",
        "|-- Declaracao(int x)",
        "|-- Atribuicao(x)",
        "|   +-- Binaria(+)",
        "|       |-- Inteiro(2)",
        "|       +-- Binaria(*)",
        "|           |-- Inteiro(3)",
        "|           +-- Inteiro(4)",
        "+-- Saida",
        "    +-- Variavel(x)",
    ]


def test_every_node_knows_its_position():
    program, _ = parse(EXAMPLE)
    declaration, assignment, output = program.items
    addition = assignment.value

    assert (declaration.token.line, declaration.token.column) == (1, 5)     # o nome, nao o 'int'
    assert (assignment.token.line, assignment.token.column) == (2, 1)
    assert (addition.token.line, addition.token.column) == (2, 7)           # o operador
    assert (addition.right.token.line, addition.right.token.column) == (2, 11)
    assert (output.token.line, output.token.column) == (3, 1)
    assert (output.value.token.line, output.value.token.column) == (3, 7)
    assert program.token is None


def test_literals_have_their_value():
    program, _ = parse("print(007); print(true); print(false);")
    values = [output.value.value for output in program.items]

    assert values == [7, True, False]
    assert type(values[0]) is int


def test_expressions_start_without_type():
    program, _ = parse("x = 1 + y;")
    addition = program.items[0].value

    assert isinstance(addition, Expression)
    assert addition.type is None
    assert addition.right.symbol is None
    assert not isinstance(program.items[0], Expression)


class NodeNames(Visitor):
    """Junta o nome do método chamado para cada nó, descendo pelos filhos"""

    def __init__(self):
        self.names = []

    def record(self, name, node):
        self.names.append(name)
        for child in node.children():
            self.visit(child)

    def visit_program(self, node):
        self.record("program", node)

    def visit_declaration(self, node):
        self.record("declaration", node)

    def visit_assignment(self, node):
        self.record("assignment", node)

    def visit_output(self, node):
        self.record("output", node)

    def visit_block(self, node):
        self.record("block", node)

    def visit_if(self, node):
        self.record("if", node)

    def visit_while(self, node):
        self.record("while", node)

    def visit_for(self, node):
        self.record("for", node)

    def visit_binary(self, node):
        self.record("binary", node)

    def visit_variable(self, node):
        self.record("variable", node)

    def visit_integer(self, node):
        self.record("integer", node)

    def visit_boolean(self, node):
        self.record("boolean", node)


def test_each_node_calls_its_own_visitor_method():
    source = "int x; x = 1; if (true) { print(x); } while (x < 2) { } for (;;) { }"
    program, _ = parse(source)

    visitor = NodeNames()
    visitor.visit(program)

    assert visitor.names == [
        "program", "declaration", "assignment", "integer",
        "if", "boolean", "block", "output", "variable",
        "while", "binary", "variable", "integer", "block",
        "for", "block",
    ]


def test_visitor_method_that_was_not_written_fails_loudly():
    program, _ = parse("print(1);")
    with pytest.raises(NotImplementedError):
        Visitor().visit(program)


def test_base_node_has_no_children_and_no_visit():
    node = Node()
    assert node.children() == []
    with pytest.raises(NotImplementedError):
        node.accept(Visitor())


def test_syntax_diagnostic_carries_the_phase():
    _, diagnostics = parse("print(2 + );")
    assert diagnostics[0].phase is Phase.SYNTAX
