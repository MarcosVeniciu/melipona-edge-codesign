# 🔬 Relatório de Auditoria — marco_120fps

- **Teste / Execução:** `marco_120fps`
- **Modelo Avaliado:** `yolo26n_batch1_nivel_3` (`disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef`)
- **Complexidade Teórica:** `5.20 GOPs` (Informado manualmente via CLI (--gops))
- **Data da Auditoria:** 2026-10-13 11:06:16

## 📋 Configuração do Teste

| Item | Valor |
| :--- | :--- |
| **Nome do Teste (Pasta)** | `marco_120fps` |
| **Modelo** | `yolo26n_batch1_nivel_3` |
| **Formato** | `Hailo Executable Format (.hef)` |
| **Pesos do Modelo** | `disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef` |
| **Complexidade Teórica (GOPs)** | `5.20 GOPs` (Informado manualmente via CLI (--gops)) |
| **Tracker** | `bytetrack` |
| **Tracker Config** | `disertacao/baterias_hef/tracker_config/bytetrack_120fps.yaml` |
| **Vídeo** | `/home/pi5/Desktop/melipona-tracking/mota_videos/marco/test/120FPS/12h00_Sol_a_Pino_120fps/12h00_Sol_a_Pino_120fps.mp4` |
| **Total Frames** | 1200 |
| **ROI** | `200,0` |
| **Área Entrada Colmeia** | `240,303,366,376` |
| **Conf Mínima (Auditoria)** | `0.01` |
| **IoU NMS** | `0.5` |
| **IoU Matching (Húngaro)** | `0.3` |
| **SAHI** | `720x720` overlap=`0.0` |
| **Dispositivo de Inferência** | `hailo` |
| **Tempo Inferência Hardware (NPU Hailo)** | `21.76s` |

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

- **Total de anotações:** 1033
- **IDs únicos:** 14 → `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]`
- **Frames com GT:** 922 de 1200

| GT ID | Frames |
| :---: | :---: |
| 1 | 67 |
| 2 | 40 |
| 3 | 34 |
| 4 | 64 |
| 5 | 11 |
| 6 | 33 |
| 7 | 69 |
| 8 | 307 |
| 9 | 50 |
| 10 | 97 |
| 11 | 32 |
| 12 | 136 |
| 13 | 57 |
| 14 | 36 |

## 🎯 Análise do Detector (Sem Tracker)

### Confiança nas Detecções

| Tipo | Qtd | Média | Mediana | Std | Mín | Máx |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **TP** (Abelhas Reais) | 918 | 0.5467 | 0.7373 | 0.2463 | 0.0235 | 0.8863 |
| **FP** (Alucinações) | 46 | 0.0905 | 0.0392 | 0.1140 | 0.0235 | 0.5020 |

### Qualidade de Localização (IoU nos TPs)

- **IoU Médio:** 0.6198
- **IoU Mediano:** 0.6232
- **IoU Mínimo:** 0.3191

### Resumo Global

- **Total TP:** 918
- **Total FP:** 46
- **Total FN (Misses):** 115
- **Recall Global:** 88.87%
- **Precision Global:** 95.23%
- **Frames com GT mas sem detecção:** 45

### Detecção por GT ID

| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 67 | 66 | 98.5% | 0.6519 | 0.0392 | 0.7373 | 0.5095 |
| 2 | 40 | 31 | 77.5% | 0.4663 | 0.0235 | 0.7373 | 0.6399 |
| 3 | 34 | 33 | 97.1% | 0.3990 | 0.0235 | 0.5020 | 0.5370 |
| 4 | 64 | 58 | 90.6% | 0.5826 | 0.0235 | 0.8863 | 0.6926 |
| 5 | 11 | 1 | 9.1% | 0.0235 | 0.0235 | 0.0235 | 0.7606 |
| 6 | 33 | 23 | 69.7% | 0.3870 | 0.1098 | 0.8863 | 0.6171 |
| 7 | 69 | 55 | 79.7% | 0.5482 | 0.0392 | 0.8863 | 0.6976 |
| 8 | 307 | 288 | 93.8% | 0.5137 | 0.0235 | 0.7373 | 0.6550 |
| 9 | 50 | 33 | 66.0% | 0.4989 | 0.0235 | 0.8863 | 0.7296 |
| 10 | 97 | 95 | 97.9% | 0.6217 | 0.0392 | 0.7373 | 0.5378 |
| 11 | 32 | 24 | 75.0% | 0.5366 | 0.0392 | 0.8863 | 0.6635 |
| 12 | 136 | 130 | 95.6% | 0.6036 | 0.0392 | 0.7373 | 0.5641 |
| 13 | 57 | 47 | 82.5% | 0.5572 | 0.0235 | 0.8863 | 0.6844 |
| 14 | 36 | 34 | 94.4% | 0.5105 | 0.0235 | 0.7373 | 0.5601 |

### Recall por Limiar de Confiança (Thresholds-Chave)

| Limiar | Recall | Precision | TPs | FPs |
| :---: | ---: | ---: | ---: | ---: |
| 0.01 | 88.9% | 95.2% | 918 | 46 |
| 0.05 | 82.0% | 98.2% | 847 | 16 |
| 0.10 | 82.0% | 98.2% | 847 | 16 |
| 0.15 | 78.0% | 99.1% | 806 | 7 |
| 0.20 | 78.0% | 99.1% | 806 | 7 |
| 0.25 | 78.0% | 99.1% | 806 | 7 |
| 0.30 | 67.3% | 99.7% | 695 | 2 |
| 0.35 | 67.3% | 99.7% | 695 | 2 |
| 0.40 | 67.3% | 99.7% | 695 | 2 |
| 0.50 | 67.3% | 99.7% | 695 | 2 |
| 0.60 | 46.9% | 100.0% | 484 | 0 |
| 0.70 | 46.9% | 100.0% | 484 | 0 |
| 0.80 | 2.3% | 100.0% | 24 | 0 |
| 0.90 | 0.0% | 0.0% | 0 | 0 |

## 🔄 Análise do Tracker (BYTETRACK)

- **Total TP (Tracker):** 728
- **Total FP (Tracker):** 0
- **Total FN (Tracker):** 305

### Cobertura do Tracker por GT ID

| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |
| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | 67 | 66 | 57 | 98.5% | 85.1% | `[61]` | 1 |
| 2 | 40 | 31 | 17 | 77.5% | 42.5% | `[61]` | 1 |
| 3 | 34 | 33 | 32 | 97.1% | 94.1% | `[61]` | 1 |
| 4 | 64 | 58 | 40 | 90.6% | 62.5% | `[76]` | 1 |
| 5 | 11 | 1 | 0 | 9.1% | 0.0% | `[]` | 0 |
| 6 | 33 | 23 | 7 | 69.7% | 21.2% | `[61, 76, 77]` | 3 |
| 7 | 69 | 55 | 45 | 79.7% | 65.2% | `[61, 76]` | 2 |
| 8 | 307 | 288 | 215 | 93.8% | 70.0% | `[76]` | 1 |
| 9 | 50 | 33 | 17 | 66.0% | 34.0% | `[76]` | 1 |
| 10 | 97 | 95 | 93 | 97.9% | 95.9% | `[76]` | 1 |
| 11 | 32 | 24 | 16 | 75.0% | 50.0% | `[76, 97]` | 2 |
| 12 | 136 | 130 | 126 | 95.6% | 92.6% | `[76]` | 1 |
| 13 | 57 | 47 | 34 | 82.5% | 59.6% | `[76, 103, 107]` | 3 |
| 14 | 36 | 34 | 29 | 94.4% | 80.6% | `[76]` | 1 |

## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)

- **Área da Entrada (Original 1280x720):** `(240, 303, 366, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(40, 303, 166, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

### 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `1` | `0` | `1` | `1` | `2` | **25.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `1` | `2` | `1` | **11.1%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `1` | `2` | `1` | **12.5%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento ponta a ponta ($\|P_N - P_1\|$). Rápido, mas vulnerável a jitter de caixas em abelhas sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de oscilações aleatórias.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

### 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `7` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `1` | — |
| **Total Válido Analisado** | `1` | `8` | `12.5%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 6 (Predito) | 14 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 3 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 2 (Predito) | 6 (GT)
> - **IDs Classificados com Fluxo Válido:** 1 (Predito) | 8 (GT)

### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#97` | 🟡 Incerto | `94.08 px` | `1.00` | `34.6 px` | `00:00:07.10 -> 00:00:07.12` | 852 -> 855 (4f) | (645.2, 320.8) (Fora) | (551.1, 323.1) (Fora) |

### 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🟢 Entrando | `615.02 px` | `00:00:00.43 -> 00:00:00.76` | 52 -> 91 (40f) | (706.2, 346.1) (Fora) | (91.2, 353.4) (Dentro) |
| `#4` | 🟢 Entrando | `636.5 px` | `00:00:01.31 -> 00:00:01.83` | 157 -> 220 (64f) | (713.4, 488.1) (Fora) | (90.9, 355.6) (Dentro) |
| `#5` | 🟡 Incerto | `79.65 px` | `00:00:01.39 -> 00:00:01.48` | 167 -> 177 (11f) | (708.0, 500.4) (Fora) | (712.4, 420.8) (Fora) |
| `#6` | 🟢 Entrando | `613.33 px` | `00:00:01.99 -> 00:00:02.26` | 239 -> 271 (33f) | (708.8, 403.7) (Fora) | (97.7, 351.3) (Dentro) |
| `#7` | 🟢 Entrando | `615.75 px` | `00:00:02.09 -> 00:00:02.66` | 251 -> 319 (69f) | (708.9, 367.0) (Fora) | (93.3, 355.9) (Dentro) |
| `#9` | 🟢 Entrando | `619.64 px` | `00:00:05.38 -> 00:00:05.78` | 645 -> 694 (50f) | (708.3, 380.2) (Fora) | (89.0, 359.5) (Dentro) |
| `#11` | 🟢 Entrando | `621.8 px` | `00:00:07.08 -> 00:00:07.33` | 849 -> 880 (32f) | (710.4, 335.2) (Fora) | (89.0, 358.1) (Dentro) |
| `#13` | 🟢 Entrando | `626.52 px` | `00:00:09.19 -> 00:00:09.66` | 1103 -> 1159 (57f) | (709.1, 466.1) (Fora) | (92.9, 352.9) (Dentro) |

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
- [GT #10 — ciclo_vida_gt_id_10.html](gt_id_10/ciclo_vida_gt_id_10.html)
- [GT #11 — ciclo_vida_gt_id_11.html](gt_id_11/ciclo_vida_gt_id_11.html)
- [GT #12 — ciclo_vida_gt_id_12.html](gt_id_12/ciclo_vida_gt_id_12.html)
- [GT #13 — ciclo_vida_gt_id_13.html](gt_id_13/ciclo_vida_gt_id_13.html)
- [GT #14 — ciclo_vida_gt_id_14.html](gt_id_14/ciclo_vida_gt_id_14.html)

## 📊 Gráficos

### Distribuição de confiança: TP vs FP

![Distribuição de confiança: TP vs FP](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/marco_120fps/distribuicao_confianca_tp_fp.png)

### Recall e Precision por limiar de confiança

![Recall e Precision por limiar de confiança](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/marco_120fps/recall_precision_por_confianca.png)

### Detecção por GT ID

![Detecção por GT ID](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/marco_120fps/deteccao_por_gt_id.png)

### Distribuição de IoU nos TPs

![Distribuição de IoU nos TPs](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/marco_120fps/distribuicao_iou_tp.png)

### Mapa espacial dos Falsos Positivos

![Mapa espacial dos Falsos Positivos](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_standard/auditoria/marco_120fps/mapa_espacial_fp.png)

---

*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — 2026-10-13 11:06:16*
