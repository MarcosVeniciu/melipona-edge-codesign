# Documentação Técnica e Fundamentação Científica: Avaliação MOTA para Modelos HEF (Hailo-8L NPU na Raspberry Pi 5)

## 📌 Resumo Executivo e Motivação Científica

No monitoramento bioacústico e visual automatizado de polinizadores (como as abelhas sem ferrão da tribo *Meliponini*), a inferência em tempo real e a precisão do rastreamento multi-objetos (MOT - *Multi-Object Tracking*) são requisitos indispensáveis para contagem populacional e análise comportamental nas entradas das colmeias.

Dispositivos de computação de borda (*Edge Computing*), especificamente o **Raspberry Pi 5** acoplado ao coprocessador neural de alta eficiência energética **Hailo-8L NPU** (capaz de atingir até 13 TOPS), exigem a compilação do modelo de visão computacional em formato proprietário binário **`.hef`** (*Hailo Executable Format*).

Diferente de ambientes de servidor com GPUs NVIDIA (onde PyTorch/TensorRT dispõem de APIs nativas para avaliação contínua de tracking), o ecossistema Hailo opera exclusivamente na camada de inferência bruta de tensores. Não há suporte nativo para rastreamento espacial, recomposição de fatias de imagem de alta resolução (SAHI - *Slicing Aided Hyper Inference*) ou computação de métricas MOTA (*Multiple Object Tracking Accuracy*).

Esta documentação descreve a arquitetura matemática, computacional e os padrões de projeto implementados no sistema **melipona-tracking** para realizar a avaliação MOTA estrita e reprodutível de modelos `.hef`.

---

## 🏗️ Arquitetura do Pipeline Computacional

```mermaid
graph TD
    A["Vídeo de Entrada (.mp4 / Cenas)"] --> B["Fatiamento SAHI (SlicedFrameDataset)"]
    B --> C["Gerenciador de Lote Fixo (HailoBatchRunner)"]
    C -->|"Lote Residual (K < B)"| D["Injeção de Zero-Padding Tensor (B, H, W, 3)"]
    C -->|"Lote Cheio (K = B)"| E["Passagem Direta ao Hailo NPU"]
    D --> F["Processamento em NPU Hailo-8L (InferVStreams)"]
    E --> F
    F --> G["Saídas Brutas da NPU"]
    G --> H["Truncamento de Saídas de Pads (Remoção 0...K-1)"]
    H --> I["Recomposição de Coordenadas Globais"]
    I --> J["NMS Intra-Frame (aplicar_nms_frame)"]
    J --> K["Algoritmo Tracker (ByteTrack / Norfair)"]
    K --> L["Cálculo de Métricas MOTA (eval_metrics_calculator.py)"]
    K --> M["Visualização Anotada (--save-video)"]
    L --> N["Exportação Consolidada (CSV e Telemetria)"]
```

---

## 🧮 Formalização Matemática e Truncamento de Lotes

### 1. Injeção em Lote Fixo e Zero-Padding no Coprocessador Hailo

Os modelos `.hef` compilados para a NPU Hailo-8L possuem dimensões de entrada estáticas definidas durante o processo de quantização e compilação no *Hailo Dataflow Compiler*. A dimensão de batch $B$ do tensor de entrada é imutável em tempo de execução:

$$\text{Input Tensor Shape} = (B, H, W, C), \quad \text{onde } H=640, W=640, C=3$$

Quando o dataset de fatias gerado pelo SAHI processa um conjunto de fatias $N_{\text{slices}}$, o último lote residual frequentemente contém $K$ imagens, tal que $1 \le K < B$. Para evitar falhas de alocação de memória no driver da NPU, aplica-se preenchimento nulo (*Zero-Padding*):

$$\mathbf{X}_{\text{batch}} = \begin{bmatrix} \mathbf{I}_1 \\ \mathbf{I}_2 \\ \vdots \\ \mathbf{I}_K \\ \mathbf{0}_{1} \\ \vdots \\ \mathbf{0}_{B-K} \end{bmatrix} \in \mathbb{R}^{B \times 640 \times 640 \times 3}$$

Onde $\mathbf{0}_{j}$ representa uma matriz nula uint8 $640 \times 640 \times 3$. Após o encaminhamento do tensor pela chamada `InferVStreams`, a resposta bruta $\hat{\mathbf{Y}}$ é filtrada truncando os últimos $B-K$ elementos:

$$\hat{\mathbf{Y}}_{\text{válido}} = \left\{ \hat{y}_i \Big| i \in [0, K-1] \right\}$$

---

### 2. Recomposição de Coordenadas Globais

Cada fatia $s$ produz caixas delimitadoras locais $b_{\text{local}} = [x_1, y_1, x_2, y_2]$ relativas a $(640 \times 640)$. Sabendo o deslocamento espacial da fatia $(x_{\text{offset}}, y_{\text{offset}})$, a projeção global na resolução nativa do vídeo é formalizada por:

$$\begin{aligned}
X_{1, \text{global}} &= x_{1, \text{local}} + x_{\text{offset}} \\
Y_{1, \text{global}} &= y_{1, \text{local}} + y_{\text{offset}} \\
X_{2, \text{global}} &= x_{2, \text{local}} + x_{\text{offset}} \\
Y_{2, \text{global}} &= y_{2, \text{local}} + y_{\text{offset}}
\end{aligned}$$

---

### 3. Métricas de Rastreamento (MOTA, IDF1, IDSW)

A métrica **MOTA** (*Multiple Object Tracking Accuracy*) avalia o desempenho global do sistema integrando erros de detecção e manutenção de identidade:

$$\text{MOTA} = 1 - \frac{\sum_{t=1}^{N_{\text{frames}}} (\text{FN}_t + \text{FP}_t + \text{IDSW}_t)}{\sum_{t=1}^{N_{\text{frames}}} \text{GT}_t}$$

Onde:
- $\text{FN}_t$: Falsos Negativos (alvos reais não detectados no frame $t$).
- $\text{FP}_t$: Falsos Positivos (detecções espúrias sem Ground Truth no frame $t$).
- $\text{IDSW}_t$: Trocas de Identidade (*ID Switches*), ocorrendo quando um rastro atribuído ao indivíduo $i$ muda incorretamente para $j$ no frame $t$.
- $\text{GT}_t$: Quantidade total de alvos reais presentes no frame $t$.

A métrica **IDF1** mede a consistência de identificação contínua como a média harmônica entre Precisão de Identificação ($\text{IDP}$) e Revocação de Identificação ($\text{IDR}$):

$$\text{IDF1} = \frac{2 \cdot \text{IDTP}}{2 \cdot \text{IDTP} + \text{IDFP} + \text{IDFN}}$$

---

### 4. Telemetria de Desempenho e Throughput ($\text{FPS}$)

O sistema calcula duas métricas de velocidade independentes para análise de gargalo computacional:

#### A. Throughput de Inferência Pura da NPU ($\text{FPS}_{\text{NPU Ideal}}$)
Mede a capacidade máxima de processamento de fatias pela NPU Hailo-8L isolando o tempo de I/O de disco e pós-processamento CPU:

$$\text{FPS}_{\text{NPU Ideal}} = \frac{N_{\text{slices}}}{\sum_{i=1}^{M} \Delta t_{\text{NPU Forward, } i}}$$

#### B. Taxa de Quadros de Ponta a Ponta ($\text{FPS}_{\text{End-to-End}}$)
Mede o throughput real do vídeo completo considerando a leitura do arquivo `.mp4`, fatiamento SAHI, NPU Forward, NMS, associação ByteTrack/Norfair e escrita em disco:

$$\text{FPS}_{\text{End-to-End}} = \frac{N_{\text{frames}}}{T_{\text{Pipeline Total}}}$$

---

## 📁 Organização de Módulos e Reprodutibilidade

| Módulo / Arquivo | Função no Sistema |
| :--- | :--- |
| [`src/utils/eval_metrics_calculator.py`](file:///home/pi5/melipona-tracking/src/utils/eval_metrics_calculator.py) | Calculadora centralizada de métricas COCO (IoU, Precision, Recall, F1, AP50, AP50-95) em NumPy puro sem PyTorch/GPU. |
| [`src/mota_eval/avaliar_mota_hef.py`](file:///home/pi5/melipona-tracking/src/mota_eval/avaliar_mota_hef.py) | Entrypoint CLI para avaliação MOTA em modelos `.hef` na Raspberry Pi 5 com suporte a batching com zero-padding e `--save-video`. |
| [`src/inferencia/eval_metrics_calculator.py`](file:///home/pi5/melipona-tracking/src/inferencia/eval_metrics_calculator.py) | Alias de compatibilidade para código legado que re-exporta as funções de `src.utils`. |
| [`tests/test_avaliar_mota_hef.py`](file:///home/pi5/melipona-tracking/tests/test_avaliar_mota_hef.py) | Suíte de testes unitários com mocks validando a lógica de zero-padding e execução de inferência NPU em lote. |

---

## 🚀 Guia de Execução no Raspberry Pi 5 e Solução de Problemas

### 1. Ambiente Virtual Padronizado (`.venv_raspberry`)
Para evitar conflitos com as dependências do sistema e do SDK Hailo, utilize o ambiente padronizado **`.venv_raspberry`** criado a partir de [requirements_raspberry.txt](file:///home/pi5/melipona-tracking/requirements_raspberry.txt):

```bash
# Ativação do ambiente no Raspberry Pi 5:
source .venv_raspberry/bin/activate
```

### 2. Documentação Complementar
- 📖 [Guia de Configuração do Ambiente Hailo-8/8L na Raspberry Pi 5](config_ambiente_hailo_raspberry.md)
- 🛠️ [Solução de Incompatibilidade HailoRT NPU e NumPy 2.x](solucao_compatibilidade_hailo_numpy.md)

---

## ⚡ Exemplo de Comando para Replicação Acadêmica

```bash
source .venv_raspberry/bin/activate
python src/mota_eval/avaliar_mota_hef.py \
  --model-path "Modelos/hef_models/yolo26n.hef" \
  --tracker-config "mota_videos/marco/validation/30FPS/tracker_30FPS_marco.yaml" \
  --test-dir "mota_videos/marco/test/30FPS" \
  --batch 4 \
  --output-dir "./resultados_mota_hef" \
  --save-video
```
