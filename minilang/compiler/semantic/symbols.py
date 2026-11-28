"""Símbolos e escopos: a tabela de símbolos da análise semântica"""


class Symbol:
    """Uma variável declarada. Dois símbolos com o mesmo nome sao diferentes: o id é que identifica"""

    def __init__(self, id, name, type, token):
        self.id = id
        self.name = name
        self.type = type
        self.token = token      # o nome na declaração, que dá a posição

    def __str__(self) -> str:
        return f"s{self.id}"


class Scope:
    def __init__(self, parent=None):
        self.parent = parent
        self.symbols = {}

    def declare(self, symbol: Symbol) -> None:
        self.symbols[symbol.name] = symbol

    def lookup_local(self, name: str):
        return self.symbols.get(name)

    def resolve(self, name: str):
        scope = self
        while scope is not None:
            symbol = scope.lookup_local(name)
            if symbol is not None:
                return symbol
            scope = scope.parent
        return None


def format_symbols(symbols: list) -> str:
    lines = []
    for symbol in symbols:
        position = f"{symbol.token.line}:{symbol.token.column}"
        lines.append(f"{symbol}  {symbol.name}  {symbol.type.value}  declarado em {position}")
    return "\n".join(lines)
