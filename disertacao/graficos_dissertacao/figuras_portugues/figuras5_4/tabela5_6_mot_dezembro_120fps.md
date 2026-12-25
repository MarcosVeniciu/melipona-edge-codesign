# Métricas Consolidadas - Subseção 5.4

## Tabela 5.6: Desempenho Completo de Rastreamento MOT e Vazão Computacional em Dezembro (120 FPS)

> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.4):**
> *Título:* Tabela 5.6: Desempenho Completo de Rastreamento MOT em Dezembro (120 FPS)  
> *Fontes Primárias Auditadas:*  
> - `testes_gpu/resultado_consolidado_bateria.csv`  
> - `testes_raspberry/resultado_consolidado_bateria_hef.csv`  
> - `testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/metadados_auditoria.json`  
> - `referencia_externa/barbalho2026borda Desempenho no Rastreamento de Abelhas na Borda Impactos da Quantização e Amostragem Temporal.txt`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

*Vídeo de teste: `2025_12_12_h14_M59_S50_120FPS.mp4` (7.157 quadros, 6.815 instâncias GT, classe TODAS).*
*Fontes Primárias: Ensaios locais consolidados em `resultado_consolidado_bateria.csv` (GPU) e `resultado_consolidado_bateria_hef.csv` (NPU).*

| Modelo / Configuração | Dispositivo / Modo | Resolução | HOTA | DetA | AssA | MOTA | IDF1 | FP | FN | IDSW | FPS Ideal | FPS Online Real | FPS Pipelined |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RT-DETR-l (Baseline)** | GPU FP32 | $720 \times 720$ | 36.46% | 63.56% | 21.00% | 92.13% | 42.10% | 384 | 143 | 9 | 90.2 | 86.2 | 90.2 |
| **YOLO11n** | GPU FP32 | $720 \times 720$ | 36.41% | 65.44% | 20.37% | **95.17%** | 41.47% | 171 | 149 | 9 | 149.5 | **139.0** | 149.5 |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU FP32 | $720 \times 720$ | 37.07% | 65.41% | 21.12% | **95.64%** | 42.73% | 168 | 121 | 8 | 142.2 | **132.6** | 142.2 |
| **YOLO26-Custom ($P_3$-Only)** | GPU FP32 | $720 \times 720$ | 36.60% | 64.28% | 20.90% | 93.63% | 42.46% | 276 | 151 | **7** | 276.6 | **242.9** | 276.6 |
| **YOLO26x Nativo** | GPU FP32 | $1280 \times 720$ | 37.65% | 67.17% | 21.21% | **95.23%** | 42.02% | 232 | 86 | 10 | 85.5 | 81.9 | 85.5 |
| **YOLO26n Nativo** | GPU FP32 | $1280 \times 720$ | 37.17% | 66.35% | 20.97% | 94.54% | 42.04% | 175 | 192 | 9 | 120.4 | 113.4 | 120.4 |
| **YOLO26n SAHI (6 fatias)** | GPU FP32 | $640 \times 640$ ($\times 6$) | 38.74% | 68.85% | 21.91% | **95.23%** | 42.21% | 205 | 114 | 9 | 695.2 | 109.3 | 115.9 |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU INT8 | $736 \times 736$ | 33.15% | 60.12% | 18.35% | 83.79% | 38.29% | 587 | 497 | 20 | 55.0 | 51.3 | 55.0 |
| **YOLO26-Custom ($P_3$-Only)** | NPU INT8 | $736 \times 736$ | 36.43% | 63.99% | 20.81% | 93.08% | 42.33% | 292 | 172 | **7** | 223.2 | **173.0** | 223.2 |


## Figura 5.4: Decomposição de Tempos de Ciclo do Pipeline (ms/frame)

![Figura 5.4](figura5_4_decomposicao_tempos_pipeline/figura5_4_decomposicao_tempos_pipeline.png)
