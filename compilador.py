"""Compilador da MiniLang

    python compilador.py programa.min -o programa.bc
"""

import argparse
import os
import sys

from minilang.compiler.compiler import COMPILATION_FAILED, compile_source
from minilang.compiler.inspection import add_inspection_options, print_diagnostics, print_stages
from minilang.files import read_text, write_text


def main(arguments=None) -> int:
    parser = argparse.ArgumentParser(description="Compila um arquivo MiniLang e grava o bytecode")
    parser.add_argument("source", help="arquivo-fonte .min")
    parser.add_argument("-o", "--output", help="arquivo de bytecode (padrao: o nome do fonte com .bc)")
    add_inspection_options(parser)
    options = parser.parse_args(arguments)

    source = read_text(options.source, sys.stderr)
    if source is None:
        return COMPILATION_FAILED

    result = compile_source(source)
    print_stages(result, options, sys.stdout)

    if result.diagnostics:
        print_diagnostics(result.diagnostics, sys.stderr)
        print("bytecode nao gerado", file=sys.stderr)
        return COMPILATION_FAILED

    output = options.output or os.path.splitext(options.source)[0] + ".bc"
    write_text(output, result.artifact.to_json())
    return 0


if __name__ == "__main__":
    sys.exit(main())
