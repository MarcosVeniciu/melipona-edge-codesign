---
project: "melipona-tracking"
branch: "feature/post-training-inference"
version: "1.1.0"
date: "2026-07-25"
status: "Active"
type: "docs"
tags:
  - "documentacao"
  - "inferencia"
  - "validacao"
---
# Módulo de Avaliação de Validação e Auditoria (`src/inferencia`)

Este módulo é responsável pela **avaliação de precisão e auditoria de modelos YOLO (PyTorch `.pt`, TensorRT `.engine` e Hailo-8L NPU `.hef`)** sobre o dataset de validação. O módulo calcula as métricas oficiais de detecção ($Precision$, $Recall$, $F1\text{-}Score$, $AP_{50}$, $AP_{50-95}$) globais e detalhadas por classe (*bee*, *pollen*), permitindo a comparação em lote automatizada por meio de baterias de testes em YAML e auditoria científica caixa-a-caixa (TP, FP-Loc, FP-Cls, FP-BG, FN).

---

## 📌 Estrutura do Pacote

```text
src/inferencia/
├── avaliar_modelo_validacao.py      # Entrypoint principal de avaliação para GPU NVIDIA (.pt / .engine)
├── avaliar_modelo_validacao_hef.py  # Entrypoint de avaliação para aceleradores Hailo-8L NPU (.hef)
├── inferir.py                        # Entrypoint de auditoria científica detalhada caixa-a-caixa (conf=0.001)
├── bateria_gpu.yaml                 # Configuração de bateria granular de testes para GPU NVIDIA
├── bateria_hef.yaml                 # Configuração de bateria granular de testes para Hailo-8L NPU
└── README.md                        # Documentação técnica do módulo
```

---

## 💻 Scripts Principais de Avaliação (Entrypoints)

O pacote dispõe de três scripts de execução principal adaptados para diferentes objetivos e arquiteturas de hardware:

1. **`avaliar_modelo_validacao.py`**: Voltado para GPUs NVIDIA (processando modelos PyTorch `.pt` e modelos otimizados via TensorRT `.engine`), extraindo métricas de validação com o Ultralytics `model.val()`.
2. **`avaliar_modelo_validacao_hef.py`**: Voltado para a Raspberry Pi 5 equipada com acelerador Hailo-8L NPU (processando arquivos compilados `.hef`), executando pós-processamento e cálculo manual COCO.
3. **`inferir.py`**: Executa auditoria em baixíssimo limiar de confiança (`conf=0.001`), comparando predição por predição contra o Ground Truth e classificando tipos de erro em planilha CSV.

### Fluxo de Execução dos Scripts de Validação:
1. **Download Global do Dataset (Opt-in via YAML ou CLI):** Se configurado `download_dataset` (ex: `dataset_v15`), o pipeline baixa do Google Drive e prepara em `Datasets/em_treino/data.yaml` antes do início dos testes.
2. **Leitura da Configuração:** Carrega os parâmetros de validação (`device`, `batch_size`, `imgsz`, `conf_thres`).
3. **Execução da Inferência no Dataset de Validação:** Processa o conjunto de validação na GPU ou Hailo NPU.
4. **Cálculo de Métricas:** Extrai $Precision$, $Recall$, $F1\text{-}Score$, $AP_{50}$ e $AP_{50-95}$ para o agregado ("TODAS") e por classe individual (*bee*, *pollen*).
5. **Geração de Relatórios:** Salva o CSV individual do teste, o `README.md` explicativo e a planilha de consolidação da bateria `resultado_consolidado_bateria.csv`.

---

## 🔄 Fluxo de Processamento e Auditoria

Para entender como a auditoria detalhada (`inferir.py`) cruza cada predição contra o Ground Truth:

```mermaid
sequenceDiagram
    participant User as CLI/Usuário
    participant CLI as src/inferencia/inferir.py
    participant YOLO as Ultralytics YOLO
    participant Parser as LabelParser
    participant Auditor as PredictionAuditor
    participant CSV as CSV Writer

    User->>CLI: Executa (com ou sem --download-dataset)
    opt Opt-In Download
        CLI->>CLI: Invoca preparar_dataset() e força data = Datasets/em_treino/data.yaml
    end
    CLI->>YOLO: Carrega modelo (.pt)
    CLI->>YOLO: model.val() (salva gráficos temporariamente)
    YOLO-->>CLI: Gráficos gerados
    CLI->>CLI: Move gráficos para subpasta /metricas
    CLI->>YOLO: model.predict(conf=0.001) nas imagens de val
    YOLO-->>CLI: Lista de objetos Results
    CLI->>Parser: Carrega Ground Truth (.txt) da pasta de labels
    Parser-->>CLI: Lista de DTOs GroundTruthBox
    CLI->>Auditor: auditor.auditar(predictions, ground_truths)
    Note over Auditor: Calcula IoU Matrix<br/>Executa Greedy Matching<br/>Classifica Erros (TP, FP-Loc, FP-Cls, FP-BG, FN)
    Auditor-->>CLI: Lista de DTOs AuditoriaRow
    CLI->>CSV: Escreve auditoria_previsoes.csv
    CSV-->>User: Pasta de teste de inferência criada com sucesso
```

---

## ⚙️ Argumentos da CLI

| Argumento | Tipo | Obrigatório | Padrão | Descrição |
| :--- | :---: | :---: | :---: | :--- |
| `--bateria-yaml` | `str` | Não* | `None` | Caminho do arquivo YAML contendo a bateria de testes a ser executada em lote. |
| `--model_path`, `-m` | `str` | Não* | `None` | Caminho completo para os pesos do modelo (`.pt`, `.engine` ou `.hef`). |
| `--data` | `str` | Não | `Datasets/em_treino/data.yaml` | Caminho do arquivo `data.yaml` do dataset de validação. |
| `--download-dataset` | `str` | Não | `None` | Nome do dataset registrado em `Datasets/criados/` (ex: `dataset_v15`) para baixar e preparar automaticamente. |
| `--output_csv` | `str` | Não | `None` | Caminho do arquivo CSV de saída (Padrão: subpasta temporal sob `resultados_avaliacao/validacao`). |
| `--device` | `str` | Não | `0` / `hailo` | Dispositivo para inferência (`0`, `cuda:0`, `cpu` ou `hailo`). |
| `--batch_size` | `int` | Não | `1` | Tamanho do batch de validação (Padrão: `1`). |
| `--imgsz` | `int` | Não | `640` | Resolução da imagem de entrada do modelo (Padrão: `640`). |
| `--conf_thres` | `float` | Não | `0.25` | Limiar de confiança para filtragem das detecções (Padrão: `0.25`). |

> *\*Nota: É necessário fornecer a combinação de parâmetros via CLI (ex: `--model_path`) OU o argumento `--bateria-yaml`.*

---

## 📝 Modos de Uso

### Modo 1: Bateria Granular Automatizada (`--bateria-yaml`) [Recomendado]

Permite definir múltiplos experimentos em um único arquivo YAML (ex: `src/inferencia/bateria_gpu.yaml` ou `src/inferencia/bateria_hef.yaml`):

#### Exemplo YAML para GPU NVIDIA (`bateria_gpu.yaml`):
```yaml
output_dir: "./resultados_avaliacao/validacao"
download_dataset: "dataset_v15"
device: "0"
batch_size: 1
imgsz: 640
conf_thres: 0.25

testes:
  - nome: "teste_precisao_yolo11n_fp32"
    model_path: "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo11n/treino_normal/2026-07-18-H15-M27/weights/engine_models/best_fp32.engine"
    data: "/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml"
    batch_size: 1
    conf_thres: 0.25

  - nome: "teste_precisao_yolo26n_int8"
    model_path: "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo26n/treino_normal/2026-07-18-H12-M59/weights/engine_models/best_int8.engine"
    data: "/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml"
    batch_size: 1
    conf_thres: 0.25
```

#### Exemplo YAML para Hailo NPU / RPi 5 (`bateria_hef.yaml`):
```yaml
output_dir: "./resultados_avaliacao/validacao_hef"
download_dataset: "dataset_v15"
device: "hailo"
batch_size: 1
conf_thres: 0.25
imgsz: 640

testes:
  - nome: "teste_hef_b1_n1"
    model_path: "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo26n/treino_normal/2026-07-18-H12-M59/weights/hef_model/yolo26n_batch1_nivel_1.hef"
    data: "/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml"
    batch_size: 1
    conf_thres: 0.25

  - nome: "teste_hef_b1_n3"
    model_path: "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo26n/treino_normal/2026-07-18-H12-M59/weights/hef_model/yolo26n_batch1_nivel_3.hef"
    data: "/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml"
    batch_size: 1
    conf_thres: 0.25
```

Execução em lote com comando único:

```bash
# Para GPU NVIDIA (.pt / .engine):
source .venv_mota/bin/activate
python src/inferencia/avaliar_modelo_validacao.py --bateria-yaml src/inferencia/bateria_gpu.yaml

# Para Raspberry Pi 5 / Hailo-8L NPU (.hef):
source .venv_raspberry/bin/activate
python src/inferencia/avaliar_modelo_validacao_hef.py --bateria-yaml src/inferencia/bateria_hef.yaml
```

> [!TIP]
> No Raspberry Pi 5, utilize sempre o ambiente isolado **`.venv_raspberry`** (criado via `requirements_raspberry.txt`). Veja a documentação técnica em [docs/mota_hef/config_ambiente_hailo_raspberry.md](file:///home/pi5/melipona-tracking/docs/mota_hef/config_ambiente_hailo_raspberry.md).

---

### Modo 2: Execução Individual Direta (CLI)

#### 1. Avaliação de Métricas por Modelo GPU (`avaliar_modelo_validacao.py`)
Para avaliar um modelo individualmente no dataset de validação e exportar métricas (`Precision`, `Recall`, `F1-Score`, `AP50`, `AP50-95`):
```bash
python src/inferencia/avaliar_modelo_validacao.py --model_path "caminho/para/pesos.pt" --conf_thres 0.25
```

#### 2. Avaliação de Modelos .hef no Raspberry Pi / Hailo NPU (`avaliar_modelo_validacao_hef.py`)
Por padrão, o script utiliza o dataset de validação em `Datasets/em_treino/data.yaml`:
```bash
python src/inferencia/avaliar_modelo_validacao_hef.py --model_path "modelos/yolo26n.hef" --conf_thres 0.25
```

Caso deseje **baixar e preparar automaticamente outro dataset** (ex: `dataset_v15`):
```bash
python src/inferencia/avaliar_modelo_validacao_hef.py --model_path "modelos/yolo26n.hef" --download-dataset "dataset_v15"
```

#### 3. Auditoria Detalhada Caixa-a-Caixa (`inferir.py`)
Para executar a auditoria de inferência localmente caixa-a-caixa:
```bash
python src/inferencia/inferir.py --weights "caminho/para/pesos.pt"
```

---

## 📁 Estrutura da Árvore de Diretórios de Saída

Ao executar a avaliação (em lote via `--bateria-yaml` ou individualmente), os resultados são organizados no padrão `{output_dir}/{timestamp}/{nome}/`:

```text
resultados_avaliacao/validacao/                   # Pasta base {output_dir}
└── 2026-07-25_00h45/                             # Pasta do {timestamp} da execução
    ├── teste_precisao_yolo11n_fp32/              # Pasta individual do teste {nome}
    │   ├── metricas_modelos_validacao.csv        # Tabela CSV individual com métricas do teste 1
    │   └── README.md                             # Relatório Markdown individual detalhado
    │
    ├── teste_precisao_yolo26n_int8/              # Pasta individual do teste 2 {nome}
    │   ├── metricas_modelos_validacao.csv        # Tabela CSV individual com métricas do teste 2
    │   └── README.md                             # Relatório Markdown individual detalhado
    │
    └── resultado_consolidado_bateria.csv         # 📊 Relatório CSV Mestre unificando todos os testes da bateria
```

---

## 🧠 Decisões de Design & Trade-offs

* **Decisão:** Realizar o cálculo de IoU em coordenadas normalizadas (intervalo $[0, 1]$).
* **Motivo:** O YOLO exporta predições via `result.boxes.xywhn` e rótulos reais são guardados como porcentagens normalizadas. Fazer os cálculos no mesmo espaço de representação evita conversões de pixel e elimina erros de arredondamento.
* **Trade-off:** Os valores de coordenadas no CSV de auditoria estarão em proporção normalizada $[0.0, 1.0]$. A conversão para pixels para plotagem posterior deve ser feita pelo script consumidor.

---

## 🧪 Estratégia de Testes

* **Tipo de Teste dominante:** Testes unitários com `pytest` localizados em `tests/test_inferencia.py`.
* **Cenários Críticos:**
  - Garantia de que caixas sem sobreposição tenham IoU igual a zero.
  - Pareamento Guloso: Garantia de que duas predições sobrepondo o mesmo GT resultem em apenas um TP e um Falso Positivo.
  - Medição de tempo e complexidade no teste de performance de pareamento.
* **Estratégia de Mocking:** Lógica e matemática isoladas em funções puras para testar o pareamento e cálculo de IoU sem necessitar de GPU ou carregamento de modelos YOLO pesados.

---

## Related Context

- [[meliponatracking_2026-07-02_post-training-inference-scope]]
- [[meliponatracking_2026-07-02_post-training-inference-artefatos]]
