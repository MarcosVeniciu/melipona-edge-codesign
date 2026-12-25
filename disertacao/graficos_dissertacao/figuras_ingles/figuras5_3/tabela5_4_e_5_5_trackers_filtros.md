# Consolidated Metrics - Subsection 5.3

## Table 5.4: Tracker Comparison and Static Filtering Technique Ablation

> **🔬 Data Audit and Forensic Traceability (Subsection 5.3):**
> *Title:* Table 5.4: Tracker Comparison and Filtering Ablation  
> *Primary Audited Sources:*  
> - `disertacao/relatorio_comparativo_trackers_fluxo.md`  
> - `comparacao_trackers/bytetrack_otimizado/metricas_por_gt_id.csv`  
> - `comparacao_trackers/ocsort_otimizado/metricas_por_gt_id.csv`  
> - `comparacao_trackers/botsort_baseline/metricas_por_gt_id.csv`  
> - `comparacao_trackers/bytetrack_otimizado/bytetrack_otimizado.md`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/metadados_auditoria.json`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/analise_falhas_gt_id_9.md`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/ciclo_vida_gt_id_9.html`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07028_baixa_confianca.png`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07069_baixa_confianca.png`  
> *100% dynamically generated via Python scripts and `comum.py`.*

*Validation clip in rampless hive: `2025_12_12_h14_M59_S50_120FPS.mp4` (December 2025, 14:59, 120 FPS, internal subsegment 44–55 s / frames 5,281–6,600 [1,320 frames, 18.4% of full 7,157-frame test video], RT-DETR-l detector).*

| Tracker | GPU Time | HOTA | IDF1 | Recall | Filtering Technique | Cutoff Criterion | In | Out | Unc | Flow Accuracy |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| ByteTrack (Optimized) | 7.51 s | 45.56% | 61.16% | 92.9% | 1. Net Euclidean | $\Delta_{\text{net}} \ge 30.0\text{ px}$ | 3 | 0 | 1 | **100.0%** (4/4) |
| ByteTrack (Optimized) | 7.51 s | 45.56% | 61.16% | 92.9% | 2. Odometry / Straightness | $S_{\text{str}} \ge 0.25 \land \Delta_{\text{net}} \ge 10\text{ px}$ | 3 | 0 | 1 | 80.0% (4/5) |
| ByteTrack (Optimized) | 7.51 s | 45.56% | 61.16% | 92.9% | 3. RMS Dispersion | $r_{\text{RMS}} \ge 15.0\text{ px}$ | 3 | 0 | 0 | **100.0%** (3/3) |
| OC-SORT (Optimized) | 7.84 s | 51.30% | 73.73% | 95.4% | 1. Net Euclidean | $\Delta_{\text{net}} \ge 30.0\text{ px}$ | 3 | 0 | 0 | 75.0% (3/4) |
| OC-SORT (Optimized) | 7.84 s | 51.30% | 73.73% | 95.4% | 2. Odometry / Straightness | $S_{\text{str}} \ge 0.25 \land \Delta_{\text{net}} \ge 10\text{ px}$ | 3 | 0 | 1 | 80.0% (4/5) |
| OC-SORT (Optimized) | 7.84 s | 51.30% | 73.73% | 95.4% | 3. RMS Dispersion | $r_{\text{RMS}} \ge 15.0\text{ px}$ | 3 | 0 | 0 | **100.0%** (3/3) |
| BoT-SORT (Baseline) | 7.91 s | 46.33% | 61.96% | 96.8% | 1. Net Euclidean | $\Delta_{\text{net}} \ge 30.0\text{ px}$ | 3 | 0 | 0 | 75.0% (3/4) |
| BoT-SORT (Baseline) | 7.91 s | 46.33% | 61.96% | 96.8% | 2. Odometry / Straightness | $S_{\text{str}} \ge 0.25 \land \Delta_{\text{net}} \ge 10\text{ px}$ | 3 | 0 | 1 | 80.0% (4/5) |
| BoT-SORT (Baseline) | 7.91 s | 46.33% | 61.96% | 96.8% | 3. RMS Dispersion | $r_{\text{RMS}} \ge 15.0\text{ px}$ | 3 | 0 | 0 | **100.0%** (3/3) |


## Table 5.5: Kinematic Profile of Ground Truth Trajectories and Identity Bleeding

> **🔬 Data Audit and Forensic Traceability (Subsection 5.3):**
> *Title:* Table 5.5: Kinematic Profile of Ground Truth Trajectories  
> *Primary Audited Sources:*  
> - `disertacao/relatorio_comparativo_trackers_fluxo.md`  
> - `comparacao_trackers/bytetrack_otimizado/metricas_por_gt_id.csv`  
> - `comparacao_trackers/ocsort_otimizado/metricas_por_gt_id.csv`  
> - `comparacao_trackers/botsort_baseline/metricas_por_gt_id.csv`  
> - `comparacao_trackers/bytetrack_otimizado/bytetrack_otimizado.md`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/metadados_auditoria.json`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/analise_falhas_gt_id_9.md`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/ciclo_vida_gt_id_9.html`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07028_baixa_confianca.png`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07069_baixa_confianca.png`  
> *100% dynamically generated via Python scripts and `comum.py`.*

*Test video: `2025_12_12_h14_M59_S50_120FPS.mp4` (December 2025, 14:59, 120 FPS).*
*Individual analysis of the 5 ground-truth trajectories showing RMS dispersion radius $r_{\text{RMS}}$ separation and identity bleeding.*

| # GT | Biological Role | Duration (frm / s) | $\Delta_{\text{net}}$ (px) | Straightness ($S_{\text{str}}$) | $r_{\text{RMS}}$ (px) | RMS Classification | BoT-SORT IDs | OC-SORT IDs | ByteTrack IDs | Forensic Diagnosis |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **#1** | Static Guard (Start) | 36 (0.30s) | 16.2 | 0.82 | **3.70** | **Discarded** | `0, 1` | `0, 1` | `**0, 2**` | Static guard isolated at entrance (RMS suppresses noise) |
| **#5** | Inbound Forager | 44 (0.37s) | 486.0 | 0.86 | **138.21** | **Approved** | `1` | `1` | `**1, 2**` | Merged with guard in BoT/OC-SORT; Decoupled in ByteTrack |
| **#6** | Continuous Guard (Interior) | 741 (6.18s) | 33.6 | 0.26 | **8.37** | **Discarded** | `2, 4` | `2, 3, 7` | `**3, 5**` | Static guard isolated at entrance (RMS suppresses noise) |
| **#7** | Inbound Forager | 58 (0.48s) | 494.6 | 0.91 | **155.62** | **Approved** | `4` | `3` | `**5**` | High-speed ballistic entry with clean traversal |
| **#8** | Inbound Forager | 44 (0.37s) | 504.2 | 0.96 | **144.06** | **Approved** | `4, 6` | `7` | `**5, 10**` | Sharp edge deflection; recovered on ByteTrack Track #10 |

> **Note:** Evaluation on the approach clip from the December 2025 campaign at 14:59 (120 FPS). Multiple IDs indicate fragmentation; repeated IDs between guards and foragers evidence undue identity transfer (identity bleeding).


## Figure 5.3: Spatial Mapping and Kinematic Separation of Trajectories

![Figure 5.3](figura5_3_trajetorias_espaciais/figura5_3_trajetorias_espaciais.png)

## Figure 5.3b: Lifecycle and Confidence Oscillation of Ground Truth ID #9

![Figure 5.3b - GT #9 Lifecycle](figura5_3b_ciclo_vida_gt_id_9/figura5_3b_ciclo_vida_gt_id_9.png)

## Figure 5.3c: Frame-by-Frame Visual Evidence of Confidence Drops on GT #9

![Figure 5.3c - Frame Montage](figura5_3c_frames_baixa_confianca_id9/figura5_3c_frames_baixa_confianca_id9.png)
