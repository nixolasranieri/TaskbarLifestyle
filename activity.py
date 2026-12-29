"""Estado das animações de digitar e mexer o mouse (desativadas)."""


class Atividade:
    def iniciar(self):
        pass

    def parar(self):
        pass

    def digitando(self):
        return False

    def clicando(self):
        return False

    def mexendo(self):
        return False
