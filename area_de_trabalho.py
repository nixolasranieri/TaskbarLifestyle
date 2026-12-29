"""A área de trabalho do computador do personagem (abre ao clicar no monitor)."""

import time
import tkinter as tk

import desempenho
import hardware
import shop

# céu (cima, baixo), montanhas, barra, destaque e posição da barra
TEMAS = {
    "win10":   ("#06234a", "#1565c0", "#0b3a75", "#101010", "#2f8fff", "baixo"),
    "win11":   ("#1b1b4b", "#7aa7ff", "#3b4a99", "#1c1c24", "#5aa0ff", "centro"),
    "ubuntu":  ("#2c0a22", "#a8476a", "#5b1f43", "#1e1e1e", "#e95420", "cima"),
    "debian":  ("#10131f", "#3d4a6b", "#232b45", "#181818", "#d70a53", "baixo"),
    "cachyos": ("#041b1b", "#0f766e", "#0b4540", "#0d1414", "#2dd4bf", "baixo"),
}
ICONES = [("pc", "Meu PC"), ("loja", "Loja"), ("perfil", "Perfil"), ("lixeira", "Lixeira")]


def _mistura(a, b, t):
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


def abrir(pai, personagem, get_moedas, abrir_loja):
    jan = tk.Toplevel(pai)
    jan.title("Taskbar Lifestyle — Computador")
    jan.resizable(False, False)
    W = min(1280, int(jan.winfo_screenwidth() * 0.92))
    H = min(720, int(jan.winfo_screenheight() * 0.85))
    jan.geometry(f"{W}x{H}")
    c = tk.Canvas(jan, width=W, height=H, bg="black", highlightthickness=0)
    c.pack()
    estado = {"aberta": None, "x": W // 2 - 240, "y": H // 2 - 160, "pega": None}
    alvos = []

    def texto(x, y, frase, cor="white", tam=10, ancora="w", **extra):
        c.create_text(x, y, text=frase, fill=cor, anchor=ancora,
                      font=("Consolas", tam, "bold"), **extra)

    def ret(x1, y1, x2, y2, cor, borda=""):
        c.create_rectangle(x1, y1, x2, y2, fill=cor, outline=borda)

    def abrir_janela(nome):
        if nome == "loja":
            abrir_loja()
        else:
            estado["aberta"] = nome

    def fechar():
        estado["aberta"] = None

    def linhas_da(nome):
        p = personagem
        if nome == "pc":
            pecas = [("Sistema", "so"), ("Processador", "cpu"), ("Vídeo", "gpu"),
                     ("Memória", "ram"), ("Placa-mãe", "placa_mae")]
            return [f"{r:<12} {hardware.CATALOGOS[k][p[k]]['nome']}" for r, k in pecas]
        if nome == "perfil":
            campos = [("Nome", "nome"), ("Idade", "idade"), ("Profissão", "profissao"),
                      ("Fazendo", "atividade")]
            return [f"{r:<12} {p.get(k, '')}" for r, k in campos]
        return ["Só um driver antigo que ninguém", "teve coragem de apagar."]

    def icone(nome, x, y, destaque):
        ret(x, y, x + 48, y + 40, "#e8e8e8")
        if nome == "pc":
            ret(x + 5, y + 5, x + 43, y + 29, destaque)
            ret(x + 18, y + 33, x + 30, y + 40, "#777777")
        elif nome == "loja":
            ret(x + 10, y + 14, x + 38, y + 36, destaque)
            c.create_rectangle(x + 17, y + 5, x + 31, y + 16, outline="#555555", width=3)
        elif nome == "perfil":
            ret(x + 17, y + 6, x + 31, y + 20, destaque)
            ret(x + 10, y + 23, x + 38, y + 36, destaque)
        else:
            ret(x + 12, y + 12, x + 36, y + 37, "#777777")
            ret(x + 9, y + 6, x + 39, y + 11, "#555555")

    def desenhar():
        c.delete("all")
        alvos.clear()
        ligado, erros = hardware.verificar_compatibilidade(personagem)
        if not ligado:  # PC com peças incompatíveis: tela de erro
            texto(W / 2, H / 2 - 30, "SEM SINAL", "#ff3b30", 36, "center")
            texto(W / 2, H / 2 + 30, "\n".join(erros), "#bbbbbb", 12, "center")
            return
        so = personagem.get("so", "win10")
        ceu1, ceu2, monte, barra, destaque, pos = TEMAS.get(so, TEMAS["win10"])
        for i in range(36):  # céu em faixas
            ret(0, i * H / 36, W, (i + 1) * H / 36, _mistura(ceu1, ceu2, i / 35))
        for x in range(0, W, 16):  # montanhas em pixel art
            alto = 120 + abs((x % 512) - 256) * 0.55 + abs((x % 144) - 72) * 0.5
            ret(x, H - int(alto // 16) * 16, x + 16, H, monte)

        by = 0 if pos == "cima" else H - 44
        margem = 52 if pos == "cima" else 16
        for n, (nome, rotulo) in enumerate(ICONES):
            x, y = 24, margem + n * 84
            icone(nome, x, y, destaque)
            texto(x + 24, y + 54, rotulo, tam=10, ancora="center")
            alvos.append((x - 8, y - 6, x + 56, y + 66, lambda v=nome: abrir_janela(v)))

        ret(0, by, W, by + 44, barra)
        inicio = W / 2 - 110 if pos == "centro" else 8
        ret(inicio, by + 8, inicio + 90, by + 36, destaque)
        texto(inicio + 45, by + 22, "Menu" if so not in ("win10", "win11") else "Iniciar",
              ancora="center")
        alvos.append((inicio, by, inicio + 90, by + 44, lambda: abrir_janela("pc")))
        nome_so = hardware.SISTEMAS[so]["nome"]
        texto(inicio + 104, by + 22, nome_so, "#aaaaaa")
        texto(W - 12, by + 22, time.strftime("%H:%M  %d/%m/%Y"), ancora="e")
        texto(W - 190, by + 22, f"Moedas: {shop.formatar_moedas(get_moedas())}", "#ffd60a",
              ancora="e")

        nome = estado["aberta"]
        if not nome:
            return
        x, y = estado["x"], estado["y"]
        ret(x, y, x + 480, y + 300, "#1b1b1b", destaque)
        ret(x, y, x + 480, y + 32, destaque)
        texto(x + 12, y + 16, dict(ICONES)[nome])
        texto(x + 462, y + 16, "✕", ancora="center", tam=12)
        alvos.append((x + 444, y, x + 480, y + 32, fechar))
        for i, linha in enumerate(linhas_da(nome)):
            texto(x + 20, y + 62 + i * 28, linha, tam=11)
        if nome == "pc":
            fracao, piada = desempenho.calcular(personagem)
            texto(x + 20, y + 218, f"Desempenho {round(fracao * 100)}%", tam=11)
            ret(x + 20, y + 232, x + 460, y + 248, "#3a3a3a")
            ret(x + 20, y + 232, x + 20 + 440 * fracao, y + 248, "#34c759")
            if piada:
                texto(x + 20, y + 272, piada, "#ffd60a", 9, width=440)

    def pressionar(e):
        x, y = estado["x"], estado["y"]
        if estado["aberta"] and x <= e.x <= x + 440 and y <= e.y <= y + 32:
            estado["pega"] = (e.x - x, e.y - y)  # arrastar pela barra de título
            return
        dentro = estado["aberta"] and x <= e.x <= x + 480 and y <= e.y <= y + 300
        for x1, y1, x2, y2, acao in reversed(alvos):
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                if dentro and acao is not fechar:
                    continue  # a janelinha cobre o que está atrás dela
                acao()
                if jan.winfo_exists():
                    desenhar()
                return

    def arrastar(e):
        if estado["pega"]:
            estado["x"] = max(0, min(e.x - estado["pega"][0], W - 480))
            estado["y"] = max(0, min(e.y - estado["pega"][1], H - 300))
            desenhar()

    def relogio():
        if jan.winfo_exists():
            desenhar()
            jan.after(1000, relogio)

    c.bind("<ButtonPress-1>", pressionar)
    c.bind("<B1-Motion>", arrastar)
    c.bind("<ButtonRelease-1>", lambda e: estado.update(pega=None))
    jan.bind("<Escape>", lambda e: jan.destroy())
    relogio()
    shop._barra_escura(jan)
    jan.focus_force()
    return jan
