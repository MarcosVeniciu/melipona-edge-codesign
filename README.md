# Hardware–Software Co-Design on a Dataflow NPU for Foraging Tracking and Pollen Detection in *Melipona capixaba*

Official code, trained weights, Hailo-8L compiled binaries (`.hef`), evaluation videos with ground-truth annotations, telemetry logs, forensic audit reports (`.md`, `.csv`, `.html`), and figure/table generation scripts for the paper:

> **Hardware–Software Co-Design on a Dataflow NPU for Foraging Tracking and Pollen Detection in *Melipona capixaba***  
> Marcos Veniciu Sá Barbalho, Tiago N. Matos, Taís A. da Silva Ribeiro, Ingrid Gomes, Helder Canto Resende, David Menotti, Ricardo Ferreira, and José Augusto M. Nacif  
> *Universidade Federal de Viçosa (UFV) & Universidade Federal do Paraná (UFPR)*

This repository is structured to enable **end-to-end independent auditing** of the tables, figures, metrics, hyperparameter configurations, and hardware telemetry reported in both the English (`main_en.tex`) and Portuguese (`main_pt.tex`) manuscripts.

---

## 1. Key Highlights

* **Optical-Spatial Co-Design & $P_3$-Only SRAM Pruning:** Replaces 6-tile SAHI with a static $720\times 720\text{ px}$ ROI (zero-padded to $736\times 736\text{ px}$ during MOT) and prunes $P_4$/$P_5$ in **YOLO26-Custom** (`yolo26n_custon_28082026.yaml`, 36 layers, 109.5k parameters, 1.9 GFLOPs). Pre-activation `Conv2D` end-node rollback compiles into a **single SRAM context** on Hailo-8L (`3.01 MB` / `2.87 MiB`, 27.9% mean / 29.7% peak SRAM, **0.0 Mbps DDR**).
* **INT8 Pollen Resilience:** On `ROI-Adapt` (`dataset_v20`), INT8 YOLO26-Custom retained **82.94% pollen $\text{mAP}_{50}$** (`+25.06 pp` vs. unpruned INT8 YOLO26n Standard at 57.88%).
* **Real-Time Edge Tracking & Kinematic Guard Filtering:** Sustained **173.0 online FPS** (93.08% MOTA, within 0.55 pp of RTX 5090 FP32) on the 7,157-frame 120 FPS field clip, with an RMS dispersion filter ($r_{\text{RMS}} \ge 15.0\text{ px}$) isolating stationary rim guards from ballistic foragers.
* **Circadian Drift Mitigation:** Replacing 3.40% of negative background frames with local empty March backgrounds (no bounding-box annotation) reduced 10:00 false positives by **93.2%** vs. unadapted RT-DETR-l (`ROI-Base`).
* **Edge Efficiency & Thermal Headroom:** Reached **479.6 FPS** (`169.6 FPS/W` at `2.83 W` on monitored Raspberry Pi 5 DA9091 PMIC rails) in batch-90 bursts, and peaked at **53.0 °C** under 10-min continuous stress (batch 60; $\ge 27.0\,^\circ\text{C}$ below the 80.0 °C cutoff, zero throttling).

---

## 2. Paper-to-Artifact Audit Matrix

Every quantitative result, table, and figure in the manuscript maps directly to the primary source files and automated generation scripts below:

| Paper Section / Table / Figure | Reproduction / Generator Script | Primary Audited Data & Reports |
| :--- | :--- | :--- |
| **Sec. III-A & Fig. 2** — Field station, ABS enclosure, Raspberry Pi 5 + Hailo-8L + Sony IMX708 ($120\text{ FPS}$, $400\,\mu\text{s}$, $3.20\text{ D}$) | [`disertacao/codigos_captura/`](disertacao/codigos_captura/) (`camera_control_gui.py`, `gravar_videos.py`, `monitor_intervalo.py`) | [`camera_settings.txt`](disertacao/codigos_captura/camera_settings.txt), [`relatorio_especificacoes_tecnicas_raspberry.md`](disertacao/relatorio_especificacoes_tecnicas_raspberry.md), [`config_ambiente_hailo_raspberry.md`](docs/mota_hef/config_ambiente_hailo_raspberry.md), [`imagens/fig2a_estacao_campo.jpg`](imagens/fig2a_estacao_campo.jpg), [`imagens/fig2b_gabinete_interno.jpg`](imagens/fig2b_gabinete_interno.jpg) |
| **Sec. III-B & Fig. 3** — Static $720\times 720\text{ px}$ ROI at $[200,0]$ vs. SAHI | [`src/mota_eval/src_mota/dataset.py`](src/mota_eval/src_mota/dataset.py) | [`imagens/ROI_en.png`](imagens/ROI_en.png), [`imagens/ROI.png`](imagens/ROI.png) |
| **Sec. III-C & Table II** — Bounding-box biometry, $P_3$-Only pruning, Hailo DFC v2025-10 synthesis, FP32 $\to$ INT8 pairing | [`src/custom_model_search/search_scales_optuna.py`](src/custom_model_search/search_scales_optuna.py), [`disertacao/modelos_raspberry/compilar_modelos_finais_batch1.py`](disertacao/modelos_raspberry/compilar_modelos_finais_batch1.py), [`subsecao5_1.py`](disertacao/graficos_dissertacao/figuras5_1/subsecao5_1.py), [`subsecao5_2.py`](disertacao/graficos_dissertacao/figuras5_2/subsecao5_2.py) | [`yolo26n_custon_28082026.yaml`](yolo26n_custon_28082026.yaml), [`relatorio_analise_bounding_boxes_v20.md`](disertacao/relatorio_analise_bounding_boxes_v20.md), [`relatorio_compilacao_dicertacao.md`](disertacao/modelos_raspberry/relatorio_compilacao_dicertacao.md), [`relatorio_cientifico_compilacao_hailo_dissertacao.md`](disertacao/modelos_raspberry/relatorio_cientifico_compilacao_hailo_dissertacao.md), [`disertacao/modelos_raspberry/*.hef`](disertacao/modelos_raspberry/), `disertacao/testes_{gpu,raspberry}/*/inferencia/batch_1/*.csv` |
| **Sec. IV-A & IV-B** — ByteTrack, OC-SORT, BoT-SORT configurations, directional automaton $\mathcal{R}_{\text{in}}$, RMS filter ($r_{\text{RMS}} \ge 15.0\text{ px}$) | [`src/mota_eval/src_mota/bee_counter.py`](src/mota_eval/src_mota/bee_counter.py), [`src/mota_eval/src_mota/tracking.py`](src/mota_eval/src_mota/tracking.py), [`src/auditorias/benchmark_comparativo_trackers.py`](src/auditorias/benchmark_comparativo_trackers.py) | [`disertacao/baterias_hef/tracker_config/`](disertacao/baterias_hef/tracker_config/), [`src/auditorias/`](src/auditorias/), [`tracker_configs/`](tracker_configs/) |
| **Sec. IV-C** — Anti-leakage *Cluster Split*, datasets (`ROI-Adapt`, `ROI-Base`, `Full-720p`, `SAHI-640`), Ray Tune YAMLs | [`src/treinamento/treinamento.py`](src/treinamento/treinamento.py), [`src/tuning_model/executar_tuning.py`](src/tuning_model/executar_tuning.py) | [`Datasets/criados/`](Datasets/criados/), [`Datasets/splits/Abelhas-V4-11/2026-07-16-H23-M25-Abelhas-V4-11_split_config.json`](Datasets/splits/Abelhas-V4-11/2026-07-16-H23-M25-Abelhas-V4-11_split_config.json), [`experimentos/`](experimentos/), `Modelos/**/hyperparameters/args.yaml` |
| **Sec. V-A & Fig. 4 (`figura5_2`)** — Confidence curves, ByteTrack band, TP/FP SNR & $\overline{\text{IoU}}_{\text{TP}}$ on post-$\text{Gap}_2$ clip | [`subsecao5_2.py`](disertacao/graficos_dissertacao/figuras5_2/subsecao5_2.py), [`src/auditorias/auditoria_deteccao.py`](src/auditorias/auditoria_deteccao.py) | `disertacao/testes_{gpu,raspberry}/*/auditoria/dezembro_120fps/` (`relatorio_auditoria_*.md`, `recall_por_confianca.csv`, `ciclo_vida_todos_ids.html`, `deteccoes_classificadas.csv`) |
| **Sec. V-B, Table III(a) & Fig. 5 (`figura5_3`)** — Tracker & kinematic filter ablation (1,320 frames) and spatial separation | [`subsecao5_3.py`](disertacao/graficos_dissertacao/figuras5_3/subsecao5_3.py) | [`relatorio_comparativo_trackers_fluxo.md`](disertacao/relatorio_comparativo_trackers_fluxo.md), [`disertacao/comparacao_trackers/`](disertacao/comparacao_trackers/) |
| **Sec. V-B & Table III(b)** — Full 7,157-frame 120 FPS MOT & throughput (GPU FP32 vs. NPU INT8 vs. SAHI baseline) | [`subsecao5_4.py`](disertacao/graficos_dissertacao/figuras5_4/subsecao5_4.py), [`avaliar_mota_gpu.py`](src/mota_eval/avaliar_mota_gpu.py), [`avaliar_mota_hef.py`](src/mota_eval/avaliar_mota_hef.py) | [`disertacao/testes_gpu/resultado_consolidado_bateria.csv`](disertacao/testes_gpu/resultado_consolidado_bateria.csv), [`disertacao/testes_raspberry/resultado_consolidado_bateria_hef.csv`](disertacao/testes_raspberry/resultado_consolidado_bateria_hef.csv), [`relatorio_bateria_gpu.md`](disertacao/relatorio_bateria_gpu.md), [`relatorio_bateria_hef_raspberry.md`](disertacao/relatorio_bateria_hef_raspberry.md) |
| **Sec. V-B & Fig. 6 (`figura5_5`)** — Temporal sampling sensitivity (30–120 FPS) & HOTA decomposition ($\text{DetA}$ / $\text{AssA}$ / $\text{IDSW}$) | [`subsecao5_5.py`](disertacao/graficos_dissertacao/figuras5_5/subsecao5_5.py) | [`relatorio_hota_decomposicao_fps.md`](disertacao/relatorio_hota_decomposicao_fps.md), `disertacao/testes_{gpu,raspberry}/*/mota_eval/dezembro_*fps/` |
| **Sec. V-C & Table IV** — March 2026 circadian drift (5 disjoint 1,200-frame windows, all-class & bee-only) | [`subsecao5_6.py`](disertacao/graficos_dissertacao/figuras5_6/subsecao5_6.py), [`auditar_marco_todas_vs_bee.py`](disertacao/scripts_debug/auditar_marco_todas_vs_bee.py) | [`resumo_marco_120fps_todas_vs_bee.csv`](disertacao/graficos_dissertacao/figuras_ingles/figuras5_6/resumo_marco_120fps_todas_vs_bee.csv), `disertacao/testes_{gpu,raspberry}/*/mota_eval/marco_*fps/` |
| **Sec. V-D & Fig. 7 (`figura5_7`)** — Batch scalability (GPU $B\in[1,2048]$, NPU $B\in[1,120]$), PMIC DA9091 power & 600 s thermal stress | [`subsecao5_7.py`](disertacao/graficos_dissertacao/figuras5_7/subsecao5_7.py), [`stress_benchmark_gpu.py`](src/teste_stress_GPU/stress_benchmark_gpu.py), [`stress_benchmark_npu.py`](src/teste_stress_NPU/stress_benchmark_npu.py) | [`resultado_throughput_gpu.csv`](disertacao/testes_gpu/stress_gpu/throughput/resultado_throughput_gpu.csv), [`disertacao/testes_raspberry/stress_npu/`](disertacao/testes_raspberry/stress_npu/), [`relatorio_stress_termico_energia_consolidado.md`](disertacao/testes_raspberry/stress_npu/relatorio_stress_termico_energia_consolidado.md) |

---

## 3. Trained Models & Compiled Binaries

| Paper Model Name | Dataset Split | PyTorch (`.pt`) | ONNX (`.onnx`) | Hailo-8L INT8 (`.hef`) | Training Reports & `args.yaml` |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **YOLO26-Custom ($P_3$-Only)** | `ROI-Adapt` (`v20`) | `0.41 MB` | `0.62 MB` | [`yolo26n_custom_batch1_nivel_3.hef`](disertacao/modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef) (`3.01 MB`) | [`Modelos/dataset_v20/yolo26n_custon_28082026/...`](Modelos/dataset_v20/yolo26n_custon_28082026/treino_normal/2026-10-09-H03-M04/) |
| **YOLO26n Standard ($P_3$–$P_5$)** | `ROI-Adapt` (`v20`) | `5.16 MB` | `9.40 MB` | [`yolo26n_batch1_nivel_3.hef`](disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef) (`13.45 MB`) | [`Modelos/dataset_v20/yolo26n/...`](Modelos/dataset_v20/yolo26n/treino_normal/2026-10-09-H02-M52/) |
| **YOLO11n** | `ROI-Adapt` (`v20`) | `5.24 MB` | `10.17 MB` | Incompatible (DFL reshape) | [`Modelos/dataset_v20/yolo11n/...`](Modelos/dataset_v20/yolo11n/treino_normal/2026-10-09-H09-M03/) |
| **YOLO26n Native** | `Full-720p` (`v16`) | `5.29 MB` | — | — | [`Modelos/dataset_v16/yolo26n/...`](Modelos/dataset_v16/yolo26n/treino_normal/2026-10-09-H08-M23/) |
| **YOLO26n SAHI** | `SAHI-640` (`v15`) | `5.14 MB` | — | — | [`Modelos/dataset_v15/yolo26n/...`](Modelos/dataset_v15/yolo26n/treino_normal/2026-10-09-H09-M11/) |
| **RT-DETR-l** | `ROI-Base` (`v19`) | *Excluded (>60 MB)*\* | — | Incompatible (`TopK`) | [`Modelos/dataset_v19/rtdetr-l/...`](Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/) |
| **YOLO26x Native** | `Full-720p` (`v16`) | *Excluded (>110 MB)*\* | — | — | [`Modelos/dataset_v16/yolo26x/...`](Modelos/dataset_v16/yolo26x/treino_normal/2026-10-09-H04-M13/) |

*\*Note on external static image archives, large baseline checkpoints & field observations:*
1. **Static image archives:** While all continuous field evaluation videos and MOT ground truths (`mota_videos/`) are bundled directly in this repository, raw static training/validation image sets (`ROI-Adapt` [`dataset_v20`: 2,352 train / 588 val], `ROI-Base` [`dataset_v19`: 2,352 / 588], `Full-720p` [`dataset_v16`: 4,832 / 744], and `SAHI-640` [`dataset_v15`: 8,545 / 2,004]) are referenced via their Google Drive archive IDs (`gdrive_file_id`) in [`Datasets/criados/dataset_v*.yaml`](Datasets/criados/) to keep repository size tractable; their full validation metrics, biometric analyses, and per-image prediction audits (`auditoria_previsoes.csv`) are archived locally.
2. **Oversized baseline checkpoints & stdout log:** Full training logs (`results.csv`), hyperparameters (`args.yaml`), validation curves, prediction audits (`auditoria_previsoes.csv`), and all MOT/audit outputs for **RT-DETR-l** and **YOLO26x** are archived in full; only their oversized `.pt` weight checkpoints (and the raw stdout log `execucao_suite_gpu.log`, whose extracted $B=1$ static latencies and model summaries are preserved in [`relatorio_bateria_gpu.md`](disertacao/relatorio_bateria_gpu.md) and [`comum.py`](disertacao/graficos_dissertacao/comum.py)) were omitted due to GitHub file size limits.
3. **Field-side manual observations:** Manual setup/field records that have no automated telemetry file — specifically the 8 GB RAM specification of the field acquisition Raspberry Pi 5 unit, the $\approx 31.2\text{ cm}$ focal distance ($3.20\text{ D}$ manual focus), and the manual terminal voltage readings of the 12 V 45 Ah battery ($12.22\text{ V} \to 11.88\text{ V}$, $\Delta V = 0.34\text{ V}$ over $\ge 48\text{ h}$) — are documented transparently in the paper and in [`relatorio_bateria_hef_raspberry.md`](disertacao/relatorio_bateria_hef_raspberry.md).
4. **Hyperparameter search vs. final training datasets:** The Ray Tune searches archived in [`experimentos/`](experimentos/) were run on earlier dataset versions, and their best hyperparameters (`lr0`, `weight_decay`, `degrees`, `mosaic`, and batch size where tuned) were reused unchanged to train the final models, as can be verified against each model's `hyperparameters/args.yaml`. Searches on `dataset_v17` (same $720 \times 720$ ROI crop and December temporal *Cluster Split* as `dataset_v20`, but *bee*-only labels) supplied the settings for **YOLO26-Custom** ([`yolo26n_custon_28082026`](experimentos/dataset_v17/yolo26n_custon_28082026/)), **YOLO26n Standard** and **YOLO11n** ([`yolo26n`](experimentos/dataset_v17/yolo26n/)), all trained on `ROI-Adapt` (`v20`), and **RT-DETR-l** ([`rtdetr-l`](experimentos/dataset_v17/rtdetr-l/)), trained on `ROI-Base` (`v19`). The search on `dataset_v15` ([`yolo26n`](experimentos/dataset_v15/yolo26n/)) supplied the settings for **YOLO26n SAHI** (`v15`) and the native-resolution **YOLO26n** and **YOLO26x** (`Full-720p`, `v16`). No additional search was performed on `dataset_v19` or `dataset_v20`, so the tuning step never accessed the March local backgrounds added in `ROI-Adapt`.

---

## 4. Repository Structure

```text
melipona-edge-codesign/
├── imagens/                      # Paper-ready figures matching \includegraphics paths
├── Datasets/                     # Dataset YAML specs (v15, v16, v17, v19, v20) & Cluster Split JSON
├── experimentos/                 # Optuna P3-Only scale search & Ray Tune hyperparameter YAMLs/PDFs
├── Modelos/                      # 7 official trained models (weights, args.yaml, curves, metrics)
├── tracker_configs/              # Bayesian optimization trials & YAMLs (ByteTrack, OC-SORT, BoT-SORT)
├── mota_videos/                  # Field test & validation videos (30–120 FPS) with MOT ground truth
├── src/                          # Core Python modules (training, inference, MOT, RMS filter, stress)
├── docs/                         # Technical guides (Raspberry Pi 5, HailoRT, benchmark pipeline)
├── tests/                        # Unit & integration test suite (pytest)
└── disertacao/                   # Frozen experimental suites, Hailo DFC scripts/HEFs, reports & plots
    ├── baterias_gpu/             # Frozen GPU benchmark suite YAMLs
    ├── baterias_hef/             # Frozen Hailo-8L benchmark suite YAMLs & ByteTrack 30–120 FPS YAMLs
    ├── codigos_captura/          # Sony IMX708 120 FPS field acquisition scripts
    ├── modelos_raspberry/        # ONNX/HEF binaries, DFC compilation scripts & silicon synthesis report
    ├── comparacao_trackers/      # 1,320-frame tracker & kinematic filter ablation outputs
    ├── graficos_dissertacao/     # Automated figure & table generators (EN & PT)
    ├── testes_gpu/               # Full RTX 5090 FP32 results (inference, audits, MOT, batch stress)
    └── testes_raspberry/         # Full Raspberry Pi 5 + Hailo-8L INT8 results (MOT, PMIC, 600 s thermal)
```

---

## 5. Quick Reproduction Commands

### A. Audit March 2026 All-Class vs. Bee-Only Metrics (Table IV)
```bash
python disertacao/scripts_debug/auditar_marco_todas_vs_bee.py
```

### B. Regenerate Paper Figures and Tables (English or Portuguese)
```bash
# Regenerate individual subsections (5.1 to 5.7)
python disertacao/graficos_dissertacao/figuras5_1/subsecao5_1.py --lang en
python disertacao/graficos_dissertacao/figuras5_2/subsecao5_2.py --lang en
python disertacao/graficos_dissertacao/figuras5_3/subsecao5_3.py --lang en
python disertacao/graficos_dissertacao/figuras5_4/subsecao5_4.py --lang en
python disertacao/graficos_dissertacao/figuras5_5/subsecao5_5.py --lang en
python disertacao/graficos_dissertacao/figuras5_6/subsecao5_6.py --lang en
python disertacao/graficos_dissertacao/figuras5_7/subsecao5_7.py --lang en
```
*(Pre-compiled vector PDFs, 300 DPI PNGs, TikZ sources, and LaTeX/Markdown tables are already stored in `disertacao/graficos_dissertacao/figuras_ingles/` and `figuras_portugues/`.)*

### C. Run Edge Inference & MOT Evaluation on Raspberry Pi 5 + Hailo-8L
See [`docs/mota_hef/config_ambiente_hailo_raspberry.md`](docs/mota_hef/config_ambiente_hailo_raspberry.md) and [`disertacao/baterias_hef/instrucoes_execucao.md`](disertacao/baterias_hef/instrucoes_execucao.md):
```bash
bash disertacao/executar_suite_baterias.sh
```

### D. Run Workstation GPU Reference Benchmarks
See [`disertacao/baterias_gpu/instrucoes_execucao_gpu.md`](disertacao/baterias_gpu/instrucoes_execucao_gpu.md):
```bash
bash disertacao/executar_suite_baterias_gpu.sh
```

---

## 6. Citation

```bibtex
@article{barbalho2026codesign,
  author  = {Barbalho, Marcos Veniciu S{\'a} and Matos, Tiago N. and Ribeiro, Ta{\'i}s A. da Silva and Gomes, Ingrid and Resende, Helder Canto and Menotti, David and Ferreira, Ricardo and Nacif, Jos{\'e} Augusto M.},
  title   = {Hardware--Software Co-Design on a Dataflow {NPU} for Foraging Tracking and Pollen Detection in \textit{Melipona capixaba}},
  journal = {IEEE Transactions on AgriFood Electronics},
  year    = {2026},
  note    = {Submitted / Under Review}
}
```
