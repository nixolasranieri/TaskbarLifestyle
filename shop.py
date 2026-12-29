"""Loja de upgrades e montagem de PC, com visual próprio desenhado em Canvas."""

import ctypes
import sys
import tkinter as tk

from PIL import ImageTk

from config import ALTURA, FUNDO, LARGURA, LOJA, MULTI, RGB_CORES
import bebida
import economia
import hardware
import sprites
import storage

L = 640  # largura da janela
NOITE, PAINEL, REALCE = "#121212", "#1e1e1e", "#2a2a2a"
LINHA, APAGADO, TEXTO = "#3d3d3d", "#6f6f6f", "#f2f2f2"
VERDE, VERMELHO, OURO = "#34c759", "#ff3b30", "#ffd60a"
FONTE = "Consolas"

ABAS = [
    ("gabinete", "GABINETE"), ("monitor", "MONITOR"), ("teclado", "TECLADO"),
    ("mouse", "MOUSE"), ("placa_mae", "PLACA-MÃE"), ("cpu", "CPU"), ("ram", "RAM"),
    ("gpu", "GPU"), ("so", "SISTEMA"),
]


def formatar_moedas(valor):
    return f"{int(valor):,}".replace(",", ".")


def _itens(cat):
    """(id, nome, preço) de qualquer categoria, da loja ou do hardware."""
    if cat in LOJA:
        return LOJA[cat]
    return [(i, hardware.rotulo_peca(cat, i), info["preco"])
            for i, info in hardware.CATALOGOS[cat].items()]


def _moeda(c, x, y):
    """Moeda em pixel art."""
    c.create_rectangle(x + 3, y, x + 9, y + 12, fill=OURO, outline="")
    c.create_rectangle(x, y + 3, x + 12, y + 9, fill=OURO, outline="")
    c.create_rectangle(x + 5, y + 3, x + 7, y + 9, fill="#a87f00", outline="")


def _barra_escura(jan):
    if sys.platform == "win32":
        jan.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(jan.winfo_id())
        sim = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(sim), 4)


def abrir_loja(pai, personagem, on_alterar, get_moedas, comprar_ou_equipar):
    jan = tk.Toplevel(pai)
    jan.title("Taskbar Lifestyle — Loja & Montagem de PC")
    jan.configure(bg=NOITE)
    jan.resizable(False, False)

    estado = {"aba": "gabinete", "frame": 0, "hover": None, "desenhado": None,
              "aviso": "", "aviso_ate": 0, "confirmar": None}
    alvos = []  # áreas clicáveis: (x1, y1, x2, y2, chave, ação)
    fundo_cache = {"largura": None, "img": None}
    emoji_img = ImageTk.PhotoImage(sprites.criar_emoji_bravo(28))

    def tela(altura, largura=L, **extra):
        return tk.Canvas(jan, width=largura, height=altura, bg=NOITE,
                         highlightthickness=0, **extra)

    topo = tela(54)
    topo.pack()
    previa = tela(ALTURA * 6, LARGURA * 6)
    previa.config(bg=FUNDO, highlightthickness=3, highlightbackground=LINHA)
    previa.pack(pady=(6, 4))
    def _colunas(cat):  # listas longas usam cartões mais estreitos
        return 4 if len(_itens(cat)) > 15 else 3

    linhas = max((len(_itens(cat)) + _colunas(cat) - 1) // _colunas(cat) for cat, _ in ABAS)
    altura_corpo = 96 + linhas * 68 + 34
    corpo = tela(altura_corpo)
    corpo.pack()

    def texto(c, x, y, frase, cor=TEXTO, tam=10, ancora="center", **extra):
        c.create_text(x, y, text=frase, fill=cor, anchor=ancora,
                      font=(FONTE, tam, "bold"), **extra)

    def caixa(x1, y1, x2, y2, fundo, borda, **extra):
        # cantos recortados, para parecer pixel art
        p = 4
        corpo.create_polygon(
            x1 + p, y1, x2 - p, y1, x2 - p, y1 + p, x2, y1 + p, x2, y2 - p,
            x2 - p, y2 - p, x2 - p, y2, x1 + p, y2, x1 + p, y2 - p, x1, y2 - p,
            x1, y1 + p, x1 + p, y1 + p, fill=fundo, outline=borda, width=2, **extra)

    def mudar_aba(cat):
        estado["aba"] = cat

    def comprar(cat, item_id, preco, nome):
        estado["confirmar"] = None
        novo = item_id not in personagem.get("desbloqueados", {}).get(cat, [])
        if comprar_ou_equipar(cat, item_id, preco):
            frase = "COMPRADO" if novo and preco else "EQUIPADO"
            if cat == "so":
                frase = "INSTALADO"
            estado["aviso"] = f"+ {frase}: {nome}"
            on_alterar()
        else:
            estado["aviso"] = f"Faltam {formatar_moedas(preco - get_moedas())} moedas"
        estado["aviso_ate"] = estado["frame"] + 18

    def vender(cat, item_id, tabela, nome):
        # dois cliques, para ninguém vender sem querer
        if estado["confirmar"] != (cat, item_id):
            estado["confirmar"] = (cat, item_id)
            valor = economia.valor_de_venda(personagem, cat, item_id, tabela)
            estado["aviso"] = f"Clique de novo para vender por {formatar_moedas(valor)}"
        else:
            estado["confirmar"] = None
            valor = economia.vender(personagem, cat, item_id, tabela)
            estado["aviso"] = f"+ VENDIDO: {nome} (+{formatar_moedas(valor)})"
            on_alterar()
        estado["aviso_ate"] = estado["frame"] + 24

    def virar_monitor():
        personagem["monitor_vertical"] = not personagem.get("monitor_vertical", False)
        storage.salvar(personagem)
        on_alterar()

    def desenhar_corpo():
        corpo.delete("all")
        alvos.clear()
        aba, moedas = estado["aba"], get_moedas()

        largura_aba = (L - 32) / len(ABAS)
        for n, (cat, rotulo) in enumerate(ABAS):
            x = 16 + n * largura_aba
            ativa = cat == aba
            realce = estado["hover"] == ("aba", cat)
            caixa(x + 2, 6, x + largura_aba - 2, 36,
                  TEXTO if ativa else REALCE if realce else PAINEL,
                  TEXTO if ativa else LINHA)
            texto(corpo, x + largura_aba / 2, 21, rotulo,
                  NOITE if ativa else TEXTO, 9)
            alvos.append((x, 6, x + largura_aba, 36, ("aba", cat),
                          lambda c=cat: mudar_aba(c)))

        possuidos = personagem.get("desbloqueados", {}).get(aba, [])
        colunas = _colunas(aba)
        largura = (L - 32 - 8 * (colunas - 1)) / colunas
        for n, (item_id, nome, preco) in enumerate(_itens(aba)):
            x = 16 + (n % colunas) * (largura + 8)
            y = 48 + (n // colunas) * 68
            x2, y2 = x + largura, y + 60
            em_uso = personagem.get(aba) == item_id
            meu = item_id in possuidos or preco == 0
            tabela = preco
            preco = economia.preco_atual(tabela, moedas)  # sobe com o saldo
            pode = meu or moedas >= preco
            chave = ("item", item_id)
            realce = estado["hover"] == chave and not em_uso
            caixa(x, y, x2, y2, REALCE if realce else PAINEL,
                  TEXTO if realce and pode else LINHA,
                  tags="em_uso" if em_uso else "")
            texto(corpo, x + 10, y + 7, nome, TEXTO if pode else APAGADO, 9,
                  "nw", width=largura - 18)
            base = y2 - 13
            instalar = aba == "so"
            if em_uso:
                texto(corpo, x + 10, base, "■ INSTALADO" if instalar else "■ EM USO", VERDE, 9, "w")
            elif meu:
                texto(corpo, x + 10, base, "▶ INSTALAR" if instalar else "▶ EQUIPAR", TEXTO, 9, "w")
                if tabela:  # itens grátis não são vendidos
                    sobre = estado["hover"] == ("vender", item_id)
                    valor = economia.valor_de_venda(personagem, aba, item_id, tabela)
                    rotulo = f"VENDER {formatar_moedas(valor)}" if largura > 170 else "VENDER"
                    vx = x2 - (100 if largura > 170 else 58)
                    corpo.create_rectangle(vx, base - 10, x2 - 5, base + 9, width=1,
                                           fill=VERMELHO if sobre else NOITE, outline=VERMELHO)
                    texto(corpo, (vx + x2 - 5) / 2, base, rotulo,
                          TEXTO if sobre else VERMELHO, 8)
                    # entra na frente para ter prioridade sobre o cartão
                    alvos.insert(0, (vx, base - 10, x2 - 5, base + 9, ("vender", item_id),
                                     lambda c=aba, i=item_id, t=tabela, m=nome: vender(c, i, t, m)))
            else:
                _moeda(corpo, x + 10, base - 6)
                texto(corpo, x + 28, base, formatar_moedas(preco),
                      OURO if pode else APAGADO, 9, "w")
                if not pode:  # barra: quanto falta para conseguir comprar
                    bx = x2 - 70
                    corpo.create_rectangle(bx, base - 3, bx + 60, base + 3, fill=NOITE, outline="")
                    corpo.create_rectangle(bx, base - 3, bx + 60 * max(moedas, 0) / preco,
                                           base + 3, fill=APAGADO, outline="")
            if not em_uso:
                alvos.append((x, y, x2, y2, chave,
                              lambda c=aba, i=item_id, p=preco, m=nome: comprar(c, i, p, m)))

        if aba == "monitor":
            y = 48 + ((len(_itens(aba)) + 2) // 3) * 68 + 4
            multi = personagem.get("monitor") in MULTI
            em_pe = personagem.get("monitor_vertical", False)
            corpo.create_rectangle(18, y, 58, y + 20, fill="#0a84ff" if em_pe else LINHA, outline="")
            px = 40 if em_pe else 20
            corpo.create_rectangle(px, y + 2, px + 16, y + 18, fill=TEXTO, outline="")
            frase = "Um monitor em pé" + ("" if multi else "  (precisa de 2+ telas)")
            texto(corpo, 68, y + 10, frase, TEXTO if multi else APAGADO, 10, "w")
            alvos.append((16, y, 330, y + 20, ("vertical",), virar_monitor))

        if estado["aviso"]:
            texto(corpo, L / 2, altura_corpo - 46, estado["aviso"], OURO)
        ligado, erros = hardware.verificar_compatibilidade(personagem)
        if ligado:
            frase = "● PC LIGADO  " + " • ".join(
                hardware.CATALOGOS[c][personagem[c]]["nome"]
                for c in ("placa_mae", "cpu", "ram", "gpu", "so"))
        else:
            frase = "● PC NÃO LIGA!  " + " | ".join(erros)
        corpo.create_rectangle(0, altura_corpo - 30, L, altura_corpo, fill=PAINEL, outline="")
        texto(corpo, L / 2, altura_corpo - 15, frase, VERDE if ligado else VERMELHO, 9,
              width=L - 20)

    def desenhar_topo():
        topo.delete("all")
        topo.create_rectangle(0, 0, L, 50, fill=PAINEL, outline="")
        texto(topo, 18, 25, "LOJA", TEXTO, 22, "w")
        pct = round((economia.inflacao(get_moedas()) - 1) * 100)
        texto(topo, 92, 30, f"preços +{pct}% pelo seu saldo" if pct else "monte o seu setup",
              APAGADO, 9, "w")
        saldo = formatar_moedas(get_moedas())
        texto(topo, L - 18, 25, saldo, OURO, 18, "e")
        _moeda(topo, L - 36 - len(saldo) * 13, 19)
        for i in range(L // 16):  # faixa RGB correndo
            cor = RGB_CORES[(i - estado["frame"]) // 2 % len(RGB_CORES)]
            topo.create_rectangle(i * 16, 50, i * 16 + 16, 54, fill=cor, outline="")

    def desenhar_previa():
        largura = LARGURA + sprites.extra_largura(personagem)
        previa.config(width=largura * 6)
        fundo = None
        if personagem.get("luz_abajur", True):
            if fundo_cache["largura"] != largura:
                img = sprites.criar_imagem_luz(largura * 6, ALTURA * 6, largura, ALTURA, ligada=True)
                fundo_cache.update(largura=largura, img=ImageTk.PhotoImage(img))
            fundo = fundo_cache["img"]
        pc_ok, _ = hardware.verificar_compatibilidade(personagem)
        sprites.desenhar(previa, personagem, estado["frame"], pixel=6, fundo_img=fundo,
                         pc_ligado=pc_ok, emoji_bravo_img=emoji_img)
        bebida.na_mesa(previa, personagem.get("bebida", "cafe"), estado["frame"])

    def atualizar():
        if estado["aviso"] and estado["frame"] >= estado["aviso_ate"]:
            estado["aviso"] = ""
        # o corpo só é redesenhado quando algo muda
        assinatura = (estado["aba"], estado["hover"], estado["aviso"], get_moedas(),
                      tuple(personagem.get(c) for c, _ in ABAS),
                      personagem.get("monitor_vertical"))
        if assinatura != estado["desenhado"]:
            estado["desenhado"] = assinatura
            desenhar_corpo()
        corpo.itemconfig("em_uso", outline=RGB_CORES[estado["frame"] % len(RGB_CORES)])

    def alvo(e):
        for x1, y1, x2, y2, chave, acao in alvos:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                return chave, acao
        return None, None

    def mover(e):
        estado["hover"] = alvo(e)[0]
        corpo.config(cursor="hand2" if estado["hover"] else "")
        atualizar()

    def clicar(e):
        acao = alvo(e)[1]
        if acao:
            acao()
            atualizar()

    def animar():
        if not jan.winfo_exists():
            return
        estado["frame"] += 1
        desenhar_topo()
        desenhar_previa()
        atualizar()
        jan.after(150, animar)

    corpo.bind("<Motion>", mover)
    corpo.bind("<Button-1>", clicar)
    jan.bind("<Escape>", lambda e: jan.destroy())
    jan.transient(pai)
    animar()
    _barra_escura(jan)
    return jan
