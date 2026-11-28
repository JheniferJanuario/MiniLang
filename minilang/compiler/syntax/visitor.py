"""Visitor da AST: quem percorre a árvore herda daqui e escreve um método por tipo de nó

Cada nó chama o método dele em accept, então o percurso nao precisa de if por tipo.
"""


class Visitor:

    def visit(self, node):
        return node.accept(self)

    # --- Expressões ---
    def visit_integer(self, node):
        raise NotImplementedError

    def visit_boolean(self, node):
        raise NotImplementedError

    def visit_variable(self, node):
        raise NotImplementedError

    def visit_binary(self, node):
        raise NotImplementedError

    # --- Comandos ---
    def visit_declaration(self, node):
        raise NotImplementedError

    def visit_assignment(self, node):
        raise NotImplementedError

    def visit_output(self, node):
        raise NotImplementedError

    def visit_block(self, node):
        raise NotImplementedError

    def visit_if(self, node):
        raise NotImplementedError

    def visit_while(self, node):
        raise NotImplementedError

    def visit_for(self, node):
        raise NotImplementedError

    def visit_program(self, node):
        raise NotImplementedError
