# 🔬 Relatório Técnico: Fundamentação e Interpretação da Métrica "Recall do Tracker"

**Projeto:** Melipona Tracking — Rastreamento de Abelhas sem Ferrão em Vídeos de Alta Velocidade (120 FPS)  
**Autor:** Antigravity (Pair Programming Partner)  
**Data:** 02 de Outubro de 2026  
**Módulo:** `src/auditorias/auditoria_deteccao.py` & `src/auditorias/benchmark_comparativo_trackers.py`  
**Dataset de Referência:** `mota_videos/dezembro/validation/120FPS/2025_12_12_h14_M59_S50_120FPS.mp4` (1320 frames, 5 IDs reais: `[1, 5, 6, 7, 8]`)  

---

## 1. 🎯 Definição Conceitual

Em tarefas de detecção de objetos em imagem estática, o **Recall** mede a proporção de objetos reais que o modelo foi capaz de localizar. No entanto, em **Multi-Object Tracking (MOT)** aplicado ao monitoramento biológico contínuo, a dimensão temporal transforma essa definição.

O **Recall do Tracker** mede a **cobertura temporal contínua da trajetória**:
> *"Durante todo o tempo de vida em que uma abelha real esteve presente na cena de vídeo, em qual porcentagem dos frames o algoritmo de rastreamento manteve uma trilha ativa, válida e espacialmente associada a ela?"*

Diferente do detector (que toma decisões isoladas frame a frame), o rastreador precisa não apenas detectar, mas **manter ativa a hipótese de trajetória** ao longo do tempo.

---

## 2. 📐 Formulação Matemática

### 2.1. Associação Espaço-Temporal Bipartida (Matching Húngaro)
A cada frame $t \in [1, T]$, sejam:
- $\mathcal{G}_t = \{g_1, g_2, \dots, g_{M_t}\}$ o conjunto de anotações reais de Ground Truth no frame $t$.
- $\mathcal{D}_t = \{d_1, d_2, \dots, d_{K_t}\}$ o conjunto de predições ativas emitidas pelo rastreador no frame $t$.

Para determinar se uma predição do tracker corresponde a uma abelha real, a função [`analisar_tracker_vs_gt`](file:///home/marcos.veniciu/melipona-tracking/src/auditorias/auditoria_deteccao.py#L300-L352) resolve o problema de casamento bipartido ótimo via **Algoritmo Húngaro** utilizando a matriz de custo de Intersection over Union ($\text{IoU}$):

$$\text{Custo}(i, j) = 1.0 - \text{IoU}(d_i, g_j), \quad \text{onde } \text{IoU}(d_i, g_j) \ge \tau_{\text{match}} = 0.30$$

Um par casado $(d_i, g_j)$ é considerado um **True Positive de Rastreamento (TP)**. O conjunto de frames nos quais a abelha real $g$ teve um casamento bem-sucedido é denotado por $\mathcal{F}_{\text{tracker}}(g)$.

### 2.2. Recall do Tracker por ID Real ($\text{GT ID}$)
Para cada abelha real com identificador $g \in \text{GT}$, que está presente no vídeo por um total de $N_g = |\mathcal{F}_{\text{gt}}(g)|$ frames:

$$\text{Recall Tracker}(g) = \frac{|\mathcal{F}_{\text{tracker}}(g)|}{|\mathcal{F}_{\text{gt}}(g)|} \times 100\% = \frac{\text{Frames Rastreados}(g)}{\text{Frames Reais no GT}(g)} \times 100\%$$

### 2.3. Recall Médio do Tracker (Macro-Average)
O **Recall Médio Tracker** apresentado na síntese comparativa é a **média aritmética simples** (macro-average) dos recalls obtidos entre todas as $K$ abelhas distintas anotadas no Ground Truth ($K = 5$ no vídeo de validação):

$$\overline{\text{Recall}}_{\text{tracker}} = \frac{1}{K} \sum_{g=1}^{K} \text{Recall Tracker}(g)$$

> [!NOTE]
> Utiliza-se a média macro (*macro-average*) para evitar que abelhas que permanecem por centenas de frames na colmeia (como a abelha `#6`, presente por 741 frames) dominem a métrica em detrimento de abelhas de passagem rápida (como a `#5` e a `#8`, presentes por apenas 44 frames cada).

---

## 3. ⚖️ Recall do Detector vs. Recall do Tracker

A tabela abaixo contrasta a semântica de ambas as métricas:

| Dimensão | Recall do Detector | Recall do Tracker |
| :--- | :--- | :--- |
| **Entrada** | Predições puras do RT-DETR + SAHI + NMS. | Trilhas confirmadas geradas pelo módulo BoxMOT (Kalman + Associação). |
| **Escopo Temporal** | Instântaneo (estático, frame a frame). | Sequencial (histórico de movimento e inércia). |
| **O que avalia?** | Sensibilidade visual da rede neural convolucional/transformer. | Capacidade do algoritmo temporal de sustentar a hipótese da abelha ativa. |
| **Causas de Perda (Misses)** | - Asa/corpo parcialmente fora da borda da câmera.<br>- Desfoque severo de movimento (*motion blur*).<br>- Confiança abaixo de `0.01`. | - **Fase de Inicialização (Warm-up):** O tracker exige $N$ detecções consecutivas para confirmar uma trilha (buffer de inicialização).<br>- **Filtragem de Confiança:** Detecções com confiança entre `0.15` e `0.40` podem não ser suficientes para iniciar nova trilha.<br>- **Perda de Predição de Kalman:** Extrapolação errônea de velocidade durante manobras bruscas. |

---

## 4. ⚠️ Por que o Recall não deve ser analisado isoladamente?

Um dos erros mais comuns em avaliação de rastreadores é priorizar o Recall sem ponderar a **Fragmentação de Identidade** e as **Trocas de ID (ID Switches)**.

### O Paradoxo do "Rastreador Instável com Alto Recall"
Considere dois rastreadores hipotéticos avaliando uma abelha de 100 frames:
- **Rastreador A (Instável):** Detecta a abelha em 98 dos 100 frames (**Recall = 98%**). Porém, a cada 10 frames ele perde a associação e gera um novo ID. Ele atribui **10 IDs distintos** para a mesma abelha.
- **Rastreador B (Estável):** Detecta a abelha em 94 dos 100 frames (**Recall = 94%**). Ele mantém **um único e exclusivo ID** durante toda a vida da abelha.

Para a **contagem biológica de fluxo e etologia de insetos**, o **Rastreador A é inútil**: ele registrará falsamente que 10 abelhas entraram na colmeia, gerando uma supercontagem de 1000%. O **Rastreador B**, por outro lado, reflete a realidade biológica com precisão quase perfeita.

Portanto, o **Recall do Tracker só tem valor se acompanhado de baixa fragmentação**:
$$\text{Qualidade de Rastreamento} = f(\text{Alto Recall}, \text{Mínima Fragmentação}, \text{Zero ID Switches Espúrios})$$

---

## 5. 📊 Avaliação Empírica dos 4 Trackers no Benchmark

Abaixo estão os dados reais extraídos das auditorias forenses realizadas em 02 de Outubro de 2026 sobre os 1320 frames do vídeo de validação:

### 5.1. Tabela Detalhada por Abelha Real (GT ID)

| Método Avaliado | GT #1 (350f) | GT #5 (44f) | GT #6 (741f) | GT #7 (58f) | GT #8 (44f) | **Recall Médio Tracker** | IDs Totais Rastreador | GTs Unificados (1 ID) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 🥇 **OC-SORT Otimizado** | **100.0%** `[0, 1]` | **93.2%** `[1]` | **100.0%** `[2, 3, 7]` | **93.1%** `[3]` | **90.9%** `[7]` | **95.4%** | **6** | **3 de 5** (GT 5, 7, 8) |
| 🥈 **BoT-SORT Baseline** | **100.0%** `[0, 1]` | **95.5%** `[1]` | **100.0%** `[2, 4]` | **93.1%** `[4]` | **95.5%** `[4, 6]` | **96.8%** | **6** | **2 de 5** (GT 5, 7) |
| 🥉 **ByteTrack Otimizado** | **100.0%** `[0, 2]` | **79.5%** `[1, 2]` | **100.0%** `[3, 5]` | **89.7%** `[5]` | **95.5%** `[5, 10]` | **92.9%** | **8** | **1 de 5** (GT 7) |
| 4️⃣ **ByteTrack Baseline** | **100.0%** `[0, 3]` | **90.9%** `[2, 3]` | **100.0%** `[4, 6, 9]` | **89.7%** `[6]` | **93.2%** `[8, 9]` | **94.7%** | **9** | **1 de 5** (GT 7) |

---

## 6. 🔬 Diagnóstico e Conclusões para o Artigo Científico

1. **Por que o BoT-SORT teve Recall ligeiramente maior (96.8%), mas perdeu para o OC-SORT?**
   - O BoT-SORT sustentou caixas ativas por mais 2 frames no GT #8. No entanto, no frame crítico 1030 (entrada da colmeia), o BoT-SORT **trocou a identidade do GT #8** (que se fundiu com o ID 4 e depois virou ID 6).
   - O **OC-SORT Otimizado**, graças ao termo de inércia angular e *observation-centric recovery*, foi o **único rastreador que manteve o GT #8 estritamente unificado** sob o ID `#7` do início ao fim do seu voo.

2. **Por que o ByteTrack Otimizado teve queda no Recall do GT #5 (79.5%)?**
   - Ao aumentar o `match_thresh` para 0.90, o ByteTrack tornou a associação mais permissiva geometricamente, mas quando a abelha #5 realizou a curva na entrada da colmeia, a velocidade estimada do Kalman desviou e o algoritmo encerrou a trilha prematuramente, reinicializando-a como ID 2 quatro frames depois.

3. **O Fenômeno do GT #6:**
   - Em todos os métodos, o GT #6 teve 100% de recall durante os períodos visíveis, mas gerou múltiplos IDs. Isso é explicado biologicamente: a abelha entra no túnel escuro da colmeia, fica completamente invisível por ~80 frames (onde nenhuma rede neural conseguiria detectá-la sem iluminação infravermelha interna) e retorna depois para a borda externa.

---

## 7. 📌 Diretriz de Redação para a Metodologia do Artigo

> *"Para além das métricas clássicas de MOTA e IDF1, definiu-se a Cobertura Temporal de Rastreamento (denominada Tracker Recall), calculada como a fração de frames de cada trajetória biológica ground-truth em que uma predição ativa do rastreador esteve espacialmente associada ao espécime via casamento húngaro com limiar de IoU $\ge 0.30$. Essa métrica, analisada em conjunto com a taxa de fragmentação por indivíduo, permite quantificar a capacidade do algoritmo de sustentar trajetórias ininterruptas sem comprometer os censos populacionais e as taxas de fluxo de forrageamento."*
