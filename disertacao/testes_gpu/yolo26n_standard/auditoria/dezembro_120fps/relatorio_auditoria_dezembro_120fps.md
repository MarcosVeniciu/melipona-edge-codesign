# 🔬 Relatório de Auditoria — dezembro_120fps

- **Teste / Execução:** `dezembro_120fps`
- **Modelo Avaliado:** `2026-10-09-H02-M52` (`Modelos/dataset_v20/yolo26n/treino_normal/2026-10-09-H02-M52/weights/best.pt`)
- **Complexidade Teórica:** `5.20 GOPs` (Informado manualmente via CLI (--gops))
- **Data da Auditoria:** 2026-10-14 01:56:37

## 📋 Configuração do Teste

| Item | Valor |
| :--- | :--- |
| **Nome do Teste (Pasta)** | `dezembro_120fps` |
| **Modelo** | `2026-10-09-H02-M52` |
| **Formato** | `PyTorch (.pt)` |
| **Pesos do Modelo** | `Modelos/dataset_v20/yolo26n/treino_normal/2026-10-09-H02-M52/weights/best.pt` |
| **Complexidade Teórica (GOPs)** | `5.20 GOPs` (Informado manualmente via CLI (--gops)) |
| **Tracker** | `bytetrack` |
| **Tracker Config** | `disertacao/baterias_hef/tracker_config/bytetrack_120fps.yaml` |
| **Vídeo** | `/home/marcos.veniciu/melipona-tracking/mota_videos/dezembro/test/120FPS/2025_12_12_h14_M59_S50_120FPS.mp4` |
| **Total Frames** | 7157 |
| **ROI** | `200,0` |
| **Área Entrada Colmeia** | `413,413,551,551` |
| **Conf Mínima (Auditoria)** | `0.01` |
| **IoU NMS** | `0.5` |
| **IoU Matching (Húngaro)** | `0.3` |
| **SAHI** | `720x720` overlap=`0.0` |
| **Dispositivo de Inferência** | `cuda:0` |
| **Tempo Inferência Hardware (GPU)** | `50.90s` |

### Parâmetros do Tracker

| Parâmetro | Valor |
| :--- | :--- |
| `byte_match_thresh` | `0.9` |
| `byte_track_thresh` | `0.35` |
| `iou_thresh_manual` | `0.6` |
| `limiar_movimento_estatico` | `3.2938` |
| `metodo_pos` | `nms` |
| `min_conf_pre_tracking` | `0.15` |
| `track_buffer` | `120` |

## 📦 Ground Truth

- **Total de anotações:** 6815
- **IDs únicos:** 9 → `[1, 2, 3, 4, 5, 6, 7, 8, 9]`
- **Frames com GT:** 6749 de 7157

| GT ID | Frames |
| :---: | :---: |
| 1 | 5272 |
| 2 | 52 |
| 3 | 46 |
| 4 | 38 |
| 5 | 44 |
| 6 | 1210 |
| 7 | 58 |
| 8 | 44 |
| 9 | 51 |

## 🎯 Análise do Detector (Sem Tracker)

### Confiança nas Detecções

| Tipo | Qtd | Média | Mediana | Std | Mín | Máx |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **TP** (Abelhas Reais) | 6801 | 0.7709 | 0.7979 | 0.0995 | 0.0749 | 0.8695 |
| **FP** (Alucinações) | 547 | 0.1523 | 0.0395 | 0.1940 | 0.0102 | 0.7405 |

### Qualidade de Localização (IoU nos TPs)

- **IoU Médio:** 0.6905
- **IoU Mediano:** 0.6859
- **IoU Mínimo:** 0.3298

### Resumo Global

- **Total TP:** 6801
- **Total FP:** 547
- **Total FN (Misses):** 14
- **Recall Global:** 99.79%
- **Precision Global:** 92.56%
- **Frames com GT mas sem detecção:** 3

### Detecção por GT ID

| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5272 | 5272 | 100.0% | 0.7799 | 0.1016 | 0.8497 | 0.7001 |
| 2 | 52 | 51 | 98.1% | 0.7718 | 0.4910 | 0.8202 | 0.8108 |
| 3 | 46 | 44 | 95.7% | 0.6810 | 0.0891 | 0.8412 | 0.7098 |
| 4 | 38 | 36 | 94.7% | 0.7379 | 0.2772 | 0.8695 | 0.6854 |
| 5 | 44 | 43 | 97.7% | 0.7580 | 0.4957 | 0.8523 | 0.7069 |
| 6 | 1210 | 1210 | 100.0% | 0.7387 | 0.0749 | 0.8304 | 0.6467 |
| 7 | 58 | 54 | 93.1% | 0.7700 | 0.5133 | 0.8598 | 0.6856 |
| 8 | 44 | 42 | 95.5% | 0.7548 | 0.4127 | 0.8652 | 0.6724 |
| 9 | 51 | 49 | 96.1% | 0.7292 | 0.2434 | 0.8654 | 0.6162 |

### Recall por Limiar de Confiança (Thresholds-Chave)

| Limiar | Recall | Precision | TPs | FPs |
| :---: | ---: | ---: | ---: | ---: |
| 0.01 | 99.8% | 92.6% | 6801 | 547 |
| 0.05 | 99.8% | 96.5% | 6801 | 247 |
| 0.10 | 99.7% | 97.2% | 6797 | 195 |
| 0.15 | 99.7% | 97.5% | 6794 | 171 |
| 0.20 | 99.5% | 97.8% | 6784 | 155 |
| 0.25 | 99.2% | 98.0% | 6763 | 140 |
| 0.30 | 98.7% | 98.2% | 6728 | 126 |
| 0.35 | 98.2% | 98.5% | 6690 | 105 |
| 0.40 | 97.5% | 98.6% | 6642 | 92 |
| 0.50 | 95.8% | 99.2% | 6532 | 54 |
| 0.60 | 93.5% | 99.8% | 6375 | 15 |
| 0.70 | 89.6% | 100.0% | 6104 | 2 |
| 0.80 | 45.0% | 100.0% | 3069 | 0 |
| 0.90 | 0.0% | 0.0% | 0 | 0 |

## 🔄 Análise do Tracker (BYTETRACK)

- **Total TP (Tracker):** 6776
- **Total FP (Tracker):** 103
- **Total FN (Tracker):** 39

### Cobertura do Tracker por GT ID

| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |
| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | 5272 | 5272 | 5271 | 100.0% | 100.0% | `[0, 1, 4, 5]` | 4 |
| 2 | 52 | 51 | 51 | 98.1% | 98.1% | `[0]` | 1 |
| 3 | 46 | 44 | 42 | 95.7% | 91.3% | `[1, 3]` | 2 |
| 4 | 38 | 36 | 34 | 94.7% | 89.5% | `[4]` | 1 |
| 5 | 44 | 43 | 42 | 97.7% | 95.5% | `[5]` | 1 |
| 6 | 1210 | 1210 | 1201 | 100.0% | 99.3% | `[6, 7, 19]` | 3 |
| 7 | 58 | 54 | 54 | 93.1% | 93.1% | `[7]` | 1 |
| 8 | 44 | 42 | 42 | 95.5% | 95.5% | `[7, 8]` | 2 |
| 9 | 51 | 49 | 39 | 96.1% | 76.5% | `[19]` | 1 |

## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)

- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

### 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `5` | `1` | `0` | `3` | `6` | **75.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `5` | `1` | `1` | `2` | `7` | **100.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `5` | `1` | `0` | `3` | `6` | **85.7%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento ponta a ponta ($\|P_N - P_1\|$). Rápido, mas vulnerável a jitter de caixas em abelhas sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de oscilações aleatórias.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

### 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `5` | `6` | `83.3%` |
| 🔵 **Saindo da Colmeia** | `1` | `1` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `6` | `7` | `85.7%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 9 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 3 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 6 (Predito) | 7 (GT)

### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#0` | 🔵 Saindo | `252.38 px` | `0.60` | `15.8 px` | `00:00:00.01 -> 00:00:06.91` | 1 -> 829 (829f) | (278.2, 516.5) (Dentro) | (476.5, 672.6) (Fora) |
| `#3` | 🟢 Entrando | `375.12 px` | `0.99` | `124.43 px` | `00:00:18.77 -> 00:00:18.83` | 2252 -> 2260 (9f) | (643.8, 505.7) (Fora) | (268.7, 498.6) (Dentro) |
| `#4` | 🟢 Entrando | `412.57 px` | `0.60` | `26.43 px` | `00:00:35.90 -> 00:00:44.31` | 4308 -> 5317 (943f) | (651.1, 627.2) (Fora) | (260.1, 495.7) (Dentro) |
| `#5` | 🟢 Entrando | `414.71 px` | `0.66` | `41.78 px` | `00:00:44.24 -> 00:00:47.62` | 5309 -> 5714 (363f) | (672.0, 478.7) (Fora) | (258.5, 510.0) (Dentro) |
| `#7` | 🟢 Entrando | `426.8 px` | `0.56` | `35.55 px` | `00:00:50.80 -> 00:00:58.56` | 6096 -> 7027 (870f) | (683.2, 539.5) (Fora) | (258.5, 497.4) (Dentro) |
| `#8` | 🟢 Entrando | `418.29 px` | `0.99` | `140.68 px` | `00:00:52.48 -> 00:00:52.58` | 6298 -> 6309 (12f) | (682.9, 542.5) (Fora) | (266.0, 508.2) (Dentro) |

### 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `325.55 px` | `00:00:06.49 -> 00:00:06.92` | 779 -> 830 (52f) | (266.3, 496.2) (Dentro) | (518.1, 702.6) (Fora) |
| `#3` | 🟢 Entrando | `424.9 px` | `00:00:18.75 -> 00:00:19.12` | 2250 -> 2294 (45f) | (687.6, 529.1) (Fora) | (263.3, 506.6) (Dentro) |
| `#4` | 🟢 Entrando | `471.64 px` | `00:00:35.88 -> 00:00:36.17` | 4305 -> 4341 (37f) | (700.9, 656.4) (Fora) | (255.5, 501.3) (Dentro) |
| `#5` | 🟢 Entrando | `446.44 px` | `00:00:44.23 -> 00:00:44.58` | 5307 -> 5350 (44f) | (705.2, 482.6) (Fora) | (259.2, 503.3) (Dentro) |
| `#7` | 🟢 Entrando | `446.42 px` | `00:00:50.77 -> 00:00:51.24` | 6093 -> 6149 (57f) | (709.0, 544.1) (Fora) | (264.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `436.87 px` | `00:00:52.48 -> 00:00:52.83` | 6297 -> 6339 (43f) | (696.4, 549.0) (Fora) | (262.5, 498.4) (Dentro) |
| `#9` | 🟢 Entrando | `451.15 px` | `00:00:58.57 -> 00:00:58.98` | 7028 -> 7077 (50f) | (694.6, 623.0) (Fora) | (260.1, 501.7) (Dentro) |

## 📈 Ciclo de Vida & Nível de Confiança por ID (Plotly Interativo)

Gráficos interativos em HTML para inspecionar a dinâmica temporal, trocas de ID e passagem pela área da colmeia:

- 🌐 **Dashboard Unificado (Todos os IDs):** [ciclo_vida_todos_ids.html](ciclo_vida_todos_ids.html)

### Gráficos Individuais por ID:

- [GT #1 — ciclo_vida_gt_id_1.html](gt_id_1/ciclo_vida_gt_id_1.html)
- [GT #2 — ciclo_vida_gt_id_2.html](gt_id_2/ciclo_vida_gt_id_2.html)
- [GT #3 — ciclo_vida_gt_id_3.html](gt_id_3/ciclo_vida_gt_id_3.html)
- [GT #4 — ciclo_vida_gt_id_4.html](gt_id_4/ciclo_vida_gt_id_4.html)
- [GT #5 — ciclo_vida_gt_id_5.html](gt_id_5/ciclo_vida_gt_id_5.html)
- [GT #6 — ciclo_vida_gt_id_6.html](gt_id_6/ciclo_vida_gt_id_6.html)
- [GT #7 — ciclo_vida_gt_id_7.html](gt_id_7/ciclo_vida_gt_id_7.html)
- [GT #8 — ciclo_vida_gt_id_8.html](gt_id_8/ciclo_vida_gt_id_8.html)
- [GT #9 — ciclo_vida_gt_id_9.html](gt_id_9/ciclo_vida_gt_id_9.html)

## 📊 Gráficos

### Distribuição de confiança: TP vs FP

![Distribuição de confiança: TP vs FP](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/distribuicao_confianca_tp_fp.png)

### Recall e Precision por limiar de confiança

![Recall e Precision por limiar de confiança](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/recall_precision_por_confianca.png)

### Detecção por GT ID

![Detecção por GT ID](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/deteccao_por_gt_id.png)

### Distribuição de IoU nos TPs

![Distribuição de IoU nos TPs](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/distribuicao_iou_tp.png)

### Mapa espacial dos Falsos Positivos

![Mapa espacial dos Falsos Positivos](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/mapa_espacial_fp.png)

---

*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — 2026-10-14 01:56:37*
