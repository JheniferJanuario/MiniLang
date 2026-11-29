"""Executa um artefato e escreve o resultado: o que vm.py e main.py têm em comum"""

from ..bytecode.artifact import Artifact, ArtifactError
from .errors import ExecutionError
from .machine import VirtualMachine

EXECUTION_FAILED = 2        # codigo de saida quando a VM para com erro


def run_bytecode(text: str, output, errors) -> int:
    """Recebe o artefato em JSON. A saída do programa vai para output e os diagnósticos para errors"""
    try:
        artifact = Artifact.from_json(text)
    except ArtifactError as error:
        print(f"[execucao] {error}", file=errors)
        return EXECUTION_FAILED

    machine = VirtualMachine(artifact)
    status = 0
    try:
        machine.run()
    except ExecutionError as error:
        print(f"[execucao] {error}", file=errors)
        status = EXECUTION_FAILED

    # o que foi impresso antes de um erro tambem sai
    for line in machine.output:
        print(line, file=output)
    return status
