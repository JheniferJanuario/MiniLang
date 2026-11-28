"""Representação intermediária (RI): os operandos e os registros que o gerador de bytecode consome

Operando é uma constante, um símbolo da análise semântica ou um temporário.
O __str__ de cada registro é a forma textual do enunciado, usada so para inspeção.
"""

from dataclasses import dataclass

from ..semantic.types import Type


# --- Operandos ---
@dataclass(frozen=True)
class Constant:
    value: object
    type: Type

    def __str__(self) -> str:
        if self.type is Type.BOOL:
            return "true" if self.value else "false"
        return str(self.value)


@dataclass(frozen=True)
class Temp:
    id: int
    type: Type

    def __str__(self) -> str:
        return f"t{self.id}"


# --- Registros ---
class Record:
    """Base dos registros. position é (linha, coluna) do trecho do fonte que gerou o registro, ou None"""
    position = None


@dataclass(frozen=True)
class Label(Record):
    """O proprio objeto serve de definição (quando esta na lista) e de alvo dos saltos"""
    id: int

    @property
    def name(self) -> str:
        return f"L{self.id}"

    def __str__(self) -> str:
        return f"{self.name}:"


@dataclass
class Copy(Record):
    destination: object
    source: object
    position: tuple = None

    def __str__(self) -> str:
        return f"{self.destination} = {self.source}"


@dataclass
class BinaryOp(Record):
    destination: Temp
    operator: str           # o lexema: "+", "<=", "AND"...
    left: object
    right: object
    position: tuple = None

    def __str__(self) -> str:
        return f"{self.destination} = {self.left} {self.operator} {self.right}"


@dataclass
class Goto(Record):
    target: Label
    position: tuple = None

    def __str__(self) -> str:
        return f"GOTO {self.target.name}"


@dataclass
class IfFalse(Record):
    value: object
    target: Label
    position: tuple = None

    def __str__(self) -> str:
        return f"IF_FALSE {self.value} GOTO {self.target.name}"


@dataclass
class Print(Record):
    value: object
    position: tuple = None

    def __str__(self) -> str:
        return f"PRINT {self.value}"


def format_ir(records: list) -> str:
    return "\n".join(str(record) for record in records)
