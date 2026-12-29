"""Ícone na bandeja do sistema."""

import threading

from PIL import Image, ImageDraw
import pystray

from config import BRANCO, CINZA_CLARO, CINZA_ESCURO, PRETO, TRANSPARENCIAS


def criar_icone():
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, 61, 61], fill=PRETO, outline=CINZA_CLARO, width=3)
    d.rectangle([10, 18, 22, 30], fill=CINZA_CLARO)   # cabeça
    d.rectangle([10, 14, 22, 19], fill=CINZA_ESCURO)  # cabelo
    d.rectangle([10, 32, 24, 48], fill=CINZA_CLARO)   # tronco
    d.rectangle([26, 42, 54, 45], fill=CINZA_CLARO)   # mesa
    d.rectangle([34, 18, 54, 36], fill=CINZA_CLARO)   # monitor
    d.rectangle([37, 21, 51, 33], fill=PRETO)
    d.rectangle([40, 26, 48, 28], fill=BRANCO)        # linha na tela
    d.rectangle([42, 36, 46, 42], fill=CINZA_CLARO)   # suporte
    return img


class Bandeja:
    def __init__(self, acoes, estados):
        def item_transp(valor):
            return pystray.MenuItem(
                f"{valor}%",
                lambda icon, item: acoes["transparencia"](valor),
                checked=lambda item: estados["transparencia"]() == valor,
                radio=True,
            )

        menu = pystray.Menu(
            pystray.MenuItem("Mostrar", acoes["mostrar"], default=True),
            pystray.MenuItem("Loja / Upgrades", acoes["loja"]),
            pystray.MenuItem("Centralizar na tela", acoes["centralizar"]),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Mover para barra de tarefas", acoes["mover_barra"]),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Sempre por cima", acoes["topo"], checked=lambda item: estados["topo"]()),
            pystray.MenuItem("Luz do abajur / vinheta", acoes["luz"], checked=lambda item: estados["luz"]()),
            pystray.MenuItem("Manter borda visível", acoes["borda"], checked=lambda item: estados["borda"]()),
            pystray.MenuItem("Transparência", pystray.Menu(*(item_transp(v) for v in TRANSPARENCIAS))),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Editar personagem", acoes["editar"]),
            pystray.MenuItem("Sair", acoes["sair"]),
        )
        self._icone = pystray.Icon(
            "taskbar_lifestyle",
            criar_icone(),
            "Taskbar Lifestyle",
            menu,
        )

    def iniciar(self):
        threading.Thread(target=self._icone.run, daemon=True).start()

    def atualizar_menu(self):
        self._icone.update_menu()

    def parar(self):
        self._icone.stop()
