# Table 5.8: Diurnal Performance and Seasonal Robustness in March 2026 (120 FPS)

> **🔬 Data Audit and Forensic Traceability (Subsection 5.6):**
> *Title:* Table 5.8: Diurnal Performance and Seasonal Robustness in March 2026 (120 FPS)  
> *Primary Audited Sources:*  
> - `testes_gpu/resultado_consolidado_bateria.csv`  
> - `testes_raspberry/resultado_consolidado_bateria_hef.csv`  
> *100% dynamically generated via Python scripts and `comum.py`.*

Evaluation of illumination and diurnal cycle effects across the 5 time windows of the March 2026 test set at 120 FPS.
Compares the RT-DETR-l (ROI-Base, GPU FP32) baseline against YOLO26-Custom and YOLO26n Standard (ROI-Adapt, GPU FP32 and NPU INT8).

| Model / Platform | Time | Lighting Condition | HOTA (%) | DetA (%) | AssA (%) | IDF1 (%) | MOTA (%) | FP | FN | IDSW | Online FPS |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ****RT-DETR-l (ROI-Base)** — GPU FP32 (RTX 5090) (ROI-Base: Control (No March))** | | | | | | | | | | | |
| | 10:00 | Late Morning (Diffuse Sun) | 39.82% | 34.86% | 45.67% | 48.22% | 0.32% | 1303 | 262 | 4 | 64.8 |
| | 12:00 | Solar Noon (Harsh Shadows) | 59.05% | 62.14% | 56.65% | 79.24% | 84.61% | 18 | 133 | 8 | 65.4 |
| | 15:00 | Afternoon Sun (Lateral Glare) | 55.72% | 57.22% | 54.79% | 78.52% | 70.15% | 361 | 761 | 5 | 64.2 |
| | 17:00 | Dusk (Soft Light) | 60.90% | 57.91% | 64.17% | 84.36% | 73.71% | 143 | 100 | 1 | 64.4 |
| | 18:00 | Deep Twilight (Low Light) | 38.24% | 23.44% | 62.91% | 49.08% | -69.08% | 1511 | 170 | 3 | 61.8 |
| | **Mean** | **Overall Consolidated (5 Videos)** | **50.75%** | **47.11%** | **56.84%** | **67.88%** | **31.94%** | **3336** | **1426** | **21** | **64.1** |
| | | | | | | | | | | | |
| ****YOLO26-Custom ($P_3$-Only)** — GPU FP32 (RTX 5090) (ROI-Adapt: $+3.4\%$ Backgrounds)** | | | | | | | | | | | |
| | 10:00 | Late Morning (Diffuse Sun) | 42.26% | 49.06% | 36.90% | 57.67% | 60.04% | 98 | 527 | 4 | 210.8 |
| | 12:00 | Solar Noon (Harsh Shadows) | 40.27% | 40.77% | 39.95% | 53.83% | 43.95% | 247 | 329 | 3 | 216.5 |
| | 15:00 | Afternoon Sun (Lateral Glare) | 27.27% | 19.30% | 39.17% | 14.06% | -43.22% | 2421 | 2987 | 0 | 201.9 |
| | 17:00 | Dusk (Soft Light) | 60.46% | 60.52% | 60.47% | 87.97% | 83.19% | 6 | 150 | 0 | 207.6 |
| | 18:00 | Deep Twilight (Low Light) | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0 | 996 | 0 | 228.2 |
| | **Mean** | **Overall Consolidated (5 Videos)** | **34.05%** | **33.93%** | **35.30%** | **42.71%** | **28.79%** | **2772** | **4989** | **7** | **213.0** |
| | | | | | | | | | | | |
| ****YOLO26-Custom ($P_3$-Only)** — NPU INT8 (Hailo-8L) (ROI-Adapt: $+3.4\%$ Backgrounds)** | | | | | | | | | | | |
| | 10:00 | Late Morning (Diffuse Sun) | 42.19% | 49.18% | 36.57% | 58.08% | 61.05% | 88 | 519 | 6 | 156.3 |
| | 12:00 | Solar Noon (Harsh Shadows) | 44.60% | 44.52% | 44.80% | 60.56% | 55.28% | 130 | 330 | 2 | 169.2 |
| | 15:00 | Afternoon Sun (Lateral Glare) | 26.79% | 19.47% | 37.50% | 12.50% | -31.01% | 1817 | 3130 | 0 | 163.9 |
| | 17:00 | Dusk (Soft Light) | 58.46% | 58.40% | 58.61% | 86.37% | 80.39% | 7 | 175 | 0 | 179.7 |
| | 18:00 | Deep Twilight (Low Light) | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0 | 996 | 0 | 214.4 |
| | **Mean** | **Overall Consolidated (5 Videos)** | **34.41%** | **34.31%** | **35.50%** | **43.50%** | **33.14%** | **2042** | **5150** | **8** | **176.7** |
| | | | | | | | | | | | |
| ****YOLO26n Standard ($P_3$--$P_5$)** — GPU FP32 (RTX 5090) (ROI-Adapt: $+3.4\%$ Backgrounds)** | | | | | | | | | | | |
| | 10:00 | Late Morning (Diffuse Sun) | 35.44% | 42.43% | 33.93% | 46.82% | 47.14% | 215 | 612 | 5 | 110.6 |
| | 12:00 | Solar Noon (Harsh Shadows) | 32.75% | 41.99% | 26.03% | 45.47% | 62.63% | 15 | 370 | 1 | 111.5 |
| | 15:00 | Afternoon Sun (Lateral Glare) | 22.55% | 20.93% | 24.52% | 4.92% | -48.68% | 2077 | 3537 | 0 | 106.8 |
| | 17:00 | Dusk (Soft Light) | 44.95% | 46.77% | 43.29% | 76.96% | 68.86% | 78 | 211 | 0 | 108.8 |
| | 18:00 | Deep Twilight (Low Light) | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0 | 996 | 0 | 112.6 |
| | **Mean** | **Overall Consolidated (5 Videos)** | **27.14%** | **30.42%** | **25.55%** | **34.83%** | **25.99%** | **2385** | **5726** | **6** | **110.1** |
| | | | | | | | | | | | |
| ****YOLO26n Standard ($P_3$--$P_5$)** — NPU INT8 (Hailo-8L) (ROI-Adapt: $+3.4\%$ Backgrounds)** | | | | | | | | | | | |
| | 10:00 | Late Morning (Diffuse Sun) | 31.12% | 40.41% | 26.62% | 38.02% | 39.33% | 292 | 657 | 6 | 50.5 |
| | 12:00 | Solar Noon (Harsh Shadows) | 35.75% | 39.27% | 32.74% | 56.42% | 49.85% | 89 | 425 | 4 | 51.8 |
| | 15:00 | Afternoon Sun (Lateral Glare) | 18.53% | 19.67% | 17.92% | 7.15% | -47.35% | 2042 | 3522 | 0 | 49.7 |
| | 17:00 | Dusk (Soft Light) | 42.10% | 42.41% | 42.05% | 48.50% | 7.11% | 371 | 491 | 0 | 51.7 |
| | 18:00 | Deep Twilight (Low Light) | 0.55% | 0.12% | 2.52% | 0.40% | 0.20% | 0 | 994 | 0 | 54.0 |
| | **Mean** | **Overall Consolidated (5 Videos)** | **25.61%** | **28.38%** | **24.37%** | **30.10%** | **9.83%** | **2794** | **6089** | **10** | **51.5** |
| | | | | | | | | | | | |


## Figure 5.6: Diurnal Robustness and Domain Drift Mitigation in March

![Figure 5.6](figura5_6_desempenho_circadiano_marco/figura5_6_desempenho_circadiano_marco.png)
