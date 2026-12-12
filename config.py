# =============================================================================
# config.py — Hiperparâmetros e configuração do mapa (Tema Pixel Art)
# =============================================================================

# ---------------------  Dimensões da grade  -----------------------------------
GRID_ROWS = 8
GRID_COLS = 8

# ---------------------  Hiperparâmetros Q-Learning  --------------------------
ALPHA          = 0.1      # Taxa de aprendizado
GAMMA          = 0.95     # Fator de desconto
EPSILON_START  = 1.0      # Exploração inicial (100 %)
EPSILON_MIN    = 0.05     # Exploração mínima
EPSILON_DECAY  = 0.995    # Multiplicador por episódio
NUM_EPISODES   = 2000     # Total de episódios de treinamento
MAX_STEPS      = 200      # Passos máximos por episódio

# ---------------------  Recompensas  -----------------------------------------
REWARD_GOAL    = +100     # Chegar ao objetivo
REWARD_TRAP    = -50      # Cair numa armadilha
REWARD_WALL    = -5       # Tentar andar na parede (rebate)
REWARD_STEP    = -1       # Custo por passo (incentiva caminhos curtos)

# ---------------------  Estocasticidade  -------------------------------------
STOCHASTIC     = False
STOCH_PROB     = 0.20     # Probabilidade de ação aleatória no ambiente

# ---------------------  Mapa padrão (8 x 8)  ---------------------------------
DEFAULT_MAP = [
    ['S', '.', '.', 'W', '.', '.', '.', '.'],
    ['.', 'W', '.', 'W', '.', 'W', 'W', '.'],
    ['.', 'W', '.', '.', '.', '.', 'W', '.'],
    ['.', '.', '.', 'W', 'W', '.', '.', '.'],
    ['W', 'T', '.', '.', '.', '.', 'T', 'W'],
    ['.', '.', 'W', 'W', '.', 'W', '.', '.'],
    ['.', 'T', '.', '.', '.', '.', 'W', '.'],
    ['.', '.', '.', 'W', '.', '.', '.', 'G'],
]

# ---------------------  Interface visual  ------------------------------------
CELL_SIZE      = 72       # Múltiplo de 12 ou 16 fica perfeito para pixel art
PANEL_WIDTH    = 320      # Largura do painel lateral (px)

SPEED_MODES    = [1, 10, 100]  # 1=normal, 10=rápido, 100=turbo
SPEED_DELAYS   = [60, 20, 1]

# ---------------------  Paleta Cyber-Amethyst (Pixel Art)  -------------------
# Base & Fundos
C_BG           = "#120C1C"   # Roxo abissal (fundo do canvas)
C_PANEL_BG     = "#191126"   # Roxo escuro (painel lateral)
C_PANEL_CARD   = "#241936"   # Roxo médio (caixas de status)
C_GRID         = "#32234A"   # Borda sutil dos tiles

# Tiles do Mapa
C_FREE         = "#1F1630"   # Piso padrão
C_FREE_ALT     = "#231936"   # Piso alternado (efeito tabuleiro sutil)
C_WALL         = "#4B366E"   # Bloco de pedra roxa
C_WALL_LIGHT   = "#6E529E"   # Brilho superior do bloco 16-bit
C_WALL_DARK    = "#2C1E42"   # Sombra inferior do bloco 16-bit

C_START        = "#2B3A67"   # Portal de início
C_GOAL         = "#1A4D3E"   # Piso do cristal/troféu
C_TRAP         = "#4A182C"   # Piso de espinhos/lava

# Elementos & Destaques
C_TEXT         = "#F8F7FF"   # Branco puro levemente frio
C_TEXT_MUTED   = "#A99BC2"   # Lilás acinzentado para rótulos
C_ACCENT       = "#C77DFF"   # Roxo neon vibrante
C_ARROW        = "#00F5D4"   # Ciano elétrico para setas de política
C_AGENT        = "#FFFFFF"   # Branco destaque

# Mapa de Calor (Roxo Escuro -> Magenta -> Branco/Dourado)
C_HEAT_LOW     = "#221438"
C_HEAT_HIGH    = "#FF2A85"

# Botões & Status
C_BTN          = "#352452"
C_BTN_HOV      = "#52387D"
C_BTN_BORDER   = "#7B56B8"
C_SUCCESS      = "#00F5D4"   # Ciano sucesso
C_WARN         = "#FFBE0B"   # Amarelo alerta
C_DANGER       = "#FF2A85"   # Magenta perigo