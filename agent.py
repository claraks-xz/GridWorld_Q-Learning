# =============================================================================
# agent.py — Agente Q-Learning com política epsilon-greedy
# =============================================================================
import random
import numpy as np
import config


class QLearningAgent:
    """
    Agente Q-Learning tabular com política epsilon-greedy e decaimento de
    epsilon ao longo dos episódios.
    """

    def __init__(self, num_estados, num_acoes):
        self.num_estados = num_estados
        self.num_acoes   = num_acoes

        # Hiperparâmetros (podem ser alterados em tempo real pela UI)
        self.alpha   = config.ALPHA
        self.gamma   = config.GAMMA
        self.epsilon = config.EPSILON_INI
        self.eps_min = config.EPSILON_MIN
        self.eps_dec = config.EPSILON_DECAI

        # Tabela Q: shape (linhas, colunas, num_acoes)
        linhas, colunas = config.GRID_LINHA, config.GRID_COLUNA
        self.Q = np.zeros((linhas, colunas, num_acoes), dtype=np.float32)

        # Histórico para métricas
        self.recompensas_episodio: list[float] = []
        self.passos_episodio:      list[int]   = []
        self.contagem_episodios    = 0
        self.contagem_sucessos     = 0   # episódios que chegaram ao objetivo

    # ------------------------------------------------------------------
    def escolher_acao(self, estado) -> int:
        """Política epsilon-greedy."""
        if random.random() < self.epsilon:
            return random.randint(0, self.num_acoes - 1)
        l, c = estado
        return int(np.argmax(self.Q[l, c]))

    # ------------------------------------------------------------------
    def atualizar(self, estado, acao, recompensa, proximo_estado, concluido):
        """Regra de atualização Q-Learning clássica."""
        l,  c  = estado
        nl, nc = proximo_estado

        q_atual = self.Q[l, c, acao]
        if concluido:
            alvo = recompensa
        else:
            alvo = recompensa + self.gamma * float(np.max(self.Q[nl, nc]))

        self.Q[l, c, acao] += self.alpha * (alvo - q_atual)

    # ------------------------------------------------------------------
    def decaimento_epsilon(self):
        """Reduz epsilon após cada episódio."""
        self.epsilon = max(self.eps_min, self.epsilon * self.eps_dec)

    # ------------------------------------------------------------------
    def registrar_episodio(self, recompensa_total, passos, alcancou_objetivo):
        self.recompensas_episodio.append(recompensa_total)
        self.passos_episodio.append(passos)
        self.contagem_episodios += 1
        if alcancou_objetivo:
            self.contagem_sucessos += 1

    # ------------------------------------------------------------------
    def recompensa_media_recente(self, janela=20) -> float:
        if not self.recompensas_episodio:
            return 0.0
        ultimos = self.recompensas_episodio[-janela:]
        return sum(ultimos) / len(ultimos)

    def taxa_sucesso(self, janela=20) -> float:
        """Taxa de sucesso nos últimos `janela` episódios."""
        if self.contagem_episodios == 0:
            return 0.0
        ultimos = self.recompensas_episodio[-janela:]
        # Considera sucesso quando a recompensa inclui +100
        sucessos = sum(1 for r in ultimos if r >= config.RECOMPENSA_GOAL * 0.5)
        return sucessos / len(ultimos)

    # ------------------------------------------------------------------
    def melhor_acao(self, estado) -> int:
        l, c = estado
        return int(np.argmax(self.Q[l, c]))

    def valor(self, estado) -> float:
        l, c = estado
        return float(np.max(self.Q[l, c]))

    # ------------------------------------------------------------------
    def reset(self):
        """Reinicia a tabela Q e todos os contadores."""
        self.Q[:] = 0.0
        self.epsilon = config.EPSILON_INI
        self.recompensas_episodio.clear()
        self.passos_episodio.clear()
        self.contagem_episodios = 0
        self.contagem_sucessos  = 0