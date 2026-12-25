# Tabela 5.9: Escalabilidade de Lote (Batching), Desempenho e Eficiência Energética

> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.7):**
> *Título:* Tabela 5.9: Escalabilidade de Lote (Batching) e Eficiência Energética  
> *Fontes Primárias Auditadas:*  
> - `testes_gpu/stress_gpu/throughput/resultado_throughput_gpu.csv`  
> - `testes_raspberry/stress_npu/throughput/metricas_stress_yolo26n_custom_batch1_nivel_3.csv`  
> - `testes_raspberry/stress_npu/throughput/metricas_stress_yolo26n_batch1_nivel_3.csv`  
> - `testes_raspberry/stress_npu/termico_energia_custom/metricas_stress_yolo26n_custom_batch1_nivel_3.csv`  
> - `testes_raspberry/stress_npu/termico_energia_standard/metricas_stress_yolo26n_batch1_nivel_3.csv`  
> - `modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef`  
> - `modelos_raspberry/yolo26n_batch1_nivel_3.hef`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

Comparativo do comportamento de saturação de lote na NPU Hailo-8L ($B \in [1, 120]$) e na GPU RTX 5090 ($B \in [1, 2048]$).

## Parte A: NPU Hailo-8L (Raspberry Pi 5) — Baterias de Throughput e Estresse Térmico

| Modelo / Configuração | Lote ($B$) | Throughput (FPS) | Latência / Frame (ms) | Temp NPU Média (°C) | Temp NPU Máx (°C) | Potência Média (W) | Eficiência (Frames/J) | FPS / Watt | Status / Regime |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **YOLO26-Custom (Single-Context, 1.9G)** | | | | | | | | | |
| | 1 | 206.61 | 4.84 ms | 39.9 °C | 40.1 °C | 2.84 W | 79.07 | 72.86 | Ótimo Streaming |
| | 8 | 344.00 | 2.91 ms | 40.4 °C | 40.6 °C | 2.94 W | 117.90 | 116.88 | Operacional |
| | 16 | 377.42 | 2.65 ms | 40.7 °C | 40.9 °C | 3.46 W | 117.73 | 108.92 | Operacional |
| | 32 | 388.86 | 2.57 ms | 41.0 °C | 41.2 °C | 3.06 W | 161.59 | 126.98 | Operacional |
| | 42 | 345.18 | 2.90 ms | 41.2 °C | 41.3 °C | 3.80 W | 94.22 | 90.93 | Operacional |
| | 60 | 370.17 | 2.70 ms | 41.5 °C | 41.6 °C | 3.22 W | 121.45 | 115.09 | Operacional |
| | 90 | 479.58 | 2.09 ms | 41.7 °C | 41.9 °C | 2.83 W | 308.04 | 169.62 | 🏆 Pico Vazão |
| | 120 | 373.74 | 2.68 ms | 41.9 °C | 42.1 °C | 3.29 W | 130.00 | 113.57 | Operacional |
| **YOLO26n Standard (Multi-Context, 5.2G)** | | | | | | | | | |
| | 1 | 56.73 | 17.63 ms | 41.6 °C | 41.7 °C | 2.49 W | 22.95 | 22.80 | Gargalo Multi-Ctx |
| | 8 | 60.93 | 16.41 ms | 41.9 °C | 42.0 °C | 3.07 W | 19.88 | 19.86 | Gargalo Multi-Ctx |
| | 16 | 64.77 | 15.44 ms | 42.1 °C | 42.2 °C | 3.00 W | 23.04 | 21.57 | Gargalo Multi-Ctx |
| | 32 | 65.42 | 15.29 ms | 42.1 °C | 42.2 °C | 2.88 W | 22.82 | 22.72 | Gargalo Multi-Ctx |
| | 42 | 64.50 | 15.50 ms | 42.2 °C | 42.3 °C | 2.80 W | 27.23 | 23.04 | Gargalo Multi-Ctx |
| | 60 | 61.94 | 16.14 ms | 42.2 °C | 42.3 °C | 2.97 W | 21.01 | 20.85 | Gargalo Multi-Ctx |
| | 90 | 79.60 | 12.56 ms | 42.3 °C | 42.4 °C | 2.43 W | 57.71 | 32.72 | Pico Standard |
| | 120 | 61.55 | 16.25 ms | 42.3 °C | 42.4 °C | 2.48 W | 25.45 | 24.79 | Gargalo Multi-Ctx |

## Parte B: Workstation GPU RTX 5090 (FP32) — Escalabilidade de Lote e Limite de VRAM

| Modelo | Lote ($B$) | Throughput (FPS) | Latência / Frame (ms) | Latência / Batch (ms) | Status / Observação |
| :--- | :---: | ---: | ---: | ---: | :--- |
| **YOLO26-Custom (P3-Only, 1.9G)** | | | | | |
| | 1 | 579.89 | 1.72 ms | 1.72 ms | ✅ OK |
| | 2 | 871.30 | 1.15 ms | 2.30 ms | ✅ OK |
| | 4 | 1176.14 | 0.85 ms | 3.40 ms | ✅ OK |
| | 8 | 1216.93 | 0.82 ms | 6.57 ms | ✅ OK 🏆 Knee Point |
| | 16 | 1069.67 | 0.93 ms | 14.96 ms | ✅ OK |
| | 32 | 1029.00 | 0.97 ms | 31.10 ms | ✅ OK |
| | 64 | 922.11 | 1.08 ms | 69.41 ms | ✅ OK |
| | 128 | 934.35 | 1.07 ms | 136.99 ms | ✅ OK |
| | 256 | 927.75 | 1.08 ms | 275.94 ms | ✅ OK |
| | 512 | 881.71 | 1.13 ms | 580.69 ms | ✅ OK |
| | 1024 | — | — | — | ❌ Falha (RuntimeError) |
| | 2048 | — | — | — | ❌ Falha (RuntimeError) |
| **YOLO26n Standard (Multi-Scale, 5.2G)** | | | | | |
| | 1 | 268.09 | 3.73 ms | 3.73 ms | ✅ OK |
| | 2 | 467.96 | 2.14 ms | 4.27 ms | ✅ OK |
| | 4 | 732.95 | 1.36 ms | 5.46 ms | ✅ OK |
| | 8 | 945.97 | 1.06 ms | 8.46 ms | ✅ OK 🏆 Knee Point |
| | 16 | 903.60 | 1.11 ms | 17.71 ms | ✅ OK |
| | 32 | 879.76 | 1.14 ms | 36.37 ms | ✅ OK |
| | 64 | 797.74 | 1.25 ms | 80.23 ms | ✅ OK |
| | 128 | 794.60 | 1.26 ms | 161.09 ms | ✅ OK |
| | 256 | 774.84 | 1.29 ms | 330.39 ms | ✅ OK |
| | 512 | 735.49 | 1.36 ms | 696.13 ms | ✅ OK |
| | 1024 | — | — | — | ❌ Falha (RuntimeError) |
| | 2048 | — | — | — | ❌ Falha (RuntimeError) |
| **RT-DETR-l (Transformer, 110G)** | | | | | |
| | 1 | 127.38 | 7.85 ms | 7.85 ms | ✅ OK |
| | 2 | 178.57 | 5.60 ms | 11.20 ms | ✅ OK |
| | 4 | 231.30 | 4.32 ms | 17.29 ms | ✅ OK |
| | 8 | 233.16 | 4.29 ms | 34.31 ms | ✅ OK 🏆 Knee Point |
| | 16 | 194.88 | 5.13 ms | 82.10 ms | ✅ OK |
| | 32 | 194.23 | 5.15 ms | 164.75 ms | ✅ OK |
| | 64 | 187.90 | 5.32 ms | 340.60 ms | ✅ OK |
| | 128 | 185.80 | 5.38 ms | 688.91 ms | ✅ OK |
| | 256 | — | — | — | ❌ Falha (RuntimeError) |
| | 512 | — | — | — | ❌ Falha (RuntimeError) |
| | 1024 | — | — | — | ❌ Falha (RuntimeError) |
| | 2048 | — | — | — | ❌ Falha (RuntimeError) |
