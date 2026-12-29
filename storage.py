import json
import os
import sys

from config import ARQUIVO_SALVO

if getattr(sys, "frozen", False):
    _BASE = os.path.dirname(sys.executable)
else:
    _BASE = os.path.dirname(os.path.abspath(__file__))

CAMINHO = os.path.join(_BASE, ARQUIVO_SALVO)


def salvar(personagem):
    # Grava num arquivo temporário e troca de uma vez: se o PC desligar no
    # meio da gravação, o save anterior continua inteiro
    temporario = CAMINHO + ".tmp"
    with open(temporario, "w", encoding="utf-8") as f:
        json.dump(personagem, f, ensure_ascii=False, indent=2)
    os.replace(temporario, CAMINHO)


def carregar():
    if not os.path.exists(CAMINHO):
        return None
    try:
        with open(CAMINHO, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None
