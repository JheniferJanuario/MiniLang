"""Máquina virtual da MiniLang: executa um bytecode ja compilado, sem precisar do fonte

    python vm.py programa.bc
"""

import argparse
import sys

from minilang.files import read_text
from minilang.vm.runner import EXECUTION_FAILED, run_bytecode


def main(arguments=None) -> int:
    parser = argparse.ArgumentParser(description="Executa um arquivo de bytecode da MiniLang")
    parser.add_argument("bytecode", help="arquivo .bc gerado pelo compilador")
    options = parser.parse_args(arguments)

    text = read_text(options.bytecode, sys.stderr)
    if text is None:
        return EXECUTION_FAILED

    return run_bytecode(text, sys.stdout, sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
