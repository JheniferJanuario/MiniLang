"""Tipos da MiniLang"""

from enum import Enum

from ..lexical.tokens import TokenType


class Type(Enum):
    INT = "int"
    BOOL = "bool"
    ERROR = "erro"      # expressao que ja teve erro relatado: quem recebe nao relata de novo


TYPE_BY_KEYWORD = {
    TokenType.KW_INT: Type.INT,
    TokenType.KW_BOOL: Type.BOOL,
}
