"""Atalhos que os testes do parser em diante usam para chegar do código-fonte até a AST"""

from minilang.compiler.codegen.bytecode_generator import BytecodeGenerator
from minilang.compiler.ir.generator import IRGenerator
from minilang.compiler.lexical.lexer import Lexer
from minilang.compiler.semantic.analyzer import SemanticAnalyzer
from minilang.compiler.syntax.parser import Parser


def tokenize(source: str) -> list:
    tokens, diagnostics = Lexer(source).scan_tokens()
    assert diagnostics == [], f"erro lexico em {source!r}: {diagnostics}"
    return tokens


def parse(source: str):
    return Parser(tokenize(source)).parse()


def compact(node) -> str:
    """A árvore em uma linha: o rótulo do nó e, entre colchetes, os filhos"""
    children = node.children()
    if not children:
        return node.label()

    return node.label() + "[" + ", ".join(compact(child) for child in children) + "]"


def analyze(source: str):
    """Do código-fonte até a AST anotada: devolve o programa, os símbolos e os diagnósticos semânticos"""
    program, diagnostics = parse(source)
    assert diagnostics == [], f"erro sintatico em {source!r}: {diagnostics}"

    symbols, diagnostics = SemanticAnalyzer().analyze(program)
    return program, symbols, diagnostics


def generate_ir(source: str) -> list:
    program, _, diagnostics = analyze(source)
    assert diagnostics == [], f"erro semantico em {source!r}: {diagnostics}"

    return IRGenerator().generate(program)


def generate_bytecode(source: str):
    return BytecodeGenerator().generate(generate_ir(source))
