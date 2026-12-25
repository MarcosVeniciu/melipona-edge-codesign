# 🔬 Relatório de Auditoria — marco_120fps

- **Teste / Execução:** `marco_120fps`
- **Modelo Avaliado:** `yolo26n_custom_batch1_nivel_3` (`disertacao/modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef`)
- **Complexidade Teórica:** `1.90 GOPs` (Informado manualmente via CLI (--gops))
- **Data da Auditoria:** 2026-10-13 11:07:21

## 📋 Configuração do Teste

| Item | Valor |
| :--- | :--- |
| **Nome do Teste (Pasta)** | `marco_120fps` |
| **Modelo** | `yolo26n_custom_batch1_nivel_3` |
| **Formato** | `Hailo Executable Format (.hef)` |
| **Pesos do Modelo** | `disertacao/modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef` |
| **Complexidade Teórica (GOPs)** | `1.90 GOPs` (Informado manualmente via CLI (--gops)) |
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
| **Tempo Inferência Hardware (NPU Hailo)** | `5.43s` |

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
| **TP** (Abelhas Reais) | 920 | 0.5194 | 0.5947 | 0.2402 | 0.0145 | 0.8226 |
| **FP** (Alucinações) | 2793 | 0.0893 | 0.0307 | 0.0994 | 0.0145 | 0.5000 |

### Qualidade de Localização (IoU nos TPs)

- **IoU Médio:** 0.7222
- **IoU Mediano:** 0.7382
- **IoU Mínimo:** 0.3097

### Resumo Global

- **Total TP:** 920
- **Total FP:** 2793
- **Total FN (Misses):** 113
- **Recall Global:** 89.06%
- **Precision Global:** 24.78%
- **Frames com GT mas sem detecção:** 53

### Detecção por GT ID

| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 67 | 61 | 91.0% | 0.5789 | 0.0307 | 0.7596 | 0.7160 |
| 2 | 40 | 30 | 75.0% | 0.3447 | 0.0145 | 0.8226 | 0.6536 |
| 3 | 34 | 34 | 100.0% | 0.5230 | 0.0911 | 0.7596 | 0.7402 |
| 4 | 64 | 60 | 93.8% | 0.4970 | 0.0639 | 0.8226 | 0.7320 |
| 5 | 11 | 2 | 18.2% | 0.1843 | 0.1282 | 0.2404 | 0.6890 |
| 6 | 33 | 22 | 66.7% | 0.3070 | 0.0212 | 0.8226 | 0.6485 |
| 7 | 69 | 58 | 84.1% | 0.4418 | 0.0145 | 0.8226 | 0.7232 |
| 8 | 307 | 281 | 91.5% | 0.5432 | 0.0145 | 0.8226 | 0.7507 |
| 9 | 50 | 37 | 74.0% | 0.3872 | 0.0145 | 0.8226 | 0.6751 |
| 10 | 97 | 96 | 99.0% | 0.5946 | 0.0145 | 0.7596 | 0.6831 |
| 11 | 32 | 23 | 71.9% | 0.3971 | 0.0145 | 0.8226 | 0.6276 |
| 12 | 136 | 131 | 96.3% | 0.5989 | 0.0145 | 0.7596 | 0.7173 |
| 13 | 57 | 54 | 94.7% | 0.4939 | 0.0145 | 0.8226 | 0.7594 |
| 14 | 36 | 31 | 86.1% | 0.4359 | 0.0212 | 0.7596 | 0.7603 |

### Recall por Limiar de Confiança (Thresholds-Chave)

| Limiar | Recall | Precision | TPs | FPs |
| :---: | ---: | ---: | ---: | ---: |
| 0.01 | 89.1% | 24.8% | 920 | 2793 |
| 0.05 | 83.5% | 41.3% | 862 | 1225 |
| 0.10 | 79.3% | 48.9% | 819 | 857 |
| 0.15 | 76.3% | 54.9% | 788 | 648 |
| 0.20 | 74.3% | 67.1% | 768 | 377 |
| 0.25 | 71.7% | 79.2% | 741 | 194 |
| 0.30 | 71.7% | 79.2% | 741 | 194 |
| 0.35 | 67.9% | 92.1% | 701 | 60 |
| 0.40 | 67.9% | 92.1% | 701 | 60 |
| 0.50 | 60.0% | 98.4% | 620 | 10 |
| 0.60 | 38.0% | 100.0% | 393 | 0 |
| 0.70 | 21.0% | 100.0% | 217 | 0 |
| 0.80 | 1.6% | 100.0% | 16 | 0 |
| 0.90 | 0.0% | 0.0% | 0 | 0 |

## 🔄 Análise do Tracker (BYTETRACK)

- **Total TP (Tracker):** 714
- **Total FP (Tracker):** 153
- **Total FN (Tracker):** 319

### Cobertura do Tracker por GT ID

| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |
| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | 67 | 61 | 58 | 91.0% | 86.6% | `[108]` | 1 |
| 2 | 40 | 30 | 18 | 75.0% | 45.0% | `[108, 109]` | 2 |
| 3 | 34 | 34 | 32 | 100.0% | 94.1% | `[108]` | 1 |
| 4 | 64 | 60 | 38 | 93.8% | 59.4% | `[108]` | 1 |
| 5 | 11 | 2 | 0 | 18.2% | 0.0% | `[]` | 0 |
| 6 | 33 | 22 | 7 | 66.7% | 21.2% | `[125]` | 1 |
| 7 | 69 | 58 | 41 | 84.1% | 59.4% | `[125]` | 1 |
| 8 | 307 | 281 | 225 | 91.5% | 73.3% | `[128]` | 1 |
| 9 | 50 | 37 | 17 | 74.0% | 34.0% | `[128, 132]` | 2 |
| 10 | 97 | 96 | 87 | 99.0% | 89.7% | `[135]` | 1 |
| 11 | 32 | 23 | 11 | 71.9% | 34.4% | `[135, 136]` | 2 |
| 12 | 136 | 131 | 125 | 96.3% | 91.9% | `[135]` | 1 |
| 13 | 57 | 54 | 32 | 94.7% | 56.1% | `[146]` | 1 |
| 14 | 36 | 31 | 23 | 86.1% | 63.9% | `[146]` | 1 |

## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)

- **Área da Entrada (Original 1280x720):** `(240, 303, 366, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(40, 303, 166, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

### 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `1` | `6` | `1` | **12.5%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `2` | `5` | `2` | **22.2%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `1` | `6` | `1` | **12.5%** |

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
> - **Total de IDs Rastreados:** 9 (Predito) | 14 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 2 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 6 (Predito) | 6 (GT)
> - **IDs Classificados com Fluxo Válido:** 1 (Predito) | 8 (GT)

### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#109` | 🟡 Incerto | `64.66 px` | `1.00` | `26.46 px` | `00:00:00.45 -> 00:00:00.47` | 54 -> 56 (3f) | (670.2, 339.9) (Fora) | (606.6, 328.0) (Fora) |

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

![Distribuição de confiança: TP vs FP](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_custom/auditoria/marco_120fps/distribuicao_confianca_tp_fp.png)

### Recall e Precision por limiar de confiança

![Recall e Precision por limiar de confiança](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_custom/auditoria/marco_120fps/recall_precision_por_confianca.png)

### Detecção por GT ID

![Detecção por GT ID](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_custom/auditoria/marco_120fps/deteccao_por_gt_id.png)

### Distribuição de IoU nos TPs

![Distribuição de IoU nos TPs](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_custom/auditoria/marco_120fps/distribuicao_iou_tp.png)

### Mapa espacial dos Falsos Positivos

![Mapa espacial dos Falsos Positivos](/home/pi5/Desktop/melipona-tracking/disertacao/testes_raspberry/yolo26n_custom/auditoria/marco_120fps/mapa_espacial_fp.png)

---

*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — 2026-10-13 11:07:21*
