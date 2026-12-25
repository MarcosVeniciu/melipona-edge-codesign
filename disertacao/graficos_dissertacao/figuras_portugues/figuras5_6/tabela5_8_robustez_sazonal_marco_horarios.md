# Tabela 5.8: Desempenho Circadiano e Robustez Sazonal em Março/2026 (120 FPS)

> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.6):**
> *Título:* Tabela 5.8: Desempenho Circadiano e Robustez Sazonal em Março/2026 (120 FPS)  
> *Fontes Primárias Auditadas:*  
> - `testes_gpu/resultado_consolidado_bateria.csv`  
> - `testes_raspberry/resultado_consolidado_bateria_hef.csv`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

Avaliação do impacto de iluminação e ciclo circadiano nos 5 horários do conjunto de teste de Março/2026 a 120 FPS.
Compara o baseline RT-DETR-l (ROI-Base, GPU FP32) com YOLO26-Custom e YOLO26n Standard (ROI-Adapt, GPU FP32 e NPU INT8).

| Modelo / Plataforma | Horário | Condição Iluminação | HOTA (%) | DetA (%) | AssA (%) | IDF1 (%) | MOTA (%) | FP | FN | IDSW | FPS Online |
| :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ****RT-DETR-l (ROI-Base)** — GPU FP32 (RTX 5090) (ROI-Base: Controle sem Março)** | | | | | | | | | | | |
| | 10h00 | Manhã Alta (Sol Difuso) | 39.82% | 34.86% | 45.67% | 48.22% | 0.32% | 1303 | 262 | 4 | 64.8 |
| | 12h00 | Sol a Pino (Sombras Duras) | 59.05% | 62.14% | 56.65% | 79.24% | 84.61% | 18 | 133 | 8 | 65.4 |
| | 15h00 | Sol da Tarde (Reflexo Lateral) | 55.72% | 57.22% | 54.79% | 78.52% | 70.15% | 361 | 761 | 5 | 64.2 |
| | 17h00 | Crepúsculo (Luz Suave) | 60.90% | 57.91% | 64.17% | 84.36% | 73.71% | 143 | 100 | 1 | 64.4 |
| | 18h00 | Penumbra Crepuscular | 38.24% | 23.44% | 62.91% | 49.08% | -69.08% | 1511 | 170 | 3 | 61.8 |
| | **Média** | **Consolidado Geral (5 Vídeos)** | **50.75%** | **47.11%** | **56.84%** | **67.88%** | **31.94%** | **3336** | **1426** | **21** | **64.1** |
| | | | | | | | | | | | |
| ****YOLO26-Custom ($P_3$-Only)** — GPU FP32 (RTX 5090) (ROI-Adapt: $+3{,}4\%$ Fundos)** | | | | | | | | | | | |
| | 10h00 | Manhã Alta (Sol Difuso) | 42.26% | 49.06% | 36.90% | 57.67% | 60.04% | 98 | 527 | 4 | 210.8 |
| | 12h00 | Sol a Pino (Sombras Duras) | 40.27% | 40.77% | 39.95% | 53.83% | 43.95% | 247 | 329 | 3 | 216.5 |
| | 15h00 | Sol da Tarde (Reflexo Lateral) | 27.27% | 19.30% | 39.17% | 14.06% | -43.22% | 2421 | 2987 | 0 | 201.9 |
| | 17h00 | Crepúsculo (Luz Suave) | 60.46% | 60.52% | 60.47% | 87.97% | 83.19% | 6 | 150 | 0 | 207.6 |
| | 18h00 | Penumbra Crepuscular | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0 | 996 | 0 | 228.2 |
| | **Média** | **Consolidado Geral (5 Vídeos)** | **34.05%** | **33.93%** | **35.30%** | **42.71%** | **28.79%** | **2772** | **4989** | **7** | **213.0** |
| | | | | | | | | | | | |
| ****YOLO26-Custom ($P_3$-Only)** — NPU INT8 (Hailo-8L) (ROI-Adapt: $+3{,}4\%$ Fundos)** | | | | | | | | | | | |
| | 10h00 | Manhã Alta (Sol Difuso) | 42.19% | 49.18% | 36.57% | 58.08% | 61.05% | 88 | 519 | 6 | 156.3 |
| | 12h00 | Sol a Pino (Sombras Duras) | 44.60% | 44.52% | 44.80% | 60.56% | 55.28% | 130 | 330 | 2 | 169.2 |
| | 15h00 | Sol da Tarde (Reflexo Lateral) | 26.79% | 19.47% | 37.50% | 12.50% | -31.01% | 1817 | 3130 | 0 | 163.9 |
| | 17h00 | Crepúsculo (Luz Suave) | 58.46% | 58.40% | 58.61% | 86.37% | 80.39% | 7 | 175 | 0 | 179.7 |
| | 18h00 | Penumbra Crepuscular | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0 | 996 | 0 | 214.4 |
| | **Média** | **Consolidado Geral (5 Vídeos)** | **34.41%** | **34.31%** | **35.50%** | **43.50%** | **33.14%** | **2042** | **5150** | **8** | **176.7** |
| | | | | | | | | | | | |
| ****YOLO26n Standard ($P_3$--$P_5$)** — GPU FP32 (RTX 5090) (ROI-Adapt: $+3{,}4\%$ Fundos)** | | | | | | | | | | | |
| | 10h00 | Manhã Alta (Sol Difuso) | 35.44% | 42.43% | 33.93% | 46.82% | 47.14% | 215 | 612 | 5 | 110.6 |
| | 12h00 | Sol a Pino (Sombras Duras) | 32.75% | 41.99% | 26.03% | 45.47% | 62.63% | 15 | 370 | 1 | 111.5 |
| | 15h00 | Sol da Tarde (Reflexo Lateral) | 22.55% | 20.93% | 24.52% | 4.92% | -48.68% | 2077 | 3537 | 0 | 106.8 |
| | 17h00 | Crepúsculo (Luz Suave) | 44.95% | 46.77% | 43.29% | 76.96% | 68.86% | 78 | 211 | 0 | 108.8 |
| | 18h00 | Penumbra Crepuscular | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0 | 996 | 0 | 112.6 |
| | **Média** | **Consolidado Geral (5 Vídeos)** | **27.14%** | **30.42%** | **25.55%** | **34.83%** | **25.99%** | **2385** | **5726** | **6** | **110.1** |
| | | | | | | | | | | | |
| ****YOLO26n Standard ($P_3$--$P_5$)** — NPU INT8 (Hailo-8L) (ROI-Adapt: $+3{,}4\%$ Fundos)** | | | | | | | | | | | |
| | 10h00 | Manhã Alta (Sol Difuso) | 31.12% | 40.41% | 26.62% | 38.02% | 39.33% | 292 | 657 | 6 | 50.5 |
| | 12h00 | Sol a Pino (Sombras Duras) | 35.75% | 39.27% | 32.74% | 56.42% | 49.85% | 89 | 425 | 4 | 51.8 |
| | 15h00 | Sol da Tarde (Reflexo Lateral) | 18.53% | 19.67% | 17.92% | 7.15% | -47.35% | 2042 | 3522 | 0 | 49.7 |
| | 17h00 | Crepúsculo (Luz Suave) | 42.10% | 42.41% | 42.05% | 48.50% | 7.11% | 371 | 491 | 0 | 51.7 |
| | 18h00 | Penumbra Crepuscular | 0.55% | 0.12% | 2.52% | 0.40% | 0.20% | 0 | 994 | 0 | 54.0 |
| | **Média** | **Consolidado Geral (5 Vídeos)** | **25.61%** | **28.38%** | **24.37%** | **30.10%** | **9.83%** | **2794** | **6089** | **10** | **51.5** |
| | | | | | | | | | | | |


## Figura 5.6: Robustez Circadiana e Mitigação de Deriva de Domínio em Março

![Figura 5.6](figura5_6_desempenho_circadiano_marco/figura5_6_desempenho_circadiano_marco.png)
