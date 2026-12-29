from PIL import Image, ImageDraw, ImageFilter

from config import (
    BRANCO,
    CINZA_CLARO,
    CINZA_ESCURO,
    CINZA_MEDIO,
    EXTRA_MESA,
    FUNDO,
    LARGURA,
    MULTI,
    PELES,
    PIXEL,
    PRETO,
    RGB_CORES,
)

TELAS = {
    "quadrado": (22, 4, 5, 5),
    "largo": (21, 5, 6, 3),
    "antigo": (22, 3, 5, 5),
    "ultrawide": (20, 4, 11, 4),
}
_pixel = PIXEL
_FUNDO_RGB = tuple(int(FUNDO[i:i + 2], 16) for i in (1, 3, 5))


def _r(c, x, y, w, h, cor):
    x1 = round(x * _pixel)
    y1 = round(y * _pixel)
    x2 = round((x + w) * _pixel)
    y2 = round((y + h) * _pixel)
    c.create_rectangle(x1, y1, x2, y2, fill=cor, outline="")


def extra_largura(p):
    """Blocos a mais no cenário quando há 2 ou mais monitores."""
    return EXTRA_MESA if p.get("monitor") in MULTI else 0


def _deslocar(c, extra, desenho, *args):
    """Desenha e empurra para a direita, acompanhando a mesa maior."""
    antes = len(c.find_all())
    desenho(c, *args)
    for item in c.find_all()[antes:]:
        c.move(item, round(extra * _pixel), 0)


def _rgb(frame, deslocamento=0):
    return RGB_CORES[(frame + deslocamento) % len(RGB_CORES)]


def criar_emoji_bravo(tamanho_px):
    """Cria emoji bravo estilo iOS (😠) em alta definição com gradiente laranja/vermelho."""
    s = max(12, int(round(tamanho_px)))
    escala = 4
    n = s * escala
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Gradiente do topo vermelho-alaranjado para amarelo-ouro (estilo iPhone)
    for y in range(n):
        t = y / max(n - 1, 1)
        r = int(235 + (255 - 235) * t)
        g = int(78 + (205 - 78) * t)
        b = int(38 + (52 - 38) * t)
        # Apenas dentro do círculo
        dy = (y + 0.5) - n / 2
        raio = n * 0.48
        if abs(dy) < raio:
            dx = (raio * raio - dy * dy) ** 0.5
            d.line([(n / 2 - dx, y), (n / 2 + dx, y)], fill=(r, g, b, 255))

    # Sobrancelhas bravas inclinadas
    w_brow = max(2, int(n * 0.085))
    d.line([(n * 0.22, n * 0.34), (n * 0.42, n * 0.46)], fill=(65, 32, 18, 255), width=w_brow)
    d.line([(n * 0.78, n * 0.34), (n * 0.58, n * 0.46)], fill=(65, 32, 18, 255), width=w_brow)

    # Olhos escuros
    r_eye = n * 0.065
    d.ellipse([n * 0.33 - r_eye, n * 0.52 - r_eye, n * 0.33 + r_eye, n * 0.52 + r_eye], fill=(55, 28, 16, 255))
    d.ellipse([n * 0.67 - r_eye, n * 0.52 - r_eye, n * 0.67 + r_eye, n * 0.52 + r_eye], fill=(55, 28, 16, 255))

    # Boca emburrada (arco invertido)
    d.arc([n * 0.30, n * 0.66, n * 0.70, n * 0.92], start=195, end=345, fill=(55, 28, 16, 255), width=max(2, int(n * 0.07)))

    return img.resize((s, s), Image.LANCZOS)


def criar_imagem_luz(largura_px, altura_px, largura_grade, altura_grade, ligada=True):
    """Gera imagem de vinheta escura com cone de luz suave do abajur."""
    w, h = max(1, int(largura_px)), max(1, int(altura_px))
    sx = w / largura_grade
    sy = h / altura_grade

    img = Image.new("RGB", (w, h), (14, 14, 14))
    draw = ImageDraw.Draw(img)

    if ligada:
        cx, cy = w * 0.50, h * 0.56
        rx, ry = w * 0.46, h * 0.52
        for passo in range(10, 0, -1):
            t = passo / 10.0
            v = int(14 + (1.0 - t) * 26)
            draw.ellipse(
                [cx - rx * t, cy - ry * t, cx + rx * t, cy + ry * t],
                fill=(v, v, v),
            )

        ajuste = largura_grade - LARGURA  # o abajur acompanha a mesa maior
        lx_top = (37.5 + ajuste) * sx
        ly_top = 7.6 * sy
        cone = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cone)
        cd.polygon(
            [
                (lx_top - 2.6 * sx, ly_top),
                (lx_top + 2.6 * sx, ly_top),
                ((44.5 + ajuste) * sx, 16.5 * sy),
                ((23.0 + ajuste) * sx, 16.5 * sy),
            ],
            fill=(242, 242, 240, 88),
        )
        cd.polygon(
            [
                (lx_top - 1.8 * sx, ly_top),
                (lx_top + 1.8 * sx, ly_top),
                ((41.5 + ajuste) * sx, 14.5 * sy),
                ((28.5 + ajuste) * sx, 14.5 * sy),
            ],
            fill=(250, 250, 248, 115),
        )
        cd.ellipse(
            [lx_top - 3.6 * sx, ly_top - 1.0 * sy, lx_top + 3.6 * sx, ly_top + 4.4 * sy],
            fill=(255, 255, 255, 130),
        )
        blur_r = max(2, int(round(min(sx, sy) * 1.4)))
        cone = cone.filter(ImageFilter.GaussianBlur(radius=blur_r))
        img = Image.alpha_composite(img.convert("RGBA"), cone).convert("RGB")

        vinheta = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        vd = ImageDraw.Draw(vinheta)
        borda = max(4, int(round(min(w, h) * 0.14)))
        for i in range(borda):
            a = int(170 * (1.0 - i / borda) ** 2)
            vd.rectangle([i, i, w - 1 - i, h - 1 - i], outline=(6, 6, 6, a))
        img = Image.alpha_composite(img.convert("RGBA"), vinheta).convert("RGB")

    fr, fg, fb = _FUNDO_RGB
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            if pixels[x, y] == (fr, fg, fb):
                pixels[x, y] = (fr + 1, fg + 1, fb + 1)
    return img


def desenhar(canvas, p, frame=0, digitando=False, clicando=False, mexendo=False,
             pixel=PIXEL, fundo_img=None, pc_ligado=True, emoji_bravo_img=None):
    global _pixel
    _pixel = pixel
    canvas.delete("all")
    if fundo_img is not None:
        canvas.create_image(0, 0, anchor="nw", image=fundo_img)
    extra = extra_largura(p)
    modelo_pc = p.get("gabinete", "preto")
    # mini e mATX continuam embaixo da mesa; mid e full ficam ao lado
    extra_pc = 0 if modelo_pc.startswith(("mini_itx", "matx")) else extra
    _cadeira(canvas)
    _mesa(canvas, extra)
    _deslocar(canvas, extra, _abajur, p.get("luz_abajur", True))
    if modelo_pc != "nenhum":
        _deslocar(canvas, extra_pc, _gabinete, modelo_pc, frame, pc_ligado)
    if p.get("monitor") in MULTI:
        _multi(canvas, p["monitor"], frame, pc_ligado, p.get("monitor_vertical", False))
    else:
        _monitor(canvas, p.get("monitor", "quadrado"), frame, pc_ligado)
    _teclado(canvas, p.get("teclado", "basico"), frame, pc_ligado)
    if pc_ligado:
        _personagem(canvas, p, frame, digitando, clicando, mexendo, bravo=False)
    else:
        _personagem(canvas, p, frame, False, False, False, bravo=True)
        _balao_bravo(canvas, emoji_bravo_img)


def _cadeira(c):
    _r(c, 2, 8, 2, 9, CINZA_ESCURO)
    _r(c, 2, 17, 8, 1, CINZA_ESCURO)
    _r(c, 5, 18, 2, 3, CINZA_ESCURO)
    _r(c, 3, 21, 6, 1, CINZA_ESCURO)


def _mesa(c, extra=0):
    _r(c, 12, 14, 29 + extra, 1, CINZA_CLARO)
    _r(c, 39 + extra, 15, 1, 7, CINZA_CLARO)


def _multi(c, modelo, frame, pc_ligado, vertical):
    largura, altura, quantidade = MULTI[modelo]
    telas = [(largura, altura)] * quantidade
    if vertical:
        telas[-1] = (5, 9)  # o da direita fica em pé
    eh_rgb = modelo == "duplo_rgb"
    moldura = PRETO if eh_rgb else CINZA_CLARO
    total = sum(w for w, _ in telas) + quantidade - 1
    x = 28 - total // 2  # centraliza na mesa
    for i, (w, h) in enumerate(telas):
        y = 1 if h > altura else 9 - h
        _r(c, x, y, w, h, moldura)
        _r(c, x + w // 2, y + h, 1, 12 - y - h, CINZA_CLARO)
        _r(c, x + 1, 12, w - 2, 1, CINZA_CLARO)
        _r(c, x + 0.7, y + 0.7, w - 1.4, h - 1.4, PRETO)
        if eh_rgb and pc_ligado:
            for j in range(w):
                _r(c, x + j, y, 1, 0.7, _rgb(frame, j + i * 3))
        if pc_ligado:
            linha = y + 1 + (frame + i * 2) % (h - 2)
            _r(c, x + 1, linha, w - 2, 0.8, _rgb(frame, i) if eh_rgb else BRANCO)
        x += w + 1


def _abajur(c, ligada=True):
    _r(c, 36, 13, 5, 1, CINZA_ESCURO)
    _r(c, 37, 12, 3, 1, CINZA_MEDIO)
    _r(c, 38, 8, 1, 4, CINZA_MEDIO)
    _r(c, 37, 8, 2, 1, CINZA_ESCURO)
    _r(c, 36, 4, 3, 1, CINZA_ESCURO)
    _r(c, 35, 5, 5, 2, CINZA_CLARO)
    _r(c, 34, 7, 7, 1, BRANCO if ligada else CINZA_MEDIO)
    _r(c, 36, 8, 3, 1, BRANCO if ligada else CINZA_ESCURO)


def _gabinete(c, modelo, frame, pc_ligado=True):
    eh_branco = "branco" in modelo
    eh_rgb = modelo.endswith("_rgb")
    corpo = BRANCO if eh_branco else PRETO
    detalhe = CINZA_CLARO if eh_branco else CINZA_ESCURO
    visor = CINZA_MEDIO if eh_branco else CINZA_ESCURO
    btn_power = (PRETO if eh_branco else BRANCO) if pc_ligado else CINZA_ESCURO

    if modelo.startswith("mini_itx"):
        gx, gy, gw, gh = 24, 17, 5, 5
        fans = [(25, 19, 2, 2)]
    elif modelo.startswith("matx"):
        gx, gy, gw, gh = 24, 15, 5, 7
        fans = [(25, 16, 2, 2), (25, 19, 2, 2)]
    elif modelo.startswith("mid"):
        gx, gy, gw, gh = 42, 12, 5, 10
        fans = [(43, 14, 2, 2), (43, 17, 2, 2)]
    else:
        gx, gy, gw, gh = 42, 9, 5, 13
        fans = [(43, 11, 2, 3), (43, 16, 2, 3)]

    _r(c, gx, gy, gw, gh, corpo)
    _r(c, gx, gy, gw, 1, detalhe)
    _r(c, gx + gw - 1, gy + 1, 1, gh - 1, detalhe)

    if eh_rgb and pc_ligado:
        for i in range(gh - 3):
            _r(c, gx + gw - 1, gy + 2 + i, 1, 1, _rgb(frame, i))
        for idx, (fx, fy, fw, fh) in enumerate(fans):
            _r(c, fx, fy, fw, fh, visor)
            _r(c, fx, fy, fw, 1, _rgb(frame, idx * 3))
            _r(c, fx, fy + fh - 1, fw, 1, _rgb(frame, idx * 3 + 4))
    else:
        for fx, fy, fw, fh in fans:
            _r(c, fx, fy, fw, fh, visor)
        _r(c, gx + 1, gy + 1, 1, 1, btn_power)

    _r(c, gx, gy + gh - 1, 1, 1, CINZA_ESCURO)
    _r(c, gx + gw - 1, gy + gh - 1, 1, 1, CINZA_ESCURO)


def _monitor(c, modelo, frame, pc_ligado=True):
    if modelo in ("duplo", "duplo_rgb"):
        eh_rgb = modelo == "duplo_rgb"
        moldura = PRETO if eh_rgb else CINZA_CLARO
        for mx in (19, 27):
            _r(c, mx, 3, 7, 6, moldura)
            _r(c, mx + 3, 9, 1, 3, CINZA_CLARO)
            _r(c, mx + 1, 12, 5, 1, CINZA_CLARO)
            if eh_rgb and pc_ligado:
                for i in range(7):
                    _r(c, mx + i, 3, 1, 1, _rgb(frame, i + mx))
                    _r(c, mx + i, 8, 1, 1, _rgb(frame, i + mx + 4))
            _r(c, mx + 1, 4, 5, 4, PRETO)
            if pc_ligado:
                cor_linha = _rgb(frame, mx) if eh_rgb else BRANCO
                _r(c, mx + 2, 4 + (frame + (0 if mx == 19 else 2)) % 4, 3, 1, cor_linha)
        return

    if modelo not in TELAS:
        modelo = "quadrado"
    if modelo == "quadrado":
        _r(c, 21, 3, 7, 7, CINZA_CLARO)
        _r(c, 24, 10, 1, 2, CINZA_CLARO)
        _r(c, 23, 12, 4, 1, CINZA_CLARO)
    elif modelo == "largo":
        _r(c, 20, 4, 8, 5, CINZA_CLARO)
        _r(c, 24, 9, 1, 3, CINZA_CLARO)
        _r(c, 23, 12, 4, 1, CINZA_CLARO)
    elif modelo == "ultrawide":
        _r(c, 19, 3, 13, 6, CINZA_CLARO)
        _r(c, 25, 9, 1, 3, CINZA_CLARO)
        _r(c, 22, 12, 7, 1, CINZA_CLARO)
    else:
        _r(c, 21, 2, 7, 8, CINZA_MEDIO)
        _r(c, 22, 10, 6, 2, CINZA_MEDIO)
        _r(c, 23, 12, 4, 1, CINZA_CLARO)
    tx, ty, tw, th = TELAS[modelo]
    _r(c, tx, ty, tw, th, PRETO)
    if pc_ligado:
        _r(c, tx + 1, ty + frame % th, tw - 2, 1, BRANCO)


def _teclado(c, modelo, frame, pc_ligado=True):
    if modelo == "mecanico":
        _r(c, 12, 13, 5, 1, PRETO)
        for x in (12, 14, 16):
            _r(c, x, 13, 1, 1, BRANCO if pc_ligado else CINZA_MEDIO)
    elif modelo == "rgb" and pc_ligado:
        for i in range(5):
            _r(c, 12 + i, 13, 1, 1, _rgb(frame, i))
    elif modelo == "rgb":
        _r(c, 12, 13, 5, 1, PRETO)
    else:
        _r(c, 12, 13, 5, 1, CINZA_MEDIO)


def _balao_bravo(c, emoji_img=None):
    # Bolinhas de pensamento saindo da cabeça do personagem (x=9, y=4)
    _r(c, 10, 5, 1, 1, BRANCO)
    _r(c, 11, 4, 1, 1, BRANCO)
    # Balão de pensamento branco arredondado (x=12..18, y=0..6)
    _r(c, 13, 0, 4, 6, BRANCO)
    _r(c, 12, 1, 6, 4, BRANCO)
    if emoji_img is not None:
        cx = round(15 * _pixel)
        cy = round(3 * _pixel)
        c.create_image(cx, cy, anchor="center", image=emoji_img)


def _personagem(c, p, frame, digitando, clicando, mexendo, bravo=False):
    pele = PELES[p["pele"]]
    camisa = p["camisa"]
    cor = PRETO if camisa == "moletom" else CINZA_CLARO

    if camisa == "moletom":
        _r(c, 3, 3, 1, 6, PRETO)
    _r(c, 5, 8, 3, 1, pele)
    _r(c, 4, 9, 5, 6, cor)
    if camisa == "listrada":
        for y in range(9, 15, 2):
            _r(c, 4, y, 5, 1, PRETO)
    _r(c, 4, 15, 8, 2, PRETO)
    _r(c, 10, 17, 2, 4, PRETO)
    _r(c, 10, 21, 3, 1, CINZA_MEDIO)

    _r(c, 4, 3, 5, 5, pele)
    _r(c, 8, 5, 1, 1, PRETO)
    if bravo:
        # Sobrancelha franzida e boca brava
        _r(c, 7, 4, 1, 1, PRETO)
        _r(c, 8, 4, 1, 1, "#c0392b")  # veia/rubor discreto de raiva
        _r(c, 7, 7, 2, 1, PRETO)

    if p["cabelo"] == "curto":
        _r(c, 4, 2, 5, 2, PRETO)
        _r(c, 3, 3, 1, 3, PRETO)
    elif p["cabelo"] == "longo":
        _r(c, 4, 2, 5, 2, PRETO)
        _r(c, 3, 3, 2, 8, PRETO)
    else:
        _r(c, 5, 1, 4, 3, PRETO)
        _r(c, 3, 3, 2, 2, PRETO)
    if p["sexo"] == "feminino" and not bravo:
        _r(c, 7, 4, 2, 1, PRETO)

    dx = frame % 2 if mexendo else 0
    _r(c, 8, 11, 11, 1, cor)
    _r(c, 18 + dx, 12, 2, 1, pele)

    mouse_tipo = p.get("mouse", "basico")
    if clicando:
        cor_mouse = BRANCO
    elif mouse_tipo == "rgb" and not bravo:
        cor_mouse = _rgb(frame, 2)
    elif mouse_tipo in ("gamer", "rgb"):
        cor_mouse = PRETO
    else:
        cor_mouse = CINZA_MEDIO
    _r(c, 18 + dx, 13, 3, 1, cor_mouse)
    if mouse_tipo == "gamer" and not clicando:
        _r(c, 19 + dx, 13, 1, 1, BRANCO)

    dy = frame % 2 if digitando else 0
    _r(c, 8, 10, 5, 1, cor)
    _r(c, 12, 11 + dy, 2, 2, pele)
