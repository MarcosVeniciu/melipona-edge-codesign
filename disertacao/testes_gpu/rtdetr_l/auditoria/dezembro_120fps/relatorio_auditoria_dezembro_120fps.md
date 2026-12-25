# 🔬 Relatório de Auditoria — dezembro_120fps

- **Teste / Execução:** `dezembro_120fps`
- **Modelo Avaliado:** `rtdetr-l (2026-09-25-H04-M39)` (`Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/weights/best.pt`)
- **Complexidade Teórica:** `110.00 GOPs` (Informado manualmente via CLI (--gops))
- **Data da Auditoria:** 2026-10-14 01:55:11

## 📋 Configuração do Teste

| Item | Valor |
| :--- | :--- |
| **Nome do Teste (Pasta)** | `dezembro_120fps` |
| **Modelo** | `rtdetr-l (2026-09-25-H04-M39)` |
| **Formato** | `PyTorch (.pt)` |
| **Pesos do Modelo** | `Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/weights/best.pt` |
| **Complexidade Teórica (GOPs)** | `110.00 GOPs` (Informado manualmente via CLI (--gops)) |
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
| **Tempo Inferência Hardware (GPU)** | `80.81s` |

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
| **TP** (Abelhas Reais) | 6807 | 0.8014 | 0.8084 | 0.0673 | 0.0106 | 0.8930 |
| **FP** (Alucinações) | 227149 | 0.0190 | 0.0165 | 0.0283 | 0.0100 | 0.8743 |

### Qualidade de Localização (IoU nos TPs)

- **IoU Médio:** 0.6896
- **IoU Mediano:** 0.6945
- **IoU Mínimo:** 0.3098

### Resumo Global

- **Total TP:** 6807
- **Total FP:** 227149
- **Total FN (Misses):** 8
- **Recall Global:** 99.88%
- **Precision Global:** 2.91%
- **Frames com GT mas sem detecção:** 1

### Detecção por GT ID

| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5272 | 5272 | 100.0% | 0.8055 | 0.0141 | 0.8311 | 0.7045 |
| 2 | 52 | 52 | 100.0% | 0.8207 | 0.7485 | 0.8664 | 0.7900 |
| 3 | 46 | 44 | 95.7% | 0.7319 | 0.0299 | 0.8787 | 0.6875 |
| 4 | 38 | 36 | 94.7% | 0.8247 | 0.7208 | 0.8870 | 0.6363 |
| 5 | 44 | 43 | 97.7% | 0.7685 | 0.0145 | 0.8875 | 0.6211 |
| 6 | 1210 | 1210 | 100.0% | 0.7897 | 0.0169 | 0.8251 | 0.6342 |
| 7 | 58 | 57 | 98.3% | 0.7718 | 0.0106 | 0.8903 | 0.6353 |
| 8 | 44 | 43 | 97.7% | 0.7757 | 0.0230 | 0.8930 | 0.6206 |
| 9 | 51 | 50 | 98.0% | 0.7584 | 0.0172 | 0.8869 | 0.5762 |

### Recall por Limiar de Confiança (Thresholds-Chave)

| Limiar | Recall | Precision | TPs | FPs |
| :---: | ---: | ---: | ---: | ---: |
| 0.01 | 99.9% | 2.9% | 6807 | 227149 |
| 0.05 | 99.2% | 88.1% | 6760 | 910 |
| 0.10 | 99.2% | 92.9% | 6759 | 514 |
| 0.15 | 99.2% | 93.8% | 6759 | 446 |
| 0.20 | 99.2% | 94.3% | 6759 | 406 |
| 0.25 | 99.2% | 94.7% | 6759 | 380 |
| 0.30 | 99.2% | 94.9% | 6759 | 361 |
| 0.35 | 99.2% | 95.3% | 6759 | 336 |
| 0.40 | 99.2% | 95.4% | 6759 | 327 |
| 0.50 | 99.2% | 95.6% | 6759 | 309 |
| 0.60 | 99.2% | 95.8% | 6758 | 295 |
| 0.70 | 99.1% | 96.5% | 6754 | 241 |
| 0.80 | 76.9% | 99.5% | 5239 | 25 |
| 0.90 | 0.0% | 0.0% | 0 | 0 |

## 🔄 Análise do Tracker (BYTETRACK)

- **Total TP (Tracker):** 6774
- **Total FP (Tracker):** 285
- **Total FN (Tracker):** 41

### Cobertura do Tracker por GT ID

| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |
| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | 5272 | 5272 | 5272 | 100.0% | 100.0% | `[0, 3, 8, 10, 12]` | 5 |
| 2 | 52 | 52 | 52 | 100.0% | 100.0% | `[0]` | 1 |
| 3 | 46 | 44 | 37 | 95.7% | 80.4% | `[5, 8]` | 2 |
| 4 | 38 | 36 | 35 | 94.7% | 92.1% | `[10]` | 1 |
| 5 | 44 | 43 | 35 | 97.7% | 79.5% | `[11, 12]` | 2 |
| 6 | 1210 | 1210 | 1210 | 100.0% | 100.0% | `[13, 15, 32]` | 3 |
| 7 | 58 | 57 | 52 | 98.3% | 89.7% | `[15]` | 1 |
| 8 | 44 | 43 | 42 | 97.7% | 95.5% | `[15, 20]` | 2 |
| 9 | 51 | 50 | 39 | 98.0% | 76.5% | `[32]` | 1 |

## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)

- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

### 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `5` | `1` | `2` | `5` | `8` | **100.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `5` | `1` | `2` | `5` | `8` | **114.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `5` | `1` | `0` | `7` | `6` | **85.7%** |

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
> - **Total de IDs Rastreados:** 14 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 7 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 6 (Predito) | 7 (GT)

### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#0` | 🔵 Saindo | `293.77 px` | `0.61` | `19.11 px` | `00:00:00.01 -> 00:00:06.92` | 1 -> 830 (830f) | (278.4, 518.2) (Dentro) | (509.4, 699.7) (Fora) |
| `#5` | 🟢 Entrando | `407.28 px` | `0.99` | `134.03 px` | `00:00:18.76 -> 00:00:18.83` | 2251 -> 2260 (10f) | (677.3, 507.4) (Fora) | (270.2, 494.9) (Dentro) |
| `#10` | 🟢 Entrando | `444.12 px` | `0.59` | `30.07 px` | `00:00:35.89 -> 00:00:44.31` | 4307 -> 5317 (947f) | (679.5, 640.2) (Fora) | (260.1, 494.1) (Dentro) |
| `#11` | 🟢 Entrando | `425.66 px` | `0.99` | `145.49 px` | `00:00:44.23 -> 00:00:44.33` | 5308 -> 5319 (12f) | (693.8, 475.0) (Fora) | (269.0, 502.6) (Dentro) |
| `#15` | 🟢 Entrando | `448.42 px` | `0.55` | `40.73 px` | `00:00:50.78 -> 00:00:58.62` | 6094 -> 7035 (894f) | (703.2, 538.5) (Fora) | (257.0, 493.9) (Dentro) |
| `#20` | 🟢 Entrando | `417.5 px` | `0.99` | `140.01 px` | `00:00:52.48 -> 00:00:52.58` | 6298 -> 6309 (12f) | (683.2, 541.8) (Fora) | (267.0, 508.5) (Dentro) |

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

![Distribuição de confiança: TP vs FP](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/distribuicao_confianca_tp_fp.png)

### Recall e Precision por limiar de confiança

![Recall e Precision por limiar de confiança](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/recall_precision_por_confianca.png)

### Detecção por GT ID

![Detecção por GT ID](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/deteccao_por_gt_id.png)

### Distribuição de IoU nos TPs

![Distribuição de IoU nos TPs](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/distribuicao_iou_tp.png)

### Mapa espacial dos Falsos Positivos

![Mapa espacial dos Falsos Positivos](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/mapa_espacial_fp.png)

---

*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — 2026-10-14 01:55:11*
