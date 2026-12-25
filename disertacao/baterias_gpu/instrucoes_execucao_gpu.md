* 🤖 Antigravity ativo na branch: `feature/execucao-baterias-hef`
* 📂 Contexto carregado do Obsidian: `01-concepcao/sdd-tracking-hailo.md`, `00-core-rules/`
* 🎯 Objetivo atual da fase: `Criação e padronização dos arquivos YAML de bateria GPU para a dissertação`

---

Os 4 arquivos YAML de bateria para os modelos executados na **GPU (NVIDIA CUDA / Tensor Cores / PyTorch)** foram estruturados no diretório [`disertacao/baterias_gpu/`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_gpu), utilizando os perfis de rastreamento calibrados em [`disertacao/baterias_hef/tracker_config/`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_hef/tracker_config).

---

### 📂 1. Estrutura de Diretórios de Saída Padronizada (`disertacao/testes_gpu`)

Com a diretiva `diretorio_exato: true` e a base `output_dir: "./disertacao/testes_gpu"`, todos os resultados serão gerados em simetria estrita com os testes da NPU (`disertacao/testes_raspberry`):

```text
melipona-tracking/disertacao/testes_gpu/
├── rtdetr_l/
│   ├── inferencia/batch_1/        # Métricas P, R, F1, mAP50, mAP50-95 no dataset_v19
│   ├── mota_eval/
│   │   ├── dezembro_120fps/       # Baseline Transformer Upper Bound (ROI 720x720)
│   │   └── marco_120fps/          # Controle de Domain Drift (sem imagens de fundo de Março)
│   └── auditoria/
│       ├── dezembro_120fps/       # Análise forense frame a frame, curvas de confiança e IoU
│       └── marco_120fps/          # Diagnóstico de falsos positivos na madeira externa
├── yolo11n/
│   ├── inferencia/batch_1/        # Controle geracional no dataset_v20
│   └── mota_eval/dezembro_120fps/ # Controle geracional em vídeo 120 FPS
├── yolo26n_standard/
│   ├── inferencia/batch_1/        # Referência FP16 oficial pareada com .hef Standard
│   ├── mota_eval/
│   │   ├── dezembro_30fps/ a 120fps/  # Curva completa de sensibilidade temporal de FPS
│   │   └── marco_120fps/              # Robustez sazonal com dataset_v20
│   └── auditoria/dezembro_120fps/     # Pareamento direto FP16 vs INT8
├── yolo26n_custom/
│   ├── inferencia/batch_1/        # Referência FP16 oficial pareada com .hef Custom (P3-Only)
│   ├── mota_eval/
│   │   ├── dezembro_30fps/ a 120fps/  # Curva completa de sensibilidade temporal de FPS
│   │   └── marco_120fps/              # Robustez sazonal com dataset_v20
│   └── auditoria/
│       ├── dezembro_120fps/           # Pareamento direto FP16 vs INT8
│       └── marco_120fps/              # Auditoria de alucinações de baixa confiança (<0.15)
├── yolo26x/
│   ├── inferencia/batch_1/        # Teto CNN em Resolução Nativa (dataset_v16, 1280x720)
│   └── mota_eval/dezembro_120fps/ # Frame cheio nativo sem ROI
├── yolo26n_nativo/
│   ├── inferencia/batch_1/        # Controle de Resolução Nativa (dataset_v16, 1280x720)
│   └── mota_eval/dezembro_120fps/ # Frame cheio nativo sem ROI
└── yolo26n_sahi/
    ├── inferencia/batch_1/        # Controle SAHI 640x640 (dataset_v15)
    └── mota_eval/dezembro_120fps/ # Fatiamento SAHI (6 fatias por frame, 30% overlap)
```

---

### 📄 2. Arquivos YAML Criados e Suas Finalidades

#### A. Inferência: [`disertacao/baterias_gpu/bateria_gpu_inferencia.yaml`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_gpu/bateria_gpu_inferencia.yaml)
* **Objetivo:** Avaliação e benchmark de latência e precisão (`P`, `R`, `F1`, `mAP50`, `mAP50-95`) no dataset oficial com `batch_size = 1`.
* **Divisão dos 7 Modelos:**
  1. **Grupo A ($720 \times 720$ ROI):**
     * `rtdetr_l/inferencia/batch_1`: Avaliado no `dataset_v19` (Upper Bound Transformer).
     * `yolo11n/inferencia/batch_1`: Avaliado no `dataset_v20` (Controle Geracional).
     * `yolo26n_standard/inferencia/batch_1`: Avaliado no `dataset_v20` (Referência FP16 Multi-Scale).
     * `yolo26n_custom/inferencia/batch_1`: Avaliado no `dataset_v20` (Referência FP16 Single-Scale P3-Only).
  2. **Grupo B (Resolução e SAHI sem ROI):**
     * `yolo26x/inferencia/batch_1`: Avaliado no `dataset_v16` em $1280 \times 720$.
     * `yolo26n_nativo/inferencia/batch_1`: Avaliado no `dataset_v16` em $1280 \times 720$.
     * `yolo26n_sahi/inferencia/batch_1`: Avaliado no `dataset_v15` em $640 \times 640$.

#### B. MOTA Eval: [`disertacao/baterias_gpu/bateria_gpu_mota.yaml`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_gpu/bateria_gpu_mota.yaml)
* **Objetivo:** Avaliação de métricas de tracking (`MOTA`, `IDF1`, `HOTA`) e contagem de fluxo biológico (`Entrada`, `Saída`, `Incerto`) com filtragem de guardiãs via Dispersão Espacial RMS ($\ge 15.0\text{ px}$).
* **Total de Ensaios:** 20 ensaios divididos em 3 blocos:
  1. **Comparativo Geral em Dezembro a 120 FPS (7 ensaios):**
     * 4 modelos do Grupo A em $720 \times 720$ com `roi: "200,0"`.
     * 2 modelos em frame nativo $1280 \times 720$ sem recorte (`yolo26x` e `yolo26n_nativo`).
     * 1 modelo com fatiamento SAHI $640 \times 640$ (30% sobreposição, `batch: 6`).
  2. **Curva de Sensibilidade de FPS em Dezembro (10 ensaios):**
     * `yolo26n_standard` e `yolo26n_custom` em $720 \times 720$ nas taxas `30, 40, 50, 60 e 100 FPS`, pareando diretamente com a tabela gerada na NPU Hailo-8L.
  3. **Amostragem Mínima de Março a 120 FPS (3 ensaios):**
     * `yolo26n_standard` e `yolo26n_custom` (treinados no `dataset_v20` com adaptação de domínio).
     * `rtdetr_l` (treinado no `dataset_v19` sem as 100 imagens de fundo de Março, evidenciando quantitativamente a deriva de domínio sazonal).

#### C. Auditoria Forense: [`disertacao/baterias_gpu/bateria_gpu_auditoria.yaml`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_gpu/bateria_gpu_auditoria.yaml)
* **Objetivo:** Diagnóstico forense em ultra-baixa confiança (`conf_audit: 0.01`) na janela ROI de $720 \times 720$ com `roi: "200,0"`.
* **Cenários Avaliados (5 ensaios):**
  1. `rtdetr_l/auditoria/dezembro_120fps`: Upper Bound de detecção e pareamento com GT (110.0 GOPs).
  2. `yolo26n_standard/auditoria/dezembro_120fps`: Referência FP16 para parear IoU Médio de TP com o `.hef` Standard (5.2 GOPs).
  3. `yolo26n_custom/auditoria/dezembro_120fps`: Referência FP16 para parear com o `.hef` Custom (1.9 GOPs).
  4. `yolo26n_custom/auditoria/marco_120fps`: Análise das predições de baixa confiança ($<0,15$) na cena de sol a pino.
  5. `rtdetr_l/auditoria/marco_120fps`: Avaliação forense de falsos positivos na madeira em modelo sem adaptação.
* **Artefatos Gerados:** Clipes por ID de abelha (`salvar_videos_id: true`), imagens PNG de falhas anotadas (`salvar_frames_falha: true`) e gráficos interativos Plotly HTML (`gerar_graficos_html: true`).

---

### 🚀 3. Comandos Prontos para Execução na Workstation

#### Execução de Toda a Suíte em Sequência (Recomendado):
```bash
bash disertacao/executar_suite_baterias_gpu.sh
```

#### Ou Execução Individual por Módulo:

1. **Inferência Pura no Dataset:**
```bash
python src/inferencia/avaliar_modelo_validacao.py --bateria-yaml disertacao/baterias_gpu/bateria_gpu_inferencia.yaml
```

2. **Auditoria Forense (Detecção + GT):**
```bash
python src/auditorias/auditoria_deteccao.py --bateria-yaml disertacao/baterias_gpu/bateria_gpu_auditoria.yaml
```

3. **Avaliação MOTA e Rastreamento:**
```bash
python src/mota_eval/avaliar_mota_gpu.py --bateria-yaml disertacao/baterias_gpu/bateria_gpu_mota.yaml
```
