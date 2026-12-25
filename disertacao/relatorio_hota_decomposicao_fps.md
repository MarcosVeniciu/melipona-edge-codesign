# 🔬 Relatório Técnico: Decomposição da Métrica HOTA vs. Taxa de Captura (FPS) e Dinâmica de Associação Temporal

- **Data de Emissão:** 13 de Outubro de 2026
- **Contexto de Pesquisa:** Dissertação de Mestrado — Rastreamento de Múltiplos Objetos (*Melipona quadrifasciata*) em Computação de Borda (Raspberry Pi 5 + Hailo-8L NPU)
- **Cenário Experimental:** Vídeo de Alta Densidade de Dezembro (`2025_12_12_h14_M59_S50`, 60 segundos de duração)
- **Arquivo de Dados Fonte (CSV):** [`disertacao/testes_raspberry/resultado_consolidado_bateria_hef.csv`](file:///home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/resultado_consolidado_bateria_hef.csv)
- **Modelos Avaliados:**
  1. `yolo26n_custom_batch1_nivel_3.hef` (Proposta Single-Scale P3-Only, 109K parâmetros, 1.9 GOPs)
  2. `yolo26n_batch1_nivel_3.hef` (Referência Multi-Scale Standard, 2.38M parâmetros, 5.2 GOPs)
- **Rastreador Utilizado:** ByteTrack Otimizado com Filtragem de Objetos Estáticos por Dispersão Espacial RMS

---

## 🎯 1. O Paradoxo Observado: HOTA Decrescente com MOTA Crescente

Ao variar a taxa de quadros de captura (de 30 FPS até 120 FPS) no mesmo vídeo contínuo de 60 segundos gravado na entrada da colmeia, observa-se um comportamento aparentemente paradoxal:

1. **O MOTA (Multiple Object Tracking Accuracy) aumenta:** passa de **90.50% a 30 FPS** para **93.08% a 120 FPS**.
2. **O HOTA (Higher Order Tracking Accuracy) diminui:** cai de **52.75% a 30 FPS** para **36.43% a 120 FPS**.

Este relatório formaliza a fundamentação matemática e física desse fenômeno através da decomposição da métrica HOTA em suas componentes ortogonais de **Detecção ($\text{DetA}$)** e **Associação ($\text{AssA}$)**.

---

## 📐 2. Formulações Matemáticas das Métricas

A métrica HOTA (*Luiten et al., International Journal of Computer Vision - IJCV 2020*) foi proposta especificamente para desacoplar e balancear uniformemente a qualidade de detecção geométrica e a preservação de identidade a longo prazo.

### 2.1. Equação Central do HOTA
A métrica HOTA é a média geométrica entre a Acurácia de Detecção ($\text{DetA}$) e a Acurácia de Associação ($\text{AssA}$), integrada sob múltiplos limiares de sobreposição espacial $\alpha$ ($\text{IoU} \in [0.05, 0.95]$):

$$\text{HOTA} = \int_{0}^{1} \text{HOTA}_{\alpha} \, d\alpha \approx \sqrt{\text{DetA} \times \text{AssA}}$$

Onde:
* **$\text{DetA}$ (Detection Accuracy):** mede o alinhamento das caixas delimitadoras e a presença de detecções quadro a quadro:
  $$\text{DetA} = \frac{|\text{TP}|}{|\text{TP}| + |\text{FN}| + |\text{FP}|}$$
* **$\text{AssA}$ (Association Accuracy):** mede a capacidade do rastreador de manter a mesma identidade temporal para o mesmo alvo ao longo de toda a duração da sequência:
  $$\text{AssA} = \frac{1}{|\text{TP}|} \sum_{c \in \text{TP}} \mathcal{A}(c)$$
  Sendo $\mathcal{A}(c)$ a acurácia de associação para cada par predito-real válido $c$:
  $$\mathcal{A}(c) = \frac{|\text{TPA}(c)|}{|\text{TPA}(c)| + |\text{FNA}(c)| + |\text{FPA}(c)|}$$
  * $\text{TPA}(c)$ (*True Positive Associations*): conjunto de quadros em que a mesma trajetória real $j$ e o mesmo ID predito $k$ coincidiram com sucesso.
  * $\text{FNA}(c)$ (*False Negative Associations*): quadros onde a trajetória real $j$ existia, mas o ID predito $k$ falhou (ou mudou para outro sub-ID).
  * $\text{FPA}(c)$ (*False Positive Associations*): quadros onde o ID predito $k$ continuou ativo, mas a trajetória real $j$ já havia terminado ou foi associada a outro alvo.

### 2.2. A Métrica MOTA (Abordagem Pontual Frame a Frame)
Em contrapartida, a métrica clássica MOTA (*Bernardin & Stiefelhagen, 2008*) é calculada puramente como uma taxa de erro somada linearmente ao longo do tempo:

$$\text{MOTA} = 1 - \frac{\sum_{t} (\text{FN}_t + \text{FP}_t + \text{IDSW}_t)}{\sum_{t} \text{GT}_t}$$

* O MOTA é altamente dominado pela razão de detecção ($\text{FN}$ e $\text{FP}$) e penaliza uma troca de identidade ($\text{IDSW}$) apenas no exato quadro $t$ em que o salto de número ocorre (custo unitário pontual de 1 erro).
* O HOTA penaliza a quebra de identidade globalmente, pois a divisão de um ID em duas metades reduz $\mathcal{A}(c)$ para aproximadamente metade em todos os quadros subsequentes.

---

## 📊 3. Tabela Comparativa Detalhada (Dezembro — 60 Segundos)

*Dados extraídos diretamente do consolidado master:* [`disertacao/testes_raspberry/resultado_consolidado_bateria_hef.csv`](file:///home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/resultado_consolidado_bateria_hef.csv)  
*Parâmetros fixos do cenário:* Vídeo contínuo de 60 segundos com **9 abelhas reais** no Ground Truth (`total_gt_ids = 9`).

### 3.1. Modelo `yolo26n_custom_batch1_nivel_3.hef` (Nossa Proposta)

| Taxa de Captura (FPS) | Total Quadros Vídeo | DetA (Detecção) | AssA (Associação) | **HOTA** | IDF1 | MOTA | IDs Preditos (GT = 9) | Trocas de ID (IDSW) | Mostly Tracked (MT) | Mostly Lost (ML) | FP Total | FN Total |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **30 FPS** | 1.800 frames | 63.51% | **43.82%** | **52.75%** | **77.39%** | 90.50% | **5 IDs** | **2** | 2 | 0 | 86 | 74 |
| **40 FPS** | 2.400 frames | 63.30% | **34.29%** | **46.57%** | 65.06% | 90.82% | 4 IDs | 2 | 2 | 0 | 116 | 90 |
| **50 FPS** | 3.000 frames | 63.46% | **23.60%** | **38.68%** | 47.06% | 91.40% | 7 IDs | 4 | 3 | 0 | 137 | 103 |
| **60 FPS** | 3.600 frames | 63.56% | **23.32%** | **38.48%** | 46.86% | 91.93% | 8 IDs | 5 | 3 | 0 | 153 | 117 |
| **100 FPS** | 6.000 frames | 63.79% | **20.59%** | **36.19%** | 42.14% | 92.58% | 10 IDs | 6 | 4 | 0 | 252 | 163 |
| **120 FPS** | 7.200 frames | 63.99% | **20.81%** | **36.43%** | 42.33% | 93.08% | **12 IDs** | **7** | 5 | 0 | 292 | 172 |

---

### 3.2. Modelo `yolo26n_batch1_nivel_3.hef` (Referência Standard)

| Taxa de Captura (FPS) | Total Quadros Vídeo | DetA (Detecção) | AssA (Associação) | **HOTA** | IDF1 | MOTA | IDs Preditos (GT = 9) | Trocas de ID (IDSW) | Mostly Tracked (MT) | Mostly Lost (ML) | FP Total | FN Total |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **30 FPS** | 1.800 frames | 59.58% | **44.35%** | **51.40%** | **77.20%** | 82.36% | **3 IDs** | **1** | 2 | 0 | 150 | 150 |
| **40 FPS** | 2.400 frames | 59.88% | **31.22%** | **43.13%** | 60.70% | 84.55% | 7 IDs | 4 | 2 | 0 | 175 | 171 |
| **50 FPS** | 3.000 frames | 59.53% | **22.11%** | **36.26%** | 43.49% | 82.13% | 9 IDs | 6 | 2 | 1 | 253 | 248 |
| **60 FPS** | 3.600 frames | 59.46% | **17.67%** | **32.35%** | 37.12% | 82.01% | 12 IDs | 8 | 3 | 0 | 303 | 302 |
| **100 FPS** | 6.000 frames | 60.10% | **18.51%** | **33.29%** | 37.96% | 83.39% | 17 IDs | 9 | 7 | 0 | 502 | 432 |
| **120 FPS** | 7.200 frames | 60.12% | **18.35%** | **33.15%** | 38.29% | 83.79% | **17 IDs** | **20** | 8 | 0 | 587 | 497 |

---

## 🔬 4. Análise e Diagnóstico Científico dos Resultados

A análise conjunta dos dados tabulares permite extrair 3 conclusões cruciais para o texto da dissertação:

### 1. Invariância da Detecção ($\text{DetA}$) em Relação ao FPS
A acurácia de detecção ($\text{DetA}$) permanece essencialmente estável ao longo de todas as taxas de amostragem temporal:
* No modelo `custom`, o $\text{DetA}$ varia estritamente entre **$63.30\%$ e $63.99\%$** (variação insignificante de apenas $\pm 0.35\%$).
* Isso comprova que a capacidade da rede neural em detectar abelhas e pólen é constante e independente da taxa de amostragem de quadros da câmera.

### 2. A Redução Drástica da Associação ($\text{AssA}$)
Diferente da detecção, a acurácia de associação ($\text{AssA}$) sofre uma queda expressiva com o aumento da taxa de amostragem:
* A 30 FPS, o $\text{AssA}$ do modelo customizado atinge **$43.82\%$**.
* A 120 FPS, o $\text{AssA}$ cai para **$20.81\%$** (uma redução relativa de mais de $52\%$).
* Como $\text{HOTA} = \sqrt{\text{DetA} \times \text{AssA}}$, e o termo $\text{DetA}$ é constante, **o HOTA é matematicamente forçado para baixo pela componente de associação temporal**.

### 3. Causa Física: Fragmentação de Trajetórias Longas no Orifício da Colmeia
Por que a associação cai tanto se o vídeo é exatamente o mesmo?
1. **Multiplicação do Comprimento Temporal das Trajetórias:**
   * Em 60 segundos de vídeo, o total de quadros salta de **1.800 frames a 30 FPS** para **7.200 frames a 120 FPS** (um fator de $4\times$).
   * Uma abelha que executa um pouso de 2 segundos aparece em apenas **60 quadros a 30 FPS**, mas ocupa **240 quadros consecutivos a 120 FPS**.
2. **Sensibilidade Estatística à Fragmentação:**
   * Durante o pouso no orifício de entrada, a abelha desacelera bruscamente, muda de ângulo e sofre oclusão parcial.
   * Se o rastreador perder a detecção por uma fração de segundo (ex: 5 a 10 quadros), a 30 FPS essa oclusão representa apenas 1 ou 2 frames (o filtro de persistência do ByteTrack tolera e une a trajetória facilmente).
   * A 120 FPS, essa mesma pausa dura 10 a 20 quadros. O rastreador atinge o limiar de perda, encerra o rastro original e instancia um novo ID.
3. **Penalização no Espaço de Associação:**
   * Repare que o número de IDs preditos criados no modelo `custom` salta de **5 IDs a 30 FPS** para **12 IDs a 120 FPS** (as 9 abelhas reais foram divididas em 12 sub-trajetórias). No modelo standard, o número saltou para **17 IDs preditos** e **20 ID switches**.
   * Quando uma trajetória real de 240 quadros é dividida em dois sub-IDs (ex: ID A com 140 quadros e ID B com 100 quadros), a interseção sobre união de associação ($\mathcal{A}$) para ambos os IDs despenca drasticamente, reduzindo severamente o $\text{AssA}$ e o $\text{IDF1}$ (que caiu de $77.39\%$ para $42.33\%$).

---

## 💡 5. Sugestão de Parágrafo Redigido para a Dissertação

> *"A análise detalhada da decomposição da métrica HOTA em função da taxa de quadros (Tabela 3) evidencia uma aparente divergência entre o MOTA e o HOTA na sequência de Dezembro. Enquanto o MOTA exibe uma tendência ascendente com o aumento da taxa de quadros (evoluindo de 90,50% a 30 FPS para 93,08% a 120 FPS para o modelo YOLO26-Custom), o HOTA apresenta um declínio de 52,75% para 36,43%.*  
> *A decomposição formal demonstra que a acurácia de detecção ($\text{DetA}$) permanece constante em aproximadamente 63,5% em todas as frequências amostrais, comprovando a estabilidade da inferência da NPU. A redução do HOTA decorre unicamente da componente de associação temporal ($\text{AssA}$), que decresce de 43,82% (30 FPS) para 20,81% (120 FPS). Isso ocorre porque, embora a alta frequência temporal forneça deslocamentos inter-frame menores — facilitando as predições do Filtro de Kalman no MOTA quadro a quadro —, trajetórias com quatro vezes mais quadros (7.200 vs. 1.800) possuem probabilidade estatística consideravelmente maior de sofrerem fragmentações pontuais durante o ingresso no orifício da colmeia. Essas quebras fragmentam trajetórias contínuas em múltiplos sub-IDs (elevando os IDs preditos de 5 para 12 e as trocas de identidade de 2 para 7), acarretando penalização severa na consistência global de identidade medida pelo HOTA e pelo IDF1."*
