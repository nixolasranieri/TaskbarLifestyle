"""Tela de personagem, com a opção "Bebida favorita"."""

import tkinter as tk
from tkinter import messagebox, ttk

import bebida
import sprites
from config import (ALTURA, CABELOS, CAMISAS, FUNDO, LARGURA, MONITORES,
                    PELES, PIXEL, SEXOS)
from creator import PADRAO


def criar_personagem(pai=None, atual=None):
    dados = {**PADRAO, "bebida": "cafe", "gabinete": "nenhum", **(atual or {})}
    resultado = {"valor": None}
    jan = tk.Toplevel(pai) if pai else tk.Tk()
    jan.title("Taskbar Lifestyle - personagem")
    campos = {}
    previa = tk.Canvas(jan, width=LARGURA * PIXEL, height=ALTURA * PIXEL,
                       bg=FUNDO, highlightthickness=0)
    previa.grid(row=0, column=2, rowspan=12, padx=10, pady=10)

    def ler():
        valores = {chave: var.get().strip() for chave, var in campos.items()}
        if "bebida" in valores:  # nome exibido -> id salvo
            valores["bebida"] = bebida.BEBIDAS[valores["bebida"]]
        return valores

    def atualizar(*_):
        p = {**dados, **ler()}
        previa.config(width=(LARGURA + sprites.extra_largura(p)) * PIXEL)
        sprites.desenhar(previa, p)
        bebida.na_mesa(previa, p["bebida"])

    def campo(rotulo, chave, valor, opcoes=None):
        linha = len(campos)
        ttk.Label(jan, text=rotulo).grid(row=linha, column=0, sticky="w", padx=8, pady=3)
        var = tk.StringVar(value=str(valor))
        if opcoes is None:
            caixa = ttk.Entry(jan, textvariable=var, width=32)
        else:
            lista = list(opcoes)
            if valor not in lista:
                lista.append(valor)
            caixa = ttk.Combobox(jan, textvariable=var, values=lista,
                                 state="readonly", width=29)
        caixa.grid(row=linha, column=1, padx=8)
        campos[chave] = var

    campo("Nome", "nome", dados["nome"])
    campo("Idade", "idade", dados["idade"])
    campo("Profissão", "profissao", dados["profissao"])
    campo("O que está fazendo", "atividade", dados["atividade"])
    campo("Sexo", "sexo", dados["sexo"], SEXOS)
    campo("Tom de pele", "pele", dados["pele"], PELES)
    campo("Blusa", "camisa", dados["camisa"], CAMISAS)
    campo("Cabelo", "cabelo", dados["cabelo"], CABELOS)
    campo("Monitor", "monitor", dados["monitor"], MONITORES)
    nomes = {ident: nome for nome, ident in bebida.BEBIDAS.items()}
    campo("Bebida favorita", "bebida", nomes[dados["bebida"]], bebida.BEBIDAS)
    for var in campos.values():
        var.trace_add("write", atualizar)

    def confirmar():
        p = ler()  # só os campos da tela: não sobrescreve moedas nem compras
        if not p["nome"]:
            messagebox.showwarning("Faltou algo", "Coloque um nome.", parent=jan)
            return
        if not p["idade"].isdigit():
            messagebox.showwarning("Faltou algo", "A idade precisa ser um número.", parent=jan)
            return
        resultado["valor"] = p
        jan.destroy()

    ttk.Button(jan, text="Salvar", command=confirmar).grid(row=11, column=0, columnspan=2, pady=10)
    atualizar()

    if pai:
        jan.transient(pai)
        jan.grab_set()
        pai.wait_window(jan)
    else:
        jan.mainloop()
    return resultado["valor"]
