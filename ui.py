# =============================================================================
# ui.py — Interface Tkinter em Estilo Pixel Art 16-bit
# =============================================================================
import tkinter as tk
from tkinter import font as tkfont
import numpy as np
import config
from env import GridWorld
from agent import QLearningAgent


# ---------------------------------------------------------------------------
# Utilitários de cor
# ---------------------------------------------------------------------------
def hex_para_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rgb_para_hex(r, g, b):
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"


def interpolar_cor(c1_hex: str, c2_hex: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = hex_para_rgb(c1_hex)
    r2, g2, b2 = hex_para_rgb(c2_hex)
    return rgb_para_hex(
        r1 + (r2 - r1) * t,
        g1 + (g2 - g1) * t,
        b1 + (b2 - b1) * t,
    )


# ---------------------------------------------------------------------------
# Sprites Pixel Art (Matrizes 12x12)
# '.' = transparente
# ---------------------------------------------------------------------------
SPRITE_AGENTE = [
    "....WWWW....",
    "...WPPPPW...",
    "..WPPPPPPW..",
    "..WPWWWWPW..",
    "..WPWCCWPW..",
    "..WPWWWWPW..",
    "..WPPPPPPW..",
    ".WWPPPPPPWW.",
    "W.WPPPPPPW.W",
    "..WPP..PPW..",
    "..WW....WW..",
    "............",
]

SPRITE_OBJETIVO = [
    ".....YY.....",
    "....YWWY....",
    "...YWWWWY...",
    "..YWCCCCWY..",
    ".YWCCCCCCWY.",
    "YWCCCCCCCCWY",
    ".YWCCCCCCWY.",
    "..YWCCCCWY..",
    "...YWWWWY...",
    "....YWWY....",
    ".....YY.....",
    "............",
]

SPRITE_ARMADILHA = [
    "............",
    "..R......R..",
    ".RWR....RWR.",
    "..RWR..RWR..",
    "...RWRRWR...",
    "....RWWWR...",
    "....RWWWR...",
    "...RWRRWR...",
    "..RWR..RWR..",
    ".RWR....RWR.",
    "..R......R..",
    "............",
]

# Setas pixeladas (8x8) para Política: 0=Cima, 1=Baixo, 2=Esquerda, 3=Direita
SETAS_PIXEL = {
    0: [
        "...XX...",
        "..XXXX..",
        ".XXXXXX.",
        "XX.XX.XX",
        "...XX...",
        "...XX...",
        "...XX...",
        "........",
    ],
    1: [
        "........",
        "...XX...",
        "...XX...",
        "...XX...",
        "XX.XX.XX",
        ".XXXXXX.",
        "..XXXX..",
        "...XX...",
    ],
    2: [
        "...XX...",
        "..XX....",
        ".XX.....",
        "XXXXXXX.",
        ".XX.....",
        "..XX....",
        "...XX...",
        "........",
    ],
    3: [
        "....XX..",
        ".....XX.",
        "......XX",
        ".XXXXXXX",
        "......XX",
        ".....XX.",
        "....XX..",
        "........",
    ],
}

PALETA_SPRITES = {
    "W": "#FFFFFF",  # Branco puro
    "P": "#9D4EDD",  # Roxo médio
    "C": "#00F5D4",  # Ciano visor/cristal
    "Y": "#FFBE0B",  # Dourado borda
    "R": "#FF2A85",  # Magenta perigo
}


# ---------------------------------------------------------------------------
class GridUI:
    """Janela principal Tkinter estilizada em Pixel Art."""

    def __init__(self, ambiente: GridWorld, agente: QLearningAgent):
        self.ambiente = ambiente
        self.agente   = agente
        self.celula   = config.CELL_TAMANHO
        self.linhas   = ambiente.linhas
        self.colunas  = ambiente.colunas

        # Estado da UI
        self.pausado      = False
        self.modo_visao   = "politica"  # "politica" | "calor" | "nenhuma"
        self.indice_vel   = 0
        self.modo_edicao  = False
        self.ferramenta   = "parede"    # "parede" | "armadilha"
        self.executando   = True

        # Dados do episódio atual
        self.estado_atual       = ambiente.reset()
        self.passo_atual        = 0
        self.recompensa_atual   = 0.0
        self.episodio_concluido = False

        self._construir_janela()
        self._configurar_atalhos()
        self._agendar_loop()

    # ------------------------------------------------------------------
    # Construção da janela
    # ------------------------------------------------------------------
    def _construir_janela(self):
        largura_grade = self.colunas * self.celula
        altura_grade  = self.linhas * self.celula

        self.raiz = tk.Tk()
        self.raiz.title("GRIDWORLD // Q-LEARNING [PIXEL EDITION]")
        self.raiz.configure(bg=config.C_BG)
        self.raiz.resizable(False, False)
        self.raiz.protocol("WM_DELETE_WINDOW", self._ao_fechar)

        # Fontes monoespaçadas (visual terminal / 16-bit)
        mono = "Courier New"
        self.f_titulo  = tkfont.Font(family=mono, size=14, weight="bold")
        self.f_negrito = tkfont.Font(family=mono, size=10, weight="bold")
        self.f_normal  = tkfont.Font(family=mono, size=10)
        self.f_pequena = tkfont.Font(family=mono, size=9)

        # Frame com borda pixelada ao redor do Canvas
        moldura_grade = tk.Frame(
            self.raiz, bg=config.C_ACCENT, padx=3, pady=3
        )
        moldura_grade.grid(row=0, column=0, padx=(10, 5), pady=10)

        self.canvas = tk.Canvas(
            moldura_grade, width=largura_grade, height=altura_grade,
            bg=config.C_BG, highlightthickness=0
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._ao_clicar_canvas)

        # Painel lateral
        self.painel = tk.Frame(
            self.raiz, width=config.PANEL_WIDTH, bg=config.C_PANEL_BG,
            highlightbackground=config.C_BTN_BORDER, highlightthickness=2
        )
        self.painel.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        self.painel.grid_propagate(False)

        self._construir_painel()

    def _construir_painel(self):
        p = self.painel
        pad = dict(padx=12, pady=2, anchor="w")

        # Cabeçalho
        tk.Label(
            p, text="> Q-LEARNING_GRID", font=self.f_titulo,
            fg=config.C_ACCENT, bg=config.C_PANEL_BG
        ).pack(pady=(12, 2), padx=12, anchor="w