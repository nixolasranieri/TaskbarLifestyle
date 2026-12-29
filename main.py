"""Taskbar Lifestyle: um joguinho idle para a área de trabalho."""

import tkinter as tk

import area_de_trabalho
import base_app
import desempenho
import bebida
import creator
import criador
import hardware
import vidro

creator.criar_personagem = criador.criar_personagem

# Botão do abajur, em unidades do desenho (no topo do abajur)
BOTAO_X, BOTAO_Y = 37, 2.6      # centro do interruptor
BOTAO_L, BOTAO_A = 0.6, 1.0     # metade da largura e da altura
FOLGA_CLIQUE = 0.8              # margem extra, para ser fácil acertar


class App(base_app.App):
    def __init__(self):
        # Definidos antes do super(), que já monta a janela e começa a animar
        self.gole = bebida.Gole()
        self._no_botao = False
        self._barra = None
        self.vidro = None
        self._pc = None  # janela do computador do personagem
        super().__init__()
        self.root.title("Taskbar Lifestyle")
        self.canvas.bind("<Motion>", self._cursor_botao)
        self._montar_barra()
        self._montar_vidro()

    def _montar_vidro(self):
        self.vidro_ligado = tk.BooleanVar(value=self.p.get("vidro", True))
        self.menu.insert_checkbutton(
            2, label="Fundo acrílico nos status",
            variable=self.vidro_ligado, command=self._alternar_vidro)
        self.vidro = vidro.Vidro(self.root)
        janela = self.vidro.janela
        janela.bind("<Enter>", lambda e: self._ao_entrar_janela())
        janela.bind("<Leave>", lambda e: self._verificar_hover())
        janela.bind("<ButtonPress-1>", self._comecar_arrasto)
        janela.bind("<B1-Motion>", self._arrastar)
        janela.bind("<ButtonRelease-1>", lambda e: self._lembrar_posicao())
        janela.bind("<Button-3>", self._abrir_menu)
        self.root.bind("<Configure>", lambda e: self._seguir_vidro(), add="+")

    def _alternar_vidro(self):
        self._salvar_e_atualizar_menu(vidro=self.vidro_ligado.get())
        self._seguir_vidro()

    def _seguir_vidro(self):
        if self.vidro is None:
            return
        if not self.vidro_ligado.get() or not self.root.winfo_viewable():
            self.vidro.esconder()
            return
        conteudo = self.texto.master
        # com a barra em pé o vidro cobre tudo; deitada, só a área dos status
        y = conteudo.winfo_rooty()
        if not self.barra_vertical.get():
            y = self.canvas.winfo_rooty() + self.canvas.winfo_height()
        altura = conteudo.winfo_rooty() + conteudo.winfo_height() - y
        opacidade = round(130 * (1 - self.transparencia.get() / 100))
        self.vidro.seguir(self.root, conteudo.winfo_rootx(), y,
                          conteudo.winfo_width(), altura, opacidade)

    def _montar_barra(self):
        conteudo = self.texto.master
        self.barra_vertical = tk.BooleanVar(value=self.p.get("barra_vertical", False))
        self._barra = tk.Canvas(conteudo, bg=base_app.FUNDO, highlightthickness=0)
        self._piada = tk.Label(conteudo, bg=base_app.FUNDO, fg="#ffd60a", justify="left")
        for w in (self._barra, self._piada):
            w.bind("<Enter>", lambda e: self._ao_entrar_janela())
            w.bind("<Leave>", lambda e: self._verificar_hover())
            w.bind("<ButtonPress-1>", self._comecar_arrasto)
            w.bind("<B1-Motion>", self._arrastar)
            w.bind("<ButtonRelease-1>", lambda e: self._lembrar_posicao())
            w.bind("<Button-3>", self._abrir_menu)
        self.menu.insert_checkbutton(
            1, label="Barra de desempenho na vertical",
            variable=self.barra_vertical, command=self._alternar_barra)
        self._posicionar_barra()

    def _posicionar_barra(self):
        for w in (self.texto, self._barra, self._piada):
            w.pack_forget()
        self.texto.config(justify="left", anchor="w")
        if self.barra_vertical.get():  # ao lado de todo o cenário
            self._barra.pack(side="right", fill="y", padx=(4, 0), before=self.canvas)
        self._piada.pack(side="bottom", anchor="w")
        self.texto.pack(side="left", anchor="nw")
        if not self.barra_vertical.get():
            self._barra.pack(side="right", anchor="n", padx=(8, 0))
        self._desenhar_barra()
        self.root.geometry("")

    def _alternar_barra(self):
        self._salvar_e_atualizar_menu(barra_vertical=self.barra_vertical.get())
        self._posicionar_barra()

    def _desenhar_barra(self):
        if self._barra is None:
            return
        fracao, piada = desempenho.calcular(self.p)
        largura_cena = round(self._largura() * self.pixel)
        fonte = self._tamanho_fonte()
        self._piada.config(text=piada or "", font=("Consolas", fonte), wraplength=largura_cena)
        if self.barra_vertical.get():
            largura = max(36, fonte * 4)
            altura = round(base_app.ALTURA * self.pixel) + self.texto.winfo_reqheight()
        else:
            largura = max(120, largura_cena - self.texto.winfo_reqwidth() - 10)
            altura = fonte * 4 + 8
        desempenho.desenhar(self._barra, fracao, largura, altura,
                            self.barra_vertical.get(), fonte)

    def _botao_x(self):  # o abajur anda junto quando a mesa cresce
        return BOTAO_X + base_app.sprites.extra_largura(self.p)

    def _sobre_botao(self, e):
        dx = e.x / self.pixel - self._botao_x()
        dy = e.y / self.pixel - BOTAO_Y
        return (e.widget is self.canvas
                and abs(dx) <= BOTAO_L + FOLGA_CLIQUE
                and abs(dy) <= BOTAO_A + FOLGA_CLIQUE)

    def _sobre_monitor(self, e):
        u, v = e.x / self.pixel, e.y / self.pixel
        multi = base_app.sprites.extra_largura(self.p) > 0
        inicio, fim = (16, 42) if multi else (18, 33)
        return e.widget is self.canvas and inicio <= u <= fim and 1 <= v <= 11

    def _abrir_pc(self):
        if self._pc is not None and self._pc.winfo_exists():
            self._pc.lift()
            self._pc.focus_force()
            return
        self._pc = area_de_trabalho.abrir(
            self.root, self.p, lambda: self.p.get("moedas", 0),
            lambda: self.menu.invoke("Loja / Upgrades"))

    def _cursor_botao(self, e):
        mao = self._sobre_botao(e) or self._sobre_monitor(e)
        self.canvas.config(cursor="hand2" if mao else "")

    def _comecar_arrasto(self, e):
        self._no_botao = self._sobre_botao(e)
        if self._no_botao:
            self._alternar_luz(inverter=True)
        elif self._sobre_monitor(e):
            self._no_botao = True  # também não arrasta a janela
            self._abrir_pc()
        else:
            super()._comecar_arrasto(e)

    def _arrastar(self, e):
        if not self._no_botao:  # clique no botão não arrasta a janela
            super()._arrastar(e)

    def _atualizar_texto(self):
        super()._atualizar_texto()
        self._desenhar_barra()
        self.root.geometry("")  # a janela volta a se ajustar ao texto

    def _desenhar_sprite(self):
        super()._desenhar_sprite()
        self._desenhar_bebida()
        self._desenhar_botao()  # por último, para ficar por cima de tudo
        self._desenhar_barra()
        self._seguir_vidro()

    def _desenhar_bebida(self):
        tipo = self.p.get("bebida", "cafe")
        pc_ok, _ = hardware.verificar_compatibilidade(self.p)
        if not pc_ok:  # bravo com o PC: não bebe
            self.gole.cancelar()
        fase = self.gole.fase() if pc_ok else None
        if fase is None:
            bebida.na_mesa(self.canvas, tipo, self.frame)
            return
        # Os 2 últimos desenhos são o braço e a mão do teclado:
        # são removidos para o boneco não ficar com um braço a mais
        for item in self.canvas.find_all()[-2:]:
            self.canvas.delete(item)
        bebida.bebendo(self.canvas, self.p, fase, self.frame)

    def _desenhar_botao(self):
        ligada = self.luz_abajur.get()
        px = self.pixel
        x, y = self._botao_x() * px, BOTAO_Y * px
        l, a = BOTAO_L * px, BOTAO_A * px
        # espelho do interruptor
        self.canvas.create_rectangle(x - l, y - a, x + l, y + a,
                                     fill="#e8e8e8", outline="#777777")
        # alavanca: para cima = ligado, para baixo = desligado
        topo = y - a * 0.75 if ligada else y
        self.canvas.create_rectangle(x - l * 0.55, topo, x + l * 0.55, topo + a * 0.75,
                                     fill="#0a84ff" if ligada else "#555555", outline="")


if __name__ == "__main__":
    App().root.mainloop()
