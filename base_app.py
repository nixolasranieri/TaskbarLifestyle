"""Janela principal do Taskbar Lifestyle."""

import ctypes
import sys
import time
import tkinter as tk

from PIL import ImageTk

import creator
import hardware
import janela
import shop
import sprites
import storage
from activity import Atividade
from config import (
    ALTURA,
    BRANCO,
    CINZA_CLARO,
    CINZA_ESCURO,
    CINZA_MEDIO,
    FUNDO,
    INTERVALO_MOEDAS_S,
    LARGURA,
    LOJA,
    MOEDAS_INICIAIS,
    MOEDAS_POR_MINUTO,
    PIXEL,
    PIXEL_MAX,
    PIXEL_MIN,
    TRANSPARENCIAS,
)
from tray import Bandeja, criar_icone

INTERVALO_MS = 120
BORDA = 3
CANTO_PX = 14
GWL_EXSTYLE = -20
WS_EX_APPWINDOW = 0x00040000
WS_EX_TOOLWINDOW = 0x00000080

CURSORES = {
    "n": "size_ns", "s": "size_ns",
    "e": "size_we", "w": "size_we",
    "nw": "size_nw_se", "se": "size_nw_se",
    "ne": "size_ne_sw", "sw": "size_ne_sw",
}


class App:
    def __init__(self):
        personagem = storage.carregar()
        if personagem is None:
            personagem = creator.criar_personagem()
            if personagem is None:
                raise SystemExit
            storage.salvar(personagem)
        self.p = personagem
        self._garantir_dados_v3()
        self.pixel = max(PIXEL_MIN, min(PIXEL_MAX, float(self.p.get("pixel", PIXEL))))
        self._fonte_atual = None
        self.frame = 0
        self._redim = None
        self._hover_janela = False
        self._hover_borda = False
        self._fundo_cache = (None, None)  # ((w, h, ligada), PhotoImage)
        self._emoji_cache = (None, None)  # (tamanho_px, PhotoImage)
        self._ultima_moeda = time.time()
        self._janela_loja = None
        self.bandeja = None
        self.atividade = Atividade()
        self.atividade.iniciar()
        self._montar_janela()
        self._aplicar_transparencia()
        self._aplicar_modo_barra(inicial=True)
        self._animar()

    def _garantir_dados_v3(self):
        mudou = False
        novo = "moedas" not in self.p  # personagem recém-criado: sem PC montado
        if novo:
            for cat in hardware.PECAS_DO_PC:
                self.p[cat] = hardware.SEM_PECA
        if "moedas" not in self.p:
            self.p["moedas"] = MOEDAS_INICIAIS
            mudou = True
        for cat, padrao in (
            ("gabinete", "preto"),
            ("monitor", "quadrado"),
            ("teclado", "basico"),
            ("mouse", "basico"),
            ("placa_mae", hardware.HARDWARE_PADRAO["placa_mae"]),
            ("cpu", hardware.HARDWARE_PADRAO["cpu"]),
            ("ram", hardware.HARDWARE_PADRAO["ram"]),
            ("gpu", hardware.HARDWARE_PADRAO["gpu"]),
            ("so", hardware.HARDWARE_PADRAO["so"]),
        ):
            if cat not in self.p:
                self.p[cat] = padrao
                mudou = True
        desbloq = self.p.setdefault("desbloqueados", {})
        for cat, itens in LOJA.items():
            lista = list(desbloq.get(cat, []))
            for item_id, _, preco in itens:
                if (preco == 0 or item_id == self.p.get(cat)) and item_id not in lista:
                    lista.append(item_id)
                    mudou = True
            if desbloq.get(cat) != lista:
                desbloq[cat] = lista
                mudou = True
        for cat, catalogo in hardware.CATALOGOS.items():
            lista = list(desbloq.get(cat, []))
            for item_id, info in catalogo.items():
                if (info["preco"] == 0 or item_id == self.p.get(cat)) and item_id not in lista:
                    lista.append(item_id)
                    mudou = True
            if desbloq.get(cat) != lista:
                desbloq[cat] = lista
                mudou = True
        if mudou:
            storage.salvar(self.p)

    def _montar_janela(self):
        self.root = tk.Tk()
        self.root.title("Taskbar Lifestyle")
        self.root.overrideredirect(True)
        self.root.config(bg=FUNDO)
        self.root.attributes("-transparentcolor", FUNDO)

        self._tk_icon = ImageTk.PhotoImage(criar_icone())
        self.root.iconphoto(True, self._tk_icon)

        self.sempre_no_topo = tk.BooleanVar(value=bool(self.p.get("sempre_no_topo", True)))
        self.root.attributes("-topmost", self.sempre_no_topo.get())
        self.luz_abajur = tk.BooleanVar(value=bool(self.p.get("luz_abajur", True)))
        self.mostrar_borda = tk.BooleanVar(value=bool(self.p.get("mostrar_borda", False)))
        self.modo_barra = tk.BooleanVar(value=bool(self.p.get("modo_barra", False)))
        transp = self.p.get("transparencia", 0)
        self.transparencia = tk.IntVar(value=transp if transp in TRANSPARENCIAS else 0)

        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        conteudo = tk.Frame(self.root, bg=FUNDO)
        conteudo.grid(row=1, column=1, sticky="nsew")

        self.canvas = tk.Canvas(
            conteudo,
            width=round(self._largura() * self.pixel),
            height=round(ALTURA * self.pixel),
            bg=FUNDO,
            highlightthickness=0,
        )
        self.canvas.pack()
        self._fonte_atual = self._tamanho_fonte()
        self.texto = tk.Label(
            conteudo, bg=FUNDO, fg="white",
            font=("Consolas", self._fonte_atual), justify="center",
        )
        self.texto.pack()
        self._atualizar_texto()
        self._criar_menu()
        self._criar_bordas()

        x, y = self._posicao_inicial()
        self.root.geometry(f"+{x}+{y}")

        for widget in (self.canvas, self.texto):
            widget.bind("<Enter>", lambda e: self._ao_entrar_janela())
            widget.bind("<Leave>", lambda e: self._verificar_hover())
            widget.bind("<ButtonPress-1>", self._comecar_arrasto)
            widget.bind("<B1-Motion>", self._arrastar)
            widget.bind("<ButtonRelease-1>", lambda e: self._lembrar_posicao())
            widget.bind("<Button-3>", self._abrir_menu)

    def _criar_menu(self):
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="Loja / Upgrades", command=self._abrir_loja)
        self.menu.add_separator()
        self.menu.add_checkbutton(label="Sempre por cima", variable=self.sempre_no_topo, command=self._alternar_topo)
        self.menu.add_checkbutton(label="Luz do abajur / vinheta", variable=self.luz_abajur, command=self._alternar_luz)
        self.menu.add_checkbutton(label="Manter borda visível", variable=self.mostrar_borda, command=self._alternar_borda)

        menu_transp = tk.Menu(self.menu, tearoff=0)
        for pct in TRANSPARENCIAS:
            menu_transp.add_radiobutton(
                label=f"{pct}%", value=pct, variable=self.transparencia,
                command=lambda v=pct: self._definir_transparencia(v),
            )
        self.menu.add_cascade(label="Transparência", menu=menu_transp)
        self.menu.add_checkbutton(
            label="Na barra de tarefas (sem bandeja)",
            variable=self.modo_barra, command=self._alternar_modo_barra,
        )
        self.menu.add_command(label="Centralizar na tela", command=self._centralizar)
        self.menu.add_separator()
        self.menu.add_command(label="Editar personagem", command=self._editar)
        self.menu.add_command(label="Sair", command=self._sair)

    def _abrir_menu(self, e):
        self.menu.tk_popup(e.x_root, e.y_root)

    def _acao_ui(self, fn):
        return lambda icon, item: self.root.after(0, fn)

    def _criar_bandeja(self):
        return Bandeja(
            acoes={
                "mostrar": self._acao_ui(self._mostrar),
                "loja": self._acao_ui(self._abrir_loja),
                "centralizar": self._acao_ui(self._centralizar),
                "mover_barra": self._acao_ui(lambda: self._alternar_modo_barra(forcar=True)),
                "topo": self._acao_ui(lambda: self._alternar_topo(inverter=True)),
                "luz": self._acao_ui(lambda: self._alternar_luz(inverter=True)),
                "borda": self._acao_ui(lambda: self._alternar_borda(inverter=True)),
                "transparencia": lambda valor: self.root.after(0, self._definir_transparencia, valor),
                "editar": self._acao_ui(self._editar),
                "sair": self._acao_ui(self._sair),
            },
            estados={
                "topo": self.sempre_no_topo.get,
                "luz": self.luz_abajur.get,
                "borda": self.mostrar_borda.get,
                "transparencia": self.transparencia.get,
            },
        )

    def _comprar_ou_equipar(self, cat, item_id, preco):
        desbloq = self.p.setdefault("desbloqueados", {})
        lista = desbloq.setdefault(cat, [])
        if item_id in lista or preco == 0:
            if item_id not in lista:
                lista.append(item_id)
            self.p[cat] = item_id
            storage.salvar(self.p)
            return True
        if self.p["moedas"] < preco:
            return False
        self.p["moedas"] -= preco
        # guarda quanto custou, para a venda devolver a metade
        self.p.setdefault("pago", {}).setdefault(cat, {})[item_id] = preco
        lista.append(item_id)
        self.p[cat] = item_id
        storage.salvar(self.p)
        return True

    def _abrir_loja(self):
        if self._janela_loja is not None and self._janela_loja.winfo_exists():
            self._janela_loja.lift()
            return
        self._janela_loja = shop.abrir_loja(
            self.root,
            self.p,
            on_alterar=lambda: (self._atualizar_texto(), self._desenhar_sprite()),
            get_moedas=lambda: self.p["moedas"],
            comprar_ou_equipar=self._comprar_ou_equipar,
        )

    def _salvar_e_atualizar_menu(self, **mudancas):
        self.p.update(mudancas)
        storage.salvar(self.p)
        if self.bandeja is not None:
            self.bandeja.atualizar_menu()

    def _aplicar_estilo_barra_windows(self, mostrar, reaplicar=True):
        if sys.platform != "win32":
            return
        self.root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
        estilo = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if mostrar:
            estilo = (estilo & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
        else:
            estilo = (estilo & ~WS_EX_APPWINDOW) | WS_EX_TOOLWINDOW
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, estilo)
        if reaplicar:
            self.root.wm_withdraw()
            self.root.after(20, self.root.wm_deiconify)

    def _aplicar_modo_barra(self, inicial=False):
        if self.modo_barra.get():
            if self.bandeja is not None:
                self.bandeja.parar()
                self.bandeja = None
            self._aplicar_estilo_barra_windows(True, reaplicar=True)
        else:
            self._aplicar_estilo_barra_windows(False, reaplicar=not inicial)
            if self.bandeja is None:
                self.bandeja = self._criar_bandeja()
                self.bandeja.iniciar()

    def _alternar_modo_barra(self, forcar=None):
        if forcar is not None:
            self.modo_barra.set(forcar)
        if self.modo_barra.get() and self.transparencia.get() == 100:
            self.transparencia.set(0)
            self.p["transparencia"] = 0
            self._aplicar_transparencia()
        self._salvar_e_atualizar_menu(modo_barra=self.modo_barra.get())
        self._aplicar_modo_barra()

    def _aplicar_transparencia(self):
        self.root.attributes("-alpha", max(0.0, min(1.0, 1.0 - self.transparencia.get() / 100.0)))

    def _definir_transparencia(self, pct):
        if pct not in TRANSPARENCIAS:
            return
        self.transparencia.set(pct)
        mudancas = {"transparencia": pct}
        if pct == 100 and self.modo_barra.get():
            self.modo_barra.set(False)
            mudancas["modo_barra"] = False
            self._aplicar_modo_barra()
        self._aplicar_transparencia()
        self._salvar_e_atualizar_menu(**mudancas)

    def _bind_redim(self, widget, lado, eh_grip=False):
        widget.bind("<Enter>", lambda e: self._ao_entrar_borda(e, widget, lado))
        widget.bind("<Leave>", lambda e: self._ao_sair_borda())
        if eh_grip:
            widget.bind("<ButtonPress-1>", lambda e: self._comecar_redim(e, "se"))
        else:
            widget.bind("<Motion>", lambda e: widget.config(cursor=CURSORES[self._modo_borda(e, widget, lado)]))
            widget.bind("<ButtonPress-1>", lambda e: self._comecar_redim(e, self._modo_borda(e, widget, lado)))
        widget.bind("<B1-Motion>", self._redimensionar)
        widget.bind("<ButtonRelease-1>", self._finalizar_redim)
        widget.bind("<Button-3>", self._abrir_menu)

    def _criar_bordas(self):
        cor = CINZA_ESCURO if self.mostrar_borda.get() else FUNDO
        especs = [
            ("nw", 0, 0, BORDA, BORDA, "nsew"), ("n", 0, 1, None, BORDA, "ew"), ("ne", 0, 2, BORDA, BORDA, "nsew"),
            ("w", 1, 0, BORDA, None, "ns"),                                      ("e", 1, 2, BORDA, None, "ns"),
            ("sw", 2, 0, BORDA, BORDA, "nsew"), ("s", 2, 1, None, BORDA, "ew"), ("se", 2, 2, BORDA, BORDA, "nsew"),
        ]
        self._bordas = []
        for lado, linha, coluna, largura, altura, sticky in especs:
            opts = {"bg": cor, "cursor": CURSORES[lado]}
            if largura is not None:
                opts["width"] = largura
            if altura is not None:
                opts["height"] = altura
            borda = tk.Frame(self.root, **opts)
            borda.grid(row=linha, column=coluna, sticky=sticky)
            self._bind_redim(borda, lado)
            self._bordas.append(borda)

        self.grip = tk.Canvas(
            self.root, width=10, height=10, bg=FUNDO,
            highlightthickness=0, cursor=CURSORES["se"],
        )
        self.grip.place(relx=1.0, rely=1.0, anchor="se")
        self._pintar_bordas()
        self._bind_redim(self.grip, "se", eh_grip=True)

    def _desenhar_grip(self, cor):
        self.grip.delete("all")
        if cor is None:
            return
        for inicio in (2, 5, 8):
            self.grip.create_line(inicio, 9, 9, inicio, fill=cor, width=2)

    def _modo_borda(self, e, widget, lado):
        if lado in ("n", "s"):
            w = max(widget.winfo_width(), 1)
            if e.x < CANTO_PX:
                return lado + "w"
            if e.x > w - CANTO_PX:
                return lado + "e"
        elif lado in ("e", "w"):
            h = max(widget.winfo_height(), 1)
            if e.y < CANTO_PX:
                return "n" + lado
            if e.y > h - CANTO_PX:
                return "s" + lado
        return lado

    def _pintar_bordas(self, destaque=False):
        if destaque or self._redim is not None:
            cor, cor_grip = CINZA_CLARO, BRANCO
        elif self._hover_janela or self.mostrar_borda.get():
            cor, cor_grip = CINZA_ESCURO, CINZA_MEDIO
        else:
            cor, cor_grip = FUNDO, None
        for borda in self._bordas:
            borda.config(bg=cor)
        self._desenhar_grip(cor_grip)

    def _mouse_na_janela(self):
        px, py = self.root.winfo_pointerxy()
        x, y = self.root.winfo_x(), self.root.winfo_y()
        w, h = self.root.winfo_width(), self.root.winfo_height()
        return x <= px <= x + w and y <= py <= y + h

    def _ao_entrar_janela(self):
        if not self._hover_janela:
            self._hover_janela = True
            self._pintar_bordas(destaque=self._hover_borda)

    def _verificar_hover(self):
        if self._redim is not None:
            return
        if not self._mouse_na_janela():
            if self._hover_janela or self._hover_borda:
                self._hover_janela = False
                self._hover_borda = False
                self._pintar_bordas(destaque=False)

    def _ao_entrar_borda(self, e, widget, lado):
        self._hover_janela = True
        self._hover_borda = True
        self._pintar_bordas(destaque=True)
        if widget is not self.grip:
            widget.config(cursor=CURSORES[self._modo_borda(e, widget, lado)])

    def _ao_sair_borda(self):
        self._hover_borda = False
        if self._redim is None:
            self._verificar_hover()
            self._pintar_bordas(destaque=False)

    def _tamanho_fonte(self):
        return max(7, int(round(self.pixel * 1.5)))

    def _atualizar_texto(self):
        p = self.p
        moedas = shop.formatar_moedas(p["moedas"])
        pc_ok, _ = hardware.verificar_compatibilidade(p)
        if hardware.pecas_faltando(p):
            extra = "\nMonte seu PC na Loja!"
        else:
            extra = "" if pc_ok else "\nPC NÃO LIGA! (ver Loja)"
        self.texto.config(
            text=f"{p['nome']}, {p['idade']} anos\n{p['profissao']}\n{p['atividade']}\nMoedas: {moedas}{extra}"
        )

    def _obter_fundo_luz(self):
        ligada = self.luz_abajur.get()
        if not ligada:
            return None
        largura = self._largura()
        w, h = round(largura * self.pixel), round(ALTURA * self.pixel)
        chave = (w, h, ligada)
        if self._fundo_cache[0] != chave:
            img = sprites.criar_imagem_luz(w, h, largura, ALTURA, ligada=True)
            self._fundo_cache = (chave, ImageTk.PhotoImage(img))
        return self._fundo_cache[1]

    def _obter_emoji_bravo(self):
        tam = max(12, round(4.5 * self.pixel))
        if self._emoji_cache[0] != tam:
            self._emoji_cache = (tam, ImageTk.PhotoImage(sprites.criar_emoji_bravo(tam)))
        return self._emoji_cache[1]

    def _largura(self):
        return LARGURA + sprites.extra_largura(self.p)

    def _ajustar_largura(self):
        nova = round(self._largura() * self.pixel)
        atual = int(self.canvas["width"])
        if nova == atual:
            return
        self.canvas.config(width=nova)
        # cresce para a esquerda, para não sair da tela no canto direito
        if self._redim is None and self.root.winfo_viewable():
            x = self.root.winfo_x() - (nova - atual)
            self.root.geometry(f"+{x}+{self.root.winfo_y()}")

    def _desenhar_sprite(self):
        self._ajustar_largura()
        a = self.atividade
        pc_ok, _ = hardware.verificar_compatibilidade(self.p)
        sprites.desenhar(
            self.canvas, self.p, self.frame,
            a.digitando(), a.clicando(), a.mexendo(),
            pixel=self.pixel, fundo_img=self._obter_fundo_luz(),
            pc_ligado=pc_ok,
            emoji_bravo_img=None if pc_ok else self._obter_emoji_bravo(),
        )

    def _comecar_arrasto(self, e):
        self._dx = e.x_root - self.root.winfo_x()
        self._dy = e.y_root - self.root.winfo_y()

    def _arrastar(self, e):
        self.root.geometry(f"+{e.x_root - self._dx}+{e.y_root - self._dy}")

    def _comecar_redim(self, e, modo):
        self._redim = {
            "modo": modo, "mx": e.x_root, "my": e.y_root, "pixel": self.pixel,
            "x": self.root.winfo_x(), "y": self.root.winfo_y(),
            "w": self.root.winfo_width(), "h": self.root.winfo_height(),
        }
        self._pintar_bordas(destaque=True)

    def _redimensionar(self, e):
        r = self._redim
        if not r:
            return
        modo = r["modo"]
        dx, dy = e.x_root - r["mx"], e.y_root - r["my"]
        dp_x = (-dx if "w" in modo else dx) / LARGURA if ("w" in modo or "e" in modo) else None
        dp_y = (-dy if "n" in modo else dy) / ALTURA if ("n" in modo or "s" in modo) else None
        dp = (dp_x + dp_y) / 2 if (dp_x is not None and dp_y is not None) else (dp_x if dp_x is not None else dp_y)

        novo_pixel = max(PIXEL_MIN, min(PIXEL_MAX, r["pixel"] + dp))
        if abs(novo_pixel - self.pixel) < 0.05:
            return
        self.pixel = novo_pixel
        self.canvas.config(width=round(self._largura() * self.pixel), height=round(ALTURA * self.pixel))
        nova_fonte = self._tamanho_fonte()
        if nova_fonte != self._fonte_atual:
            self._fonte_atual = nova_fonte
            self.texto.config(font=("Consolas", nova_fonte))
        self._desenhar_sprite()
        self.root.update_idletasks()
        nw, nh = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        nx = (r["x"] + r["w"] - nw) if "w" in modo else r["x"]
        ny = (r["y"] + r["h"] - nh) if "n" in modo else r["y"]
        self.root.geometry(f"{nw}x{nh}+{nx}+{ny}")

    def _finalizar_redim(self, e):
        if not self._redim:
            return
        self._redim = None
        self._lembrar_posicao(gravar=False)
        self._salvar_e_atualizar_menu(pixel=round(self.pixel, 2))
        self._verificar_hover()
        self._pintar_bordas(destaque=self._hover_borda)

    def _area_telas(self):
        """Retorna (x, y, largura, altura) da área de todos os monitores."""
        if sys.platform == "win32":
            user32 = ctypes.windll.user32
            origem_x = user32.GetSystemMetrics(76)  # SM_XVIRTUALSCREEN
            origem_y = user32.GetSystemMetrics(77)  # SM_YVIRTUALSCREEN
            largura = user32.GetSystemMetrics(78)   # SM_CXVIRTUALSCREEN
            altura = user32.GetSystemMetrics(79)    # SM_CYVIRTUALSCREEN
            if largura > 0 and altura > 0:
                return origem_x, origem_y, largura, altura
        return 0, 0, self.root.winfo_screenwidth(), self.root.winfo_screenheight()

    def _posicao_inicial(self):
        self.root.update_idletasks()
        largura = max(self.root.winfo_reqwidth(), 1)
        altura = max(self.root.winfo_reqheight(), 1)
        padrao_x = self.root.winfo_screenwidth() - largura - 20
        padrao_y = self.root.winfo_screenheight() - altura - 60
        if "janela_x" not in self.p or "janela_y" not in self.p:
            return padrao_x, padrao_y
        try:
            x, y = int(self.p["janela_x"]), int(self.p["janela_y"])
        except (TypeError, ValueError):
            return padrao_x, padrao_y
        origem_x, origem_y, tela_w, tela_h = self._area_telas()
        return janela.enquadrar_posicao(x, y, largura, altura, origem_x, origem_y, tela_w, tela_h)

    def _lembrar_posicao(self, gravar=True):
        if not self.root.winfo_viewable():
            return
        x, y = int(self.root.winfo_x()), int(self.root.winfo_y())
        if self.p.get("janela_x") == x and self.p.get("janela_y") == y:
            return
        self.p["janela_x"] = x
        self.p["janela_y"] = y
        if gravar:
            storage.salvar(self.p)

    def _alternar_topo(self, inverter=False):
        if inverter:
            self.sempre_no_topo.set(not self.sempre_no_topo.get())
        self.root.attributes("-topmost", self.sempre_no_topo.get())
        self._salvar_e_atualizar_menu(sempre_no_topo=self.sempre_no_topo.get())

    def _alternar_luz(self, inverter=False):
        if inverter:
            self.luz_abajur.set(not self.luz_abajur.get())
        self._salvar_e_atualizar_menu(luz_abajur=self.luz_abajur.get())
        self._desenhar_sprite()

    def _alternar_borda(self, inverter=False):
        if inverter:
            self.mostrar_borda.set(not self.mostrar_borda.get())
        self._pintar_bordas(destaque=self._hover_borda)
        self._salvar_e_atualizar_menu(mostrar_borda=self.mostrar_borda.get())

    def _mostrar(self):
        self.root.deiconify()
        self.root.lift()
        self.root.attributes("-topmost", True)
        if not self.sempre_no_topo.get():
            self.root.after(100, lambda: self.root.attributes("-topmost", False))

    def _centralizar(self):
        self.root.update_idletasks()
        w, h = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")
        self._mostrar()
        self._lembrar_posicao()

    def _editar(self):
        novo = creator.criar_personagem(self.root, self.p)
        if novo:
            self._salvar_e_atualizar_menu(**novo)
            self._garantir_dados_v3()
            self._atualizar_texto()
            self.root.update_idletasks()
            self.root.geometry(f"{self.root.winfo_reqwidth()}x{self.root.winfo_reqheight()}")

    def _atualizar_moedas(self):
        agora = time.time()
        decorrido = agora - self._ultima_moeda
        if decorrido >= INTERVALO_MOEDAS_S:
            minutos = int(decorrido // INTERVALO_MOEDAS_S)
            self._ultima_moeda += minutos * INTERVALO_MOEDAS_S
            self.p["moedas"] += minutos * MOEDAS_POR_MINUTO
            storage.salvar(self.p)
            self._atualizar_texto()

    def _sair(self):
        self._lembrar_posicao(gravar=False)
        storage.salvar(self.p)
        if self.bandeja is not None:
            self.bandeja.parar()
            self.bandeja = None
        self.atividade.parar()
        self.root.destroy()

    def _animar(self):
        self.frame += 1
        self._atualizar_moedas()
        if self._hover_janela:
            self._verificar_hover()
        self._desenhar_sprite()
        self.root.after(INTERVALO_MS, self._animar)


if __name__ == "__main__":
    App().root.mainloop()
