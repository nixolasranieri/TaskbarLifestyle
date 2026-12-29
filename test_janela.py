"""Verifica o enquadramento da janela sem abrir o jogo."""

from janela import enquadrar_posicao


def test_posicao_dentro_permanece():
    assert enquadrar_posicao(100, 80, 200, 120, 0, 0, 1920, 1080) == (100, 80)


def test_canto_direito_inferior_nao_sai_da_tela():
    x, y = enquadrar_posicao(5000, 5000, 200, 120, 0, 0, 1920, 1080)
    assert x == 1920 - 48
    assert y == 1080 - 48


def test_monitor_a_esquerda_continua_valido():
    # Área virtual começa em x=-1920 (monitor à esquerda do principal).
    assert enquadrar_posicao(-1500, 40, 200, 120, -1920, 0, 3840, 1080) == (-1500, 40)


def test_janela_totalmente_fora_volta_para_a_borda():
    x, y = enquadrar_posicao(-8000, -400, 300, 150, 0, 0, 1366, 768)
    assert x == -300 + 48
    assert y == 0


if __name__ == "__main__":
    test_posicao_dentro_permanece()
    test_canto_direito_inferior_nao_sai_da_tela()
    test_monitor_a_esquerda_continua_valido()
    test_janela_totalmente_fora_volta_para_a_borda()
    print("ok")
