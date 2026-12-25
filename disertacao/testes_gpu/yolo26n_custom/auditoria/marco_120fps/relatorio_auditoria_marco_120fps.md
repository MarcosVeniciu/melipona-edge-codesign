# 🔬 Relatório de Auditoria — marco_120fps

- **Teste / Execução:** `marco_120fps`
- **Modelo Avaliado:** `2026-10-09-H03-M04` (`Modelos/dataset_v20/yolo26n_custon_28082026/treino_normal/2026-10-09-H03-M04/weights/best.pt`)
- **Complexidade Teórica:** `1.90 GOPs` (Informado manualmente via CLI (--gops))
- **Data da Auditoria:** 2026-10-14 01:58:21

## 📋 Configuração do Teste

| Item | Valor |
| :--- | :--- |
| **Nome do Teste (Pasta)** | `marco_120fps` |
| **Modelo** | `2026-10-09-H03-M04` |
| **Formato** | `PyTorch (.pt)` |
| **Pesos do Modelo** | `Modelos/dataset_v20/yolo26n_custon_28082026/treino_normal/2026-10-09-H03-M04/weights/best.pt` |
| **Complexidade Teórica (GOPs)** | `1.90 GOPs` (Informado manualmente via CLI (--gops)) |
| **Tracker** | `bytetrack` |
| **Tracker Config** | `disertacao/baterias_hef/tracker_config/bytetrack_120fps.yaml` |
| **Vídeo** | `/home/marcos.veniciu/melipona-tracking/mota_videos/marco/test/120FPS/12h00_Sol_a_Pino_120fps/12h00_Sol_a_Pino_120fps.mp4` |
| **Total Frames** | 1200 |
| **ROI** | `200,0` |
| **Área Entrada Colmeia** | `240,303,366,376` |
| **Conf Mínima (Auditoria)** | `0.01` |
| **IoU NMS** | `0.5` |
| **IoU Matching (Húngaro)** | `0.3` |
| **SAHI** | `720x720` overlap=`0.0` |
| **Dispositivo de Inferência** | `cuda:0` |
| **Tempo Inferência Hardware (GPU)** | `4.91s` |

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
| **TP** (Abelhas Reais) | 915 | 0.5200 | 0.6085 | 0.2416 | 0.0103 | 0.8273 |
| **FP** (Alucinações) | 3976 | 0.0786 | 0.0253 | 0.1065 | 0.0100 | 0.5535 |

### Qualidade de Localização (IoU nos TPs)

- **IoU Médio:** 0.7260
- **IoU Mediano:** 0.7402
- **IoU Mínimo:** 0.3031

### Resumo Global

- **Total TP:** 915
- **Total FP:** 3976
- **Total FN (Misses):** 118
- **Recall Global:** 88.58%
- **Precision Global:** 18.71%
- **Frames com GT mas sem detecção:** 59

### Detecção por GT ID

| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 67 | 61 | 91.0% | 0.5928 | 0.0209 | 0.7038 | 0.7240 |
| 2 | 40 | 29 | 72.5% | 0.3794 | 0.0171 | 0.7865 | 0.6395 |
| 3 | 34 | 34 | 100.0% | 0.5293 | 0.0658 | 0.7313 | 0.7411 |
| 4 | 64 | 60 | 93.8% | 0.5030 | 0.0656 | 0.8071 | 0.7309 |
| 5 | 11 | 2 | 18.2% | 0.2584 | 0.2422 | 0.2745 | 0.6774 |
| 6 | 33 | 25 | 75.8% | 0.2543 | 0.0107 | 0.8273 | 0.6566 |
| 7 | 69 | 56 | 81.2% | 0.4491 | 0.0170 | 0.7973 | 0.7213 |
| 8 | 307 | 277 | 90.2% | 0.5471 | 0.0103 | 0.7818 | 0.7615 |
| 9 | 50 | 37 | 74.0% | 0.3724 | 0.0179 | 0.7995 | 0.6844 |
| 10 | 97 | 96 | 99.0% | 0.5580 | 0.0258 | 0.7683 | 0.6849 |
| 11 | 32 | 23 | 71.9% | 0.3961 | 0.0108 | 0.8152 | 0.6288 |
| 12 | 136 | 131 | 96.3% | 0.6005 | 0.0115 | 0.7863 | 0.7189 |
| 13 | 57 | 53 | 93.0% | 0.5309 | 0.0202 | 0.8189 | 0.7578 |
| 14 | 36 | 31 | 86.1% | 0.4394 | 0.0146 | 0.7557 | 0.7590 |

### Recall por Limiar de Confiança (Thresholds-Chave)

| Limiar | Recall | Precision | TPs | FPs |
| :---: | ---: | ---: | ---: | ---: |
| 0.01 | 88.6% | 18.7% | 915 | 3976 |
| 0.05 | 82.9% | 39.9% | 856 | 1287 |
| 0.10 | 79.5% | 46.1% | 821 | 959 |
| 0.15 | 76.4% | 49.2% | 789 | 815 |
| 0.20 | 74.2% | 57.5% | 767 | 566 |
| 0.25 | 72.6% | 70.0% | 750 | 322 |
| 0.30 | 70.2% | 77.2% | 725 | 214 |
| 0.35 | 67.2% | 80.8% | 694 | 165 |
| 0.40 | 63.6% | 86.2% | 657 | 105 |
| 0.50 | 55.2% | 96.8% | 570 | 19 |
| 0.60 | 45.1% | 100.0% | 466 | 0 |
| 0.70 | 27.0% | 100.0% | 279 | 0 |
| 0.80 | 0.4% | 100.0% | 4 | 0 |
| 0.90 | 0.0% | 0.0% | 0 | 0 |

## 🔄 Análise do Tracker (BYTETRACK)

- **Total TP (Tracker):** 712
- **Total FP (Tracker):** 335
- **Total FN (Tracker):** 321

### Cobertura do Tracker por GT ID

| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |
| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | 67 | 61 | 57 | 91.0% | 85.1% | `[0]` | 1 |
| 2 | 40 | 29 | 17 | 72.5% | 42.5% | `[0, 1]` | 2 |
| 3 | 34 | 34 | 32 | 100.0% | 94.1% | `[0]` | 1 |
| 4 | 64 | 60 | 37 | 93.8% | 57.8% | `[0]` | 1 |
| 5 | 11 | 2 | 0 | 18.2% | 0.0% | `[]` | 0 |
| 6 | 33 | 25 | 7 | 75.8% | 21.2% | `[0]` | 1 |
| 7 | 69 | 56 | 38 | 81.2% | 55.1% | `[0]` | 1 |
| 8 | 307 | 277 | 222 | 90.2% | 72.3% | `[20]` | 1 |
| 9 | 50 | 37 | 23 | 74.0% | 46.0% | `[20, 22]` | 2 |
| 10 | 97 | 96 | 87 | 99.0% | 89.7% | `[24]` | 1 |
| 11 | 32 | 23 | 12 | 71.9% | 37.5% | `[24, 25]` | 2 |
| 12 | 136 | 131 | 122 | 96.3% | 89.7% | `[24]` | 1 |
| 13 | 57 | 53 | 35 | 93.0% | 61.4% | `[24]` | 1 |
| 14 | 36 | 31 | 23 | 86.1% | 63.9% | `[24]` | 1 |

## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)

- **Área da Entrada (Original 1280x720):** `(240, 303, 366, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(40, 303, 166, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

### 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `1` | `0` | `1` | `4` | `2` | **25.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `1` | `0` | `2` | `3` | `3` | **33.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `1` | `0` | `1` | `4` | `2` | **25.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento ponta a ponta ($\|P_N - P_1\|$). Rápido, mas vulnerável a jitter de caixas em abelhas sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de oscilações aleatórias.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

### 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `1` | `7` | `14.3%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `1` | — |
| **Total Válido Analisado** | `2` | `8` | `25.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 7 (Predito) | 14 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 4 (Predito) | 6 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 8 (GT)

### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🟡 Incerto | `64.63 px` | `1.00` | `26.45 px` | `00:00:00.45 -> 00:00:00.47` | 54 -> 56 (3f) | (670.2, 339.5) (Fora) | (606.6, 327.9) (Fora) |
| `#22` | 🟢 Entrando | `495.39 px` | `1.00` | `181.36 px` | `00:00:05.40 -> 00:00:05.55` | 648 -> 666 (9f) | (657.9, 357.3) (Fora) | (162.8, 339.5) (Dentro) |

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

![Distribuição de confiança: TP vs FP](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/marco_120fps/distribuicao_confianca_tp_fp.png)

### Recall e Precision por limiar de confiança

![Recall e Precision por limiar de confiança](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/marco_120fps/recall_precision_por_confianca.png)

### Detecção por GT ID

![Detecção por GT ID](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/marco_120fps/deteccao_por_gt_id.png)

### Distribuição de IoU nos TPs

![Distribuição de IoU nos TPs](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/marco_120fps/distribuicao_iou_tp.png)

### Mapa espacial dos Falsos Positivos

![Mapa espacial dos Falsos Positivos](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/yolo26n_custom/auditoria/marco_120fps/mapa_espacial_fp.png)

---

*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — 2026-10-14 01:58:21*
