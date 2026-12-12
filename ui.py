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
def hex2rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rgb2hex(r, g, b):
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"


def lerp_color(c1_hex: str, c2_hex: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = hex2rgb(c1_hex)
    r2, g2, b2 = hex2rgb(c2_hex)
    return rgb2hex(
        r1 + (r2 - r1) * t,
        g1 + (g2 - g1) * t,
        b1 + (b2 - b1) * t,
    )


# ---------------------------------------------------------------------------
# Sprites Pixel Art (Matrizes 12x12)
# '.' = transparente
# ---------------------------------------------------------------------------
SPRITE_AGENT = [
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

SPRITE_GOAL = [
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

SPRITE_TRAP = [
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
PIXEL_ARROWS = {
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

SPRITE_PALETTE = {
    "W": "#FFFFFF",  # Branco puro
    "P": "#9D4EDD",  # Roxo médio
    "C": "#00F5D4",  # Ciano visor/cristal
    "Y": "#FFBE0B",  # Dourado borda
    "R": "#FF2A85",  # Magenta perigo
}


# ---------------------------------------------------------------------------
class GridUI:
    """Janela principal Tkinter estilizada em Pixel Art."""

    def __init__(self, env: GridWorld, agent: QLearningAgent):
        self.env   = env
        self.agent = agent
        self.cell  = config.CELL_SIZE
        self.rows  = env.rows
        self.cols  = env.cols

        # Estado da UI
        self.paused       = False
        self.view_mode    = "policy"   # "policy" | "heat" | "none"
        self.speed_idx    = 0
        self.edit_mode    = False
        self.edit_tool    = "wall"     # "wall" | "trap"
        self.running      = True

        # Dados do episódio atual
        self.cur_state    = env.reset()
        self.cur_step     = 0
        self.cur_reward   = 0.0
        self.episode_done = False

        self._build_window()
        self._build_bindings()
        self._schedule_loop()

    # ------------------------------------------------------------------
    # Construção da janela
    # ------------------------------------------------------------------
    def _build_window(self):
        grid_w = self.cols * self.cell
        grid_h = self.rows * self.cell

        self.root = tk.Tk()
        self.root.title("GRIDWORLD // Q-LEARNING [PIXEL EDITION]")
        self.root.configure(bg=config.C_BG)
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Fontes monoespaçadas (visual terminal / 16-bit)
        mono = "Courier New"
        self.f_title = tkfont.Font(family=mono, size=14, weight="bold")
        self.f_bold  = tkfont.Font(family=mono, size=10, weight="bold")
        self.f_norm  = tkfont.Font(family=mono, size=10)
        self.f_small = tkfont.Font(family=mono, size=9)

        # Frame com borda pixelada ao redor do Canvas
        grid_frame = tk.Frame(
            self.root, bg=config.C_ACCENT, padx=3, pady=3
        )
        grid_frame.grid(row=0, column=0, padx=(10, 5), pady=10)

        self.canvas = tk.Canvas(
            grid_frame, width=grid_w, height=grid_h,
            bg=config.C_BG, highlightthickness=0
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        # Painel lateral
        self.panel = tk.Frame(
            self.root, width=config.PANEL_WIDTH, bg=config.C_PANEL_BG,
            highlightbackground=config.C_BTN_BORDER, highlightthickness=2
        )
        self.panel.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        self.panel.grid_propagate(False)

        self._build_panel()

    def _build_panel(self):
        p = self.panel
        pad = dict(padx=12, pady=2, anchor="w")

        # Cabeçalho
        tk.Label(
            p, text="> Q-LEARNING_GRID", font=self.f_title,
            fg=config.C_ACCENT, bg=config.C_PANEL_BG
        ).pack(pady=(12, 2), padx=12, anchor="w")
        self._sep(p)

        # Variáveis reativas
        self.var_episode = tk.StringVar(value="EPISÓDIO: 0 / 0")
        self.var_step    = tk.StringVar(value="PASSO: 0")
        self.var_reward  = tk.StringVar(value="RECOMPENSA: 0.0")
        self.var_epsilon = tk.StringVar(value="ε (EXPLOR): 1.0000")
        self.var_alpha   = tk.StringVar(value=f"α (LR)    : {config.ALPHA}")
        self.var_gamma   = tk.StringVar(value=f"γ (DESC)  : {config.GAMMA}")
        self.var_avg     = tk.StringVar(value="MÉDIA (20): 0.0")
        self.var_succ    = tk.StringVar(value="SUCESSO   : 0%")
        self.var_status  = tk.StringVar(value="[▶] TREINANDO")
        self.var_view    = tk.StringVar(value="VISÃO: POLÍTICA")
        self.var_speed   = tk.StringVar(value="VELOC: 1x")
        self.var_edit    = tk.StringVar(value="")

        # Progresso
        tk.Label(p, textvariable=self.var_episode, font=self.f_bold,
                 fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)

        self.prog_canvas = tk.Canvas(
            p, height=12, bg=config.C_BG,
            highlightbackground=config.C_BTN_BORDER, highlightthickness=1
        )
        self.prog_canvas.pack(padx=12, pady=4, fill="x")
        self.prog_bar = self.prog_canvas.create_rectangle(
            0, 0, 0, 12, fill=config.C_ACCENT, width=0
        )

        tk.Label(p, textvariable=self.var_step, font=self.f_norm,
                 fg=config.C_TEXT_MUTED, bg=config.C_PANEL_BG).pack(**pad)
        tk.Label(p, textvariable=self.var_reward, font=self.f_norm,
                 fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        self._sep(p)

        # Hiperparâmetros
        tk.Label(p, text=":: HIPERPARÂMETROS", font=self.f_bold,
                 fg=config.C_ACCENT, bg=config.C_PANEL_BG).pack(**pad)
        for var in (self.var_epsilon, self.var_alpha, self.var_gamma):
            tk.Label(p, textvariable=var, font=self.f_small,
                     fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        self._sep(p)

        # Métricas
        tk.Label(p, text=":: MÉTRICAS", font=self.f_bold,
                 fg=config.C_ACCENT, bg=config.C_PANEL_BG).pack(**pad)
        for var in (self.var_avg, self.var_succ):
            tk.Label(p, textvariable=var, font=self.f_small,
                     fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        self._sep(p)

        # Status
        self.lbl_status = tk.Label(
            p, textvariable=self.var_status, font=self.f_bold,
            fg=config.C_SUCCESS, bg=config.C_PANEL_BG
        )
        self.lbl_status.pack(**pad)
        tk.Label(p, textvariable=self.var_view, font=self.f_small,
                 fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        tk.Label(p, textvariable=self.var_speed, font=self.f_small,
                 fg=config.C_TEXT, bg=config.C_PANEL_BG).pack(**pad)
        self.lbl_edit = tk.Label(
            p, textvariable=self.var_edit, font=self.f_bold,
            fg=config.C_WARN, bg=config.C_PANEL_BG
        )
        self.lbl_edit.pack(**pad)
        self._sep(p)

        # Botões estilo 16-bit
        self._add_btn(p, "[ESPAÇO] PAUSAR / PLAY", self._toggle_pause)
        self._add_btn(p, "[R] RESETAR TABELA Q",    self._do_reset, config.C_DANGER)
        self._add_btn(p, "[V] ALTERNAR VISÃO",      self._cycle_view)
        self._add_btn(p, "[↑] VELOCIDADE +",        self._inc_speed)
        self._add_btn(p, "[↓] VELOCIDADE -",        self._dec_speed)
        self._add_btn(p, "[E] MODO EDIÇÃO",         self._toggle_edit, "#2B4C7E")
        self._add_btn(p, "[T] TROCAR BLOCO",        self._toggle_tool, "#5C3D2E")

    def _sep(self, parent):
        tk.Frame(parent, height=2, bg=config.C_GRID).pack(fill="x", padx=10, pady=5)

    def _add_btn(self, parent, label, cmd, bg=None):
        bg = bg or config.C_BTN
        btn = tk.Button(
            parent, text=label, command=cmd,
            font=self.f_small, fg=config.C_TEXT, bg=bg,
            activebackground=config.C_BTN_HOV, activeforeground=config.C_TEXT,
            relief="ridge", bd=2, cursor="hand2", pady=3
        )
        btn.pack(fill="x", padx=12, pady=2)

    # ------------------------------------------------------------------
    # Bindings de teclado
    # ------------------------------------------------------------------
    def _build_bindings(self):
        self.root.bind("<space>", lambda e: self._toggle_pause())
        self.root.bind("<r>",     lambda e: self._do_reset())
        self.root.bind("<R>",     lambda e: self._do_reset())
        self.root.bind("<v>",     lambda e: self._cycle_view())
        self.root.bind("<V>",     lambda e: self._cycle_view())
        self.root.bind("<e>",     lambda e: self._toggle_edit())
        self.root.bind("<E>",     lambda e: self._toggle_edit())
        self.root.bind("<t>",     lambda e: self._toggle_tool())
        self.root.bind("<T>",     lambda e: self._toggle_tool())
        self.root.bind("<Up>",    lambda e: self._inc_speed())
        self.root.bind("<Down>",  lambda e: self._dec_speed())
        self.root.focus_set()

    # ------------------------------------------------------------------
    # Ações
    # ------------------------------------------------------------------
    def _toggle_pause(self):
        self.paused = not self.paused

    def _do_reset(self):
        self.agent.reset()
        self.cur_state    = self.env.reset()
        self.cur_step     = 0
        self.cur_reward   = 0.0
        self.episode_done = False
        self.paused       = False

    def _cycle_view(self):
        modes = ["policy", "heat", "none"]
        self.view_mode = modes[(modes.index(self.view_mode) + 1) % len(modes)]

    def _inc_speed(self):
        self.speed_idx = min(self.speed_idx + 1, len(config.SPEED_MODES) - 1)

    def _dec_speed(self):
        self.speed_idx = max(self.speed_idx - 1, 0)

    def _toggle_edit(self):
        self.edit_mode = not self.edit_mode

    def _toggle_tool(self):
        self.edit_tool = "trap" if self.edit_tool == "wall" else "wall"

    def _on_canvas_click(self, event):
        if not self.edit_mode:
            return
        c = event.x // self.cell
        r = event.y // self.cell
        if 0 <= r < self.rows and 0 <= c < self.cols:
            if self.edit_tool == "wall":
                self.env.toggle_wall(r, c)
            else:
                self.env.toggle_trap(r, c)
            self.agent.reset()
            self.cur_state    = self.env.reset()
            self.cur_step     = 0
            self.cur_reward   = 0.0
            self.episode_done = False

    def _on_close(self):
        self.running = False
        self.root.destroy()

    # ------------------------------------------------------------------
    # Loop de treinamento
    # ------------------------------------------------------------------
    def step_training(self):
        if self.paused:
            return

        speed = config.SPEED_MODES[self.speed_idx]

        for _ in range(speed):
            if self.episode_done:
                reached = (self.env.agent_pos == self.env.goal_pos)
                self.agent.record_episode(self.cur_reward, self.cur_step, reached)
                self.agent.decay_epsilon()

                if self.agent.episode_count >= config.NUM_EPISODES:
                    self.paused = True
                    return

                self.cur_state    = self.env.reset()
                self.cur_step     = 0
                self.cur_reward   = 0.0
                self.episode_done = False

            action = self.agent.choose_action(self.cur_state)
            next_state, reward, done, _ = self.env.step(action)
            self.agent.update(self.cur_state, action, reward, next_state, done)

            self.cur_state    = next_state
            self.cur_step    += 1
            self.cur_reward  += reward
            self.episode_done = done

    def _schedule_loop(self):
        if not self.running:
            return
        self.step_training()
        self._draw()
        delay = config.SPEED_DELAYS[self.speed_idx]
        self.root.after(delay, self._schedule_loop)

    def _draw(self):
        self._draw_grid()
        self._update_panel()

    # ------------------------------------------------------------------
    # Renderização Pixel Art
    # ------------------------------------------------------------------
    def _draw_sprite(self, x0, y0, matrix, override_color=None, scale_ratio=0.75):
        """Renderiza uma matriz de caracteres como blocos pixelados centralizados."""
        rows = len(matrix)
        cols = len(matrix[0])
        sprite_px = int(self.cell * scale_ratio)
        px_size = max(1, sprite_px // cols)

        total_w = cols * px_size
        total_h = rows * px_size
        ox = x0 + (self.cell - total_w) // 2
        oy = y0 + (self.cell - total_h) // 2

        for r, row in enumerate(matrix):
            for c, ch in enumerate(row):
                if ch == ".":
                    continue
                color = override_color if override_color else SPRITE_PALETTE.get(ch, "#FFFFFF")
                px0 = ox + c * px_size
                py0 = oy + r * px_size
                self.canvas.create_rectangle(
                    px0, py0, px0 + px_size, py0 + px_size,
                    fill=color, outline=""
                )

    def _draw_wall_tile(self, x0, y0, x1, y1):
        """Desenha um bloco de parede 16-bit com luz e sombra chanfradas."""
        b = max(4, self.cell // 12)  # espessura do chanfro
        # Base
        self.canvas.create_rectangle(x0, y0, x1, y1, fill=config.C_WALL, outline="")
        # Luz (topo e esquerda)
        self.canvas.create_rectangle(x0, y0, x1, y0 + b, fill=config.C_WALL_LIGHT, outline="")
        self.canvas.create_rectangle(x0, y0, x0 + b, y1, fill=config.C_WALL_LIGHT, outline="")
        # Sombra (base e direita)
        self.canvas.create_rectangle(x0, y1 - b, x1, y1, fill=config.C_WALL_DARK, outline="")
        self.canvas.create_rectangle(x1 - b, y0, x1, y1, fill=config.C_WALL_DARK, outline="")
        # Detalhe interno de tijolo
        mid_y = (y0 + y1) // 2
        self.canvas.create_line(x0 + b, mid_y, x1 - b, mid_y, fill=config.C_WALL_DARK, width=2)

    def _heat_color(self, r, c):
        all_vals = [
            float(np.max(self.agent.Q[rr, cc]))
            for rr in range(self.rows)
            for cc in range(self.cols)
            if self.env.cell_type(rr, cc) != "wall"
        ]
        if not all_vals:
            return config.C_HEAT_LOW
        mn, mx = min(all_vals), max(all_vals)
        if mx == mn:
            return config.C_HEAT_LOW
        v = float(np.max(self.agent.Q[r, c]))
        t = (v - mn) / (mx - mn)
        return lerp_color(config.C_HEAT_LOW, config.C_HEAT_HIGH, t)

    def _draw_grid(self):
        canvas = self.canvas
        canvas.delete("all")
        cell = self.cell
        env  = self.env

        for r in range(self.rows):
            for c in range(self.cols):
                x0, y0 = c * cell, r * cell
                x1, y1 = x0 + cell, y0 + cell
                ct = env.cell_type(r, c)

                if ct == "wall":
                    self._draw_wall_tile(x0, y0, x1, y1)
                    continue

                # Cor base com efeito tabuleiro sutil no piso livre
                if ct == "goal":
                    bg = config.C_GOAL
                elif ct == "trap":
                    bg = config.C_TRAP
                elif ct == "start":
                    bg = config.C_START
                elif self.view_mode == "heat":
                    bg = self._heat_color(r, c)
                else:
                    bg = config.C_FREE if (r + c) % 2 == 0 else config.C_FREE_ALT

                canvas.create_rectangle(
                    x0, y0, x1, y1, fill=bg, outline=config.C_GRID, width=1
                )

                # Sprites dos elementos fixos
                if ct == "goal":
                    self._draw_sprite(x0, y0, SPRITE_GOAL, scale_ratio=0.78)
                elif ct == "trap":
                    self._draw_sprite(x0, y0, SPRITE_TRAP, scale_ratio=0.75)
                elif ct == "start":
                    # Moldura pontilhada pixelada no spawn
                    m = 6
                    canvas.create_rectangle(
                        x0 + m, y0 + m, x1 - m, y1 - m,
                        outline="#60A5FA", width=2, dash=(4, 4)
                    )

                # Sobreposição: Política (setas pixel) ou Mapa de Calor
                if ct not in ("wall", "goal", "trap"):
                    if self.view_mode == "policy":
                        self._draw_pixel_arrow(r, c, x0, y0)
                    elif self.view_mode == "heat":
                        v = float(np.max(self.agent.Q[r, c]))
                        canvas.create_text(
                            x1 - 5, y1 - 4, text=f"{v:.0f}",
                            font=self.f_small, fill="#FFFFFF", anchor="se"
                        )

        # Desenha o Agente por cima de tudo
        ar, ac = env.agent_pos
        self._draw_sprite(ac * cell, ar * cell, SPRITE_AGENT, scale_ratio=0.82)

    def _draw_pixel_arrow(self, r, c, x0, y0):
        best = self.agent.best_action((r, c))
        q_row = self.agent.Q[r, c]
        spread = float(np.max(q_row) - np.min(q_row))

        # Só desenha se houver alguma diferença aprendida
        if spread < 0.01:
            return

        alpha = min(1.0, spread / 20.0)
        col = lerp_color(config.C_GRID, config.C_ARROW, alpha)
        self._draw_sprite(x0, y0, PIXEL_ARROWS[best], override_color=col, scale_ratio=0.55)

    # ------------------------------------------------------------------
    # Painel Lateral
    # ------------------------------------------------------------------
    def _update_panel(self):
        ep  = self.agent.episode_count
        tot = config.NUM_EPISODES
        pct = ep / tot if tot > 0 else 0

        self.var_episode.set(f"EPISÓDIO: {ep}/{tot} ({pct*100:.0f}%)")
        self.var_step.set(   f"PASSO     : {self.cur_step}")
        self.var_reward.set( f"RECOMPENSA: {self.cur_reward:.1f}")
        self.var_epsilon.set(f"ε (EXPLOR): {self.agent.epsilon:.4f}")
        self.var_alpha.set(  f"α (LR)    : {self.agent.alpha}")
        self.var_gamma.set(  f"γ (DESC)  : {self.agent.gamma}")
        self.var_avg.set(    f"MÉDIA (20): {self.agent.recent_avg_reward(20):.1f}")
        self.var_succ.set(   f"SUCESSO   : {self.agent.success_rate(20)*100:.0f}%")

        bw = self.prog_canvas.winfo_width()
        self.prog_canvas.coords(self.prog_bar, 0, 0, int(bw * pct), 12)

        if self.paused:
            self.var_status.set("[||] PAUSADO")
            self.lbl_status.config(fg=config.C_WARN)
        elif self.agent.episode_count >= config.NUM_EPISODES:
            self.var_status.set("[OK] CONCLUÍDO")
            self.lbl_status.config(fg=config.C_SUCCESS)
        else:
            self.var_status.set("[▶] TREINANDO")
            self.lbl_status.config(fg=config.C_SUCCESS)

        speeds = {0: "1x [LENTO]", 1: "10x [RÁPIDO]", 2: "100x [TURBO]"}
        self.var_speed.set(f"VELOC: {speeds.get(self.speed_idx, '?')}")

        views = {"policy": "POLÍTICA (SETAS)", "heat": "MAPA DE CALOR", "none": "LIMPA"}
        self.var_view.set(f"VISÃO: {views[self.view_mode]}")

        if self.edit_mode:
            tool = "PAREDE" if self.edit_tool == "wall" else "ARMADILHA"
            self.var_edit.set(f"✎ EDIÇÃO: {tool}")
        else:
            self.var_edit.set("")

    def run(self):
        self.root.mainloop()