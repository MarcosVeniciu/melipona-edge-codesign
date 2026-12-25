# Busca e Otimização de Escalas para YOLO26 Customizado (P3-Only)

Este módulo automatiza a busca de hiperparâmetros de arquitetura (*scales*: `depth`, `width`, `max_channels`) para uma versão customizada do **YOLO26** podada para alvos pequenos (abelhas *Melipona*), removendo as escalas P4 (stride 16) e P5 (stride 32) e mantendo exclusivamente a escala P3 (stride 8).

Cada arquitetura avaliada é treinada, quantizada para **TensorRT INT8** com calibração pós-treinamento (PTQ) e avaliada rigorosamente em $720 \times 720$. Ao final de todos os trials, os **TOP-3** melhores modelos têm seus relatórios completos de inferência e matrizes de confusão gerados em PDF.

---

## 📐 Grafo Arquitetural P3-Only (`yolo26_custom_p3.yaml`)

```text
Input: 720 x 720 x 3
  │
  ▼
[Conv P1 / Stride 2] (360 x 360)
  │
  ▼
[Conv P2 / Stride 4] + [C3k2] (180 x 180)
  │
  ▼
[Conv P3 / Stride 8] + [C3k2] (90 x 90)
  │
  ▼
[SPPF] (Pirâmide de Contexto Espacial)
  │
  ▼
[C3k2 Head de Refinamento P3]
  │
  ▼
[Detect Layer (Single-Scale / Stride 8)] ──► Bounding Boxes (End-to-End)
```

---

## 🎯 Espaço de Busca Discreto (100 Combinações)

O Optuna explora um espaço estritamente discreto com amostragem bayesiana (TPE) ou varredura completa:

* **Depth (`depth_multiple`):** `[0.15, 0.20, 0.25, 0.33, 0.50]` (5 opções)
* **Width (`width_multiple`):** `[0.10, 0.125, 0.15, 0.20, 0.25]` (5 opções)
* **Max Channels:** `[256, 384, 512, 1024]` (4 opções)
* **Total:** $5 \times 5 \times 4 = 100$ combinações únicas.
* **Trial 0 (Baseline Enqueued):** `depth=0.50`, `width=0.25`, `max_channels=1024` (escala original nano para isolar o ganho do grafo P3).

---

## ⚖️ Estratégia de Duplo Critério (Dual-Ranking)

Para garantir tanto a **capacidade pura de representação** da arquitetura quanto a sua **fidelidade real de execução em borda**, o pipeline calcula dois scores independentes para cada trial e mantém os TOP-3 modelos em pastas separadas:

### 1. Critério Realista de Borda (`ranking_int8`)
* **Foco:** Avaliação pós-quantização PTQ com calibração em $720 \times 720$ para deploy na NPU Hailo-8 (13 TOPS) ou GPU TensorRT.
* **Linha de Base Empírica de Referência:** Modelo completo YOLO26n INT8 em 640p ($\text{mAP50} = 0.9393$, $\text{mAP50-95} = 0.5772$).
* **Fórmula do Fitness:**
  $$\text{Fitness}_{\text{INT8}} = (0.7 \times \text{mAP50}_{\text{INT8}} + 0.3 \times \text{mAP50-95}_{\text{INT8}}) - 0.005 \times \text{GFLOPs}$$
* **Salvaguarda (*Hard Constraint*):** Se $\text{mAP50}_{\text{INT8}} < 0.950$ em treinos $\ge 10$ épocas, o score é zerado para direcionar o amostrador para longe de modelos subdimensionados.

### 2. Critério Rígido / Arquitetural (`ranking_fp32`)
* **Foco:** Avaliação pura da capacidade do grafo em PyTorch FP32/FP16 em $720 \times 720$, livre de qualquer ruído de quantização.
* **Linha de Base de Referência:** Modelo completo YOLO26n FP32 ($\text{mAP50} = 0.9771$, $\text{mAP50-95} = 0.5949$).
* **Fórmula do Fitness:**
  $$\text{Fitness}_{\text{FP32}} = (0.7 \times \text{mAP50}_{\text{PT}} + 0.3 \times \text{mAP50-95}_{\text{PT}}) - 0.005 \times \text{GFLOPs}$$

---

## 🚀 Como Executar

### 1. Pré-requisitos no Ambiente Virtual

Certifique-se de que as dependências adicionais estão instaladas no `.venv`:

```bash
.venv/bin/pip install optuna tensorrt
```

### 2. Execução Padrão Concorrente (100 Trials / 2 Workers na RTX 5090)

```bash
.venv/bin/python src/custom_model_search/search_scales_optuna.py \
    --dataset dataset_v17.yaml \
    --n-trials 100 \
    --n-jobs 2 \
    --epochs 50 \
    --batch 32 \
    --imgsz 720 \
    --lambda-flops 0.005 \
    --min-map50 0.950 \
    --top-k 3
```

---

## 📂 Estrutura de Diretórios e Arquivos Gerados

Ao executar o estudo, os resultados são organizados com timestamp dentro de `experimentos/custom_p3_optuna/`:

```text
melipona-tracking/
├── src/
│   └── custom_model_search/
│       ├── __init__.py
│       ├── README.md                      # Esta documentação
│       ├── yolo26_custom_p3.yaml          # Template da arquitetura P3-Only
│       ├── model_utils.py                 # Injeção de escalas, GFLOPs e carregamento de pesos
│       ├── export_and_eval.py             # Exportação TensorRT INT8 e validação
│       ├── csv_logger.py                  # Gravação síncrona thread-safe de métricas
│       └── search_scales_optuna.py        # Orquestrador Optuna e DualRankingManager
│
└── experimentos/
    └── custom_p3_optuna/
        └── 2026-08-28-H01-M00/            # Pasta do experimento (timestamp)
            ├── optuna_study.db            # Banco SQLite (permite retomar o estudo e n_jobs > 1)
            ├── search_config.yaml         # Configuração completa da busca e hiperparâmetros fixos
            ├── best_scales.yaml           # Melhores escalas encontradas pelo Optuna
            ├── trials_summary.csv         # Tabela síncrona com todos os 100 trials
            │
            ├── top_models/                # Persistência separada dos dois rankings
            │   │
            │   ├── ranking_int8/          # TOP-3 modelos pelo critério realista de borda (INT8)
            │   │   ├── trial_002/
            │   │   │   ├── best.pt
            │   │   │   ├── best_int8.engine
            │   │   │   ├── model_config.yaml
            │   │   │   └── teste_inferencia_.../
            │   │   │       ├── relatorio_metricas.pdf
            │   │   │       └── ...
            │   │   ├── trial_017/
            │   │   └── trial_068/
            │   │
            │   └── ranking_fp32/          # TOP-3 modelos pelo critério rígido arquitetural (FP32)
            │       ├── trial_002/
            │       ├── trial_018/
            │       └── trial_024/
            │
            └── trials_temp/               # Diretório temporário (limpo automaticamente pós-trial)
```

---

## 📊 Colunas do Arquivo `trials_summary.csv`

| Coluna | Descrição |
|---|---|
| `trial_id` | Identificador sequencial do trial no Optuna |
| `depth` | Fator multiplicador de profundidade das camadas C3k2 |
| `width` | Fator multiplicador de canais convolucionais |
| `max_channels` | Limite máximo de canais suportados na rede |
| `params` | Contagem total de parâmetros do modelo compilado |
| `gflops` | GFLOPs teóricos calculados em resolução $720 \times 720$ |
| `precision_pt` | Precisão obtida no checkpoint PyTorch (validação FP32/FP16) |
| `recall_pt` | Recall obtido no checkpoint PyTorch |
| `map50_pt` | mAP na IoU 0.50 no modelo PyTorch |
| `map50_95_pt` | mAP50-95 no modelo PyTorch |
| `precision_int8` | Precisão pós-quantização no engine TensorRT INT8 |
| `recall_int8` | Recall pós-quantização no engine TensorRT INT8 |
| `map50_int8` | mAP50 pós-quantização em INT8 |
| `map50_95_int8` | mAP50-95 pós-quantização em INT8 |
| `fitness_fp32` | **Score pelo Critério Rígido Arquitetural (FP32)** |
| `fitness_int8` | **Score pelo Critério Realista de Borda (INT8)** |
| `fitness_score` | Score principal usado para orientar o amostrador do Optuna |
| `train_time_sec` | Tempo total de execução do trial em segundos |
| `status` | `SUCCESS` ou `FAILED` |
| `error_msg` | Descrição do erro caso o trial falhe |

---

## ⚙️ Argumentos de Linha de Comando

| Argumento | Tipo | Padrão | Descrição |
|---|---|---|---|
| `--dataset` | `str` | `dataset_v17.yaml` | Arquivo do dataset em `Datasets/criados/` |
| `--hyperparams` | `str` | `.../best_hyperparameters.yaml` | Caminho do YAML com hiperparâmetros fixos |
| `--n-trials` | `int` | `100` | Número total de trials a executar |
| `--n-jobs` | `int` | `2` | Concorrência de workers no Optuna (paralelismo) |
| `--epochs` | `int` | `50` | Épocas de treinamento por trial |
| `--patience` | `int` | `10` | Early stopping patience |
| `--batch` | `int` | `32` | Tamanho do batch de treinamento |
| `--imgsz` | `int` | `720` | Resolução da imagem de entrada |
| `--lambda-flops` | `float` | `0.005` | Peso de penalidade dos GFLOPs no fitness |
| `--min-map50` | `float` | `0.950` | Piso mínimo rígido de mAP50 INT8 para aceitação |
| `--top-k` | `int` | `3` | Quantidade de modelos para preservar por ranking |
| `--device` | `str` | `0` | ID da GPU (ex: `0`) ou `cpu` |
| `--no-warmstart` | `flag` | `False` | Desativa o carregamento de pesos pré-treinados do `yolo26n.pt` |

