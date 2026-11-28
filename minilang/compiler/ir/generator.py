"""Gerador de RI: traduz a AST anotada para a lista de registros

So roda depois de uma análise semântica sem erros, entao todo nó ja tem símbolo e tipo.
"""

from ..semantic.types import Type
from ..syntax.visitor import Visitor
from .instructions import BinaryOp, Constant, Copy, Goto, IfFalse, Label, Print, Temp

# o que cada execucao de uma declaracao grava na variavel
DEFAULT_VALUE = {
    Type.INT: Constant(0, Type.INT),
    Type.BOOL: Constant(False, Type.BOOL),
}


def position(token) -> tuple:
    return (token.line, token.column)


class IRGenerator(Visitor):

    def __init__(self):
        self.records = []
        self.temp_count = 0
        self.label_count = 0

    def generate(self, program) -> list:
        self.visit(program)
        return self.records

    def emit(self, record) -> None:
        self.records.append(record)

    def new_temp(self, type: Type) -> Temp:
        self.temp_count += 1
        return Temp(self.temp_count, type)

    def new_label(self) -> Label:
        self.label_count += 1
        return Label(self.label_count)

    # --- Expressões: cada visita devolve o operando que guarda o resultado ---
    def visit_integer(self, node):
        return Constant(node.value, Type.INT)

    def visit_boolean(self, node):
        return Constant(node.value, Type.BOOL)

    def visit_variable(self, node):
        return node.symbol

    def visit_binary(self, node):
        # esquerda antes da direita, e os dois sempre: AND e OR nao tem curto-circuito
        left = self.visit(node.left)
        right = self.visit(node.right)

        result = self.new_temp(node.type)
        self.emit(BinaryOp(result, node.token.lexeme, left, right, position(node.token)))
        return result

    # --- Comandos ---
    def visit_program(self, node):
        for item in node.items:
            self.visit(item)

    def visit_block(self, node):
        for item in node.items:
            self.visit(item)

    def visit_declaration(self, node):
        # vira uma copia do valor padrao: dentro de laço a variavel volta pra 0 ou false a cada volta
        self.emit(Copy(node.symbol, DEFAULT_VALUE[node.symbol.type], position(node.token)))

    def visit_assignment(self, node):
        value = self.visit(node.value)
        self.emit(Copy(node.symbol, value, position(node.token)))

    def visit_output(self, node):
        value = self.visit(node.value)
        self.emit(Print(value, position(node.token)))

    def visit_if(self, node):
        otherwise = self.new_label()

        condition = self.visit(node.condition)
        self.emit(IfFalse(condition, otherwise, position(node.token)))
        self.visit(node.then_branch)

        if node.else_branch is None:
            self.emit(otherwise)
            return

        # terminou o ramo verdadeiro: pula o ramo do else
        end = self.new_label()
        self.emit(Goto(end, position(node.token)))
        self.emit(otherwise)
        self.visit(node.else_branch)
        self.emit(end)

    def visit_while(self, node):
        self.loop(node, None)

    def visit_for(self, node):
        if node.initializer is not None:
            self.visit(node.initializer)
        self.loop(node, node.increment)

    def loop(self, node, increment) -> None:
        start = self.new_label()
        end = self.new_label()

        # o salto de volta cai antes do calculo da condicao, pra ela ser recalculada
        self.emit(start)
        if node.condition is not None:
            condition = self.visit(node.condition)
            self.emit(IfFalse(condition, end, position(node.token)))

        self.visit(node.body)
        if increment is not None:
            self.visit(increment)

        self.emit(Goto(start, position(node.token)))
        self.emit(end)
