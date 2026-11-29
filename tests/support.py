"""Atalhos que os testes usam para levar um código-fonte até a etapa que querem conferir"""

from minilang.bytecode.artifact import Artifact
from minilang.compiler.codegen.bytecode_generator import BytecodeGenerator
from minilang.compiler.compiler import compile_source
from minilang.compiler.ir.generator import IRGenerator
from minilang.compiler.lexical.lexer import Lexer
from minilang.compiler.semantic.analyzer import SemanticAnalyzer
from minilang.compiler.syntax.parser import Parser
from minilang.vm.errors import ExecutionError
from minilang.vm.machine import VirtualMachine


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


def compile_and_run(source: str):
    """O caminho inteiro. Devolve (linhas impressas, erros), com cada erro como (fase, linha, coluna)"""
    result = compile_source(source)
    if result.diagnostics:
        return [], [(d.phase.value, d.line, d.column) for d in result.diagnostics]

    # a VM le o artefato serializado, como no comando integrado
    machine = VirtualMachine(Artifact.from_json(result.artifact.to_json()))
    try:
        machine.run()
    except ExecutionError as error:
        return machine.output, [("execucao", error.position[0], error.position[1])]
    return machine.output, []
