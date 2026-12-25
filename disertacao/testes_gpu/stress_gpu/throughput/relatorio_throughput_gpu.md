# 📊 Relatório de Throughput e Escalabilidade de Lote na GPU (CUDA)

- **Data da Execução:** 2026-10-14 02:25:35
- **Arquivo de Configuração:** `disertacao/baterias_gpu/bateria_stress_gpu.yaml`
- **Dispositivo:** `cuda:0`
- **Resolução Espacial:** `736x736`
- **Frames por Ensaio:** `300`

---

## 📈 Tabela Consolidada de Throughput e Latência (1 a 2048)

| modelo           |   batch_size | status               |     fps |   latencia_frame_ms |   latencia_batch_ms |   frames_processados |   tempo_total_s |
|:-----------------|-------------:|:---------------------|--------:|--------------------:|--------------------:|---------------------:|----------------:|
| rtdetr_l         |            1 | OK                   |  127.38 |                7.85 |                7.85 |                  300 |          2.3552 |
| rtdetr_l         |            2 | OK                   |  178.57 |                5.6  |               11.2  |                  300 |          1.68   |
| rtdetr_l         |            4 | OK                   |  231.3  |                4.32 |               17.29 |                  300 |          1.297  |
| rtdetr_l         |            8 | OK                   |  233.16 |                4.29 |               34.31 |                  296 |          1.2695 |
| rtdetr_l         |           16 | OK                   |  194.88 |                5.13 |               82.1  |                  288 |          1.4778 |
| rtdetr_l         |           32 | OK                   |  194.23 |                5.15 |              164.75 |                  288 |          1.4828 |
| rtdetr_l         |           64 | OK                   |  187.9  |                5.32 |              340.6  |                  256 |          1.3624 |
| rtdetr_l         |          128 | OK                   |  185.8  |                5.38 |              688.91 |                  256 |          1.3778 |
| rtdetr_l         |          256 | Falha (RuntimeError) |   -1    |               -1    |               -1    |                    0 |         -1      |
| rtdetr_l         |          512 | Falha (RuntimeError) |   -1    |               -1    |               -1    |                    0 |         -1      |
| rtdetr_l         |         1024 | Falha (RuntimeError) |   -1    |               -1    |               -1    |                    0 |         -1      |
| rtdetr_l         |         2048 | Falha (RuntimeError) |   -1    |               -1    |               -1    |                    0 |         -1      |
| yolo26n_standard |            1 | OK                   |  268.09 |                3.73 |                3.73 |                  300 |          1.119  |
| yolo26n_standard |            2 | OK                   |  467.96 |                2.14 |                4.27 |                  300 |          0.6411 |
| yolo26n_standard |            4 | OK                   |  732.95 |                1.36 |                5.46 |                  300 |          0.4093 |
| yolo26n_standard |            8 | OK                   |  945.97 |                1.06 |                8.46 |                  296 |          0.3129 |
| yolo26n_standard |           16 | OK                   |  903.6  |                1.11 |               17.71 |                  288 |          0.3187 |
| yolo26n_standard |           32 | OK                   |  879.76 |                1.14 |               36.37 |                  288 |          0.3274 |
| yolo26n_standard |           64 | OK                   |  797.74 |                1.25 |               80.23 |                  256 |          0.3209 |
| yolo26n_standard |          128 | OK                   |  794.6  |                1.26 |              161.09 |                  256 |          0.3222 |
| yolo26n_standard |          256 | OK                   |  774.84 |                1.29 |              330.39 |                  256 |          0.3304 |
| yolo26n_standard |          512 | OK                   |  735.49 |                1.36 |              696.13 |                  512 |          0.6961 |
| yolo26n_standard |         1024 | Falha (RuntimeError) |   -1    |               -1    |               -1    |                    0 |         -1      |
| yolo26n_standard |         2048 | Falha (RuntimeError) |   -1    |               -1    |               -1    |                    0 |         -1      |
| yolo26n_custom   |            1 | OK                   |  579.89 |                1.72 |                1.72 |                  300 |          0.5173 |
| yolo26n_custom   |            2 | OK                   |  871.3  |                1.15 |                2.3  |                  300 |          0.3443 |
| yolo26n_custom   |            4 | OK                   | 1176.14 |                0.85 |                3.4  |                  300 |          0.2551 |
| yolo26n_custom   |            8 | OK                   | 1216.93 |                0.82 |                6.57 |                  296 |          0.2432 |
| yolo26n_custom   |           16 | OK                   | 1069.67 |                0.93 |               14.96 |                  288 |          0.2692 |
| yolo26n_custom   |           32 | OK                   | 1029    |                0.97 |               31.1  |                  288 |          0.2799 |
| yolo26n_custom   |           64 | OK                   |  922.11 |                1.08 |               69.41 |                  256 |          0.2776 |
| yolo26n_custom   |          128 | OK                   |  934.35 |                1.07 |              136.99 |                  256 |          0.274  |
| yolo26n_custom   |          256 | OK                   |  927.75 |                1.08 |              275.94 |                  256 |          0.2759 |
| yolo26n_custom   |          512 | OK                   |  881.71 |                1.13 |              580.69 |                  512 |          0.5807 |
| yolo26n_custom   |         1024 | Falha (RuntimeError) |   -1    |               -1    |               -1    |                    0 |         -1      |
| yolo26n_custom   |         2048 | Falha (RuntimeError) |   -1    |               -1    |               -1    |                    0 |         -1      |

---
*Nota: Valores de FPS = -1.0 indicam esgotamento de memória VRAM (OOM - Out Of Memory).*  
*Gerado automaticamente por `src/teste_stress_GPU/stress_benchmark_gpu.py`.*
