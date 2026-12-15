# =============================================================================
# config.py — Hiperparâmetros e configuração do mapa (Tema Pixel Art)
# =============================================================================

# ---------------------  Dimensões da grade  -----------------------------------
GRADE_LINHAS = 8
GRADE_COLUNAS = 8

# ---------------------  Hiperparâmetros Q-Learning  --------------------------
ALPHA          = 0.1      # Taxa de aprendizado
GAMMA          = 0.95     # Fator de desconto
EPSILON_INICIAL = 1.0     # Exploração inicial (100 %)
EPSILON_MIN    = 0.05     # Exploração mínima
EPSILON_DECAIMENTO = 0.995 # Multiplicador por episódio
NUM_EPISODIOS  = 2000     # Total de episódios de treinamento
MAX_PASSOS     = 200      # Passos máximos por episódio

# ---------------------  Recompensas  -----------------------------------------
RECOMPENSA_OBJETIVO   = +100   # Chegar ao objetivo
RECOMPENSA_ARMADILHA  = -50    # Cair numa armadilha
RECOMPENSA_PAREDE     = -5     # Tentar andar na parede (rebate)
RECOMPENSA_PASSO      = -1     # Custo por passo (incentiva caminhos curtos)

# ---------------------  Estocasticidade  -------------------------------------
ESTOCASTICO       = False
PROB_ESTOCASTICA  = 0.20     # Probabilidade de ação aleatória no ambiente

# ---------------------  Mapa padrão (8 x 8)  ---------------------------------
# Legenda sugerida: 'I' = Início, '.' = Livre, 'P' = Parede, 'A' = Armadilha, 'O' = Objetivo
MAPA_PADRAO = [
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
TAMANHO_CELULA   = 72       # Múltiplo de 12 ou 16 fica perfeito para pixel art
LARGURA_PAINEL   = 320      # Largura do painel lateral (px)

MODOS_VELOCIDADE   = [1, 10, 100]  # 1=normal, 10=rápido, 100=turbo
ATRASOS_VELOCIDADE = [60, 20, 1]

# ---------------------  Paleta Cyber-Amethyst (Pixel Art)  -------------------
# Base & Fundos
C_FUNDO        = "#120C1C"   # Roxo abissal (fundo do canvas)
C_PAINEL_FUNDO = "#191126"   # Roxo escuro (painel lateral)
C_PAINEL_CARD  = "#241936"   # Roxo médio (caixas de status)
C_GRADE        = "#32234A"   # Borda sutil dos tiles

# Tiles do Mapa
C_LIVRE        = "#1F1630"   # Piso padrão
C_LIVRE_ALT    = "#231936"   # Piso alternado (efeito tabuleiro sutil)
C_PAREDE       = "#4B366E"   # Bloco de pedra roxa
C_PAREDE_CLARA = "#6E529E"   # Brilho superior do bloco 16-bit
C_PAREDE_ESCURA= "#2C1E42"   # Sombra inferior do bloco 16-bit

C_INICIO       = "#2B3A67"   # Portal de início
C_OBJETIVO     = "#1A4D3E"   # Piso do cristal/troféu
C_ARMADILHA    = "#4A182C"   # Piso de espinhos/lava

# Elementos & Destaques
C_TEXTO        = "#F8F7FF"   # Branco puro levemente frio
C_TEXTO_SUAVE  = "#A99BC2"   # Lilás acinzentado para rótulos
C_DESTAQUE     = "#C77DFF"   # Roxo neon vibrante
C_SETA         = "#00F5D4"   # Ciano elétrico para setas de política
C_AGENTE       = "#FFFFFF"   # Branco destaque

# Mapa de Calor (Roxo Escuro -> Magenta -> Branco/Dourado)
C_CALOR_BAIXO  = "#221438"
C_CALOR_ALTO   = "#FF2A85"

# Botões & Status
C_BOTAO        = "#352452"
C_BOTAO_HOVER  = "#52387D"
C_BOTAO_BORDA  = "#7B56B8"
C_SUCESSO      = "#00F5D4"   # Ciano sucesso
C_ALERTA       = "#FFBE0B"   # Amarelo alerta
C_PERIGO       = "#FF2A85"   # Magenta perigo