# 🔬 Relatório de Auditoria — marco_120fps

- **Teste / Execução:** `marco_120fps`
- **Modelo Avaliado:** `rtdetr-l (2026-09-25-H04-M39)` (`Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/weights/best.pt`)
- **Complexidade Teórica:** `110.00 GOPs` (Informado manualmente via CLI (--gops))
- **Data da Auditoria:** 2026-10-14 01:58:52

## 📋 Configuração do Teste

| Item | Valor |
| :--- | :--- |
| **Nome do Teste (Pasta)** | `marco_120fps` |
| **Modelo** | `rtdetr-l (2026-09-25-H04-M39)` |
| **Formato** | `PyTorch (.pt)` |
| **Pesos do Modelo** | `Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/weights/best.pt` |
| **Complexidade Teórica (GOPs)** | `110.00 GOPs` (Informado manualmente via CLI (--gops)) |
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
| **Tempo Inferência Hardware (GPU)** | `17.86s` |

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
| **TP** (Abelhas Reais) | 1019 | 0.6863 | 0.7446 | 0.1695 | 0.0106 | 0.8629 |
| **FP** (Alucinações) | 44069 | 0.0168 | 0.0122 | 0.0269 | 0.0100 | 0.7704 |

### Qualidade de Localização (IoU nos TPs)

- **IoU Médio:** 0.7286
- **IoU Mediano:** 0.7385
- **IoU Mínimo:** 0.3037

### Resumo Global

- **Total TP:** 1019
- **Total FP:** 44069
- **Total FN (Misses):** 14
- **Recall Global:** 98.64%
- **Precision Global:** 2.26%
- **Frames com GT mas sem detecção:** 4

### Detecção por GT ID

| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 67 | 67 | 100.0% | 0.7253 | 0.0460 | 0.7809 | 0.7181 |
| 2 | 40 | 40 | 100.0% | 0.5826 | 0.0156 | 0.8559 | 0.6723 |
| 3 | 34 | 34 | 100.0% | 0.7297 | 0.5487 | 0.7790 | 0.7556 |
| 4 | 64 | 62 | 96.9% | 0.6672 | 0.0111 | 0.8629 | 0.7837 |
| 5 | 11 | 6 | 54.5% | 0.3625 | 0.0113 | 0.7640 | 0.7634 |
| 6 | 33 | 29 | 87.9% | 0.6908 | 0.1756 | 0.8608 | 0.6590 |
| 7 | 69 | 68 | 98.5% | 0.6380 | 0.0106 | 0.8582 | 0.7416 |
| 8 | 307 | 307 | 100.0% | 0.7182 | 0.0247 | 0.7875 | 0.7440 |
| 9 | 50 | 50 | 100.0% | 0.5609 | 0.0112 | 0.8547 | 0.6957 |
| 10 | 97 | 97 | 100.0% | 0.7189 | 0.1229 | 0.7733 | 0.6890 |
| 11 | 32 | 32 | 100.0% | 0.6551 | 0.0119 | 0.8494 | 0.6812 |
| 12 | 136 | 136 | 100.0% | 0.7114 | 0.0363 | 0.7697 | 0.7151 |
| 13 | 57 | 55 | 96.5% | 0.6467 | 0.0110 | 0.8553 | 0.7407 |
| 14 | 36 | 36 | 100.0% | 0.6704 | 0.5470 | 0.7202 | 0.8123 |

### Recall por Limiar de Confiança (Thresholds-Chave)

| Limiar | Recall | Precision | TPs | FPs |
| :---: | ---: | ---: | ---: | ---: |
| 0.01 | 98.6% | 2.3% | 1019 | 44069 |
| 0.05 | 95.6% | 51.1% | 988 | 947 |
| 0.10 | 95.2% | 62.4% | 983 | 593 |
| 0.15 | 94.3% | 72.5% | 974 | 369 |
| 0.20 | 94.0% | 78.9% | 971 | 259 |
| 0.25 | 93.6% | 86.3% | 967 | 153 |
| 0.30 | 93.1% | 90.7% | 962 | 99 |
| 0.35 | 92.5% | 92.7% | 956 | 75 |
| 0.40 | 92.1% | 96.5% | 951 | 34 |
| 0.50 | 90.1% | 98.9% | 931 | 10 |
| 0.60 | 85.2% | 99.2% | 880 | 7 |
| 0.70 | 66.7% | 99.9% | 689 | 1 |
| 0.80 | 7.7% | 100.0% | 79 | 0 |
| 0.90 | 0.0% | 0.0% | 0 | 0 |

## 🔄 Análise do Tracker (BYTETRACK)

- **Total TP (Tracker):** 911
- **Total FP (Tracker):** 6
- **Total FN (Tracker):** 122

### Cobertura do Tracker por GT ID

| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |
| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| 1 | 67 | 67 | 66 | 100.0% | 98.5% | `[0]` | 1 |
| 2 | 40 | 40 | 33 | 100.0% | 82.5% | `[0, 1]` | 2 |
| 3 | 34 | 34 | 33 | 100.0% | 97.1% | `[2]` | 1 |
| 4 | 64 | 62 | 45 | 96.9% | 70.3% | `[2, 9]` | 2 |
| 5 | 11 | 6 | 0 | 54.5% | 0.0% | `[]` | 0 |
| 6 | 33 | 29 | 16 | 87.9% | 48.5% | `[9, 35]` | 2 |
| 7 | 69 | 68 | 49 | 98.5% | 71.0% | `[9, 35, 36]` | 3 |
| 8 | 307 | 307 | 304 | 100.0% | 99.0% | `[35]` | 1 |
| 9 | 50 | 50 | 33 | 100.0% | 66.0% | `[36, 48, 56]` | 3 |
| 10 | 97 | 97 | 96 | 100.0% | 99.0% | `[56]` | 1 |
| 11 | 32 | 32 | 27 | 100.0% | 84.4% | `[36, 56, 57]` | 3 |
| 12 | 136 | 136 | 132 | 100.0% | 97.1% | `[56]` | 1 |
| 13 | 57 | 55 | 41 | 96.5% | 71.9% | `[59, 66]` | 2 |
| 14 | 36 | 36 | 36 | 100.0% | 100.0% | `[66]` | 1 |

## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)

- **Área da Entrada (Original 1280x720):** `(240, 303, 366, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(40, 303, 166, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

### 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `2` | `0` | `4` | `6` | `6` | **75.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `2` | `0` | `4` | `6` | `6` | **66.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `2` | `0` | `3` | `7` | `5` | **62.5%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento ponta a ponta ($\|P_N - P_1\|$). Rápido, mas vulnerável a jitter de caixas em abelhas sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de oscilações aleatórias.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

### 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `2` | `7` | `28.6%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `3` | `1` | — |
| **Total Válido Analisado** | `5` | `8` | `62.5%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 12 (Predito) | 14 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 7 (Predito) | 6 (GT)
> - **IDs Classificados com Fluxo Válido:** 5 (Predito) | 8 (GT)

### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🟢 Entrando | `584.67 px` | `0.99` | `182.09 px` | `00:00:00.44 -> 00:00:00.58` | 53 -> 70 (18f) | (693.4, 342.3) (Fora) | (108.7, 348.9) (Dentro) |
| `#9` | 🟡 Incerto | `66.85 px` | `0.83` | `26.74 px` | `00:00:01.38 -> 00:00:02.16` | 166 -> 259 (4f) | (479.4, 398.3) (Fora) | (491.6, 332.5) (Fora) |
| `#48` | 🟡 Incerto | `248.41 px` | `1.00` | `87.76 px` | `00:00:05.41 -> 00:00:05.49` | 649 -> 659 (8f) | (641.0, 358.7) (Fora) | (394.5, 327.6) (Fora) |
| `#57` | 🟢 Entrando | `568.61 px` | `1.00` | `192.28 px` | `00:00:07.09 -> 00:00:07.23` | 851 -> 868 (14f) | (679.1, 328.3) (Fora) | (111.0, 353.3) (Dentro) |
| `#59` | 🟡 Incerto | `231.54 px` | `1.00` | `75.3 px` | `00:00:09.21 -> 00:00:09.28` | 1105 -> 1113 (6f) | (680.6, 454.0) (Fora) | (456.6, 395.5) (Fora) |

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

![Distribuição de confiança: TP vs FP](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/marco_120fps/distribuicao_confianca_tp_fp.png)

### Recall e Precision por limiar de confiança

![Recall e Precision por limiar de confiança](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/marco_120fps/recall_precision_por_confianca.png)

### Detecção por GT ID

![Detecção por GT ID](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/marco_120fps/deteccao_por_gt_id.png)

### Distribuição de IoU nos TPs

![Distribuição de IoU nos TPs](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/marco_120fps/distribuicao_iou_tp.png)

### Mapa espacial dos Falsos Positivos

![Mapa espacial dos Falsos Positivos](/home/marcos.veniciu/melipona-tracking/disertacao/testes_gpu/rtdetr_l/auditoria/marco_120fps/mapa_espacial_fp.png)

---

*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — 2026-10-14 01:58:52*
