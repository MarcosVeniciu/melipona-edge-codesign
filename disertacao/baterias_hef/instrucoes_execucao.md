* 🤖 Antigravity ativo na branch: `feature/execucao-baterias-hef`
* 📂 Contexto carregado do Obsidian: `01-concepcao/sdd-tracking-hailo.md`, `00-core-rules/`
* 🎯 Objetivo atual da fase: `Criação e padronização dos arquivos YAML de bateria (.hef) para a dissertação`

---

Os 3 arquivos YAML de bateria para os modelos `.hef` foram estruturados na pasta [`disertacao/baterias_hef/`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_hef).

---

### 📂 1. Estrutura de Diretórios de Saída Padronizada

Com a diretiva `diretorio_exato: true` e a base `output_dir: "./disertacao/testes_raspberry"`, todos os resultados serão gerados na seguinte hierarquia por modelo e módulo:

```text
melipona-tracking/disertacao/testes_raspberry/
├── yolo26n_standard/
│   ├── inferencia/
│   │   ├── batch_1/
│   │   ├── batch_2/
│   │   ├── batch_4/
│   │   └── batch_8/
│   ├── mota_eval/
│   │   ├── dezembro_120fps/       # Contém: vídeos anotados, CSV de métricas, HUD e cópia do tracker YAML
│   │   └── marco_120fps/          # Benchmark das 5 cenas de iluminação em Março
│   └── auditoria/
│       └── dezembro_120fps/       # Contém: vídeo lento (1/12x), clipes por ID, gráficos HTML, falhas PNG e tracker YAML
│
└── yolo26n_custom/
    ├── inferencia/
    │   ├── batch_1/
    │   ├── batch_2/
    │   ├── batch_4/
    │   └── batch_8/
    ├── mota_eval/
    │   ├── dezembro_120fps/
    │   └── marco_120fps/
    └── auditoria/
        └── dezembro_120fps/
```

---

### 📄 2. Arquivos YAML Criados

#### A. Inferência: [`disertacao/baterias_hef/bateria_hef_inferencia.yaml`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_hef/bateria_hef_inferencia.yaml)
* **Dataset:** `dataset_v20` (download automático e calibração nativa em `Datasets/em_treino/data.yaml`).
* **Resolução:** $736 \times 736$ (restrição física de Stride 32 da NPU).
* **Matriz:** Batches 1, 2, 4 e 8 para `yolo26n_standard` (5.2 GFLOPs) e `yolo26n_custom` (1.9 GFLOPs).

#### B. MOTA Eval: [`disertacao/baterias_hef/bateria_hef_mota.yaml`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_hef/bateria_hef_mota.yaml)
* **Hardware & Modo:** Hailo NPU (`device: "hailo"`), `batch: 1` (fluxo contínuo).
* **Taxas de Amostragem Temporal Avaliadas:** 30, 40, 50, 60, 100 e 120 FPS.
* **Calibração de Memória Temporal do Rastreador:**
  * Arquivos em [`disertacao/baterias_hef/tracker_config/`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_hef/tracker_config) com janela temporal normalizada em **1 segundo** (`track_buffer = FPS`: 30, 40, 50, 60, 100 e 120 frames).
* **Cenário Dezembro:**
  * Entrada: `roi: "200,0"` e `area_entrada: "413,413,551,551"`.
  * Filtragem: `metodo_estatico: "dispersao"` com `min_raio_dispersao: 15.0` e `comparar_metodos: true`.
* **Cenário Março:**
  * Benchmark multi-cenas (`10h`, `12h`, `15h`, `17h`, `18h`) avaliado em todas as taxas de FPS (30 a 120 FPS) para análise de sensibilidade e deriva de domínio sazonal.

#### C. Auditoria Forense: [`disertacao/baterias_hef/bateria_hef_auditoria.yaml`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_hef/bateria_hef_auditoria.yaml)
* **Vídeos Avaliados (Total de 4 testes):**
  1. `yolo26n_standard/auditoria/dezembro_120fps`: Dezembro 120 FPS (`roi: "200,0"`, `area_entrada: "413,413,551,551"`).
  2. `yolo26n_custom/auditoria/dezembro_120fps`: Dezembro 120 FPS (`roi: "200,0"`, `area_entrada: "413,413,551,551"`).
  3. `yolo26n_standard/auditoria/marco_120fps`: Março 120 FPS cena `12h00_Sol_a_Pino_120fps` (`roi: "200,0"`, `area_entrada: "240,303,366,376"`).
  4. `yolo26n_custom/auditoria/marco_120fps`: Março 120 FPS cena `12h00_Sol_a_Pino_120fps` (`roi: "200,0"`, `area_entrada: "240,303,366,376"`).
* **Configuração Tracker:** [`disertacao/baterias_hef/tracker_config/bytetrack_120fps.yaml`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_hef/tracker_config/bytetrack_120fps.yaml) *(com cópia automática nos resultados)*.
* **Diagnósticos Ativados:**
  * Vídeo full anotado com HUD (`salvar_video: true`, `slow_motion: 12.0` — 10 FPS).
  * Clipes individuais de vídeo por GT ID (`salvar_videos_id: true`).
  * Gráficos interativos Plotly HTML de ciclo de vida e confiança (`gerar_graficos_html: true`).
  * Recortes com zoom 3x nos frames de falha ou baixa confiança (`salvar_frames_falha: true`).
* **Complexidade (GOPs):** YOLO26n Standard anotado com `5.2` GOPs e YOLO26n Custom com `1.9` GOPs.

#### D. Estresse 1: Throughput e Escala de Lote: [`disertacao/baterias_hef/bateria_stress_throughput.yaml`](file:///home/marcos.veniciu/melipona-tracking/disertacao/baterias_hef/bateria_stress_throughput.yaml)
* **Objetivo:** Mapear a curva de Throughput (FPS) e latência por lote em regime contínuo.
* **Lotes Avaliados (1 a 120):** `[1, 8, 16, 32, 42, 60, 90, 120]`.
* **Frames por Lote:** 300 frames.
* **Proteção de Hardware:** Corte térmico automático de segurança em $\ge 80^\circ\text{C}$.

#### E. Estresse 2: Perfil Térmico e Consumo: [`disertacao/baterias_hef/bateria_stress_termico_energia.yaml`](file:///home/pi5/Desktop/melipona-tracking/disertacao/baterias_hef/bateria_stress_termico_energia.yaml)
* **Objetivo:** Medir temperatura estacionária e consumo de energia (Watts / Joules) com máxima fidelidade científica.
* **Pontos de Teste (5 amostras):** `[1, 16, 32, 60, 120]`.
* **Carga Contínua (Regime Permanente):** Loop contínuo de inferência por **10 minutos** por lote para estabilização térmica completa do silício e dissipador ($\ge 99\%$ do regime estacionário).
* **Proteção Térmica de Segurança (Fail-Safe):** Corte térmico automático imediato caso a NPU ou SoC atinja $\ge 80^\circ\text{C}$.
* **Arquivos Separados por Modelo (para permitir repouso entre ensaios):**
  * YOLO26-Custom: [`disertacao/baterias_hef/bateria_stress_termico_energia_custom.yaml`](file:///home/pi5/Desktop/melipona-tracking/disertacao/baterias_hef/bateria_stress_termico_energia_custom.yaml)
  * YOLO26n Standard: [`disertacao/baterias_hef/bateria_stress_termico_energia_standard.yaml`](file:///home/pi5/Desktop/melipona-tracking/disertacao/baterias_hef/bateria_stress_termico_energia_standard.yaml)

---

### 💡 Esclarecimento sobre os Vídeos e Áreas de Entrada

* **Dezembro 120 FPS:** Câmera posicionada rente ao orifício circular de entrada na madeira (`roi: "200,0"`, área da entrada `413,413,551,551`).
* **Março 120 FPS:** Colmeia com rampa de pouso externa de madeira dividida em 5 arquivos de vídeo por horário solar. Área do orifício de entrada às 12h calibrada em `240,303,366,376` (canto superior esquerdo $(240, 303)$ e canto inferior direito $(366, 376)$). Na auditoria forense, foi selecionada a cena de pico solar `12h00_Sol_a_Pino_120fps` com `roi: "200,0"`.

---

### 🚀 Comandos Prontos para Execução na Raspberry Pi

```bash
# 1. Bateria de Inferência (Dataset v20)
python src/inferencia/avaliar_modelo_validacao_hef.py --bateria-yaml disertacao/baterias_hef/bateria_hef_inferencia.yaml

# 2. Bateria de MOTA Eval (Dezembro + Março)
python src/mota_eval/avaliar_mota_hef.py --bateria-yaml disertacao/baterias_hef/bateria_hef_mota.yaml

# 3. Bateria de Auditoria Forense (Vídeos, Gráficos HTML e Recortes)
python src/auditorias/auditoria_deteccao.py --bateria-yaml disertacao/baterias_hef/bateria_hef_auditoria.yaml

# 4. Bateria de Estresse: Throughput e Escala de Lote (1 a 120)
python src/teste_stress_NPU/stress_benchmark_npu.py --bateria-yaml disertacao/baterias_hef/bateria_stress_throughput.yaml

# 5. Bateria de Estresse: Perfil Térmico e Energia (10 min por lote)
# 5.1 Ensaio YOLO26-Custom:
python src/teste_stress_NPU/stress_benchmark_npu.py --bateria-yaml disertacao/baterias_hef/bateria_stress_termico_energia_custom.yaml

# (Aguardar o tempo de repouso desejado entre os testes para resfriamento completo da placa)

# 5.2 Ensaio YOLO26n Standard:
python src/teste_stress_NPU/stress_benchmark_npu.py --bateria-yaml disertacao/baterias_hef/bateria_stress_termico_energia_standard.yaml
```


