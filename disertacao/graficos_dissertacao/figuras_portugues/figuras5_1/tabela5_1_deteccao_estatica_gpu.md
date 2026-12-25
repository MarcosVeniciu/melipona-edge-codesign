# Métricas Consolidadas - Subseção 5.1

## Tabela 5.1: Desempenho Estático dos Detectores em GPU NVIDIA RTX 5090 (FP32, Batch 1)

> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.1):**
> *Título:* Desempenho Estático em GPU RTX 5090  
> *Fontes Primárias Auditadas:*  
> - `testes_gpu/yolo26n_custom/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/yolo11n/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/yolo26n_standard/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/yolo26n_sahi/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/yolo26n_nativo/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/rtdetr_l/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/yolo26x/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/execucao_suite_gpu.log`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

| Modelo | Enquadramento / Res. | Params | GFLOPs | Latência | FPS | Abelha $\text{mAP}_{50}$ | Abelha $\text{mAP}_{50\text{--}95}$ | Pólen $\text{mAP}_{50}$ | Pólen $\text{mAP}_{50\text{--}95}$ | Global $\text{mAP}_{50}$ | Global $\text{mAP}_{50\text{--}95}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO26-Custom** | ROI $720 \times 720$ (V20) | 109,5 k | 1.9 | 1.10 ms | 909.1 | 94.32% | 55.17% | 82.17% | 29.00% | 88.25% | 42.08% |
| **YOLO11n** | ROI $720 \times 720$ (V20) | 2,58 M | 6.3 | 2.50 ms | 400.0 | 96.96% | 57.36% | 92.00% | 32.50% | 94.48% | 44.93% |
| **YOLO26n Standard** | ROI $720 \times 720$ (V20) | 2,38 M | 5.2 | 3.00 ms | 333.3 | 95.11% | 57.58% | 91.13% | 34.50% | 93.12% | 46.04% |
| **YOLO26n SAHI** | Fatias $640 \times 640$ (V15) | 2,38 M | 5.2 | 3.00 ms | 333.3 | 96.10% | 60.38% | 90.82% | 39.05% | 93.46% | 49.71% |
| **YOLO26n Nativo** | Integral $1280 \times 720$ (V16) | 2,38 M | 5.2 | 3.20 ms | 312.5 | 94.88% | 58.52% | 89.00% | 35.64% | 91.94% | 47.08% |
| **RT-DETR-l (Baseline)** | ROI $720 \times 720$ (V19) | 31,99 M | 103.4 | 7.00 ms | 142.9 | 97.94% | 59.71% | 89.65% | 33.18% | 93.80% | 46.45% |
| **YOLO26x** | Integral $1280 \times 720$ (V16) | 55,64 M | 193.4 | 11.20 ms | 89.3 | 96.91% | 57.68% | 82.87% | 31.35% | 89.89% | 44.51% |


### Desempenho na Classe: `Global (TODAS)`

| Modelo | Resolução / Modo | Parâmetros | GFLOPs | Latência GPU | FPS GPU | Precisão ($P$) | Revocação ($R$) | $F_1$-Score | $\text{mAP}_{50}$ | $\text{mAP}_{50\text{--}95}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO26-Custom** | ROI $720 \times 720$ (V20) | 109,5 k | 1.9 | 1.10 ms | 909.1 | 91.28% | 86.30% | 88.72% | 88.25% | 42.08% |
| **YOLO11n** | ROI $720 \times 720$ (V20) | 2,58 M | 6.3 | 2.50 ms | 400.0 | 95.38% | 92.46% | 93.89% | 94.48% | 44.93% |
| **YOLO26n Standard** | ROI $720 \times 720$ (V20) | 2,38 M | 5.2 | 3.00 ms | 333.3 | 94.38% | 92.24% | 93.30% | 93.12% | 46.04% |
| **YOLO26n SAHI** | Fatias $640 \times 640$ (V15) | 2,38 M | 5.2 | 3.00 ms | 333.3 | 93.44% | 94.47% | 93.96% | 93.46% | 49.71% |
| **YOLO26n Nativo** | Integral $1280 \times 720$ (V16) | 2,38 M | 5.2 | 3.20 ms | 312.5 | 92.94% | 91.28% | 92.10% | 91.94% | 47.08% |
| **RT-DETR-l (Baseline)** | ROI $720 \times 720$ (V19) | 31,99 M | 103.4 | 7.00 ms | 142.9 | 90.12% | 95.62% | 92.79% | 93.80% | 46.45% |
| **YOLO26x** | Integral $1280 \times 720$ (V16) | 55,64 M | 193.4 | 11.20 ms | 89.3 | 95.34% | 89.25% | 92.19% | 89.89% | 44.51% |


### Desempenho na Classe: `Abelha (bee)`

| Modelo | Resolução / Modo | Parâmetros | GFLOPs | Latência GPU | FPS GPU | Precisão ($P$) | Revocação ($R$) | $F_1$-Score | $\text{mAP}_{50}$ | $\text{mAP}_{50\text{--}95}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO26-Custom** | ROI $720 \times 720$ (V20) | 109,5 k | 1.9 | 1.10 ms | 909.1 | 93.06% | 91.20% | 92.12% | 94.32% | 55.17% |
| **YOLO11n** | ROI $720 \times 720$ (V20) | 2,58 M | 6.3 | 2.50 ms | 400.0 | 96.52% | 94.22% | 95.36% | 96.96% | 57.36% |
| **YOLO26n Standard** | ROI $720 \times 720$ (V20) | 2,38 M | 5.2 | 3.00 ms | 333.3 | 96.66% | 93.78% | 95.20% | 95.11% | 57.58% |
| **YOLO26n SAHI** | Fatias $640 \times 640$ (V15) | 2,38 M | 5.2 | 3.00 ms | 333.3 | 93.59% | 96.53% | 95.03% | 96.10% | 60.38% |
| **YOLO26n Nativo** | Integral $1280 \times 720$ (V16) | 2,38 M | 5.2 | 3.20 ms | 312.5 | 95.41% | 93.52% | 94.46% | 94.88% | 58.52% |
| **RT-DETR-l (Baseline)** | ROI $720 \times 720$ (V19) | 31,99 M | 103.4 | 7.00 ms | 142.9 | 95.00% | 98.06% | 96.51% | 97.94% | 59.71% |
| **YOLO26x** | Integral $1280 \times 720$ (V16) | 55,64 M | 193.4 | 11.20 ms | 89.3 | 94.91% | 95.68% | 95.29% | 96.91% | 57.68% |


### Desempenho na Classe: `Pólen (pollen)`

| Modelo | Resolução / Modo | Parâmetros | GFLOPs | Latência GPU | FPS GPU | Precisão ($P$) | Revocação ($R$) | $F_1$-Score | $\text{mAP}_{50}$ | $\text{mAP}_{50\text{--}95}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO26-Custom** | ROI $720 \times 720$ (V20) | 109,5 k | 1.9 | 1.10 ms | 909.1 | 89.50% | 81.40% | 85.25% | 82.17% | 29.00% |
| **YOLO11n** | ROI $720 \times 720$ (V20) | 2,58 M | 6.3 | 2.50 ms | 400.0 | 94.23% | 90.70% | 92.43% | 92.00% | 32.50% |
| **YOLO26n Standard** | ROI $720 \times 720$ (V20) | 2,38 M | 5.2 | 3.00 ms | 333.3 | 92.10% | 90.70% | 91.39% | 91.13% | 34.50% |
| **YOLO26n SAHI** | Fatias $640 \times 640$ (V15) | 2,38 M | 5.2 | 3.00 ms | 333.3 | 93.30% | 92.42% | 92.86% | 90.82% | 39.05% |
| **YOLO26n Nativo** | Integral $1280 \times 720$ (V16) | 2,38 M | 5.2 | 3.20 ms | 312.5 | 90.47% | 89.03% | 89.75% | 89.00% | 35.64% |
| **RT-DETR-l (Baseline)** | ROI $720 \times 720$ (V19) | 31,99 M | 103.4 | 7.00 ms | 142.9 | 85.24% | 93.18% | 89.03% | 89.65% | 33.18% |
| **YOLO26x** | Integral $1280 \times 720$ (V16) | 55,64 M | 193.4 | 11.20 ms | 89.3 | 95.77% | 82.81% | 88.82% | 82.87% | 31.35% |


## Figura 5.1: Fronteira de Pareto estilo Ultralytics (mAP50 vs. Latência)

![Figura 5.1](figura5_1_pareto_gpu/figura5_1_pareto_gpu.png)
