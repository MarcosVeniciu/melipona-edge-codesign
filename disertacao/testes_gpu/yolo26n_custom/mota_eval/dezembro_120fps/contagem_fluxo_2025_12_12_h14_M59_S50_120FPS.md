# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `2025_12_12_h14_M59_S50_120FPS.mp4`
- **Taxa de Quadros (FPS):** `120.0`
- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `4` | `1` | `1` | `6` | `6` | **75.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `4` | `1` | `1` | `6` | `6` | **85.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `4` | `1` | `1` | `6` | `6` | **85.7%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `93.63%` | Multi-Object Tracking Accuracy |
| **HOTA** | `36.6%` | Higher Order Tracking Accuracy |
| **IDF1** | `42.46%` | Identification F1-Score |
| **AssA (WSA)** | `20.9%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `64.28%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `74.45%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `7` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `276` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `151` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `4` | `6` | `66.7%` |
| 🔵 **Saindo da Colmeia** | `1` | `1` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
| **Total Válido Analisado** | `6` | `7` | `85.7%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 12 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 6 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 6 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#0` | 🔵 Saindo | `254.66 px` | `0.57` | `16.1 px` | `00:00:00.01 -> 00:00:06.91` | 1 -> 829 (829f) | (277.5, 516.9) (Dentro) | (476.3, 676.0) (Fora) |
| `#9` | 🟢 Entrando | `445.49 px` | `0.92` | `135.1 px` | `00:00:35.89 -> 00:00:36.18` | 4307 -> 4342 (36f) | (681.3, 638.2) (Fora) | (257.4, 501.3) (Dentro) |
| `#11` | 🟢 Entrando | `408.54 px` | `0.99` | `137.03 px` | `00:00:44.24 -> 00:00:44.33` | 5309 -> 5319 (10f) | (678.0, 481.1) (Fora) | (270.2, 505.0) (Dentro) |
| `#12` | 🟡 Incerto | `44.18 px` | `0.60` | `15.9 px` | `00:00:44.34 -> 00:00:44.59` | 5321 -> 5351 (31f) | (278.9, 540.5) (Dentro) | (259.3, 500.9) (Dentro) |
| `#15` | 🟢 Entrando | `430.04 px` | `0.86` | `123.21 px` | `00:00:50.80 -> 00:00:51.28` | 6096 -> 6154 (58f) | (687.6, 543.4) (Fora) | (259.2, 505.6) (Dentro) |
| `#17` | 🟢 Entrando | `392.55 px` | `0.99` | `130.48 px` | `00:00:52.49 -> 00:00:52.58` | 6299 -> 6309 (11f) | (657.8, 537.1) (Fora) | (266.4, 507.7) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `325.55 px` | `0.99` | `69.94 px` | `00:00:06.49 -> 00:00:06.92` | 779 -> 830 (52f) | (266.3, 496.2) (Dentro) | (518.1, 702.6) (Fora) |
| `#3` | 🟢 Entrando | `424.9 px` | `0.89` | `115.94 px` | `00:00:18.75 -> 00:00:19.12` | 2250 -> 2294 (45f) | (687.6, 529.1) (Fora) | (263.3, 506.6) (Dentro) |
| `#4` | 🟢 Entrando | `471.64 px` | `0.97` | `151.52 px` | `00:00:35.88 -> 00:00:36.17` | 4305 -> 4341 (37f) | (700.9, 656.4) (Fora) | (255.5, 501.3) (Dentro) |
| `#5` | 🟢 Entrando | `446.44 px` | `0.84` | `134.02 px` | `00:00:44.23 -> 00:00:44.58` | 5307 -> 5350 (44f) | (705.2, 482.6) (Fora) | (259.2, 503.3) (Dentro) |
| `#7` | 🟢 Entrando | `446.42 px` | `0.90` | `144.0 px` | `00:00:50.77 -> 00:00:51.24` | 6093 -> 6149 (57f) | (709.0, 544.1) (Fora) | (264.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `436.87 px` | `0.95` | `127.84 px` | `00:00:52.48 -> 00:00:52.83` | 6297 -> 6339 (43f) | (696.4, 549.0) (Fora) | (262.5, 498.4) (Dentro) |
| `#9` | 🟢 Entrando | `451.15 px` | `0.96` | `123.73 px` | `00:00:58.57 -> 00:00:58.98` | 7028 -> 7077 (50f) | (694.6, 623.0) (Fora) | (260.1, 501.7) (Dentro) |

