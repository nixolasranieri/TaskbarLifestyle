"""Nomes fictícios da edição comercial. Os ids não mudam, então os saves continuam."""

import re

import desempenho
import hardware

# A ordem importa: GTX e RTX precisam vir antes de GT.
NOMES_COMERCIAIS = [
    (r"\b(?:Intel|AMD)\s+(?:Core\s+)?(?=i[3579]|Xeon|FX|Ryzen|Radeon|Arc)", ""),
    (r"\bXeon\b", "Zeon"), (r"\bi([3579])[- ]", r"hi\1-"),
    (r"\bFX[- ]", "efexi-"), (r"\bRyzen\b", "Arraize"),
    (r"\b(?:GTX|RTX)\b", "ZTX"), (r"\bGT\b", "ZT"),
    (r"\bRX\b", "AX"), (r"\bRadeon\b", "RadeOnix"), (r"\bArc\b", "Arq"),
    (r"\bWindows\b", "Janelas"), (r"\bUbuntu\b", "Buntutu"),
    (r"\bDebian\b", "Derpian"), (r"\bCachyOS\b", "CacheOS"),
    (r"\bASUS\b", "Azus"), (r"\bGigabyte\b", "GigaBit"), (r"\bMSI\b", "MSY"),
    (r"\bASRock\b", "AZRock"), (r"\bDell\b", "Dall"), (r"\bIntel\b", "Intello"),
    (r"\bAMD\b", "Amadê"), (r"\bKingston\b", "Kingstone"),
    (r"\bCorsair\b", "Corsário"), (r"\bCrucial\b", "Cruzial"),
    (r"\bHyperX\b", "HiperX"),
]


def _renomear(texto):
    for padrao, novo in NOMES_COMERCIAIS:
        texto = re.sub(padrao, novo, texto)
    return texto


for _catalogo in hardware.CATALOGOS.values():
    for _info in _catalogo.values():
        for _campo in ("nome", "marca"):
            if _campo in _info:
                _info[_campo] = _renomear(_info[_campo])

desempenho.PIADA = _renomear(desempenho.PIADA)
