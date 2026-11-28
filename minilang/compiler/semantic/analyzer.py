"""Análise semântica: liga cada uso à sua declaração, calcula os tipos e confere as regras da linguagem

Percorre a AST na ordem do programa e anota symbol, type e scope nos próprios nós.
"""

from ..common.diagnostics import Diagnostic, Phase
from ..syntax.grammar import (ADDITIVE_OPERATORS, EQUALITY_OPERATORS, MULTIPLICATIVE_OPERATORS,
                              ORDERING_OPERATORS)
from ..syntax.visitor import Visitor
from .symbols import Scope, Symbol
from .types import TYPE_BY_KEYWORD, Type

ARITHMETIC_OPERATORS = ADDITIVE_OPERATORS + MULTIPLICATIVE_OPERATORS


def operand_rule(operator_type):
    """O tipo que o operador exige dos dois operandos e o tipo do resultado"""
    if operator_type in ARITHMETIC_OPERATORS:
        return Type.INT, Type.INT
    if operator_type in ORDERING_OPERATORS:
        return Type.INT, Type.BOOL
    return Type.BOOL, Type.BOOL         # AND e OR


class SemanticAnalyzer(Visitor):

    def __init__(self):
        self.scope = Scope()        # o escopo global
        self.symbols = []           # todos os simbolos criados, na ordem: continuam aqui depois que o bloco fecha
        self.diagnostics = []

    def analyze(self, program):
        self.visit(program)
        return self.symbols, self.diagnostics

    def error(self, token, message: str) -> None:
        self.diagnostics.append(Diagnostic(Phase.SEMANTIC, token.line, token.column, message, token.lexeme))

    # --- Escopos e nomes ---
    def open_scope(self) -> Scope:
        self.scope = Scope(self.scope)
        return self.scope

    def close_scope(self) -> None:
        self.scope = self.scope.parent

    def resolve(self, token):
        symbol = self.scope.resolve(token.lexeme)
        if symbol is None:
            self.error(token, f"'{token.lexeme}' nao foi declarado")
        return symbol

    # --- Comandos ---
    def visit_program(self, node):
        for item in node.items:
            self.visit(item)

    def visit_block(self, node):
        node.scope = self.open_scope()
        for item in node.items:
            self.visit(item)
        self.close_scope()

    def visit_declaration(self, node):
        name = node.token.lexeme

        # so o escopo atual conta: declarar de novo num bloco de dentro é sombreamento, nao erro
        previous = self.scope.lookup_local(name)
        if previous is not None:
            position = f"{previous.token.line}:{previous.token.column}"
            self.error(node.token, f"'{name}' ja foi declarado em {position}")
            return

        node.symbol = Symbol(len(self.symbols), name, TYPE_BY_KEYWORD[node.keyword.type], node.token)
        self.scope.declare(node.symbol)
        self.symbols.append(node.symbol)

    def visit_assignment(self, node):
        node.symbol = self.resolve(node.token)
        value_type = self.visit(node.value)

        if node.symbol is None or value_type is Type.ERROR:
            return

        if node.symbol.type is not value_type:
            self.error(node.token, f"'{node.symbol.name}' é {node.symbol.type.value} "
                                   f"e a expressao atribuida é {value_type.value}")

    def visit_output(self, node):
        # int e bool podem ser impressos, entao aqui so resta analisar a expressao
        self.visit(node.value)

    def visit_if(self, node):
        self.check_condition(node)
        self.visit(node.then_branch)
        if node.else_branch is not None:
            self.visit(node.else_branch)

    def visit_while(self, node):
        self.check_condition(node)
        self.visit(node.body)

    def visit_for(self, node):
        # o cabeçalho tem escopo proprio: a variavel declarada nele some depois do laço
        node.scope = self.open_scope()
        if node.initializer is not None:
            self.visit(node.initializer)
        if node.condition is not None:
            self.check_condition(node)
        if node.increment is not None:
            self.visit(node.increment)
        self.visit(node.body)
        self.close_scope()

    def check_condition(self, node) -> None:
        condition_type = self.visit(node.condition)
        if condition_type is Type.INT:
            self.error(node.token, f"condicao do '{node.token.lexeme}' deve ser bool, encontrado int")

    # --- Expressões: cada visita anota o tipo no nó e devolve ele ---
    def visit_integer(self, node):
        node.type = Type.INT
        return node.type

    def visit_boolean(self, node):
        node.type = Type.BOOL
        return node.type

    def visit_variable(self, node):
        node.symbol = self.resolve(node.token)
        if node.symbol is None:
            node.type = Type.ERROR
        else:
            node.type = node.symbol.type
        return node.type

    def visit_binary(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        node.type = self.binary_type(node.token, left, right)
        return node.type

    def binary_type(self, operator, left, right):
        if left is Type.ERROR or right is Type.ERROR:
            return Type.ERROR

        if operator.type in EQUALITY_OPERATORS:
            if left is right:
                return Type.BOOL
            expected = "int e int, ou bool e bool"
        else:
            operand, result = operand_rule(operator.type)
            if left is operand and right is operand:
                return result
            expected = f"{operand.value} e {operand.value}"

        self.error(operator, f"operador '{operator.lexeme}' exige {expected}, "
                             f"encontrado {left.value} e {right.value}")
        return Type.ERROR
