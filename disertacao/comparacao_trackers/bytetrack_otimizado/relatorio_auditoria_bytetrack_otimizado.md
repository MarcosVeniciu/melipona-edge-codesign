# 🔬 Relatório de Auditoria — bytetrack_otimizado

- **Teste / Execução:** `bytetrack_otimizado`
- **Modelo Avaliado:** `rtdetr-l (2026-09-25-H04-M39)` (`Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/weights/best.pt`)
- **Complexidade Teórica:** `0.00 GOPs` (Calculado via Ultralytics model.info (720x720px))
- **Data da Auditoria:** 2026-10-10 15:49:02

## 📋 Configuração do Teste

| Item | Valor |
| :--- | :--- |
| **Nome do Teste (Pasta)** | `bytetrack_otimizado` |
| **Modelo** | `rtdetr-l (2026-09-25-H04-M39)` |
| **Formato** | `PyTorch (.pt)` |
| **Pesos do Modelo** | `Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/weights/best.pt` |
| **Complexidade Teórica (GOPs)** | `0.00 GOPs` (Calculado via Ultralytics model.info (720x720px)) |
| **Tracker** | `bytetrack` |
| **Tracker Config** | `src/auditorias/bytetrack_120fps_otimizado.yaml` |
| **Vídeo** | `/home/marcos.veniciu/melipona-tracking/mota_videos/dezembro/validation/120FPS/2025_12_12_h14_M59_S50_120FPS.mp4` |
| **Total Frames** | 1320 |
| **ROI** | `200,0` |
| **Área Entrada Colmeia** | `413,413,551,551` |
| **Conf Mínima (Auditoria)** | `0.01` |
| **IoU NMS** | `0.3` |
| **IoU Matching (Húngaro)** | `0.3` |
| **SAHI** | `720x720` overlap=`0.0` |
| **Dispositivo de Inferência** | `cuda:0` |
| **Tempo Inferência Hardware (GPU)** | `7.11s` |

### Parâmetros do Tracker

| Parâmetro | Valor |
| :--- | :--- |
| `area_entrada` | `413,413,551,551` |
| `byte_match_thresh` | `0.9` |
| `byte_track_thresh` | `0.35` |
| `iou_thresh_manual` | `0.6` |
| `limiar_movimento_estatico` | `3.2938` |
| `metodo_pos` | `nms` |
| `min_conf_pre_tracking` | `0.15` |
| `track_buffer` | `120` |

## 📦 Ground Truth

- **Total de anotações:** 1237
- **IDs únicos:** 5 → `[1, 5, 6, 7, 8]`
- **Frames com GT:** 1183 de 1320

| GT ID | Frames |
| :---: | :---: |
| 1 | 350 |
| 5 | 44 |
| 6 | 741 |
| 7 | 58 |
| 8 | 44 |

## 🎯 Análise do Detector (Sem Tracker)

### Confiança nas Detecções

| Tipo | Qtd | Média | Mediana | Std | Mín | Máx |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **TP** (Abelhas Reais) | 1233 | 0.7960 | 0.8019 | 0.0551 | 0.0106 | 0.8930 |
| **FP** (Alucinações) | 26470 | 0.0226 | 0.0165 | 0.0523 | 0.0100 | 0.8743 |

### Qualidade de Localização (IoU nos TPs)

- **IoU Médio:** 0.6384
- **IoU Mediano:** 0.6418
- **IoU Mínimo:** 0.3091

### Resumo Global

- **Total TP:** 1233
- **Total FP:** 26470
- **Total FN (Misses):** 4
- **Recall Global:** 99.68%
- **Precision Global:** 4.45%
- **Frames com GT mas sem detecção:** 0

### Detecção por GT ID

| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 350 | 350 | 100.0% | 0.7956 | 0.0146 | 0.8187 | 0.6711 |
| 5 | 44 | 43 | 97.7% | 0.7885 | 0.0289 | 0.8875 | 0.6198 |
| 6 | 741 | 741 | 100.0% | 0.7985 | 0.5805 | 0.8251 | 0.6250 |
| 7 | 58 | 57 | 98.3% | 0.7718 | 0.0106 | 0.8903 | 0.6353 |
| 8 | 44 | 42 | 95.5% | 0.7936 | 0.6993 | 0.8930 | 0.6269 |

### Recall por Limiar de Confiança (Thresholds-Chave)

| Limiar | Recall | Precision | TPs | FPs |
| :---: | ---: | ---: | ---: | ---: |
| 0.01 | 99.7% | 4.5% | 1233 | 26470 |
| 0.05 | 99.3% | 80.6% | 1228 | 295 |
| 0.10 | 99.3% | 87.1% | 1228 | 182 |
| 0.15 | 99.3% | 88.0% | 1228 | 167 |
| 0.20 | 99.3% | 88.3% | 1228 | 162 |
| 0.25 | 99.3% | 88.5% | 1228 | 159 |
| 0.30 | 99.3% | 89.0% | 1228 | 151 |
| 0.35 | 99.3% | 89.5% | 1228 | 144 |
| 0.40 | 99.3% | 89.6% | 1228 | 143 |
| 0.50 | 99.3% | 89.8% | 1228 | 140 |
| 0.60 | 99.2% | 90.4% | 1227 | 130 |
| 0.70 | 99.0% | 92.9% | 1224 | 94 |
| 0.80 | 56.9% | 99.2% | 704 | 6 |
| 0.90 | 0.0% | 0.0% | 0 | 0 |

## 🔄 Análise do Tracker (BYTETRACK)

- **Total TP (Tracker):** 1220
- **Total FP (Tracker):** 144
- **Total FN (Tracker):** 17

### Cobertura do Tracker por GT ID

| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |
| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | 350 | 350 | 350 | 100.0% | 100.0% | `[0, 2]` | 2 |
| 5 | 44 | 43 | 35 | 97.7% | 79.5% | `[1, 2]` | 2 |
| 6 | 741 | 741 | 741 | 100.0% | 100.0% | `[3, 5]` | 2 |
| 7 | 58 | 57 | 52 | 98.3% | 89.7% | `[5]` | 1 |
| 8 | 44 | 42 | 42 | 95.5% | 95.5% | `[5, 10]` | 2 |

## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)

- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `euclidiano` (Deslocamento Mínimo: `30.0 px`)
- **Persistência Mínima:** `3 frames`

### 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `3` | `0` | `1` | `3` | `4` | **100.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `3` | `0` | `1` | `3` | `4` | **80.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `3` | `0` | `0` | `4` | `3` | **100.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento ponta a ponta ($\|P_N - P_1\|$). Rápido, mas vulnerável a jitter de caixas em abelhas sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de oscilações aleatórias.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

### 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `3` | `3` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `1` | — |
| **Total Válido Analisado** | `4` | `4` | `100.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 8 (Predito) | 5 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 3 (Predito) | 1 (GT)
> - **IDs Classificados com Fluxo Válido:** 4 (Predito) | 4 (GT)

### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🟢 Entrando | `425.66 px` | `0.99` | `145.49 px` | `00:00:00.23 -> 00:00:00.33` | 28 -> 39 (12f) | (693.8, 475.0) (Fora) | (269.0, 502.6) (Dentro) |
| `#2` | 🟡 Incerto | `36.9 px` | `0.19` | `8.81 px` | `00:00:00.34 -> 00:00:03.64` | 41 -> 437 (357f) | (278.1, 537.8) (Dentro) | (254.9, 509.1) (Dentro) |
| `#5` | 🟢 Entrando | `431.56 px` | `0.61` | `56.47 px` | `00:00:06.78 -> 00:00:11.00` | 814 -> 1320 (459f) | (703.2, 538.5) (Fora) | (273.6, 497.6) (Dentro) |
| `#10` | 🟢 Entrando | `417.51 px` | `0.99` | `140.01 px` | `00:00:08.48 -> 00:00:08.57` | 1018 -> 1029 (12f) | (683.2, 541.8) (Fora) | (267.0, 508.5) (Dentro) |

### 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#5` | 🟢 Entrando | `485.97 px` | `00:00:00.23 -> 00:00:00.58` | 27 -> 70 (44f) | (744.8, 482.6) (Fora) | (259.2, 503.3) (Dentro) |
| `#6` | 🟡 Incerto | `33.57 px` | `00:00:03.49 -> 00:00:11.00` | 419 -> 1320 (741f) | (266.8, 471.4) (Dentro) | (273.2, 504.3) (Dentro) |
| `#7` | 🟢 Entrando | `494.56 px` | `00:00:06.77 -> 00:00:07.24` | 812 -> 869 (58f) | (757.3, 545.0) (Fora) | (264.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `504.17 px` | `00:00:08.47 -> 00:00:08.82` | 1016 -> 1059 (44f) | (763.6, 553.5) (Fora) | (262.5, 498.4) (Dentro) |

## 📈 Ciclo de Vida & Nível de Confiança por ID (Plotly Interativo)

Gráficos interativos em HTML para inspecionar a dinâmica temporal, trocas de ID e passagem pela área da colmeia:

- 🌐 **Dashboard Unificado (Todos os IDs):** [ciclo_vida_todos_ids.html](ciclo_vida_todos_ids.html)

### Gráficos Individuais por ID:

- [GT #1 — ciclo_vida_gt_id_1.html](gt_id_1/ciclo_vida_gt_id_1.html)
- [GT #5 — ciclo_vida_gt_id_5.html](gt_id_5/ciclo_vida_gt_id_5.html)
- [GT #6 — ciclo_vida_gt_id_6.html](gt_id_6/ciclo_vida_gt_id_6.html)
- [GT #7 — ciclo_vida_gt_id_7.html](gt_id_7/ciclo_vida_gt_id_7.html)
- [GT #8 — ciclo_vida_gt_id_8.html](gt_id_8/ciclo_vida_gt_id_8.html)

## 📊 Gráficos

### Distribuição de confiança: TP vs FP

![Distribuição de confiança: TP vs FP](/home/marcos.veniciu/melipona-tracking/disertacao/comparacao_trackers/bytetrack_otimizado/distribuicao_confianca_tp_fp.png)

### Recall e Precision por limiar de confiança

![Recall e Precision por limiar de confiança](/home/marcos.veniciu/melipona-tracking/disertacao/comparacao_trackers/bytetrack_otimizado/recall_precision_por_confianca.png)

### Detecção por GT ID

![Detecção por GT ID](/home/marcos.veniciu/melipona-tracking/disertacao/comparacao_trackers/bytetrack_otimizado/deteccao_por_gt_id.png)

### Distribuição de IoU nos TPs

![Distribuição de IoU nos TPs](/home/marcos.veniciu/melipona-tracking/disertacao/comparacao_trackers/bytetrack_otimizado/distribuicao_iou_tp.png)

### Mapa espacial dos Falsos Positivos

![Mapa espacial dos Falsos Positivos](/home/marcos.veniciu/melipona-tracking/disertacao/comparacao_trackers/bytetrack_otimizado/mapa_espacial_fp.png)

---

*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — 2026-10-10 15:49:02*
