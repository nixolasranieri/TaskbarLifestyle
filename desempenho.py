"""Barra de desempenho, baseada nos comparativos da PassMark."""

import hardware

# CPU Mark (cpubenchmark.net). Os valores são arredondados e mudam com o tempo.
CPU_MARK = {
    "i5_4460": 7019,  # Xeon E3-1240 v3
    "i7_4790k": 8000, "fx_6300": 4233, "fx_8350": 5900,
    "i5_10400f": 12100, "i7_11700k": 23800, "r5_3600": 17600,
    "r7_5800x": 27500, "r5_7600": 26800, "r9_7950x": 62139,
    "i5_13600k": 37500, "i9_14900k": 58245,
}
# G3D Mark (videocardbenchmark.net)
GPU_MARK = {
    "gt1030": 2393, "gtx1050ti": 6315, "gtx1080ti": 18600, "rtx2060": 14150,
    "rtx2080": 18800, "rtx3050": 12800, "rtx3060": 17050, "rtx3080": 25300,
    "rtx4070": 26980,
    # AMD (rx550, rx6600, rx6600xt e rx7600 conferidas; as demais são aproximadas)
    "rx550": 2701, "rx560": 3500, "rx5600xt": 13900, "rx6600": 15100,
    "rx6600xt": 16449, "rx7600": 16609, "rx6700xt": 19000, "rx6800xt": 24500,
    "rx7800xt": 25500,
    # Intel Arc (aproximadas)
    "arc_a380": 5300, "arc_a750": 13000, "arc_b580": 15700,
}
PIADA = "Xeon DDR3: barra cheia! Confia, roda tudo. (palavra do dono)"


def calcular(p):
    """Retorna (fração de 0 a 1, piada ou None). A GPU pesa 60% e a CPU 40%."""
    ligado, _ = hardware.verificar_compatibilidade(p)
    if not ligado:
        return 0.0, None
    cpu = p.get("cpu", "i5_4460")
    ram = hardware.RAMS.get(p.get("ram"), hardware.RAMS["ddr3_8"])
    if cpu == "i5_4460" and ram["ddr"] == "DDR3":
        return 1.0, PIADA  # a fé do dono de Xeon não se mede em benchmark
    nota_cpu = CPU_MARK.get(cpu, 0) / max(CPU_MARK.values())
    nota_gpu = GPU_MARK.get(p.get("gpu", "gt1030"), 0) / max(GPU_MARK.values())
    return 0.4 * nota_cpu + 0.6 * nota_gpu, None


def desenhar(c, fracao, largura, altura, vertical, fonte):
    c.delete("all")
    c.config(width=largura, height=altura)
    letra = ("Consolas", fonte, "bold")
    pct = f"{round(fracao * 100)}%"
    total = 12
    cheios = round(fracao * total)
    cor = "#ff3b30" if fracao < 0.34 else "#ffd60a" if fracao < 0.67 else "#34c759"
    if vertical:
        c.create_text(largura / 2, 2, text=pct, anchor="n", fill="white", font=letra)
        topo, base = fonte * 2 + 4, altura - 2
        passo = (base - topo) / total
        for i in range(total):
            y = base - (i + 1) * passo
            c.create_rectangle(4, y + 1, largura - 4, y + passo - 1, outline="",
                               fill=cor if i < cheios else "#4a4a4a")
    else:
        c.create_text(0, 2, text=f"DESEMPENHO {pct}", anchor="nw", fill="white", font=letra)
        topo = fonte * 2 + 4
        passo = largura / total
        for i in range(total):
            c.create_rectangle(i * passo + 1, topo, (i + 1) * passo - 1, altura - 2,
                               outline="", fill=cor if i < cheios else "#4a4a4a")
