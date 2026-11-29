"""Leitura e gravação de arquivo de texto, usadas pelos três comandos"""


def read_text(path: str, errors):
    """Devolve o conteúdo do arquivo, ou None (depois de avisar em errors) se nao der para ler"""
    try:
        # newline="" entrega o CRLF como esta no arquivo, pro lexer contar as linhas certo
        with open(path, encoding="utf-8", newline="") as file:
            return file.read()
    except OSError as error:
        print(f"nao foi possivel ler '{path}': {error.strerror}", file=errors)
        return None


def write_text(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8") as file:
        file.write(text + "\n")
