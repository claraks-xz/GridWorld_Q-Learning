# =============================================================================
# env.py — Ambiente GridWorld
# =============================================================================
import random
import config


class GridWorld:
    """
    Ambiente GridWorld determinístico (ou estocástico) com suporte a
    paredes, armadilhas e célula objetivo.
    """

    # Ações: 0=Cima, 1=Baixo, 2=Esquerda, 3=Direita
    ACOES = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    ACOES_NOMES = ["Cima", "Baixo", "Esquerda", "Direita"]
    NUM_ACOES = 4

    def __init__(self, mapa_grade=None):
        self.linhas = config.GRID_LINHA
        self.colunas = config.GRID_COLUNA
        self.estocastico = config.ESTOCASTICO

        # Inicializa o mapa (pode ser editado em tempo real)
        mapa_bruto = mapa_grade if mapa_grade else config.DEFAULT_MAP
        self._init_grade(mapa_bruto)

        self.pos_agente = self.pos_ini
        self.concluido = False
        self.total_recompensa = 0.0
        self.passos = 0

    # ------------------------------------------------------------------
    def _init_grade(self, mapa_bruto):
        """Converte o mapa textual em estruturas internas."""
        self.grade = []          # tipo de cada célula: 'livre', 'parede', etc.
        self.pos_ini = (0, 0)
        self.pos_objetivo = (0, 0)
        self.armadilhas = set()
        self.paredes = set()

        for l, linha in enumerate(mapa_bruto):
            grade_linha = []
            for c, celula in enumerate(linha):
                if celula == 'S':
                    self.pos_ini = (l, c)
                    grade_linha.append('livre')
                elif celula == 'G':
                    self.pos_objetivo = (l, c)
                    grade_linha.append('objetivo')
                elif celula == 'W':
                    self.paredes.add((l, c))
                    grade_linha.append('parede')
                elif celula == 'T':
                    self.armadilhas.add((l, c))
                    grade_linha.append('armadilha')
                else:
                    grade_linha.append('livre')
            self.grade.append(grade_linha)

    # ------------------------------------------------------------------
    def reset(self):
        """Reseta o agente para a posição inicial e retorna o estado."""
        self.pos_agente = self.pos_ini
        self.concluido = False
        self.total_recompensa = 0.0
        self.passos = 0
        return self._estado()

    # ------------------------------------------------------------------
    def passo(self, acao):
        """
        Executa uma ação no ambiente.
        Retorna: (proximo_estado, recompensa, concluido, info)
        """
        if self.concluido:
            return self._estado(), 0.0, True, {}

        # Estocasticidade opcional
        if self.estocastico and random.random() < config.ESTOQ_PROB:
            acao = random.randint(0, self.NUM_ACOES - 1)

        dl, dc = self.ACOES[acao]
        nl, nc = self.pos_agente[0] + dl, self.pos_agente[1] + dc

        # Verifica limites e paredes
        if not self._nos_limites(nl, nc) or (nl, nc) in self.paredes:
            # Rebate: permanece na mesma posição
            recompensa = config.RECOMPENSA_PAREDE
            proxima_pos = self.pos_agente
        else:
            proxima_pos = (nl, nc)
            if proxima_pos == self.pos_objetivo:
                recompensa = config.RECOMPENSA_GOAL
                self.concluido = True
            elif proxima_pos in self.armadilhas:
                recompensa = config.RECOMPENSA_TRAP
                self.concluido = True    # armadilha encerra episódio
            else:
                recompensa = config.RECOMPENSA_PASSO

        self.pos_agente = proxima_pos
        self.total_recompensa += recompensa
        self.passos += 1

        if self.passos >= config.MAX_PASSOS:
            self.concluido = True

        return self._estado(), recompensa, self.concluido, {}

    # ------------------------------------------------------------------
    def _estado(self):
        return self.pos_agente   # estado = (linha, coluna)

    def _nos_limites(self, l, c):
        return 0 <= l < self.linhas and 0 <= c < self.colunas

    def num_estados(self):
        return self.linhas * self.colunas

    # ------------------------------------------------------------------
    # Utilitários para edição ao vivo pelo mouse
    # ------------------------------------------------------------------
    def alternar_parede(self, l, c):
        """Alterna parede em (l, c). Protege início e objetivo."""
        if (l, c) in (self.pos_ini, self.pos_objetivo):
            return
        if (l, c) in self.armadilhas:
            self.armadilhas.discard((l, c))
        if (l, c) in self.paredes:
            self.paredes.discard((l, c))
            self.grade[l][c] = 'livre'
        else:
            self.paredes.add((l, c))
            self.grade[l][c] = 'parede'

    def alternar_armadilha(self, l, c):
        """Alterna armadilha em (l, c). Protege início e objetivo."""
        if (l, c) in (self.pos_ini, self.pos_objetivo):
            return
        if (l, c) in self.paredes:
            self.paredes.discard((l, c))
        if (l, c) in self.armadilhas:
            self.armadilhas.discard((l, c))
            self.grade[l][c] = 'livre'
        else:
            self.armadilhas.add((l, c))
            self.grade[l][c] = 'armadilha'

    def tipo_celula(self, l, c):
        if (l, c) == self.pos_objetivo:
            return 'objetivo'
        if (l, c) == self.pos_ini:
            return 'ini'
        if (l, c) in self.paredes:
            return 'parede'
        if (l, c) in self.armadilhas:
            return 'armadilha'
        return 'livre'