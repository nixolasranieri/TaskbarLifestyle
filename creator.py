import tkinter as tk
from tkinter import ttk, messagebox

from config import (
    ALTURA,
    CABELOS,
    CAMISAS,
    FUNDO,
    GABINETES_INICIAIS,
    LARGURA,
    MONITORES,
    PELES,
    PIXEL,
    SEXOS,
)
import sprites

PADRAO = {
    "nome": "", "idade": "", "profissao": "", "atividade": "Em frente ao computador",
    "sexo": "masculino", "pele": "claro", "camisa": "lisa",
    "cabelo": "curto", "monitor": "quadrado",
    "gabinete": "preto", "teclado": "basico", "mouse": "basico",
}


def criar_personagem(pai=None, atual=None):
    dados = dict(PADRAO)
    if atual:
        dados.update(atual)
    resultado = {"valor": None}
    jan = tk.Toplevel(pai) if pai else tk.Tk()
    jan.title("Taskbar Lifestyle - personagem")
    campos = {}

    previa = tk.Canvas(
        jan, width=LARGURA * PIXEL, height=ALTURA * PIXEL,
        bg=FUNDO, highlightthickness=0,
    )
    previa.grid(row=0, column=2, rowspan=11, padx=10, pady=10)

    def montar():
        p = dict(dados)
        for chave, var in campos.items():
            p[chave] = var.get().strip()
        return p

    def atualizar(*_):
        sprites.desenhar(previa, montar())

    def texto(rotulo, chave, linha):
        ttk.Label(jan, text=rotulo).grid(row=linha, column=0, sticky="w", padx=8, pady=3)
        var = tk.StringVar(value=str(dados[chave]))
        ttk.Entry(jan, textvariable=var, width=32).grid(row=linha, column=1, padx=8)
        campos[chave] = var

    def escolha(rotulo, chave, opcoes, linha):
        ttk.Label(jan, text=rotulo).grid(row=linha, column=0, sticky="w", padx=8, pady=3)
        valor_inicial = dados[chave]
        lista = list(opcoes)
        if valor_inicial not in lista:
            lista.append(valor_inicial)
        var = tk.StringVar(value=valor_inicial)
        caixa = ttk.Combobox(jan, textvariable=var, values=lista, state="readonly", width=29)
        caixa.grid(row=linha, column=1, padx=8)
        var.trace_add("write", atualizar)
        campos[chave] = var

    texto("Nome", "nome", 0)
    texto("Idade", "idade", 1)
    texto("Profissão", "profissao", 2)
    texto("O que está fazendo", "atividade", 3)
    escolha("Sexo", "sexo", SEXOS, 4)
    escolha("Tom de pele", "pele", PELES, 5)
    escolha("Blusa", "camisa", CAMISAS, 6)
    escolha("Cabelo", "cabelo", CABELOS, 7)
    escolha("Monitor", "monitor", MONITORES, 8)
    escolha("Gabinete inicial", "gabinete", GABINETES_INICIAIS, 9)

    def confirmar():
        p = montar()
        if not p["nome"]:
            messagebox.showwarning("Faltou algo", "Coloque um nome.", parent=jan)
            return
        if not p["idade"].isdigit():
            messagebox.showwarning("Faltou algo", "A idade precisa ser um número.", parent=jan)
            return
        resultado["valor"] = p
        jan.destroy()

    ttk.Button(jan, text="Salvar", command=confirmar).grid(row=10, column=0, columnspan=2, pady=10)
    atualizar()

    if pai:
        jan.transient(pai)
        jan.grab_set()
        pai.wait_window(jan)
    else:
        jan.mainloop()
    return resultado["valor"]
