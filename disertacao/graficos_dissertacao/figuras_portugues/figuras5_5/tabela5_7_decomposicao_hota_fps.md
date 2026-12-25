# Métricas Consolidadas - Subseção 5.5

## Tabela 5.7: Decomposição Ortogonal da Métrica HOTA e Sensibilidade Temporal (30 a 120 FPS)

> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.5):**
> *Título:* Tabela 5.7: Decomposição Ortogonal da Métrica HOTA e Sensibilidade Temporal (30 a 120 FPS)  
> *Fontes Primárias Auditadas:*  
> - `testes_gpu/resultado_consolidado_bateria.csv`  
> - `testes_raspberry/resultado_consolidado_bateria_hef.csv`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

*Sequência de validação contínua em Dezembro: `2025_12_12_h14_M59_S50_<FPS>.mp4` (classe TODAS, 9 GT IDs).*
*Fontes Primárias: Extraído dinamicamente de `resultado_consolidado_bateria.csv` (GPU) e `resultado_consolidado_bateria_hef.csv` (NPU).*

| Modelo | Plataforma | FPS | Quadros | DetA | AssA | HOTA | IDF1 | MOTA | IDs Pred. | IDSW | MT | FP | FN | FPS Online |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO26-Custom ($P_3$-Only)** | NPU INT8 (Hailo-8L) | 30 | 1789 | 63.51% | 43.82% | **52.75%** | 77.39% | 90.50% | 5 | **2** | 2 | 86 | 74 | **173.9** |
| **YOLO26-Custom ($P_3$-Only)** | NPU INT8 (Hailo-8L) | 40 | 2385 | 63.30% | 34.29% | 46.57% | 65.06% | 90.82% | 4 | **2** | 2 | 116 | 90 | **170.3** |
| **YOLO26-Custom ($P_3$-Only)** | NPU INT8 (Hailo-8L) | 50 | 2982 | 63.46% | 23.60% | 38.68% | 47.06% | 91.40% | 7 | 4 | 3 | 137 | 103 | **173.2** |
| **YOLO26-Custom ($P_3$-Only)** | NPU INT8 (Hailo-8L) | 60 | 3578 | 63.56% | 23.32% | 38.48% | 46.86% | 91.93% | 8 | 5 | 3 | 153 | 117 | **169.7** |
| **YOLO26-Custom ($P_3$-Only)** | NPU INT8 (Hailo-8L) | 100 | 5964 | 63.79% | 20.59% | 36.19% | 42.14% | 92.58% | 10 | 6 | 4 | 252 | 163 | **172.9** |
| **YOLO26-Custom ($P_3$-Only)** | NPU INT8 (Hailo-8L) | 120 | 7157 | 63.99% | 20.81% | 36.43% | 42.33% | **93.08%** | 12 | 7 | 5 | 292 | 172 | **173.0** |
| **YOLO26-Custom ($P_3$-Only)** | GPU FP32 (RTX 5090) | 30 | 1789 | 63.70% | 43.95% | **52.91%** | 77.71% | 91.27% | 5 | **2** | 2 | 79 | 68 | **245.9** |
| **YOLO26-Custom ($P_3$-Only)** | GPU FP32 (RTX 5090) | 40 | 2385 | 63.90% | 34.53% | 46.96% | 65.38% | 91.08% | 6 | 3 | 2 | 112 | 87 | **244.7** |
| **YOLO26-Custom ($P_3$-Only)** | GPU FP32 (RTX 5090) | 50 | 2982 | 63.84% | 23.46% | 38.68% | 47.00% | 92.07% | 8 | 5 | 3 | 126 | 94 | **245.6** |
| **YOLO26-Custom ($P_3$-Only)** | GPU FP32 (RTX 5090) | 60 | 3578 | 63.91% | 19.90% | 35.62% | 41.64% | 92.31% | 9 | 6 | 3 | 146 | 110 | **245.9** |
| **YOLO26-Custom ($P_3$-Only)** | GPU FP32 (RTX 5090) | 100 | 5964 | 64.07% | 20.51% | 36.20% | 42.04% | **93.08%** | 11 | 7 | 5 | 244 | 142 | **246.4** |
| **YOLO26-Custom ($P_3$-Only)** | GPU FP32 (RTX 5090) | 120 | 7157 | 64.28% | 20.90% | 36.60% | 42.46% | **93.63%** | 12 | 7 | 6 | 276 | 151 | **242.9** |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU INT8 (Hailo-8L) | 30 | 1789 | 59.58% | 44.35% | **51.40%** | 77.20% | 82.36% | 3 | **1** | 2 | 150 | 150 | 50.4 |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU INT8 (Hailo-8L) | 40 | 2385 | 59.88% | 31.22% | 43.13% | 60.70% | 84.55% | 7 | 4 | 2 | 175 | 171 | 50.7 |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU INT8 (Hailo-8L) | 50 | 2982 | 59.53% | 22.11% | 36.26% | 43.49% | 82.13% | 9 | 6 | 2 | 253 | 248 | 50.3 |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU INT8 (Hailo-8L) | 60 | 3578 | 59.46% | 17.67% | 32.35% | 37.12% | 82.01% | 12 | 8 | 3 | 303 | 302 | 51.1 |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU INT8 (Hailo-8L) | 100 | 5964 | 60.10% | 18.51% | 33.29% | 37.96% | 83.39% | 17 | 9 | 7 | 502 | 432 | 51.2 |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU INT8 (Hailo-8L) | 120 | 7157 | 60.12% | 18.35% | 33.15% | 38.29% | 83.79% | 17 | 20 | 8 | 587 | 497 | 51.3 |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU FP32 (RTX 5090) | 30 | 1789 | 64.11% | 34.29% | 46.85% | 65.71% | 91.32% | 7 | 3 | 3 | 68 | 77 | **131.6** |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU FP32 (RTX 5090) | 40 | 2385 | 64.40% | 34.41% | 47.03% | 65.93% | 92.36% | 7 | 3 | 3 | 83 | 87 | **131.3** |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU FP32 (RTX 5090) | 50 | 2982 | 64.45% | 24.86% | 40.00% | 47.22% | **93.94%** | 8 | 5 | 3 | 78 | 89 | **131.3** |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU FP32 (RTX 5090) | 60 | 3578 | 64.63% | 20.09% | 35.95% | 41.42% | **93.31%** | 10 | 7 | 4 | 110 | 111 | **131.2** |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU FP32 (RTX 5090) | 100 | 5964 | 65.19% | 20.73% | 36.67% | 42.47% | **95.17%** | 13 | 9 | 6 | 144 | 121 | **130.6** |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU FP32 (RTX 5090) | 120 | 7157 | 65.41% | 21.12% | 37.07% | 42.73% | **95.64%** | 13 | 8 | 7 | 168 | 121 | **132.6** |


## Figura 5.5: Sensibilidade à Taxa de Amostragem Temporal e Decomposição HOTA

![Figura 5.5](figura5_5_curvas_sensibilidade_fps/figura5_5_curvas_sensibilidade_fps.png)
