# Relatório Técnico: Análise Dimensional das Bounding Boxes no Dataset v20

* **Data da Análise:** 14/10/2026
* **Ambiente / Branch:** `feature/execucao-baterias-hef`
* **Dataset Avaliado:** `dataset_v20` (`abelhas-v4-v11`)
* **Resolução Espacial de Entrada:** $720 \times 720$ pixels (Janela ROI)
* **Localização Local:** [`Datasets/em_treino/`](file:///home/marcos.veniciu/melipona-tracking/Datasets/em_treino)

---

## 1. Visão Geral do Dataset v20

O **Dataset v20** constitui o conjunto de dados oficial refinado para o treinamento e avaliação comparativa dos detectores (YOLO11n, YOLO26n Standard, YOLO26-Custom P3-Only e RT-DETR-l) no recorte de entrada ROI ($720 \times 720$).

* **Total de Imagens:** 2.940 imagens
  * **Treino:** 2.352 imagens (80,0%)
  * **Validação Oficial:** 588 imagens (20,0%)
* **Imagens de Background (sem anotação / controle de falso-positivos):** 440 imagens
  * Treino: 352 imagens
  * Validação: 88 imagens
* **Distribuição de Imagens com Instâncias Anotadas:**
  * Imagens com Abelha: 2.500 imagens (2.000 treino / 500 validação)
  * Imagens com Carga Polínica: 484 imagens (441 treino / 43 validação)
* **Total Geral de Bounding Boxes:** 4.103 instâncias
  * Abelhas (`bee`): 3.557 instâncias
  * Pólen (`pollen`): 546 instâncias

---

## 2. Estatísticas Dimensionais das Bounding Boxes

### 2.1. Classe 0: Abelha (`bee`)
* **Total de Instâncias Anotadas:** 3.557 boxes

| Métrica Estatística | Largura ($W$) | Altura ($H$) | Área ($W \times H$) | Lado Equivalente ($\sqrt{\text{Área}}$) |
| :--- | :---: | :---: | :---: | :---: |
| **Menor (Mínimo)** | **15,45 px** | **19,09 px** | **421,31 px²** | **20,53 px** |
| **Maior (Máximo)** | **266,00 px** | **229,00 px** | **60.914,01 px²** | **246,81 px** |
| **Média ($\mu$)** | **62,37 px** | **62,79 px** | **4.195,17 px²** | **61,78 px** |
| **Desvio Padrão ($\sigma$)** | 25,10 px | 19,46 px | 2.593,24 px² | 19,53 px |
| **Mediana ($p_{50}$)** | 57,56 px | 58,18 px | 3.472,01 px² | 58,92 px |
| **Percentil 5% ($p_5$)** | 27,76 px | 38,18 px | 1.152,00 px² | 33,94 px |
| **Percentil 25% ($p_{25}$)** | 44,60 px | 49,09 px | 2.250,56 px² | 47,44 px |
| **Percentil 75% ($p_{75}$)** | 75,60 px | 72,73 px | 5.340,64 px² | 73,08 px |
| **Percentil 95% ($p_{95}$)** | 111,82 px | 102,00 px | 9.771,98 px² | 98,85 px |

---

### 2.2. Classe 1: Pólen (`pollen`)
* **Total de Instâncias Anotadas:** 546 boxes

| Métrica Estatística | Largura ($W$) | Altura ($H$) | Área ($W \times H$) | Lado Equivalente ($\sqrt{\text{Área}}$) |
| :--- | :---: | :---: | :---: | :---: |
| **Menor (Mínimo)** | **11,82 px** | **11,82 px** | **192,00 px²** | **13,86 px** |
| **Maior (Máximo)** | **46,80 px** | **47,00 px** | **2.047,98 px²** | **45,25 px** |
| **Média ($\mu$)** | **24,71 px** | **27,98 px** | **702,80 px²** | **26,15 px** |
| **Desvio Padrão ($\sigma$)** | 4,85 px | 5,51 px | 269,73 px² | 5,03 px |
| **Mediana ($p_{50}$)** | 24,55 px | 27,62 px | 681,96 px² | 26,11 px |
| **Percentil 5% ($p_5$)** | 17,00 px | 19,09 px | 337,92 px² | 18,38 px |
| **Percentil 25% ($p_{25}$)** | 21,82 px | 24,00 px | 512,00 px² | 22,63 px |
| **Percentil 75% ($p_{75}$)** | 28,00 px | 32,00 px | 864,00 px² | 29,39 px |
| **Percentil 95% ($p_{95}$)** | 33,00 px | 37,00 px | 1.189,44 px² | 34,49 px |

---

## 3. Avaliação Rigorosa da Afirmação Biométrico-Dimensional

### Texto da Afirmação Avaliada:
> *"Por se tratar de um micro-atributo anatômico cujas dimensões na imagem comumente variam entre 8 × 8 e 20 × 20 pixels"*

### Veredito: **FALSA (Empiricamente Incorreta)**

A afirmação subestima expressivamente as dimensões reais das cargas polínicas registradas no sensor da bancada experimental em resolução de $720 \times 720$.

#### 🔬 Evidências Empíricas Extraídas do Dataset:

1. **Inexistência de instâncias $< 8$ pixels ($0{,}00\%$):**
   * O valor mínimo absoluto observado no dataset inteiro é de **$11{,}82 \times 11{,}82$ pixels**.
   * Não há nenhuma ocorrência de pólen com largura ou altura inferior a $8$ pixels.

2. **Apenas 2,93% das boxes estão contidas na faixa $8 \times 8$ a $20 \times 20$ pixels:**
   * Das 546 instâncias anotadas, somente **16 instâncias** possuem simultaneamente largura $\le 20$ px e altura $\le 20$ px.
   * Se avaliado pelo Lado Equivalente ($\sqrt{\text{Área}}$), apenas **7,51%** (41 de 546) situam-se no intervalo $[8, 20]$ pixels.

3. **97,07% das instâncias de pólen ultrapassam o limite de 20 pixels:**
   * Em **530 de 546 instâncias**, a largura ou a altura (ou ambas) ultrapassam 20 pixels.
   * Em **83,52%** das instâncias (456 boxes), **ambas as dimensões ($W$ e $H$) superam concomitantemente 20 pixels**.

---

## 4. Distribuição de Frequência das Dimensões do Pólen ($720 \times 720$)

### 4.1. Largura ($W$) por Faixas:
* $[0 - 8\text{ px}]$: **0 boxes** ($0{,}00\%$)
* $[8 - 12\text{ px}]$: **1 box** ($0{,}18\%$)
* $[12 - 16\text{ px}]$: **21 boxes** ($3{,}85\%$)
* $[16 - 20\text{ px}]$: **54 boxes** ($9{,}89\%$)
* **$[20 - 25\text{ px}]$: 227 boxes ($41{,}58\%$)** $\leftarrow$ Moda / Pico de Densidade
* **$[25 - 30\text{ px}]$: 156 boxes ($28{,}57\%$)**
* $[30 - 50\text{ px}]$: **87 boxes** ($15{,}93\%$)

> **Conclusão para Largura:** **70,15%** de todo o pólen possui largura concentrada estritamente entre **$20$ e $30$ pixels**.

### 4.2. Altura ($H$) por Faixas:
* $[0 - 8\text{ px}]$: **0 boxes** ($0{,}00\%$)
* $[8 - 12\text{ px}]$: **1 box** ($0{,}18\%$)
* $[12 - 16\text{ px}]$: **5 boxes** ($0{,}92\%$)
* $[16 - 20\text{ px}]$: **24 boxes** ($4{,}40\%$)
* **$[20 - 25\text{ px}]$: 146 boxes ($26{,}74\%$)**
* **$[25 - 30\text{ px}]$: 158 boxes ($28{,}94\%$)** $\leftarrow$ Moda / Pico de Densidade
* **$[30 - 50\text{ px}]$: 212 boxes ($38{,}83\%$)**

> **Conclusão para Altura:** **94,51%** de todo o pólen possui altura concentrada entre **$20$ e $50$ pixels**.

### 4.3. Lado Equivalente ($\sqrt{\text{Área}}$) por Faixas:
* $[0 - 8\text{ px}]$: **0 boxes** ($0{,}00\%$)
* $[8 - 16\text{ px}]$: **8 boxes** ($1{,}47\%$)
* $[16 - 20\text{ px}]$: **33 boxes** ($6{,}04\%$)
* **$[20 - 25\text{ px}]$: 186 boxes ($34{,}07\%$)**
* **$[25 - 30\text{ px}]$: 218 boxes ($39{,}93\%$)**
* **$[30 - 50\text{ px}]$: 101 boxes ($18{,}50\%$)**

---

## 5. Implicações Arquiteturais e Recomendação para a Dissertação

### 5.1. Origem Provável do Equívoco dos "8 × 8 pixels"
A faixa de $8 \times 8$ px frequentemente surge na literatura de detecção por confusão entre:
1. **O stride do mapa de características P3 (stride 8):** Uma célula de grade no estágio P3 de uma rede com entrada $720 \times 720$ possui amostragem a cada $8 \times 8$ pixels da imagem nativa ($90 \times 90$ células).
2. **Resoluções reamostradas muito baixas:** Se a imagem de $720 \times 720$ fosse reduzida para $240 \times 240$ ou $320 \times 320$, o pólen decairia para a faixa de $8 \times 8$ a $12 \times 12$ pixels.
3. No entanto, no recorte ROI nativo ($720 \times 720$) empregado na dissertação, a escala de representação visual é mais rica e as cargas polínicas são substancialmente maiores que $8 \times 8$.

### 5.2. Sugestão Formal de Redação para a Seção Metodológica

Recomenda-se ajustar o texto para refletir a distribuição estatística exata apurada no Dataset v20:

> *"Por se tratar de um micro-atributo anatômico cujas dimensões na imagem comumente variam entre **$20 \times 20$ e $35 \times 35$ pixels** — com média observada de $24{,}7 \times 28{,}0$ pixels e lado equivalente médio ($\sqrt{\text{Área}}$) de $26{,}1$ pixels na janela de interesse de $720 \times 720$ —, sua detecção impõe desafios severos de resolução espacial e preservação de gradientes finos no extrator de características..."*
