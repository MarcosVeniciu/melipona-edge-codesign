# Métricas Consolidadas - Subseção 5.2

## Tabela 5.2: Pareamento Direto GPU (FP32) vs. NPU Hailo-8L (INT8) no Dataset V20 ($736 \times 736$)

> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.2):**
> *Título:* Pareamento Direto GPU FP32 vs. NPU INT8 (Dataset V20)  
> *Fontes Primárias Auditadas:*  
> - `testes_gpu/yolo26n_custom/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/yolo26n_standard/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/execucao_suite_gpu.log`  
> - `testes_raspberry/yolo26n_custom/inferencia/batch_1/metricas_modelos_validacao_hef.csv`  
> - `testes_raspberry/yolo26n_standard/inferencia/batch_1/metricas_modelos_validacao_hef.csv`  
> - `modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef`  
> - `modelos_raspberry/yolo26n_batch1_nivel_3.hef`  
> - `modelos_raspberry/relatorio_cientifico_compilacao_hailo_dissertacao.md`  
> - `testes_gpu/rtdetr_l/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_gpu/rtdetr_l/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> - `testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> - `testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> - `testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> - `testes_raspberry/yolo26n_custom/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_raspberry/yolo26n_custom/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

| Modelo | Dispositivo | Formato | Contexto / HEF | Classe | Precisão ($P$) | Revocação ($R$) | $\text{mAP}_{50}$ | $\text{mAP}_{50\text{--}95}$ | $\Delta\,\text{mAP}_{50}$ | $\Delta\,\text{mAP}_{50\text{--}95}$ | Latência | FPS |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YOLO26-Custom ($P_3$-Only)** | GPU RTX 5090 | FP32 | — | Abelha (bee) | 93.06% | 91.20% | 94.32% | 55.17% | — | — | 1.10 ms | 909.1 |
| **YOLO26-Custom ($P_3$-Only)** | NPU Hailo-8L | INT8 | 3.01 MB / 2.87 MiB (Single) | Abelha (bee) | 94.51% | 94.66% | 93.94% | 54.14% | **-0.38 pp** | **-1.03 pp** | 4.38 ms | 228.3 |
| **YOLO26-Custom ($P_3$-Only)** | GPU RTX 5090 | FP32 | — | Pólen (pollen) | 89.50% | 81.40% | 82.17% | 29.00% | — | — | 1.10 ms | 909.1 |
| **YOLO26-Custom ($P_3$-Only)** | NPU Hailo-8L | INT8 | 3.01 MB / 2.87 MiB (Single) | Pólen (pollen) | 88.10% | 86.05% | 82.94% | 27.04% | **+0.77 pp** | **-1.96 pp** | 4.38 ms | 228.3 |
| **YOLO26-Custom ($P_3$-Only)** | GPU RTX 5090 | FP32 | — | Global (Todas) | 91.28% | 86.30% | 88.25% | 42.08% | — | — | 1.10 ms | 909.1 |
| **YOLO26-Custom ($P_3$-Only)** | NPU Hailo-8L | INT8 | 3.01 MB / 2.87 MiB (Single) | Global (Todas) | 91.30% | 90.35% | 88.44% | 40.59% | **+0.19 pp** | **-1.49 pp** | 4.38 ms | 228.3 |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU RTX 5090 | FP32 | — | Abelha (bee) | 96.66% | 93.78% | 95.11% | 57.58% | — | — | 3.00 ms | 333.3 |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU Hailo-8L | INT8 | 13.45 MB / 12.83 MiB (Multi (4 Ctx)) | Abelha (bee) | 93.23% | 95.79% | 94.60% | 39.51% | **-0.51 pp** | **-18.07 pp** | 17.93 ms | 55.8 |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU RTX 5090 | FP32 | — | Pólen (pollen) | 92.10% | 90.70% | 91.13% | 34.50% | — | — | 3.00 ms | 333.3 |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU Hailo-8L | INT8 | 13.45 MB / 12.83 MiB (Multi (4 Ctx)) | Pólen (pollen) | 70.45% | 72.09% | 57.88% | 11.64% | **-33.25 pp** | **-22.86 pp** | 17.93 ms | 55.8 |
| **YOLO26n Standard ($P_3$--$P_5$)** | GPU RTX 5090 | FP32 | — | Global (Todas) | 94.38% | 92.24% | 93.12% | 46.04% | — | — | 3.00 ms | 333.3 |
| **YOLO26n Standard ($P_3$--$P_5$)** | NPU Hailo-8L | INT8 | 13.45 MB / 12.83 MiB (Multi (4 Ctx)) | Global (Todas) | 81.84% | 83.94% | 76.24% | 25.57% | **-16.88 pp** | **-20.47 pp** | 17.93 ms | 55.8 |


## Tabela 5.3: Diagnóstico e Inspeção Quadro a Quadro (Dezembro 120 FPS, 6.815 GTs)

> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.2):**
> *Título:* Tabela 5.3: Diagnóstico e Inspeção Quadro a Quadro  
> *Fontes Primárias Auditadas:*  
> - `testes_gpu/yolo26n_custom/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/yolo26n_standard/inferencia/batch_1/metricas_modelos_validacao.csv`  
> - `testes_gpu/execucao_suite_gpu.log`  
> - `testes_raspberry/yolo26n_custom/inferencia/batch_1/metricas_modelos_validacao_hef.csv`  
> - `testes_raspberry/yolo26n_standard/inferencia/batch_1/metricas_modelos_validacao_hef.csv`  
> - `modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef`  
> - `modelos_raspberry/yolo26n_batch1_nivel_3.hef`  
> - `modelos_raspberry/relatorio_cientifico_compilacao_hailo_dissertacao.md`  
> - `testes_gpu/rtdetr_l/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_gpu/rtdetr_l/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> - `testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> - `testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> - `testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> - `testes_raspberry/yolo26n_custom/auditoria/dezembro_120fps/relatorio_auditoria_*.md`  
> - `testes_raspberry/yolo26n_custom/auditoria/dezembro_120fps/recall_por_confianca.csv`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

| Modelo / Plataforma | Formato | Recall (0.01) | Precisão (0.01) | IoU Médio TP | Conf. Média TP | Conf. Média FP | Gap Confiança ($\Delta$) | TP (Tracker) | FP (Tracker) | Filtragem FP |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RT-DETR-l (Baseline)** | GPU (PyTorch) | 99,88% | 2,91% | 0,6896 | 0,8014 | 0,0190 | **+0,7824** | 6.774 | 285 | 226.864 (99,9%) |
| **YOLO26n Standard** | GPU (PyTorch) | 99,79% | 92,56% | 0,6905 | 0,7709 | 0,1523 | **+0,6186** | 6.776 | 103 | 444 (81,2%) |
| **YOLO26n Standard** | NPU (Hailo INT8) | 99,81% | 91,47% | 0,6483 | 0,8316 | 0,1985 | **+0,6331** | 6.781 | 129 | 505 (79,7%) |
| **YOLO26-Custom** | GPU (PyTorch) | 99,79% | 93,28% | 0,6877 | 0,8121 | 0,2549 | **+0,5572** | 6.767 | 187 | 303 (61,8%) |
| **YOLO26-Custom** | NPU (Hailo INT8) | 99,79% | 94,29% | 0,6851 | 0,8129 | 0,2844 | **+0,5285** | 6.770 | 173 | 239 (58,0%) |


## Figura 5.2: Curvas de Confiança e Razão Sinal-Ruído na NPU Hailo-8L

![Figura 5.2](figura5_2_curvas_confianca_fp32_int8/figura5_2_curvas_confianca_fp32_int8.png)
