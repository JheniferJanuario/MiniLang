"""Diagnóstico de execução da máquina virtual"""


class ExecutionError(Exception):
    def __init__(self, message: str, pc: int, position=None):
        super().__init__(message)
        self.message = message
        self.pc = pc                # indice da instrucao que falhou
        self.position = position    # (linha, coluna) no fonte, quando o artefato informa

    def __str__(self) -> str:
        if self.position is None:
            return f"instrucao {self.pc}: {self.message}"
        return f"{self.position[0]}:{self.position[1]}: {self.message} (instrucao {self.pc})"
