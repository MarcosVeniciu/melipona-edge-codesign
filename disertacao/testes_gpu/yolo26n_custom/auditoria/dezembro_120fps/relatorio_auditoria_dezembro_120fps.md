# 🔬 Relatório de Auditoria — dezembro_120fps

- **Teste / Execução:** `dezembro_120fps`
- **Modelo Avaliado:** `2026-10-09-H03-M04` (`Modelos/dataset_v20/yolo26n_custon_28082026/treino_normal/2026-10-09-H03-M04/weights/best.pt`)
- **Complexidade Teórica:** `1.90 GOPs` (Informado manualmente via CLI (--gops))
- **Data da Auditoria:** 2026-10-14 01:57:50

## 📋 Configuração do Teste

| Item | Valor |
| :--- | :--- |
| **Nome do Teste (Pasta)** | `dezembro_120fps` |
| **Modelo** | `2026-10-09-H03-M04` |
| **Formato** | `PyTorch (.pt)` |
| **Pesos do Modelo** | `Modelos/dataset_v20/yolo26n_custon_28082026/treino_normal/2026-10-09-H03-M04/weights/best.pt` |
| **Complexidade Teórica (GOPs)** | `1.90 GOPs` (Informado manualmente via CLI (--gops)) |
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
| **Tempo Inferência Hardware (GPU)** | `25.72s` |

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
| **TP** (Abelhas Reais) | 6801 | 0.8121 | 0.8343 | 0.0794 | 0.0421 | 0.8994 |
| **FP** (Alucinações) | 490 | 0.2549 | 0.1201 | 0.2748 | 0.0100 | 0.8143 |

### Qualidade de Localização (IoU nos TPs)

- **IoU Médio:** 0.6877
- **IoU Mediano:** 0.6917
- **IoU Mínimo:** 0.3221

### Resumo Global

- **Total TP:** 6801
- **Total FP:** 490
- **Total FN (Misses):** 14
- **Recall Global:** 99.79%
- **Precision Global:** 93.28%
- **Frames com GT mas sem detecção:** 3

### Detecção por GT ID

| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5272 | 5272 | 100.0% | 0.8199 | 0.1038 | 0.8808 | 0.7018 |
| 2 | 52 | 51 | 98.1% | 0.7981 | 0.5114 | 0.8596 | 0.7910 |
| 3 | 46 | 44 | 95.7% | 0.6431 | 0.0421 | 0.8563 | 0.6730 |
| 4 | 38 | 36 | 94.7% | 0.7835 | 0.5609 | 0.8994 | 0.6736 |
| 5 | 44 | 43 | 97.7% | 0.7321 | 0.2840 | 0.8822 | 0.6586 |
| 6 | 1210 | 1210 | 100.0% | 0.7957 | 0.1328 | 0.8627 | 0.6308 |
| 7 | 58 | 54 | 93.1% | 0.7428 | 0.2994 | 0.8887 | 0.6621 |
| 8 | 44 | 42 | 95.5% | 0.7403 | 0.3634 | 0.8717 | 0.6471 |
| 9 | 51 | 49 | 96.1% | 0.7741 | 0.1653 | 0.8859 | 0.5811 |

### Recall por Limiar de Confiança (Thresholds-Chave)

| Limiar | Recall | Precision | TPs | FPs |
| :---: | ---: | ---: | ---: | ---: |
| 0.01 | 99.8% | 93.3% | 6801 | 490 |
| 0.05 | 99.8% | 96.1% | 6800 | 275 |
| 0.10 | 99.8% | 96.5% | 6800 | 249 |
| 0.15 | 99.7% | 96.7% | 6792 | 235 |
| 0.20 | 99.6% | 96.9% | 6788 | 217 |
| 0.25 | 99.5% | 97.1% | 6782 | 201 |
| 0.30 | 99.3% | 97.4% | 6771 | 180 |
| 0.35 | 99.2% | 97.7% | 6762 | 157 |
| 0.40 | 98.9% | 98.0% | 6740 | 139 |
| 0.50 | 98.3% | 98.3% | 6699 | 118 |
| 0.60 | 97.0% | 98.7% | 6610 | 89 |
| 0.70 | 93.8% | 99.0% | 6392 | 63 |
| 0.80 | 79.2% | 99.9% | 5396 | 3 |
| 0.90 | 0.0% | 0.0% | 0 | 0 |

## 🔄 Análise do Tracker (BYTETRACK)

- **Total TP (Tracker):** 6767
- **Total FP (Tracker):** 187
- **Total FN (Tracker):** 48

### Cobertura do Tracker por GT ID

| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |
| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | 5272 | 5272 | 5267 | 100.0% | 99.9% | `[0, 1, 8, 10]` | 4 |
| 2 | 52 | 51 | 51 | 98.1% | 98.1% | `[0]` | 1 |
| 3 | 46 | 44 | 32 | 95.7% | 69.6% | `[1]` | 1 |
| 4 | 38 | 36 | 35 | 94.7% | 92.1% | `[8]` | 1 |
| 5 | 44 | 43 | 40 | 97.7% | 90.9% | `[9, 10]` | 2 |
| 6 | 1210 | 1210 | 1209 | 100.0% | 99.9% | `[11, 12]` | 2 |
| 7 | 58 | 54 | 53 | 93.1% | 91.4% | `[12]` | 1 |
| 8 | 44 | 42 | 41 | 95.5% | 93.2% | `[12, 13]` | 2 |
| 9 | 51 | 49 | 39 | 96.1% | 76.5% | `[12]` | 1 |

## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)

- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

### 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `4` | `1` | `1` | `2` | `6` | **75.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `4` | `1` | `0` | `3` | `5` | **71.4%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `4` | `1` | `0` | `3` | `5` | **71.4%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento ponta a ponta ($\|P_N - P_1\|$). Rápido, mas vulnerável a jitter de caixas em abelhas sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de oscilações aleatórias.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

### 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `4` | `6` | `66.7%` |
| 🔵 **Saindo da Colmeia** | `1` | `1` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `5` | `7` | `71.4%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 8 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 3 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 5 (Predito) | 7 (GT)

### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#0` | 🔵 Saindo | `254.66 px` | `0.57` | `16.1 px` | `00:00:00.01 -> 00:00:06.91` | 1 -> 829 (829f) | (277.5, 516.9) (Dentro) | (476.3, 676.0) (Fora) |
| `#8` | 🟢 Entrando | `444.28 px` | `0.57` | `30.17 px` | `00:00:35.89 -> 00:00:44.31` | 4307 -> 5317 (943f) | (681.3, 638.2) (Fora) | (260.7, 495.1) (Dentro) |
| `#9` | 🟢 Entrando | `408.54 px` | `0.99` | `137.03 px` | `00:00:44.24 -> 00:00:44.33` | 5309 -> 5319 (10f) | (678.0, 481.1) (Fora) | (270.2, 505.0) (Dentro) |
| `#12` | 🟢 Entrando | `421.91 px` | `0.47` | `34.06 px` | `00:00:50.80 -> 00:00:59.64` | 6096 -> 7157 (978f) | (687.6, 543.4) (Fora) | (267.8, 501.5) (Dentro) |
| `#13` | 🟢 Entrando | `392.55 px` | `0.99` | `130.48 px` | `00:00:52.49 -> 00:00:52.58` | 6299 -> 6309 (11f) | (657.8, 537.1) (Fora) | (266.4, 507.7) (Dentro) |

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

![Distribuição de confiança: TP vs FP](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/distribuicao_confianca_tp_fp.png)

### Recall e Precision por limiar de confiança

![Recall e Precision por limiar de confiança](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/recall_precision_por_confianca.png)

### Detecção por GT ID

![Detecção por GT ID](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/deteccao_por_gt_id.png)

### Distribuição de IoU nos TPs

![Distribuição de IoU nos TPs](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/distribuicao_iou_tp.png)

### Mapa espacial dos Falsos Positivos

![Mapa espacial dos Falsos Positivos](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/mapa_espacial_fp.png)

---

*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — 2026-10-14 01:57:50*
