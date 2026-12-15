# Documentação de Estudo e Análise do Projeto: GridWorld com Q-Learning

> **Material de apoio acadêmico e guia de estudo em grupo**  
> **Tema:** Aprendizado por Reforço (*Reinforcement Learning*) aplicado à navegação em ambiente discreto (*GridWorld*) com algoritmo **Q-Learning** e interface gráfica interativa em **Python/Tkinter**.

---

## 1. Descrição Clara do Problema

O problema abordado neste projeto é a **navegação autônoma de um agente em um ambiente desconhecido com obstáculos e riscos**, modelado como um **GridWorld** (mundo em grade bidimensional).

Nesse cenário, um agente começa em uma posição inicial (`S`, do inglês *Start*) e precisa descobrir, **por tentativa e erro** (sem conhecer o mapa previamente e sem receber um caminho pronto), qual é a sequência de movimentos que o leva até o objetivo (`G`, *Goal*) acumulando a **maior recompensa total possível** — o que significa encontrar o **caminho mais curto** enquanto **desvia de armadilhas** (`T`, *Trap*) e **evita colidir com paredes** (`W`, *Wall*).

### Formulação como Processo de Decisão de Markov (MDP)

Matematicamente, o problema implementado em [`env.py`](env.py) e [`config.py`](config.py) é modelado como um **MDP** (*Markov Decision Process*), definido pelos seguintes componentes:

| Componente | Representação no Projeto | Descrição |
|---|---|---|
| **Espaço de Estados ($S$)** | Posição `(linha, coluna)` na grade `8 × 8` (`64` estados possíveis) | Cada célula da matriz representa um estado distinto em que o agente pode estar. |
| **Espaço de Ações ($A$)** | `4` ações discretas: `0 = Cima`, `1 = Baixo`, `2 = Esquerda`, `3 = Direita` | Movimentos ortogonais de 1 célula por passo (`ACTIONS` em `GridWorld`). |
| **Função de Transição ($T$)** | Determinística (`STOCHASTIC = False`) ou Estocástica (`STOCHASTIC = True`, com `STOCH_PROB = 0.20`) | No modo padrão, a ação escolhida é executada exatamente. No modo estocástico, em `20%` das vezes o ambiente executa uma ação aleatória (simulando escorregões/ruído). Se bater na parede ou borda, o agente permanece na mesma célula. |
| **Função de Recompensa ($R$)** | `REWARD_GOAL = +100`<br>`REWARD_TRAP = -50`<br>`REWARD_WALL = -5`<br>`REWARD_STEP = -1` | Incentiva chegar ao objetivo (`+100`), pune severamente cair em armadilhas (`-50`, encerrando o episódio), pune tentativas de atravessar paredes (`-5`) e cobra um custo por passo (`-1`) para evitar caminhos longos ou voltas desnecessárias. |
| **Critério de Término** | Objetivo, Armadilha ou `MAX_STEPS = 200` | O episódio termina quando o agente alcança `G`, cai em `T` ou atinge o limite de `200` passos. |

---

## 2. O Que o Programa Faz (Visão Funcional e Arquitetura)

O programa simula, em tempo real e de forma visual, o treinamento e a tomada de decisão de um agente inteligente usando **Aprendizado por Reforço**. Em vez de apenas imprimir números no terminal, ele oferece uma **interface interativa em Tkinter** para que o usuário observe o agente aprendendo episódio após episódio.

### Funcionalidades Principais da Aplicação

1. **Simulação e Treinamento Contínuo:** Executa até `2000` episódios (`NUM_EPISODES`), atualizando os valores de qualidade das ações a cada passo.
2. **Painel de Métricas em Tempo Real:** Exibe episódio atual e barra de progresso, passos do episódio, recompensa acumulada, valor atual de $\varepsilon$ (*epsilon*), hiperparâmetros ($\alpha$ e $\gamma$), recompensa média dos últimos 20 episódios e taxa de sucesso recente (%).
3. **Modos de Visualização do Conhecimento Aprendido (tecla `V`):**
   - **Política aprendida (setas):** Mostra em cada célula livre uma seta (`↑`, `↓`, `←`, `→`) apontando para a melhor ação aprendida até o momento, com intensidade de cor proporcional à confiança (diferença entre o maior e o menor valor $Q$ da célula).
   - **Mapa de calor (*heatmap*):** Colore as células do azul escuro ao laranja conforme o valor máximo $\max_a Q(s, a)$ e exibe o valor numérico estimado daquele estado.
   - **Sem sobreposição:** Mostra apenas o mapa limpo e o agente em movimento.
4. **Controle de Velocidade (`↑` / `↓`):** Permite alternar entre `1×` (acompanhar passo a passo), `10×` (rápido) e `100×` (modo Turbo, ideal para convergir em segundos durante a apresentação).
5. **Edição do Mapa ao Vivo (`E` e `T` + clique):** Permite pausar ou editar o mapa clicando nas células para adicionar/remover paredes ou armadilhas (protegendo início e objetivo), reiniciando o agente para demonstrar ao vivo como ele aprende um novo caminho diante de mudanças no ambiente.

### Estrutura Modular do Código

```text
gridworld_qlearning/
├── config.py        # Centraliza hiperparâmetros, recompensas, cores e o mapa DEFAULT_MAP (8x8)
├── env.py           # Classe GridWorld: regras do ambiente, transições, recompensas e edição do mapa
├── agent.py         # Classe QLearningAgent: tabela Q, política epsilon-greedy, regra Q-Learning e métricas
├── ui.py            # Classe GridUI: renderização no Canvas Tkinter, painel lateral, botões e atalhos
├── main.py          # Ponto de entrada: instancia GridWorld, QLearningAgent e GridUI
└── test_headless.py # Script de teste automatizado sem interface gráfica para validar env e agent
```

---

## 3. Como o Aprendizado por Reforço (Q-Learning) Está Implementado no Código

O **Aprendizado por Reforço (RL)** baseia-se no ciclo contínuo de interação **Agente $\leftrightarrow$ Ambiente**:
1. O agente observa o estado atual $s$ (`self.cur_state`).
2. Escolhe e executa uma ação $a$ (`agent.choose_action(state)`).
3. O ambiente transiciona para o próximo estado $s'$ e devolve uma recompensa $r$ e um sinal de término `done` (`env.step(action)`).
4. O agente usa essa experiência $(s, a, r, s')$ para ajustar sua estimativa de valor futuro (`agent.update(...)`).

### 3.1. A Tabela $Q$ (`self.Q`)

Em [`agent.py`](agent.py), o conhecimento do agente é armazenado em uma matriz tridimensional NumPy com formato `(8, 8, 4)` (`rows × cols × num_actions`), inicializada com zeros:

- Cada entrada $Q(s, a)$ representa a **utilidade esperada** (recompensa total descontada futura) de executar a ação $a$ estando na célula $s = (\text{linha}, \text{coluna})$ e seguir a melhor política daí em diante.

### 3.2. Regra de Atualização do Q-Learning (Equação de Bellman / TD)

O **Q-Learning** é um algoritmo **model-free** (não precisa conhecer previamente as probabilidades de transição nem o mapa completo) e **off-policy** (aprende o valor da política ótima $\max_{a'} Q(s', a')$ mesmo enquanto ainda explora ações aleatórias).

A atualização implementada no método `QLearningAgent.update()` em [`agent.py`](agent.py) segue a fórmula clássica:

$$Q(s, a) \leftarrow Q(s, a) + \alpha \cdot \left[ r + \gamma \cdot \max_{a'} Q(s', a') - Q(s, a) \right]$$

Onde:
- **$\alpha$ (`ALPHA = 0.1`) — Taxa de aprendizado:** Controla o peso da nova informação em relação ao valor já conhecido. Se $\alpha = 0$, o agente não aprende; se $\alpha$ for muito alto, os valores oscilam bastante.
- **$\gamma$ (`GAMMA = 0.95`) — Fator de desconto:** Define o quanto o agente valoriza recompensas futuras em relação às imediatas. Próximo de `1` faz o agente planejar a longo prazo (enxergar o `+100` distante); próximo de `0` o torna "míope".
- **$r + \gamma \max_{a'} Q(s', a')$ — Alvo temporal (*TD Target*):** Quando o episódio termina (`done == True`), o alvo é apenas $r$, pois não há estados futuros após o objetivo ou armadilha.
- **$\left[\text{alvo} - Q(s, a)\right]$ — Erro TD (*Temporal Difference Error*):** Mede a surpresa entre o que o agente esperava ganhar e o que realmente observou.

### 3.3. Política $\varepsilon$-Greedy e o Dilema *Exploration vs. Exploitation*

No método `QLearningAgent.choose_action()`, o agente precisa equilibrar:
- **Exploração (*Exploration*):** Com probabilidade $\varepsilon$, escolhe uma ação aleatória para descobrir novos caminhos e evitar ficar preso em rotas ruins.
- **Explotação (*Exploitation*):** Com probabilidade $1 - \varepsilon$, escolhe a ação com maior valor $Q$ naquele estado (`np.argmax(self.Q[r, c])`).

Ao final de cada episódio (`decay_epsilon()`), $\varepsilon$ é reduzido gradualmente:

$$\varepsilon \leftarrow \max\left(\varepsilon_{\min},\ \varepsilon \times \text{EPSILON\_DECAY}\right)$$

Com `EPSILON_START = 1.0`, `EPSILON_DECAY = 0.995` e `EPSILON_MIN = 0.05`, o agente começa explorando 100% aleatoriamente e, por volta do episódio `600`, já reduziu $\varepsilon$ para cerca de `0.05` (95% explotação e 5% exploração residual).

---

## 4. Comparação de Resultados

Para avaliar objetivamente o comportamento do algoritmo implementado no mapa padrão `8 × 8` (`DEFAULT_MAP`), foram executados experimentos controlados usando exatamente as classes `GridWorld` e `QLearningAgent` do projeto (média de 5 sementes aleatórias por cenário, `2000` episódios por execução, avaliando também a política gulosa final com $\varepsilon = 0$ em `100` episódios de teste).

> **Referência do caminho ótimo no mapa padrão:** A menor rota da posição inicial `(0, 0)` até o objetivo `(7, 7)` sem pisar em armadilhas nem bater em paredes exige **`14` passos** (`13` passos intermediários com custo `-1` + `1` passo de chegada com `+100` = recompensa ótima de **`+87.00`**).

### 4.1. Evolução do Aprendizado no Cenário Padrão (`ALPHA=0.1`, `GAMMA=0.95`, `EPSILON_DECAY=0.995`, Determinístico)

| Episódio | $\varepsilon$ | Recompensa Média (últimos 50 ep.) | Passos Médios (últimos 50 ep.) | Taxa de Sucesso (últimos 50 ep.) | Interpretação |
|---:|---:|---:|---:|---:|---|
| **50** | `0.7783` | `-191.98` | `57.9` | `0.0%` | Exploração quase totalmente aleatória; muitas colisões com paredes e quedas em armadilhas. |
| **200** | `0.3670` | `+36.22` | `21.6` | `66.4%` | O sinal do objetivo (`+100`) já se propagou até o início; o agente encontra a rota, mas ainda erra por exploração. |
| **500** | `0.0816` | `+77.16` | `15.1` | `95.6%` | Política praticamente consolidada; caminhos muito próximos do ótimo de 14 passos. |
| **1000** | `0.0500` | `+83.27` | `14.7` | `98.8%` | $\varepsilon$ estabilizado no mínimo (`0.05`); quase todos os episódios chegam ao objetivo. |
| **2000** | `0.0500` | `+83.38` | `14.6` | `98.8%` | Convergência estável. Na avaliação gulosa pura ($\varepsilon = 0$): **100.0% de sucesso**, **`+87.00` de recompensa** e **`14.0` passos**. |

### 4.2. Comparação Entre Cenários e Variação de Hiperparâmetros

A tabela a seguir compara a configuração padrão com variações importantes para a análise acadêmica (valores médios de 5 execuções):

| Cenário Testado | Sucesso no Ep. 200 | Recomp. Média no Ep. 200 | Sucesso no Ep. 2000 (treino, $\varepsilon=0.05$) | Recomp. Média no Ep. 2000 (treino) | Avaliação Gulosa ($\varepsilon=0$): Sucesso | Avaliação Gulosa ($\varepsilon=0$): Recompensa | Avaliação Gulosa ($\varepsilon=0$): Passos |
|---|---:|---:|---:|---:|---:|---:|---:|
| **1. Padrão Determinístico** (`α=0.1, γ=0.95, dec=0.995`) | `66.4%` | `+36.22` | `98.8%` | `+83.38` | **`100.0%`** | **`+87.00`** | **`14.0`** |
| **2. Ambiente Estocástico (20% ruído)** (`STOCHASTIC=True`) | `16.4%` | `-42.42` | `90.4%` | `+62.68` | `93.8%` | `+69.08` | `17.5` |
| **3. Decaimento Rápido** (`EPSILON_DECAY=0.98`) | **`98.4%`** | **`+82.94`** | `99.2%` | `+84.08` | `100.0%` | `+87.00` | `14.0` |
| **4. Gamma Baixo / Míope** (`GAMMA=0.50`) | `48.8%` | `+17.91` | `98.4%` | `+82.47` | `100.0%` | `+87.00` | `14.0` |
| **5. Alpha Alto** (`ALPHA=0.50`) | `47.6%` | `+14.59` | `96.8%` | `+80.39` | `100.0%` | `+87.00` | `14.0` |

### Análise Comparativa dos Resultados

1. **Determinístico vs. Estocástico (Cenário 1 vs. 2):**
   - No ambiente estocástico (`20%` de chance de movimento aleatório), o aprendizado inicial é bem mais lento (`16.4%` vs. `66.4%` no episódio 200), porque uma ação boa pode levar o agente acidentalmente para uma armadilha ou parede, gerando ruído nas estimativas da tabela $Q$.
   - Mesmo após treinar `2000` episódios e desligar a exploração ($\varepsilon = 0$), a taxa de sucesso cai de `100.0%` para `93.8%`, e a rota média sobe de `14.0` para `17.5` passos (`+69.08` de recompensa), pois o ruído do ambiente desvia o agente durante o percurso.
2. **Impacto do Decaimento de $\varepsilon$ (Cenário 1 vs. 3):**
   - Com `EPSILON_DECAY = 0.98`, $\varepsilon$ atinge o mínimo (`0.05`) antes mesmo do episódio 200, acelerando muito a subida inicial (`98.4%` já no ep. 200).
   - **Ressalva importante:** Em grades maiores ou com múltiplos caminhos de qualidades diferentes, decair $\varepsilon$ rápido demais pode fazer o agente parar de explorar antes de descobrir o melhor caminho, ficando preso em um ótimo local. O padrão `0.995` é mais seguro para exploração ampla.
3. **Impacto do Fator de Desconto $\gamma$ (Cenário 1 vs. 4):**
   - Com $\gamma = 0.50$, recompensas distantes valem muito pouco ($\gamma^{14} \approx 0.00006$). Por isso, o aprendizado demora mais para se propagar até a célula inicial (`48.8%` vs. `66.4%` no ep. 200). Em mapas muito maiores, um $\gamma$ baixo pode impedir completamente a convergência.
4. **Impacto da Taxa de Aprendizado $\alpha$ (Cenário 1 vs. 5):**
   - Com $\alpha = 0.50$, cada atualização altera metade do valor $Q$, causando maior instabilidade durante a fase de exploração (`47.6%` no ep. 200 e `96.8%` no ep. 2000, contra `98.8%` com $\alpha = 0.1$).

---

## 5. Vantagens e Limitações da Abordagem Utilizada

### Vantagens

1. **Simplicidade e Interpretabilidade (Tabela $Q$):** A matriz $Q$ `8 × 8 × 4` possui apenas `256` valores numéricos, permitindo inspecionar exatamente *por que* o agente tomou cada decisão (visualização por setas e mapa de calor).
2. **Não Requer Modelo do Ambiente (*Model-Free*):** O agente não precisa conhecer previamente as coordenadas das paredes, armadilhas ou probabilidades de transição; tudo é descoberto pela interação.
3. **Garantia de Convergência em Domínios Tabulares:** Em MDPs finitos e discretos, desde que todos os pares estado-ação continuem sendo visitados e $\alpha$ seja adequado, o Q-Learning converge para a função valor ótima $Q^*$.
4. **Aprendizado *Off-Policy*:** O agente aprende o valor da política ótima ($\max_{a'} Q(s', a')$) mesmo enquanto executa ações exploratórias aleatórias.
5. **Visualização Didática e Edição em Tempo Real:** A interface em Tkinter (sem dependências pesadas além do `numpy`) torna conceitos abstratos — como propagação de valor, exploração vs. explotação e adaptação a obstáculos — visíveis ao vivo.

### Limitações

1. **Maldição da Dimensionalidade (Não Escala para Estados Contínuos ou Grandes):** Como a tabela $Q$ armazena explicitamente cada par `(estado, ação)`, se o problema envolver imagens, variáveis contínuas ou grades enormes (ex.: `1000 × 1000` com múltiplos itens coletáveis), a memória e o tempo de treinamento explodem. Nesses casos, é necessário usar aproximadores de função como redes neurais (**Deep Q-Network — DQN**).
2. **Comportamento Arriscado em Ambientes Estocásticos (Q-Learning vs. SARSA):** Por ser *off-policy* e usar $\max_{a'}$, o Q-Learning tende a aprender caminhos que passam rente às armadilhas (por serem mais curtos), assumindo que seguirá a ação ótima. Em ambientes muito estocásticos, um algoritmo *on-policy* como o **SARSA** costuma escolher rotas mais conservadoras e seguras, longe dos perigos.
3. **Sensibilidade ao Desenho de Recompensas (*Reward Shaping*) e Hiperparâmetros:** Sem o custo por passo (`REWARD_STEP = -1`), o agente não teria incentivo para escolher o caminho mais curto. Da mesma forma, escolhas ruins de $\alpha$, $\gamma$ ou `EPSILON_DECAY` podem tornar o aprendizado lento ou instável.
4. **Invalidação do Conhecimento ao Alterar o Mapa:** No modo edição atual (`ui.py`), ao adicionar ou remover uma parede/armadilha, o programa chama `self.agent.reset()`, zerando toda a tabela $Q$. Isso demonstra o reaprendizado do zero, mas mostra uma limitação do Q-Learning tabular puro: ele não transfere facilmente o conhecimento espacial se a estrutura do ambiente mudar drasticamente sem reaprendizagem.
5. **Política $\varepsilon$-Greedy com Exploração Residual:** Como `EPSILON_MIN = 0.05`, mesmo após convergir (ep. 1000–2000), o agente ainda executa uma ação aleatória em `5%` dos passos durante o modo de treinamento, o que explica a taxa de sucesso de `98.8%` (e não `100%`) durante o treino no cenário determinístico.

---

## 6. Guia de Estudo Rápido para a Apresentação em Grupo

### Divisão Sugerida de Tópicos (Apresentação de ~20 min)

| Parte | Integrante / Foco | O que explicar |
|---|---|---|
| **1. Introdução e Problema** (~4 min) | Conceito de RL e MDP | Explicar o GridWorld (`8×8`), o objetivo do agente, os estados, as 4 ações e o sistema de recompensas (`+100`, `-50`, `-5`, `-1`). |
| **2. Algoritmo Q-Learning** (~5 min) | Teoria + `agent.py` | Mostrar a fórmula $Q(s,a)$, explicar $\alpha$, $\gamma$ e o equilíbrio entre exploração e explotação ($\varepsilon$-greedy com decaimento). |
| **3. Demonstração ao Vivo** (~6 min) | Operação da interface | Rodar em `100×` (Turbo), mostrar o $\varepsilon$ caindo e a taxa de sucesso subindo; alternar com `V` para Setas e Mapa de Calor; ativar Edição (`E`), bloquear o caminho e resetar (`R`) para mostrar adaptação. |
| **4. Resultados e Conclusão** (~5 min) | Análise crítica | Apresentar a comparação Determinístico vs. Estocástico, o efeito dos hiperparâmetros e discutir vantagens/limitações (tabular vs. DQN, Q-Learning vs. SARSA). |

### Perguntas Comuns de Professor / Banca (e como responder)

- **Por que há custo `-1` em cada passo livre?**  
  Para incentivar o agente a encontrar o **caminho mais curto**. Sem penalidade por passo, qualquer caminho longo sem armadilhas daria a mesma recompensa final `+100`.
- **Qual a diferença entre `ALPHA` ($\alpha$) e `GAMMA` ($\gamma$)?**  
  $\alpha$ define a **velocidade com que a tabela $Q$ absorve novas experiências** (peso da atualização). $\gamma$ define a **importância do futuro** (quanto uma recompensa distante vale hoje).
- **Por que o agente continua errando às vezes mesmo no episódio 2000?**  
  Porque `EPSILON_MIN = 0.05` mantém `5%` de ações aleatórias durante o treinamento. Se avaliarmos com $\varepsilon = 0$ (política gulosa pura), a taxa de sucesso no mapa determinístico é `100%` em `14` passos.
- **Como escalar esse projeto para um problema real (ex.: robótica ou jogos complexos)?**  
  Substituindo a tabela $Q$ por uma rede neural (**DQN — Deep Q-Network**) para lidar com espaços de estados grandes ou contínuos.
