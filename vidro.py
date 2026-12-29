"""Fundo acrílico (desfoque) atrás dos status.

A janela do jogo usa uma cor transparente, que não combina com o desfoque do
Windows. Por isso o vidro é uma segunda janela, posta logo atrás da principal.
"""

import ctypes
import sys
import tkinter as tk


class _Accent(ctypes.Structure):
    _fields_ = [("estado", ctypes.c_int), ("flags", ctypes.c_int),
                ("cor", ctypes.c_uint), ("animacao", ctypes.c_int)]


class _Dados(ctypes.Structure):
    _fields_ = [("atributo", ctypes.c_int), ("dados", ctypes.c_void_p),
                ("tamanho", ctypes.c_size_t)]


def _transparencia_ligada():
    """"Efeitos de transparência" nas configurações de cores do Windows."""
    import winreg
    chave = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, chave) as k:
            return bool(winreg.QueryValueEx(k, "EnableTransparency")[0])
    except OSError:
        return True


class Vidro:
    def __init__(self, root):
        self.janela = tk.Toplevel(root)
        self.janela.overrideredirect(True)
        self.janela.config(bg="black")
        self.janela.withdraw()
        self.visivel = False
        self._hwnd = None
        self._tinta = None

    def _preparar(self):
        self.janela.deiconify()
        self.janela.update_idletasks()
        user32 = ctypes.windll.user32
        self._hwnd = int(self.janela.wm_frame(), 16)  # janela externa de verdade
        # não rouba o foco e não aparece na barra de tarefas
        estilo = user32.GetWindowLongW(self._hwnd, -20)
        user32.SetWindowLongW(self._hwnd, -20, estilo | 0x08000000 | 0x80)

    def _tingir(self, opacidade):
        """opacidade: 0 a 255 do tom escuro por cima do desfoque."""
        if opacidade == self._tinta:
            return
        self._tinta = opacidade
        # Windows 10: desfoque (3), mais confiável que o acrílico; 11: acrílico (4)
        estado = 3 if sys.getwindowsversion().build < 22000 else 4
        accent = _Accent(estado, 2, (opacidade << 24) | 0x141414, 0)
        dados = _Dados(19, ctypes.cast(ctypes.pointer(accent), ctypes.c_void_p),
                       ctypes.sizeof(accent))
        funcao = getattr(ctypes.windll.user32, "SetWindowCompositionAttribute", None)
        if not _transparencia_ligada() or not funcao or not funcao(
                self._hwnd, ctypes.byref(dados)):
            # sem desfoque disponível: painel escuro semitransparente
            self.janela.config(bg="#141414")
            self.janela.attributes("-alpha", opacidade / 255)

    def esconder(self):
        if self.visivel:
            self.janela.withdraw()
            self.visivel = False

    def seguir(self, principal, x, y, largura, altura, opacidade):
        if sys.platform != "win32" or largura < 2 or altura < 2 or opacidade <= 0:
            self.esconder()
            return
        if self._hwnd is None:
            self._preparar()
        elif not self.visivel:
            self.janela.deiconify()
        self.visivel = True
        self._tingir(opacidade)
        # posição e tamanho pelo próprio Tk, que assim não os desfaz depois
        self.janela.geometry(f"{largura}x{altura}+{x}+{y}")
        frente = int(principal.wm_frame(), 16)
        # só a ordem: logo atrás da janela do jogo, sem mover nem ativar (0x13)
        ctypes.windll.user32.SetWindowPos(self._hwnd, frente, 0, 0, 0, 0, 0x13)
