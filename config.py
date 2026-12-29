PIXEL = 6
PIXEL_MIN = 2.0
PIXEL_MAX = 24.0
LARGURA = 48
ALTURA = 22
ARQUIVO_SALVO = "personagem.json"

MOEDAS_INICIAIS = 5000
MOEDAS_POR_MINUTO = 1000
INTERVALO_MOEDAS_S = 60

PRETO = "#111111"
BRANCO = "#f2f2f2"
CINZA_CLARO = "#cfcfcf"
CINZA_MEDIO = "#8c8c8c"
CINZA_ESCURO = "#4a4a4a"
FUNDO = "#2b2b2b"  # vira transparente na janela principal

# Cores usadas exclusivamente nos itens RGB
RGB_CORES = [
    "#ff3b30", "#ff9500", "#ffd60a", "#34c759",
    "#00c7be", "#0a84ff", "#bf5af2", "#ff375f",
]

PELES = {"claro": "#d9d9d9", "medio": "#9a9a9a", "escuro": "#5a5a5a"}
CAMISAS = ["lisa", "listrada", "moletom"]
CABELOS = ["curto", "longo", "topete"]
MONITORES = ["quadrado", "largo", "antigo"]
GABINETES_INICIAIS = ["preto", "branco"]
SEXOS = ["masculino", "feminino"]
TRANSPARENCIAS = [0, 25, 50, 75, 100]

# Setups com vários monitores: id -> (largura, altura, quantidade)
MULTI = {
    "duplo": (7, 6, 2),
    "duplo_rgb": (7, 6, 2),
    "duplo_wide": (9, 5, 2),
    "duplo_ultrawide": (12, 5, 2),
    "triplo": (7, 6, 3),
}
EXTRA_MESA = 8  # quanto a mesa cresce com 2 ou mais monitores

# Catálogo da loja: categoria -> lista de (id, nome_exibido, preco)
LOJA = {
    "gabinete": [
        # Mini-ITX (pequeno — fica debaixo da mesa)
        ("mini_itx_preto", "Mini-ITX Preto", 1000),
        ("mini_itx_branco", "Mini-ITX Branco", 1000),
        ("mini_itx_rgb", "Mini-ITX RGB", 2000),
        # Micro-ATX (compacto — fica debaixo da mesa)
        ("matx_preto", "mATX Preto", 1200),
        ("matx_branco", "mATX Branco", 1200),
        ("matx_rgb", "mATX RGB", 2200),
        # Mid-Tower ATX (médio — ao lado da mesa)
        ("mid_preto", "Mid Preto", 1500),
        ("mid_branco", "Mid Branco", 1500),
        ("mid_rgb", "Mid RGB", 2500),
        # Full-Tower E-ATX (grande — ao lado da mesa)
        ("preto", "Full Preto", 800),
        ("branco", "Full Branco", 800),
        ("preto_rgb", "Full Preto RGB", 2500),
        ("branco_rgb", "Full Branco RGB", 2500),
    ],
    "monitor": [
        ("quadrado", "Quadrado", 0),
        ("largo", "Largo (Wide)", 0),
        ("antigo", "Antigo (CRT)", 0),
        ("ultrawide", "Ultrawide", 1500),
        ("duplo", "Dois Monitores", 3000),
        ("duplo_rgb", "Dois Monitores RGB", 4500),
        ("duplo_wide", "Dois Wide", 5000),
        ("duplo_ultrawide", "Dois Ultrawide", 7000),
        ("triplo", "Três Monitores", 9000),
    ],
    "teclado": [
        ("basico", "Básico", 0),
        ("mecanico", "Mecânico", 1500),
        ("rgb", "Gamer RGB", 3000),
    ],
    "mouse": [
        ("basico", "Básico", 0),
        ("gamer", "Gamer P&B", 1200),
        ("rgb", "Gamer RGB", 2500),
    ],
}

NOMES_CATEGORIAS = {
    "gabinete": "Gabinete (PC)",
    "monitor": "Monitor",
    "teclado": "Teclado",
    "mouse": "Mouse",
}
