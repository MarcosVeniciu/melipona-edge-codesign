# 🔬 Relatório de Auditoria — dezembro_120fps

- **Teste / Execução:** `dezembro_120fps`
- **Modelo Avaliado:** `yolo26n_batch1_nivel_3` (`disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef`)
- **Complexidade Teórica:** `5.20 GOPs` (Informado manualmente via CLI (--gops))
- **Data da Auditoria:** 2026-10-13 11:00:42

## 📋 Configuração do Teste

| Item | Valor |
| :--- | :--- |
| **Nome do Teste (Pasta)** | `dezembro_120fps` |
| **Modelo** | `yolo26n_batch1_nivel_3` |
| **Formato** | `Hailo Executable Format (.hef)` |
| **Pesos do Modelo** | `disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef` |
| **Complexidade Teórica (GOPs)** | `5.20 GOPs` (Informado manualmente via CLI (--gops)) |
| **Tracker** | `bytetrack` |
| **Tracker Config** | `disertacao/baterias_hef/tracker_config/bytetrack_120fps.yaml` |
| **Vídeo** | `/home/pi5/Desktop/melipona-tracking/mota_videos/dezembro/test/120FPS/2025_12_12_h14_M59_S50_120FPS.mp4` |
| **Total Frames** | 7157 |
| **ROI** | `200,0` |
| **Área Entrada Colmeia** | `413,413,551,551` |
| **Conf Mínima (Auditoria)** | `0.01` |
| **IoU NMS** | `0.5` |
| **IoU Matching (Húngaro)** | `0.3` |
| **SAHI** | `720x720` overlap=`0.0` |
| **Dispositivo de Inferência** | `hailo` |
| **Tempo Inferência Hardware (NPU Hailo)** | `128.41s` |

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
| **TP** (Abelhas Reais) | 6802 | 0.8316 | 0.8863 | 0.1155 | 0.0235 | 0.8863 |
| **FP** (Alucinações) | 634 | 0.1985 | 0.0392 | 0.2254 | 0.0235 | 0.7373 |

### Qualidade de Localização (IoU nos TPs)

- **IoU Médio:** 0.6483
- **IoU Mediano:** 0.6393
- **IoU Mínimo:** 0.3247

### Resumo Global

- **Total TP:** 6802
- **Total FP:** 634
- **Total FN (Misses):** 13
- **Recall Global:** 99.81%
- **Precision Global:** 91.47%
- **Frames com GT mas sem detecção:** 3

### Detecção por GT ID

| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5272 | 5272 | 100.0% | 0.8378 | 0.0235 | 0.8863 | 0.6552 |
| 2 | 52 | 51 | 98.1% | 0.8023 | 0.5020 | 0.8863 | 0.7230 |
| 3 | 46 | 44 | 95.7% | 0.7253 | 0.2588 | 0.8863 | 0.6946 |
| 4 | 38 | 36 | 94.7% | 0.7987 | 0.5020 | 0.8863 | 0.6428 |
| 5 | 44 | 43 | 97.7% | 0.8026 | 0.5020 | 0.8863 | 0.6349 |
| 6 | 1210 | 1210 | 100.0% | 0.8142 | 0.1098 | 0.8863 | 0.6137 |
| 7 | 58 | 55 | 94.8% | 0.8344 | 0.5020 | 0.8863 | 0.6815 |
| 8 | 44 | 42 | 95.5% | 0.8233 | 0.5020 | 0.8863 | 0.6703 |
| 9 | 51 | 49 | 96.1% | 0.7765 | 0.2588 | 0.8863 | 0.6014 |

### Recall por Limiar de Confiança (Thresholds-Chave)

| Limiar | Recall | Precision | TPs | FPs |
| :---: | ---: | ---: | ---: | ---: |
| 0.01 | 99.8% | 91.5% | 6802 | 634 |
| 0.05 | 99.6% | 95.8% | 6788 | 301 |
| 0.10 | 99.6% | 95.8% | 6788 | 301 |
| 0.15 | 99.5% | 96.5% | 6779 | 247 |
| 0.20 | 99.5% | 96.5% | 6779 | 247 |
| 0.25 | 99.5% | 96.5% | 6779 | 247 |
| 0.30 | 98.3% | 97.8% | 6698 | 150 |
| 0.35 | 98.3% | 97.8% | 6698 | 150 |
| 0.40 | 98.3% | 97.8% | 6698 | 150 |
| 0.50 | 98.3% | 97.8% | 6698 | 150 |
| 0.60 | 95.3% | 99.4% | 6494 | 41 |
| 0.70 | 95.3% | 99.4% | 6494 | 41 |
| 0.80 | 73.2% | 100.0% | 4992 | 0 |
| 0.90 | 0.0% | 0.0% | 0 | 0 |

## 🔄 Análise do Tracker (BYTETRACK)

- **Total TP (Tracker):** 6781
- **Total FP (Tracker):** 129
- **Total FN (Tracker):** 34

### Cobertura do Tracker por GT ID

| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |
| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | 5272 | 5272 | 5266 | 100.0% | 99.9% | `[1, 7, 9, 18, 21]` | 5 |
| 2 | 52 | 51 | 51 | 98.1% | 98.1% | `[1]` | 1 |
| 3 | 46 | 44 | 40 | 95.7% | 87.0% | `[7, 14]` | 2 |
| 4 | 38 | 36 | 35 | 94.7% | 92.1% | `[18]` | 1 |
| 5 | 44 | 43 | 42 | 97.7% | 95.5% | `[21]` | 1 |
| 6 | 1210 | 1210 | 1205 | 100.0% | 99.6% | `[25, 26, 27, 30]` | 4 |
| 7 | 58 | 55 | 52 | 94.8% | 89.7% | `[27]` | 1 |
| 8 | 44 | 42 | 42 | 95.5% | 95.5% | `[27, 28]` | 2 |
| 9 | 51 | 49 | 48 | 96.1% | 94.1% | `[30]` | 1 |

## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)

- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

### 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `6` | `1` | `0` | `4` | `7` | **87.5%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `6` | `1` | `1` | `3` | `8` | **114.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `6` | `1` | `0` | `4` | `7` | **100.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento ponta a ponta ($\|P_N - P_1\|$). Rápido, mas vulnerável a jitter de caixas em abelhas sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de oscilações aleatórias.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

### 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `6` | `6` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `1` | `1` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `7` | `7` | `100.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 11 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 4 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 7 (Predito) | 7 (GT)

### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `246.07 px` | `0.54` | `16.18 px` | `00:00:00.01 -> 00:00:06.91` | 1 -> 829 (829f) | (278.4, 515.0) (Dentro) | (470.7, 668.6) (Fora) |
| `#14` | 🟢 Entrando | `229.04 px` | `0.99` | `81.75 px` | `00:00:18.79 -> 00:00:18.83` | 2255 -> 2260 (6f) | (499.0, 484.4) (Fora) | (270.2, 494.1) (Dentro) |
| `#18` | 🟢 Entrando | `442.44 px` | `0.46` | `29.72 px` | `00:00:35.89 -> 00:00:44.31` | 4307 -> 5317 (945f) | (674.4, 634.7) (Fora) | (256.0, 490.9) (Dentro) |
| `#21` | 🟢 Entrando | `407.31 px` | `0.53` | `41.75 px` | `00:00:44.24 -> 00:00:47.62` | 5309 -> 5714 (362f) | (668.8, 472.6) (Fora) | (263.3, 510.8) (Dentro) |
| `#27` | 🟢 Entrando | `432.41 px` | `0.45` | `38.0 px` | `00:00:50.79 -> 00:00:58.56` | 6095 -> 7027 (874f) | (688.3, 533.1) (Fora) | (257.7, 494.0) (Dentro) |
| `#28` | 🟢 Entrando | `409.87 px` | `0.98` | `138.29 px` | `00:00:52.48 -> 00:00:52.58` | 6298 -> 6309 (12f) | (675.8, 538.7) (Fora) | (267.1, 508.0) (Dentro) |
| `#30` | 🟢 Entrando | `407.14 px` | `0.77` | `75.71 px` | `00:00:58.58 -> 00:00:59.64` | 7030 -> 7157 (100f) | (661.9, 601.3) (Fora) | (268.1, 497.8) (Dentro) |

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

![Distribuição de confiança: TP vs FP](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/distribuicao_confianca_tp_fp.png)

### Recall e Precision por limiar de confiança

![Recall e Precision por limiar de confiança](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/recall_precision_por_confianca.png)

### Detecção por GT ID

![Detecção por GT ID](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/deteccao_por_gt_id.png)

### Distribuição de IoU nos TPs

![Distribuição de IoU nos TPs](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/distribuicao_iou_tp.png)

### Mapa espacial dos Falsos Positivos

![Mapa espacial dos Falsos Positivos](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/mapa_espacial_fp.png)

---

*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — 2026-10-13 11:00:42*
