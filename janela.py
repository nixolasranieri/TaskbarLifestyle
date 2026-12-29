"""Posição da janela na área de trabalho (virtual screen)."""


def enquadrar_posicao(x, y, largura, altura, origem_x, origem_y, tela_w, tela_h, margem=48):
    """Mantém pelo menos `margem` pixels da janela dentro da área visível.

    origem_x/origem_y são o canto da área de trabalho virtual (pode ser
    negativo quando há um monitor à esquerda ou acima do principal).
    """
    x = int(x)
    y = int(y)
    largura = max(int(largura), 1)
    altura = max(int(altura), 1)
    margem = max(1, min(int(margem), largura, altura))
    direita = int(origem_x) + max(int(tela_w), 1)
    baixo = int(origem_y) + max(int(tela_h), 1)
    x_min = int(origem_x) - largura + margem
    x_max = direita - margem
    y_min = int(origem_y)
    y_max = baixo - margem
    if x_max < x_min:
        x_max = x_min
    if y_max < y_min:
        y_max = y_min
    return max(x_min, min(x, x_max)), max(y_min, min(y, y_max))
