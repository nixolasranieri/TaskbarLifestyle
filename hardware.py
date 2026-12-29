"""Catálogo de hardware e verificação de compatibilidade."""

PLACAS_MAE = {
    "asus_b85":   {"nome": "ASUS B85M-E",    "marca": "ASUS",     "socket": "LGA1150", "ddr": "DDR3", "preco": 600},
    "dell_02yrk5": {"nome": "Dell 02YRK5 SFF", "marca": "Dell",   "socket": "LGA1150", "ddr": "DDR3", "preco": 500},
    "giga_970":   {"nome": "Gigabyte 970A",  "marca": "Gigabyte", "socket": "AM3+",    "ddr": "DDR3", "preco": 850},
    "giga_b450":  {"nome": "Gigabyte B450M", "marca": "Gigabyte", "socket": "AM4",     "ddr": "DDR4", "preco": 1600},
    "asus_b460":  {"nome": "ASUS B460M",     "marca": "ASUS",     "socket": "LGA1200", "ddr": "DDR4", "preco": 1700},
    "msi_b550":   {"nome": "MSI B550M Pro",  "marca": "MSI",      "socket": "AM4",     "ddr": "DDR4", "preco": 2200},
    "asrock_b650":{"nome": "ASRock B650M",   "marca": "ASRock",   "socket": "AM5",     "ddr": "DDR5", "preco": 3200},
    "asus_z790":  {"nome": "ASUS Z790 Prime","marca": "ASUS",     "socket": "LGA1700", "ddr": "DDR5", "preco": 3800},
    "giga_x670":  {"nome": "Gigabyte X670",  "marca": "Gigabyte", "socket": "AM5",     "ddr": "DDR5", "preco": 4000},
}

CPUS = {
    "i5_4460":   {"nome": "Xeon E3-1240 v3",    "marca": "Intel", "socket": "LGA1150", "preco": 500},
    "i7_4790k":  {"nome": "Intel i7-4790K",     "marca": "Intel", "socket": "LGA1150", "preco": 1200},
    "fx_6300":   {"nome": "AMD FX-6300",        "marca": "AMD",   "socket": "AM3+",    "preco": 650},
    "fx_8350":   {"nome": "AMD FX-8350",        "marca": "AMD",   "socket": "AM3+",    "preco": 1100},
    "i5_10400f": {"nome": "Intel i5-10400F",    "marca": "Intel", "socket": "LGA1200", "preco": 1600},
    "i7_11700k": {"nome": "Intel i7-11700K",    "marca": "Intel", "socket": "LGA1200", "preco": 2700},
    "r5_3600":   {"nome": "AMD Ryzen 5 3600",   "marca": "AMD",   "socket": "AM4",     "preco": 1800},
    "r7_5800x":  {"nome": "AMD Ryzen 7 5800X",  "marca": "AMD",   "socket": "AM4",     "preco": 2900},
    "r5_7600":   {"nome": "AMD Ryzen 5 7600",   "marca": "AMD",   "socket": "AM5",     "preco": 3500},
    "r9_7950x":  {"nome": "AMD Ryzen 9 7950X",  "marca": "AMD",   "socket": "AM5",     "preco": 5800},
    "i5_13600k": {"nome": "Intel i5-13600K",    "marca": "Intel", "socket": "LGA1700", "preco": 3600},
    "i9_14900k": {"nome": "Intel i9-14900K",    "marca": "Intel", "socket": "LGA1700", "preco": 5500},
}

RAMS = {
    "ddr3_8":  {"nome": "8GB DDR3 1600MHz",  "ddr": "DDR3", "preco": 300},
    "ddr3_16": {"nome": "16GB DDR3 1600MHz", "ddr": "DDR3", "preco": 900},
    "ddr4_16": {"nome": "16GB DDR4 3200MHz", "ddr": "DDR4", "preco": 1400},
    "ddr4_32": {"nome": "32GB DDR4 3200MHz", "ddr": "DDR4", "preco": 2200},
    "ddr5_32": {"nome": "32GB DDR5 5600MHz", "ddr": "DDR5", "preco": 3400},
    "ddr5_64": {"nome": "64GB DDR5 6000MHz", "ddr": "DDR5", "preco": 5200},
}

GPUS = {
    "gt1030":   {"nome": "GT 1030",     "preco": 400},
    "gtx1050ti": {"nome": "GTX 1050 Ti", "preco": 900},
    "gtx1080ti": {"nome": "GTX 1080 Ti", "preco": 2500},
    "rtx2060":  {"nome": "RTX 2060",    "preco": 2800},
    "rtx2080":  {"nome": "RTX 2080",    "preco": 3800},
    "rtx3050":  {"nome": "RTX 3050",    "preco": 3000},
    "rtx3060":  {"nome": "RTX 3060",    "preco": 4000},
    "rtx3080":  {"nome": "RTX 3080",    "preco": 6500},
    "rtx4070":  {"nome": "RTX 4070",    "preco": 8000},
    # AMD, na mesma escada das NVIDIA
    "rx550":    {"nome": "RX 550",      "preco": 200},
    "rx560":    {"nome": "RX 560",      "preco": 800},
    "rx5600xt": {"nome": "RX 5600 XT",  "preco": 2600},
    "rx6600":   {"nome": "RX 6600",     "preco": 2400},
    "rx6600xt": {"nome": "RX 6600 XT",  "preco": 2900},
    "rx7600":   {"nome": "RX 7600",     "preco": 3600},
    "rx6700xt": {"nome": "RX 6700 XT",  "preco": 3700},
    "rx6800xt": {"nome": "RX 6800 XT",  "preco": 6200},
    "rx7800xt": {"nome": "RX 7800 XT",  "preco": 7500},
    # Intel Arc: entrada, intermediária e topo
    "arc_a380": {"nome": "Arc A380",    "preco": 700},
    "arc_a750": {"nome": "Arc A750",    "preco": 2200},
    "arc_b580": {"nome": "Arc B580",    "preco": 3400},
}

# "ddr" lista as memórias aceitas; sem a chave, o sistema roda em qualquer uma
SISTEMAS = {
    "win10":   {"nome": "Windows 10", "preco": 0},
    "win11":   {"nome": "Windows 11", "preco": 0, "ddr": ("DDR4", "DDR5")},
    "ubuntu":  {"nome": "Ubuntu",     "preco": 0},
    "debian":  {"nome": "Debian",     "preco": 0},
    "cachyos": {"nome": "CachyOS",    "preco": 0},
}

HARDWARE_PADRAO = {
    "placa_mae": "asus_b85",
    "cpu": "i5_4460",  # id antigo mantido para não quebrar saves
    "ram": "ddr3_8",
    "gpu": "gt1030",
    "so": "win10",
}

CATALOGOS = {
    "placa_mae": PLACAS_MAE,
    "cpu": CPUS,
    "ram": RAMS,
    "gpu": GPUS,
    "so": SISTEMAS,
}


def rotulo_peca(categoria, item_id):
    info = CATALOGOS[categoria][item_id]
    if categoria == "placa_mae":
        return f"{info['nome']} [{info['socket']} | {info['ddr']}]"
    if categoria == "cpu":
        return f"{info['nome']} [{info['socket']}]"
    if "ddr" in info and categoria == "so":
        return f"{info['nome']} [DDR4+]"
    return info["nome"]


PECAS_DO_PC = {
    "gabinete": "gabinete", "placa_mae": "placa-mãe", "cpu": "processador",
    "ram": "memória", "gpu": "placa de vídeo",
}
SEM_PECA = "nenhum"  # personagem novo ainda não comprou a peça


def pecas_faltando(personagem):
    return [nome for cat, nome in PECAS_DO_PC.items() if personagem.get(cat) == SEM_PECA]


def verificar_compatibilidade(personagem):
    """Retorna (ligado: bool, erros: list[str])."""
    faltando = pecas_faltando(personagem)
    if faltando:
        return False, ["Falta comprar: " + ", ".join(faltando)]

    mobo_id = personagem.get("placa_mae", HARDWARE_PADRAO["placa_mae"])
    cpu_id = personagem.get("cpu", HARDWARE_PADRAO["cpu"])
    ram_id = personagem.get("ram", HARDWARE_PADRAO["ram"])

    mobo = PLACAS_MAE.get(mobo_id, PLACAS_MAE[HARDWARE_PADRAO["placa_mae"]])
    cpu = CPUS.get(cpu_id, CPUS[HARDWARE_PADRAO["cpu"]])
    ram = RAMS.get(ram_id, RAMS[HARDWARE_PADRAO["ram"]])

    erros = []
    if cpu["socket"] != mobo["socket"]:
        erros.append(f"Soquete incompatível: {cpu['nome']} ({cpu['socket']}) ≠ {mobo['nome']} ({mobo['socket']})")
    if ram["ddr"] != mobo["ddr"]:
        erros.append(f"RAM incompatível: {ram['ddr']} ≠ {mobo['nome']} ({mobo['ddr']})")
    so = SISTEMAS.get(personagem.get("so"), SISTEMAS[HARDWARE_PADRAO["so"]])
    if ram["ddr"] not in so.get("ddr", (ram["ddr"],)):
        erros.append(f"{so['nome']} exige DDR4 ou superior")
    return (len(erros) == 0), erros
