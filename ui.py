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
        ).pack(pady=(12, 2), padx=12, anchor="w")
        self._separador(p)

        # Variáveis reativas
        self.var_episodio   = tk.StringVar(value="EPISÓDIO: 0 / 0")
        self.var_passo      = tk.StringVar(value="PASSO: 0")
        self.var_recompensa = tk.StringVar(value="RECOMPENSA: 0.0")
        self.var_epsilon    = tk.StringVar(value="ε (EXPLOR): 1.0000")
        self.var_alpha      = tk.StringVar(value=f"α (LR)    : {config.ALPHA}")
        self.var_gamma      = tk.StringVar(value=f"γ (DESC)  : {config.GAMMA}")
        self.var_media      = tk.StringVar(value="MÉDIA (20): 0.0")
        self.var_sucesso    = tk.StringVar(value="SUCESSO   : 0%")
        self.var_status     = tk.StringVar(value="[▶] TREINANDO")
        self.var_visao      = tk.StringVar(value="VISÃO: POLÍTICA")
        self.var_velocidade = tk.StringVar(value="VELOC: 1x")
        self.var_edicao     = tk.StringVar(value="")

        # Progresso
        tk.Label(p, textvariable=self.var_episodio, font=self.f_negrito,
                 fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)

        self.canvas_prog = tk.Canvas(
            p, height=12, bg=config.C_BG,
            highlightbackground=config.C_BTN_BORDER, highlightthickness=1
        )
        self.canvas_prog.pack(padx=12, pady=4, fill="x")
        self.barra_prog = self.canvas_prog.create_rectangle(
            0, 0, 0, 12, fill=config.C_ACCENT, width=0
        )

        tk.Label(p, textvariable=self.var_passo, font=self.f_normal,
                 fg=config.C_TEXT_MUTED, bg=config.C_PANEL_BG).pack(**pad)
        tk.Label(p, textvariable=self.var_recompensa, font=self.f_normal,
                 fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        self._separador(p)

        # Hiperparâmetros
        tk.Label(p, text=":: HIPERPARÂMETROS", font=self.f_negrito,
                 fg=config.C_ACCENT, bg=config.C_PANEL_BG).pack(**pad)
        for var in (self.var_epsilon, self.var_alpha, self.var_gamma):
            tk.Label(p, textvariable=var, font=self.f_pequena,
                     fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        self._separador(p)

        # Métricas
        tk.Label(p, text=":: MÉTRICAS", font=self.f_negrito,
                 fg=config.C_ACCENT, bg=config.C_PANEL_BG).pack(**pad)
        for var in (self.var_media, self.var_sucesso):
            tk.Label(p, textvariable=var, font=self.f_pequena,
                     fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        self._separador(p)

        # Status
        self.lbl_status = tk.Label(
            p, textvariable=self.var_status, font=self.f_negrito,
            fg=config.C_SUCCESS, bg=config.C_PANEL_BG
        )
        self.lbl_status.pack(**pad)
        tk.Label(p, textvariable=self.var_visao, font=self.f_pequena,
                 fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        tk.Label(p, textvariable=self.var_velocidade, font=self.f_pequena,
                 fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        self.lbl_edicao = tk.Label(
            p, textvariable=self.var_edicao, font=self.f_negrito,
            fg=config.C_WARN, bg=config.C_PANEL_BG
        )
        self.lbl_edicao.pack(**pad)
        self._separador(p)

        # Botões estilo 16-bit
        self._adicionar_botao(p, "[ESPAÇO] PAUSAR / PLAY", self._alternar_pausa)
        self._adicionar_botao(p, "[R] RESETAR TABELA Q",    self._executar_reset, config.C_DANGER)
        self._adicionar_botao(p, "[V] ALTERNAR VISÃO",      self._alternar_visao)
        self._adicionar_botao(p, "[↑] VELOCIDADE +",        self._aumentar_velocidade)
        self._adicionar_botao(p, "[↓] VELOCIDADE -",        self._diminuir_velocidade)
        self._adicionar_botao(p, "[E] MODO EDIÇÃO",         self._alternar_edicao, "#2B4C7E")
        self._adicionar_botao(p, "[T] TROCAR BLOCO",        self._alternar_ferramenta, "#5C3D2E")

    def _separador(self, pai):
        tk.Frame(pai, height=2, bg=config.C_GRID).pack(fill="x", padx=10, pady=5)

    def _adicionar_botao(self, pai, rotulo, comando, cor_fundo=None):
        cor_fundo = cor_fundo or config.C_BTN
        btn = tk.Button(
            pai, text=rotulo, command=comando,
            font=self.f_pequena, fg=config.C_TEXT, bg=cor_fundo,
            activebackground=config.C_BTN_HOV, activeforeground=config.C_TEXT,
            relief="ridge", bd=2, cursor="hand2", pady=3
        )
        btn.pack(fill="x", padx=12, pady=2)

    # ------------------------------------------------------------------
    # Bindings de teclado
    # ------------------------------------------------------------------
    def _configurar_atalhos(self):
        self.raiz.bind("<space>", lambda e: self._alternar_pausa())
        self.raiz.bind("<r>",     lambda e: self._executar_reset())
        self.raiz.bind("<R>",     lambda e: self._executar_reset())
        self.raiz.bind("<v>",     lambda e: self._alternar_visao())
        self.raiz.bind("<V>",     lambda e: self._alternar_visao())
        self.raiz.bind("<e>",     lambda e: self._alternar_edicao())
        self.raiz.bind("<E>",     lambda e: self._alternar_edicao())
        self.raiz.bind("<t>",     lambda e: self._alternar_ferramenta())
        self.raiz.bind("<T>",     lambda e: self._alternar_ferramenta())
        self.raiz.bind("<Up>",    lambda e: self._aumentar_velocidade())
        self.raiz.bind("<Down>",  lambda e: self._diminuir_velocidade())
        self.raiz.focus_set()

    # ------------------------------------------------------------------
    # Ações
    # ------------------------------------------------------------------
    def _alternar_pausa(self):
        self.pausado = not self.pausado

    def _executar_reset(self):
        self.agente.reset()
        self.estado_atual       = self.ambiente.reset()
        self.passo_atual        = 0
        self.recompensa_atual   = 0.0
        self.episodio_concluido = False
        self.pausado            = False

    def _alternar_visao(self):
        modos = ["politica", "calor", "nenhuma"]
        self.modo_visao = modos[(modos.index(self.modo_visao) + 1) % len(modos)]

    def _aumentar_velocidade(self):
        self.indice_vel = min(self.indice_vel + 1, len(config.SPEED_MODES) - 1)

    def _diminuir_velocidade(self):
        self.indice_vel = max(self.indice_vel - 1, 0)

    def _alternar_edicao(self):
        self.modo_edicao = not self.modo_edicao

    def _alternar_ferramenta(self):
        self.ferramenta = "armadilha" if self.ferramenta == "parede" else "parede"

    def _ao_clicar_canvas(self, evento):
        if not self.modo_edicao:
            return
        c = evento.x // self.celula
        l = evento.y // self.celula
        if 0 <= l < self.linhas and 0 <= c < self.colunas:
            if self.ferramenta == "parede":
                self.ambiente.alternar_parede(l, c)
            else:
                self.ambiente.alternar_armadilha(l, c)
            self.agente.reset()
            self.estado_atual       = self.ambiente.reset()
            self.passo_atual        = 0
            self.recompensa_atual   = 0.0
            self.episodio_concluido = False

    def _ao_fechar(self):
        self.executando = False
        self.raiz.destroy()

    # ------------------------------------------------------------------
    # Loop de treinamento
    # ------------------------------------------------------------------
    def passo_treinamento(self):
        if self.pausado:
            return

        velocidade = config.SPEED_MODES[self.indice_vel]

        for _ in range(velocidade):
            if self.episodio_concluido:
                alcancou = (self.ambiente.pos_agente == self.ambiente.pos_objetivo)
                self.agente.registrar_episodio(self.recompensa_atual, self.passo_atual, alcancou)
                self.agente.decaimento_epsilon()

                if self.agente.contagem_episodios >= config.NUM_EPISODES:
                    self.pausado = True
                    return

                self.estado_atual       = self.ambiente.reset()
                self.passo_atual        = 0
                self.recompensa_atual   = 0.0
                self.episodio_concluido = False

            acao = self.agente.escolher_acao(self.estado_atual)
            proximo_estado, recompensa, concluido, _ = self.ambiente.passo(acao)
            self.agente.atualizar(self.estado_atual, acao, recompensa, proximo_estado, concluido)

            self.estado_atual       = proximo_estado
            self.passo_atual       += 1
            self.recompensa_atual  += recompensa
            self.episodio_concluido = concluido

    def _agendar_loop(self):
        if not self.executando:
            return
        self.passo_treinamento()
        self._desenhar()
        atraso = config.SPEED_DELAYS[self.indice_vel]
        self.raiz.after(atraso, self._agendar_loop)

    def _desenhar(self):
        self._desenhar_grade()
        self._atualizar_painel()

    # ------------------------------------------------------------------
    # Renderização Pixel Art
    # ------------------------------------------------------------------
    def _desenhar_sprite(self, x0, y0, matriz, cor_substituta=None, proporcao_escala=0.75):
        """Renderiza uma matriz de caracteres como blocos pixelados centralizados."""
        linhas = len(matriz)
        colunas = len(matriz[0])
        sprite_px = int(self.celula * proporcao_escala)
        tam_px = max(1, sprite_px // colunas)

        largura_total = colunas * tam_px
        altura_total  = linhas * tam_px
        ox = x0 + (self.celula - largura_total) // 2
        oy = y0 + (self.celula - altura_total) // 2

        for l, linha in enumerate(matriz):
            for c, ch in enumerate(linha):
                if ch == ".":
                    continue
                cor = cor_substituta if cor_substituta else PALETA_SPRITES.get(ch, "#FFFFFF")
                px0 = ox + c * tam_px
                py0 = oy + l * tam_px
                self.canvas.create_rectangle(
                    px0, py0, px0 + tam_px, py0 + tam_px,
                    fill=cor, outline=""
                )

    def _desenhar_tile_parede(self, x0, y0, x1, y1):
        """Desenha um bloco de parede 16-bit com luz e sombra chanfradas."""
        b = max(4, self.celula // 12)  # espessura do chanfro
        # Base
        self.canvas.create_rectangle(x0, y0, x1, y1, fill=config.C_PAREDE, outline="")
        # Luz (topo e esquerda)
        self.canvas.create_rectangle(x0, y0, x1, y0 + b, fill=config.C_PAREDE_LIGHT, outline="")
        self.canvas.create_rectangle(x0, y0, x0 + b, y1, fill=config.C_PAREDE_LIGHT, outline="")
        # Sombra (base e direita)
        self.canvas.create_rectangle(x0, y1 - b, x1, y1, fill=config.C_PAREDE_DARK, outline="")
        self.canvas.create_rectangle(x1 - b, y0, x1, y1, fill=config.C_PAREDE_DARK, outline="")
        # Detalhe interno de tijolo
        meio_y = (y0 + y1) // 2
        self.canvas.create_line(x0 + b, meio_y, x1 - b, meio_y, fill=config.C_PAREDE_DARK, width=2)

    def _cor_calor(self, l, c):
        todos_valores = [
            float(np.max(self.agente.Q[ll, cc]))
            for ll in range(self.linhas)
            for cc in range(self.colunas)
            if self.ambiente.tipo_celula(ll, cc) != "parede"
        ]
        if not todos_valores:
            return config.C_HEAT_LOW
        mn, mx = min(todos_valores), max(todos_valores)
        if mx == mn:
            return config.C_HEAT_LOW
        v = float(np.max(self.agente.Q[l, c]))
        t = (v - mn) / (mx - mn)
        return interpolar_cor(config.C_HEAT_LOW, config.C_HEAT_HIGH, t)

    def _desenhar_grade(self):
        canvas   = self.canvas
        canvas.delete("all")
        celula   = self.celula
        ambiente = self.ambiente

        for l in range(self.linhas):
            for c in range(self.colunas):
                x0, y0 = c * celula, l * celula
                x1, y1 = x0 + celula, y0 + celula
                tc = ambiente.tipo_celula(l, c)

                if tc == "parede":
                    self._desenhar_tile_parede(x0, y0, x1, y1)
                    continue

                # Cor base com efeito tabuleiro sutil no piso livre
                if tc == "objetivo":
                    fundo = config.C_GOAL
                elif tc == "armadilha":
                    fundo = config.C_TRAP
                elif tc == "ini":
                    fundo = config.C_INI
                elif self.modo_visao == "calor":
                    fundo = self._cor_calor(l, c)
                else:
                    fundo = config.C_FREE if (l + c) % 2 == 0 else config.C_FREE_ALT

                canvas.create_rectangle(
                    x0, y0, x1, y1, fill=fundo, outline=config.C_GRID, width=1
                )

                # Sprites dos elementos fixos
                if tc == "objetivo":
                    self._desenhar_sprite(x0, y0, SPRITE_OBJETIVO, proporcao_escala=0.78)
                elif tc == "armadilha":
                    self._desenhar_sprite(x0, y0, SPRITE_ARMADILHA, proporcao_escala=0.75)
                elif tc == "ini":
                    # Moldura pontilhada pixelada no spawn
                    m = 6
                    canvas.create_rectangle(
                        x0 + m, y0 + m, x1 - m, y1 - m,
                        outline="#60A5FA", width=2, dash=(4, 4)
                    )

                # Sobreposição: Política (setas pixel) ou Mapa de Calor
                if tc not in ("parede", "objetivo", "armadilha"):
                    if self.modo_visao == "politica":
                        self._desenhar_seta_pixel(l, c, x0, y0)
                    elif self.modo_visao == "calor":
                        v = float(np.max(self.agente.Q[l, c]))
                        canvas.create_text(
                            x1 - 5, y1 - 4, text=f"{v:.0f}",
                            font=self.f_pequena, fill="#FFFFFF", anchor="se"
                        )

        # Desenha o Agente por cima de tudo
        al, ac = ambiente.pos_agente
        self._desenhar_sprite(ac * celula, al * celula, SPRITE_AGENTE, proporcao_escala=0.82)

    def _desenhar_seta_pixel(self, l, c, x0, y0):
        melhor = self.agente.melhor_acao((l, c))
        linha_q = self.agente.Q[l, c]
        amplitude = float(np.max(linha_q) - np.min(linha_q))

        # Só desenha se houver alguma diferença aprendida
        if amplitude < 0.01:
            return

        alfa = min(1.0, amplitude / 20.0)
        cor = interpolar_cor(config.C_GRID, config.C_ARROW, alfa)
        self._desenhar_sprite(x0, y0, SETAS_PIXEL[melhor], cor_substituta=cor, proporcao_escala=0.55)

    # ------------------------------------------------------------------
    # Painel Lateral
    # ------------------------------------------------------------------
    def _atualizar_painel(self):
        ep  = self.agente.contagem_episodios
        tot = config.NUM_EPISODES
        pct = ep / tot if tot > 0 else 0

        self.var_episodio.set(  f"EPISÓDIO: {ep}/{tot} ({pct*100:.0f}%)")
        self.var_passo.set(     f"PASSO     : {self.passo_atual}")
        self.var_recompensa.set(f"RECOMPENSA: {self.recompensa_atual:.1f}")
        self.var_epsilon.set(   f"ε (EXPLOR): {self.agente.epsilon:.4f}")
        self.var_alpha.set(     f"α (LR)    : {self.agente.alpha}")
        self.var_gamma.set(     f"γ (DESC)  : {self.agente.gamma}")
        self.var_media.set(     f"MÉDIA (20): {self.agente.recompensa_media_recente(20):.1f}")
        self.var_sucesso.set(   f"SUCESSO   : {self.agente.taxa_sucesso(20)*100:.0f}%")

        largura_barra = self.canvas_prog.winfo_width()
        self.canvas_prog.coords(self.barra_prog, 0, 0, int(largura_barra * pct), 12)

        if self.pausado:
            self.var_status.set("[||] PAUSADO")
            self.lbl_status.config(fg=config.C_WARN)
        elif self.agente.contagem_episodios >= config.NUM_EPISODES:
            self.var_status.set("[OK] CONCLUÍDO")
            self.lbl_status.config(fg=config.C_SUCCESS)
        else:
            self.var_status.set("[▶] TREINANDO")
            self.lbl_status.config(fg=config.C_SUCCESS)

        velocidades = {0: "1x [LENTO]", 1: "10x [RÁPIDO]", 2: "100x [TURBO]"}
        self.var_velocidade.set(f"VELOC: {velocidades.get(self.indice_vel, '?')}")

        visoes = {"politica": "POLÍTICA (SETAS)", "calor": "MAPA DE CALOR", "nenhuma": "LIMPA"}
        self.var_visao.set(f"VISÃO: {visoes[self.modo_visao]}")

        if self.modo_edicao:
            ferramenta = "PAREDE" if self.ferramenta == "parede" else "ARMADILHA"
            self.var_edicao.set(f"✎ EDIÇÃO: {ferramenta}")
        else:
            self.var_edicao.set("")

    def iniciar(self):
        self.raiz.mainloop()