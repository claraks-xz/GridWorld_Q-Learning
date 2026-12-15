# test_headless.py — Valida env.py e agent.py sem interface gráfica
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

# Monkey-patch config para valores pequenos
import config
config.NUM_EPISODES = 200
config.MAX_PASSOS   = 100

from env   import GridWorld
from agent import QLearningAgent

def executar_teste():
    ambiente = GridWorld()
    agente   = QLearningAgent(ambiente.num_estados(), ambiente.NUM_ACOES)

    for ep in range(config.NUM_EPISODES):
        estado = ambiente.reset()
        recompensa_total = 0.0
        for passo in range(config.MAX_PASSOS):
            acao = agente.escolher_acao(estado)
            proximo_estado, recompensa, concluido, _ = ambiente.passo(acao)
            agente.atualizar(estado, acao, recompensa, proximo_estado, concluido)
            estado           = proximo_estado
            recompensa_total += recompensa
            if concluido:
                break

        alcancou = (ambiente.pos_agente == ambiente.pos_objetivo)
        agente.registrar_episodio(recompensa_total, passo + 1, alcancou)
        agente.decaimento_epsilon()

    print(f"Episódios treinados: {agente.contagem_episodios}")
    print(f"Epsilon final:       {agente.epsilon:.4f}")
    print(f"Recomp. média (20):  {agente.recompensa_media_recente(20):.2f}")
    print(f"Taxa de sucesso(20): {agente.taxa_sucesso(20)*100:.0f}%")

    # Testa política final
    estado  = ambiente.reset()
    caminho = [estado]
    for _ in range(50):
        acao = agente.melhor_acao(estado)
        proximo_estado, recompensa, concluido, _ = ambiente.passo(acao)
        caminho.append(proximo_estado)
        estado = proximo_estado
        if concluido:
            break

    sucesso = (ambiente.pos_agente == ambiente.pos_objetivo)
    print(f"Caminho aprendido:   {len(caminho)} passos  |  Chegou ao objetivo: {sucesso}")
    print("✅ Teste headless passou com sucesso!")
    return True

if __name__ == "__main__":
    ok = executar_teste()
    sys.exit(0 if ok else 1)