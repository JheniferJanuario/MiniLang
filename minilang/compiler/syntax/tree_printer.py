"""Visualizador textual da AST: um nó por linha, com os filhos recuados"""

from .syntax_tree import Expression


def format_tree(node, annotated: bool = False) -> str:
    """Com annotated, cada linha ganha o que a análise semântica anotou: símbolo, tipo e posição"""
    describe = annotated_label if annotated else plain_label

    lines = [describe(node)]
    add_children(node, "", lines, describe)
    return "\n".join(lines)


def add_children(parent, prefix: str, lines: list, describe) -> None:
    children = parent.children()
    for index, child in enumerate(children):
        last = index == len(children) - 1

        if last:
            lines.append(prefix + "+-- " + describe(child))
            add_children(child, prefix + "    ", lines, describe)
        else:
            lines.append(prefix + "|-- " + describe(child))
            add_children(child, prefix + "|   ", lines, describe)


def plain_label(node) -> str:
    return node.label()


def annotated_label(node) -> str:
    notes = []

    # so declaracao, atribuicao e variavel tem simbolo
    symbol = getattr(node, "symbol", None)
    if symbol is not None:
        notes.append(str(symbol))

    if isinstance(node, Expression) and node.type is not None:
        notes.append(node.type.value)
    elif symbol is not None:
        notes.append(symbol.type.value)

    if node.token is not None:
        notes.append(f"{node.token.line}:{node.token.column}")

    if not notes:
        return node.label()
    return node.label() + " [" + ", ".join(notes) + "]"
