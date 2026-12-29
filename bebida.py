"""Bebida favorita: desenho e animação de beber."""

import random
import time

import sprites
from config import BRANCO, CINZA_CLARO, CINZA_ESCURO, CINZA_MEDIO, PELES, PRETO

BEBIDAS = {"Xícara de café": "cafe", "Energético em lata": "energetico"}

INTERVALO_MIN_S = 120  # nunca menos que 2 minutos entre um gole e outro
INTERVALO_MAX_S = 360

# (duração em segundos, x da mão, y da mão, x da bebida, y da bebida)
FASES = [
    (0.6, 13, 11, 15, 11),  # pega na mesa
    (0.6, 11, 9, 12, 8),    # levanta
    (3.0, 9, 7, 9, 6),      # bebe
    (0.6, 11, 9, 12, 8),    # abaixa
    (0.6, 13, 11, 15, 11),  # coloca na mesa
]


class Gole:
    """Decide quando o boneco bebe e em que fase da animação está."""

    def __init__(self):
        self._inicio = None
        self._agendar()

    def _agendar(self):
        self._proximo = time.time() + random.uniform(INTERVALO_MIN_S, INTERVALO_MAX_S)

    def fase(self):
        agora = time.time()
        if self._inicio is None:
            if agora < self._proximo:
                return None
            self._inicio = agora
        passado = agora - self._inicio
        for indice, dados in enumerate(FASES):
            if passado < dados[0]:
                return indice
            passado -= dados[0]
        self.cancelar()
        return None

    def cancelar(self):
        if self._inicio is not None:
            self._inicio = None
            self._agendar()  # o intervalo conta a partir do fim do gole


def _bebida(c, tipo, x, y):
    r = sprites._r
    if tipo == "energetico":
        r(c, x, y - 1, 2, 3, CINZA_ESCURO)  # lata
        r(c, x, y - 1, 2, 0.4, CINZA_CLARO)  # tampa
        r(c, x, y, 2, 0.6, BRANCO)  # faixa do rótulo
    else:
        r(c, x, y, 2, 2, BRANCO)  # xícara
        r(c, x, y, 2, 0.4, PRETO)  # café
        r(c, x + 2, y + 0.5, 0.5, 1, BRANCO)  # asa


def na_mesa(c, tipo, frame=0):
    _bebida(c, tipo, 15, 11)
    if tipo == "cafe":  # vapor
        sprites._r(c, 15.5 + (frame // 4) % 2 * 0.5, 10, 0.5, 0.7, CINZA_MEDIO)


def bebendo(c, p, fase, frame):
    """Desenha o braço levando a bebida à boca."""
    _, mx, my, bx, by = FASES[fase]
    cor = PRETO if p["camisa"] == "moletom" else CINZA_CLARO
    r = sprites._r
    r(c, 8, 10, 2, 1, cor)  # ombro até o cotovelo
    for y in range(min(my, 10), max(my, 10) + 1):
        r(c, 9, y, 1, 1, cor)  # antebraço sobe ou desce
    r(c, 9, my, max(mx - 9, 1), 1, cor)
    r(c, mx, my, 1, 2, PELES[p["pele"]])  # mão
    gole = 0.3 if fase == 2 and (frame // 4) % 2 else 0  # inclina ao engolir
    _bebida(c, tipo=p.get("bebida", "cafe"), x=bx, y=by - gole)
