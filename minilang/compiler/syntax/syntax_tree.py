"""Nós da árvore sintática abstrata (AST) da MiniLang

O parser constrói os nós e a análise semântica anota os campos que começam em None.
Parênteses não viram nó: o agrupamento já está na forma da árvore.
"""

from dataclasses import dataclass

from ..lexical.tokens import Token
from .grammar import COMPARISON_OPERATORS


class Node:
    """Base de todos os nós. O campo token de cada nó é o token que dá a posição dele no código-fonte"""

    def label(self) -> str:
        raise NotImplementedError

    def children(self) -> list:
        return []

    def accept(self, visitor):
        raise NotImplementedError


class Expression(Node):
    """Nó que tem valor. O campo type é preenchido pela análise semântica"""


# --- Expressões ---
@dataclass
class Integer(Expression):
    token: Token
    type: object = None

    @property
    def value(self) -> int:
        return int(self.token.lexeme)

    def label(self) -> str:
        return f"Inteiro({self.token.lexeme})"       # o lexema como veio: 007 não vira 7

    def accept(self, visitor):
        return visitor.visit_integer(self)


@dataclass
class Boolean(Expression):
    token: Token
    type: object = None

    @property
    def value(self) -> bool:
        return self.token.lexeme == "true"

    def label(self) -> str:
        return f"Booleano({self.token.lexeme})"

    def accept(self, visitor):
        return visitor.visit_boolean(self)


@dataclass
class Variable(Expression):
    token: Token            # o nome usado
    symbol: object = None
    type: object = None

    def label(self) -> str:
        return f"Variavel({self.token.lexeme})"

    def accept(self, visitor):
        return visitor.visit_variable(self)


@dataclass
class Binary(Expression):
    token: Token            # o operador
    left: Expression
    right: Expression
    type: object = None

    def label(self) -> str:
        if self.token.type in COMPARISON_OPERATORS:
            return f"Relacional({self.token.lexeme})"
        return f"Binaria({self.token.lexeme})"

    def children(self) -> list:
        return [self.left, self.right]

    def accept(self, visitor):
        return visitor.visit_binary(self)


# --- Comandos ---
@dataclass
class Declaration(Node):
    keyword: Token          # 'int' ou 'bool'
    token: Token            # o nome declarado
    symbol: object = None

    def label(self) -> str:
        return f"Declaracao({self.keyword.lexeme} {self.token.lexeme})"

    def accept(self, visitor):
        return visitor.visit_declaration(self)


@dataclass
class Assignment(Node):
    token: Token            # o nome do destino
    value: Expression
    symbol: object = None

    def label(self) -> str:
        return f"Atribuicao({self.token.lexeme})"

    def children(self) -> list:
        return [self.value]

    def accept(self, visitor):
        return visitor.visit_assignment(self)


@dataclass
class Output(Node):
    token: Token            # o 'print'
    value: Expression

    def label(self) -> str:
        return "Saida"

    def children(self) -> list:
        return [self.value]

    def accept(self, visitor):
        return visitor.visit_output(self)


@dataclass
class Block(Node):
    token: Token            # o '{'
    items: list
    scope: object = None

    def label(self) -> str:
        return "Bloco"

    def children(self) -> list:
        return self.items

    def accept(self, visitor):
        return visitor.visit_block(self)


@dataclass
class If(Node):
    token: Token            # o 'if'
    condition: Expression
    then_branch: Block
    else_branch: Block      # None quando nao tem else

    def label(self) -> str:
        return "If"

    def children(self) -> list:
        if self.else_branch is None:
            return [self.condition, self.then_branch]
        return [self.condition, self.then_branch, self.else_branch]

    def accept(self, visitor):
        return visitor.visit_if(self)


@dataclass
class While(Node):
    token: Token            # o 'while'
    condition: Expression
    body: Block

    def label(self) -> str:
        return "While"

    def children(self) -> list:
        return [self.condition, self.body]

    def accept(self, visitor):
        return visitor.visit_while(self)


@dataclass
class For(Node):
    token: Token            # o 'for'
    initializer: Node       # as três partes do cabeçalho podem faltar (None)
    condition: Expression
    increment: Node
    body: Block
    scope: object = None

    def label(self) -> str:
        return "For"

    def children(self) -> list:
        children = []
        for part in [self.initializer, self.condition, self.increment]:
            if part is not None:
                children.append(part)
        children.append(self.body)
        return children

    def accept(self, visitor):
        return visitor.visit_for(self)


@dataclass
class Program(Node):
    items: list
    token = None            # o programa inteiro nao tem um token so dele

    def label(self) -> str:
        return "Programa"

    def children(self) -> list:
        return self.items

    def accept(self, visitor):
        return visitor.visit_program(self)
