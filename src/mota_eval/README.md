# Módulo de Avaliação MOTA e Throughput em Batch (`src/mota_eval`)

Este módulo é responsável por **avaliar o desempenho dos rastreadores (ByteTrack, OC-SORT, BoT-SORT, DeepOCSORT, etc.)** e mensurar a **capacidade máxima de throughput da GPU/NPU (FPS ideal)** utilizando inferência em batch desacoplada com SAHI fatiado.

> **Nota sobre a compatibilidade com NumPy 2.x, motmetrics e Labels MOT:** Para manter o ecossistema moderno do BoxMOT e CuPy operando no NumPy 2.x, o módulo `src_mota/mot_evaluator.py` inclui um *polyfill* automático para a função `np.asfarray` (removida no NumPy 2.0.0, mas ainda chamada internamente pela biblioteca `motmetrics`). Além disso, o leitor de Ground Truth (`carregar_gt_dataframe`) agora lê dinamicamente o arquivo `labels.txt` presente na pasta do vídeo para mapear corretamente as classes 1-based do MOT (onde linha 1 = `class_id 1`, linha 2 = `class_id 2`) para os índices 0-based do modelo YOLO (`0: bee`, `1: pollen`), evitando incompatibilidades de classes entre meses/vídeos. Os rastreadores suportados atualmente são: `bytetrack`, `ocsort`, `botsort` e `deepocsort`.


---

## 📌 Estrutura do Pacote

```text
src/mota_eval/
├── avaliar_mota_gpu.py        # Entrypoint principal de avaliação para GPU NVIDIA (.pt / .engine)
├── avaliar_mota_hef.py        # Entrypoint para aceleradores Hailo-8L (.hef) na Raspberry Pi 5
└── src_mota/                  # Módulo Python com os componentes do pipeline
    ├── config.py              # CLI Argument Parser com suporte a --limpeza, --area-entrada e --roi
    ├── telemetry.py           # Coleta de hardware (GPU pynvml, VRAM, CPU cores, RAM)
    ├── dataset.py             # SlicedFrameDataset (Fatiamento SAHI + Suporte a ROI 720x720)
    ├── inference.py           # Engine de inferência em batch e medição estrita de GPU Forward Pass
    ├── tracking.py            # Execução de trackers, anotação de vídeo com HUD e desenho de área
    ├── bee_counter.py         # Contador de fluxo de abelhas (Entrando, Saindo, Incerto) e relatório .md
    ├── mot_evaluator.py       # Cálculo de métricas MOTA/HOTA/IDF1 (com patch NumPy 2.x np.asfarray)
    └── exporter.py            # Exportador do relatório CSV consolidado
```


---

## 💻 Scripts Principais de Avaliação (Entrypoints)

O pacote dispõe de dois scripts principais de execução, adaptados para diferentes arquiteturas de hardware:

1. **`avaliar_mota_gpu.py`**: Voltado para GPUs NVIDIA (processando modelos PyTorch `.pt` e modelos otimizados via TensorRT `.engine`).
2. **`avaliar_mota_hef.py`**: Voltado para a Raspberry Pi 5 equipada com acelerador NPU Hailo-8L (processando arquivos compilados `.hef`).

### Fluxo de Execução dos Scripts:
1. **Coleta de Telemetria:** Registra o hardware em uso (Modelo GPU/NPU, VRAM Total e Pico, CPU Cores, RAM).
2. **Leitura da Configuração:** Carrega o arquivo YAML do tracker configurado via `--tracker-config` (ex: `tracker_configs/marco/30FPS/2026-07-23-H01-M00/bytetrack_30FPS_marco.yaml`), resolvendo dinamicamente o algoritmo (`tracker_name`) e seus hiperparâmetros.
3. **Fatiamento e DataLoader:** Carrega os vídeos do diretório de teste (`--test-dir`), fatia os frames com SAHI e popula o `DataLoader` em batches configurados via `--batch`.
4. **Forward Pass Isolado (GPU/NPU):** Processa os batches no acelerador medindo estritamente o tempo de inferência ($\text{FPS\_GPU\_Ideal} = \frac{\text{Total de Slices}}{\text{Tempo Forward GPU (s)}}$).
5. **Reconstrução Global, NMS e Tracking:** Mapeia detecções de volta para o frame original, aplica NMS inter-fatias e executa a associação do tracker configurado (`bytetrack`, `ocsort`, `botsort`, `deepocsort`).
6. **Gravação e Exportação:** Gera relatórios em CSV consolidado e grava o vídeo anotado (se `--save-video` estiver ativo).

---

## 🔄 Fluxo de Processamento e Medição de Throughput

Para garantir uma avaliação precisa da capacidade do hardware e evitar que etapas de I/O mascarem o desempenho real da GPU/NPU, o pipeline divide a execução nas seguintes etapas:

```mermaid
graph TD
    A["Vídeo MP4"] -->|"Frame a Frame"| B["Fatiamento SAHI"]
    B -->|"Fatias 640x640"| C["DataLoader / Fila de Batches"]
    
    subgraph GPU_Forward [" Medição Estrita: FPS_GPU_Ideal "]
        C -->|"Batch de N Fatias"| D["Torch CUDA / Hailo Synchronize - Start"]
        D --> E["YOLO Predict / TensorRT / Hailo Forward Pass"]
        E --> F["Torch CUDA / Hailo Synchronize - End"]
    end
    
    F -->|"Detecções por Fatia"| G["Remapeamento Coordenadas Globais"]
    G --> H["NMS entre Fatias Overlapped"]
    H --> I["Tracker - ByteTrack / OC-SORT / BoT-SORT / DeepOCSORT"]
    I --> J["Cálculo de Métricas MOTA/HOTA e Vídeo Anotado"]
```

### Detalhamento das Etapas e Separação de Tempos:

1. **Extração & Fatiamento NATIVO (SAHI + DataLoader):**
   - Cada frame do vídeo é recortado em sub-imagens/fatias de $640 \times 640$ pixels em **resolução nativa 1:1**, sem nenhum redimensionamento (*resize*) ou *upscale*. Isso preserva a resolução original e a qualidade dos pequenos objetos (abelhas).
   - As fatias entram na fila do PyTorch `DataLoader` (com `pin_memory=True` e `num_workers=2`) configurado com o tamanho do batch `--batch` (ex: 32, 64, 128).

2. **Inferência Isolada na GPU/NPU (`tempo_forward_gpu_sec`):**
   - O tempo medido para calcular o `fps_gpu_ideal` é estritamente isolado via `torch.cuda.synchronize()` (ou sincronização equivalente no SDK Hailo) antes e depois de cada chamada ao modelo.
   - **Objetivo:** Ignorar o tempo de decodificação OpenCV, fatiamento em CPU, I/O de disco e pós-processamento, mensurando o throughput computacional bruto do acelerador em fatias por segundo ($\text{fatias/s}$).

3. **Reconstrução Global, NMS e Rastreamento:**
   - As caixas detectadas em coordenadas locais das fatias são convertidas de volta para as coordenadas originais do frame completo.
   - É aplicado o Non-Maximum Suppression (NMS) para eliminar detecções duplicadas originadas dos overlaps do SAHI.
   - As detecções consolidadas do frame são enviadas sequencialmente ao *tracker* para atualização das trajetórias e IDs.

4. **Desempenho Ponta a Ponta (`tempo_total_segundos` & `fps_end_to_end`):**
   - Mede o tempo total do pipeline para calcular o `fps_end_to_end` ($\text{FPS\_End\_to\_End} = \frac{\text{Total de Frames do Vídeo}}{\text{Tempo Total (s)}}$), refletindo a taxa real de quadros do vídeo processados por segundo considerando todas as etapas.
   - **Isolamento de Gravação de Vídeo (`save_video`):** A medição de `tempo_total_segundos` e `fps_end_to_end` é capturada **estritamente antes** da gravação do vídeo anotado em disco (`save_video: true`). Isso garante que operações de escrita I/O não corrompam as métricas de tempo da pipeline real.

---

## 🧩 O Uso do SAHI é Obrigatório? (Modo Fatiado vs. Modo Sem SAHI)

O uso do SAHI **NÃO é obrigatório** em todos os cenários. A decisão de utilizá-lo depende da resolução de treinamento do modelo e do compromisso entre detecção de pequenos objetos e taxa de quadros (FPS):

### 1. Quando utilizar o SAHI:
* **Vídeos em Resolução Completa ($1280 \times 720$):** Onde abelhas individuais ocupam áreas reduzidas (ex: $20 \times 20$ pixels) e precisam ser preservadas em resolução 1:1 nativa.
* **Modelos Treinados em Fatias:** Modelos YOLO cujo dataset de treino foi gerado por recorte fatiado $640 \times 640$ sem *resize*.

### 2. Quando NÃO utilizar o SAHI (Inferência Direta / Frame Inteiro):
* **Modelos Treinados no Recorte da Entrada ($720 \times 720$ com `--roi`):** Se o modelo foi treinado diretamente na área de interesse quadrada de $720 \times 720$, recortar esse quadrado com sub-janelas SAHI adiciona sobreposição desnecessária, corta abelhas nas bordas e sobrecarrega o NMS.
* **Modelos Treinados com Resize Full-Frame:** Modelos treinados recebendo o quadro completo redimensionado (ex: $1280 \times 720 \rightarrow 640 \times 640$).
* **Aplicações de Throughput Máximo:** Sem o SAHI, processa-se **1 inferência por frame** em vez de 3 a 6 fatias, multiplicando o `fps_end_to_end` por 3x a 5x (ideal para hardware embarcado como a Raspberry Pi 5 / Hailo-8L).

### 3. Como Desativar o SAHI na Prática:
O `SlicedFrameDataset` calcula a grade de recortes a partir dos parâmetros de dimensão e sobreposição. Para desativar o fatiamento e executar inferência direta de 1 frame completo (ou recorte ROI completo):
* **Para Vídeo Original ($1280 \times 720$):**
  Defina `slice_width: 1280`, `slice_height: 736` (múltiplo de 32 para YOLO), `overlap_width_ratio: 0.0` e `overlap_height_ratio: 0.0`.
* **Para Vídeo com Recorte ROI ($720 \times 720$ via `--roi`):**
  Defina `slice_width: 720` (ou 736), `slice_height: 720` (ou 736), `overlap_width_ratio: 0.0` e `overlap_height_ratio: 0.0`.

#### Exemplo no YAML de Bateria (`bateria_gpu.yaml` ou `bateria_hef.yaml`):
```yaml
# Desativação do SAHI (1 inferência por frame):
slice_width: 1280
slice_height: 736
overlap_width_ratio: 0.0
overlap_height_ratio: 0.0
```

---

## 📊 Métricas de Throughput e Velocidade de Inferência

Os scripts exportam duas métricas complementares de velocidade no CSV:

| Métrica no CSV | Fórmula / Definição | O que Avalia no Artigo Científico |
| :--- | :--- | :--- |
| **`fps_gpu_ideal`** | $\frac{\text{Total de Fatias SAHI}}{\text{Tempo Forward NPU/GPU}}$ | **Capacidade Bruta do Hardware:** Quantas fatias $640 \times 640$ o acelerador NPU/GPU consegue processar por segundo (independente de I/O, CPU e visualização). |
| **`fps_end_to_end`** | $\frac{\text{Total de Frames do Vídeo}}{\text{Tempo Total Pipeline}}$ | **Desempenho Real da Aplicação:** Taxa de quadros inteiros por segundo processados em tempo real na Raspberry Pi 5 / GPU, incluindo fatiamento, inferência e *tracking*. |

---

## ⚙️ Argumentos da CLI

| Argumento | Tipo | Obrigatório | Padrão | Descrição |
| :--- | :---: | :---: | :---: | :--- |
| `--bateria-yaml` | `str` | Não* | `None` | Caminho do YAML contendo a bateria granular de testes (opção simplificada). |
| `--model-path` | `str` | Não* | — | Caminho para o modelo YOLO (`.pt`, `.engine` TensorRT ou `.hef` Hailo). |
| `--tracker-config` | `str` | Não* | — | Caminho exato do arquivo YAML com a configuração do tracker. |
| `--test-dir` | `str` | Não* | — | Diretório contendo as pastas de cenas/vídeos do FPS (ou caminho direto de um `.mp4`). |
| `--batch` | `int` | Não | `32` | Tamanho máximo do batch para inferência na GPU/NPU (ex: `32`, `64`, `128`). |
| `--tracker` | `str` | Não | `bytetrack` | Algoritmo de rastreamento de fallback (`bytetrack`, `ocsort`, `botsort`, `deepocsort`). |
| `--output-dir` | `str` | Não | `./output_mota` | Pasta base onde os resultados serão salvos na estrutura `{output_dir}/{timestamp}/{nome}/`. |
| `--save-video` | `flag` | Não | `False` | Se ativado, gera o vídeo final `.mp4` com as caixas e IDs rastreados. |
| `--device` | `str` | Não | `cuda:0` | Dispositivo para pós-processamento PyTorch/Tracker (`cuda:0` para GPU ou `cpu` para Raspberry Pi 5). |

> *\*Nota 1: É necessário fornecer o conjunto (`--model-path`, `--tracker-config`, `--test-dir`) OU o argumento `--bateria-yaml`.*  
> *\*Nota 2 (Hailo-8L na Raspberry Pi 5): No script `avaliar_mota_hef.py` / `bateria_hef.yaml`, o parâmetro `device: "cpu"` refere-se exclusivamente às etapas de fatiamento de imagem, NMS e algoritmo de rastreamento rodando na CPU ARM da Raspberry Pi 5. A inferência das convoluções do modelo `.hef` continua sendo executada 100% no acelerador Hailo-8L NPU via SDK nativo (`hailo_platform`).*

---

## 📝 Modos de Uso

### Modo 1: Bateria Granular Automatizada (`--bateria-yaml`) [Recomendado]

Permite definir múltiplos experimentos em um único arquivo YAML (ex: `src/mota_eval/bateria_gpu.yaml` ou `bateria_hef.yaml`):

```yaml
output_dir: "./resultados_mota_gpu"
save_video: false
device: "cuda:0"

testes:
  - nome: "teste_1_int8_bytetrack_30fps"
    model_path: "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo11n/treino_normal/2026-07-18-H15-M27/weights/engine_models/best_int8.engine"
    tracker_config: "/home/marcos.veniciu/melipona-tracking/tracker_configs/marco/30FPS/2026-07-23-H15-M15/bytetrack_30FPS_marco.yaml"
    test_dir: "/home/marcos.veniciu/melipona-tracking/mota_videos/marco/test/30FPS"
    batch: 128
    save_video: true

  - nome: "teste_2_fp16_ocsort_60fps"
    model_path: "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo11n/treino_normal/2026-07-18-H15-M27/weights/engine_models/best_fp16.engine"
    tracker_config: "/home/marcos.veniciu/melipona-tracking/tracker_configs/marco/60FPS/2026-07-23-H15-M15/ocsort_60FPS_marco.yaml"
    test_dir: "/home/marcos.veniciu/melipona-tracking/mota_videos/marco/test/60FPS"
    batch: 64
```

Execução em lote com comando único:

```bash
# Para GPU NVIDIA:
source .venv_mota/bin/activate
python src/mota_eval/avaliar_mota_gpu.py --bateria-yaml src/mota_eval/bateria_gpu.yaml

# Para Raspberry Pi 5 (Hailo-8L NPU):
source .venv_raspberry/bin/activate
python src/mota_eval/avaliar_mota_hef.py --bateria-yaml src/mota_eval/bateria_hef.yaml
```

#### 💡 Alternativa em Segundo Plano (Recomendada para não travar o terminal)

Para baterias longas com múltiplos modelos e vídeos de alta taxa de FPS, é altamente recomendável executar o processo em segundo plano (*background*) com `nohup`. Isso garante que a execução não seja interrompida caso a sessão SSH caia ou o terminal seja fechado:

```bash
# Execução em background salvando saída em log:
nohup python src/mota_eval/avaliar_mota_gpu.py --bateria-yaml src/mota_eval/bateria_artigo.yaml > mota_artigo.log 2>&1 &
```

Para acompanhar o progresso das barras de inferência, tracking e contagem em tempo real:
```bash
tail -f mota_artigo.log
```

> [!TIP]
> Na Raspberry Pi 5, utilize sempre o ambiente isolado **`.venv_raspberry`** (criado com `requirements_raspberry.txt`). Veja o guia de configuração em [docs/mota_hef/config_ambiente_hailo_raspberry.md](file:///home/pi5/melipona-tracking/docs/mota_hef/config_ambiente_hailo_raspberry.md).

---

### Modo 2: Execução Individual Direta (CLI)

#### 1. Inferência e Avaliação na GPU NVIDIA (`avaliar_mota_gpu.py`)

```bash
python src/mota_eval/avaliar_mota_gpu.py \
  --model-path "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo11n/treino_normal/2026-07-18-H15-M27/weights/engine_models/best_int8.engine" \
  --tracker-config "/home/marcos.veniciu/melipona-tracking/tracker_configs/marco/30FPS/2026-07-23-H15-M15/bytetrack_30FPS_marco.yaml" \
  --test-dir "/home/marcos.veniciu/melipona-tracking/mota_videos/marco/test/30FPS" \
  --batch 128 \
  --output-dir "./resultados_mota_gpu" \
  --save-video
```

#### 2. Inferência e Avaliação no Acelerador Hailo-8L NPU / RPi 5 (`avaliar_mota_hef.py`)

```bash
python src/mota_eval/avaliar_mota_hef.py \
  --model-path "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo26n/hef_models/model.hef" \
  --tracker-config "/home/marcos.veniciu/melipona-tracking/tracker_configs/marco/30FPS/2026-07-23-H01-M00/ocsort_30FPS_marco.yaml" \
  --test-dir "/home/marcos.veniciu/melipona-tracking/mota_videos/marco/test/30FPS" \
  --batch 4 \
  --output-dir "./resultados_mota_hef" \
  --save-video
```

---

## ⚙️ Argumentos da CLI (`config.py`)

| Argumento | Tipo | Padrão | Descrição / Referência no Código |
| :--- | :---: | :---: | :--- |
| `--limpeza` / `-limpeza` | `bool` | `False` | Se `True`, ativa o pipeline de limpeza pré-tracking (`executar_pipeline_limpeza_deteccoes`). Padrão: `False`. |
| `--area-entrada` | `str` | `None` | Coordenadas da área de entrada da colmeia no formato `x1,y1,x2,y2` (**sempre baseadas no vídeo original $1280 \times 720$**). Se fornecido, ativa a contagem de abelhas (Entrando / Saindo / Incerto). |
| `--roi` | `str` | `None` | Ponto de origem `x0,y0` para recorte de $720 \times 720$. Recorta os frames antes da inferência e exporta o vídeo anotado recortado em $720 \times 720$. |
| `--min-deslocamento` | `float` | `100.0` | Deslocamento euclidiano líquido mínimo (em pixels) para considerar uma trajetória válida, descartando ruídos e abelhas estáticas. |
| `--model-path` | `str` | `None` | Caminho do modelo (`.pt`, `.engine` ou `.hef`). |
| `--tracker-config` | `str` | `None` | Caminho exato do arquivo de configuração YAML do tracker. |
| `--test-dir` | `str` | `None` | Diretório contendo os vídeos do teste. |
| `--bateria-yaml` | `str` | `None` | Caminho do arquivo YAML da bateria de testes. |
| `--batch` | `int` | `32` | Tamanho do batch para inferência na GPU/NPU. |
| `--tracker` | `str` | `bytetrack` | Algoritmo de rastreamento (`bytetrack`, `ocsort`, `botsort`). |
| `--save-video` | `flag` | `False` | Se presente, grava o vídeo anotado com os rastros, área de entrada e placar dinâmico HUD. |
| `--output-dir` | `str` | `./output_mota` | Diretório base para salvamento dos relatórios CSV e vídeos. |

---

## 🐝 Contagem de Fluxo de Abelhas e Recorte ROI (`--area-entrada` e `--roi`)

O módulo permite quantificar o fluxo biológico de entrada e saída na colmeia de forma totalmente desacoplada das métricas de MOTA:

### 1. Sistema de Coordenadas e Recorte (`--roi`)
* **Regra Fundamental de Coordenadas:** O parâmetro `--area-entrada x1,y1,x2,y2` **DEVE SER SEMPRE FORNECIDO EM FUNÇÃO DO VÍDEO ORIGINAL ($1280 \times 720$)**.
* Quando a flag `--roi x0,y0` estiver presente, o sistema realiza um recorte quadrado de $720 \times 720$ a partir de $(x_0, y_0)$:
  $$\text{Frame}_{\text{crop}} = \text{Frame}[y_0 : y_0 + 720,\; x_0 : x_0 + 720]$$
* As coordenadas da entrada são **recalculadas automaticamente** para o frame recortado subtraindo o ponto de origem:
  $$x_1' = x_1 - x_0, \quad y_1' = y_1 - y_0$$
  $$x_2' = x_2 - x_0, \quad y_2' = y_2 - y_0$$
  *(Exemplo: Se o recorte começa em $x_0 = 100$ e a área da entrada original começa em $x_1 = 150$, a nova coordenada da entrada passa a ser $x_1' = 50$).*
* Quando `--save-video` estiver ativo junto a `--roi`, o vídeo anotado salvo em disco terá a resolução do recorte ($720 \times 720$).

### 2. Critérios de Classificação e Filtragem
* **Ponto de Referência:** Centroide $(\frac{x_1+x_2}{2}, \frac{y_1+y_2}{2})$ da bounding box.
* **Filtro de Deslocamento Mínimo (`--min-deslocamento`):**
  Deslocamento euclidiano ponta a ponta:
  $$D = \sqrt{(x_{\text{last}} - x_{\text{first}})^2 + (y_{\text{last}} - y_{\text{first}})^2}$$
  Trajetórias com $D < 100\text{ px}$ (ou valor configurado) são descartadas como ruído estático (abelhas guardas/ventiladoras paradas ou texturas da madeira).
* **Trava de Persistência Temporal:** Trajetórias com menos de 3 frames ativos são descartadas para evitar cintilações e *ID switches* espúrios.
* **Classificação de Fluxo:**
  * 🟢 **Entrando:** Centroide inicial fora da área da entrada e centroide final dentro da área.
  * 🔵 **Saindo:** Centroide inicial dentro da área da entrada e centroide final fora da área.
  * 🟡 **Incerto:** Centroide inicial e final ambos dentro ou ambos fora da área.

### 3. Relatório em Markdown (`contagem_fluxo_[video].md`)
Salvo automaticamente no diretório do teste junto aos arquivos CSV e MP4, contendo:
* **Cabeçalho:** Totais consolidados de abelhas que entraram, saíram, incertas, total analisado e estatísticas de descarte por ruído/estático.
* **Tabela Granular:** ID rastreado, Status, Deslocamento em pixels, Intervalo de tempo do vídeo (`HH:MM:SS.ss -> HH:MM:SS.ss`), contagem de frames de vida e coordenadas de origem/destino.

### 4. Exemplo de Execução CLI com Contagem e Recorte

```bash
python src/mota_eval/avaliar_mota_gpu.py \
  --model-path "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo11n/treino_normal/2026-07-18-H15-M27/weights/engine_models/best_int8.engine" \
  --tracker-config "/home/marcos.veniciu/melipona-tracking/tracker_configs/marco/30FPS/2026-07-23-H15-M15/bytetrack_30FPS_marco.yaml" \
  --test-dir "/home/marcos.veniciu/melipona-tracking/mota_videos/marco/test/30FPS" \
  --area-entrada "500,300,643,443" \
  --roi "280,0" \
  --min-deslocamento 100 \
  --save-video
```

---

## 📁 Estrutura da Árvore de Diretórios de Saída


Ao executar a avaliação (em lote via `--bateria-yaml` ou individualmente), os resultados são organizados no padrão `{output_dir}/{timestamp}/{nome}/`:

```text
resultados_mota_gpu/                             # Pasta base {output_dir}
└── 2026-07-24-H17M00/                           # Pasta do {timestamp} da execução
    ├── teste_1_int8_bytetrack_30fps/            # Pasta individual do teste {nome}
    │   ├── tracked_10h00_Manhã_Alta_30fps.mp4   # Vídeo anotado gerado (se --save-video)
    │   ├── tracked_12h00_Sol_a_Pino_30fps.mp4   # Vídeo anotado de outra cena
    │   └── resultados_mota_gpu_bytetrack_30FPS.csv # Métricas individuais do teste 1
    │
    ├── teste_2_fp16_ocsort_60fps/               # Pasta individual do teste {nome}
    │   ├── tracked_10h00_Manhã_Alta_60fps.mp4
    │   └── resultados_mota_gpu_ocsort_60FPS.csv    # Métricas individuais do teste 2
    │
    └── resultado_consolidado_bateria.csv        # 📊 Relatório CSV Mestre unificando todos os testes
```
