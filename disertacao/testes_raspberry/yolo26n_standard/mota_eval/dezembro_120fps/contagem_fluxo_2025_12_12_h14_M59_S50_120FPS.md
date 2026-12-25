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
| **Euclidiano** | Deslocamento >= 30.0 px | `6` | `1` | `0` | `10` | `7` | **87.5%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `6` | `1` | `1` | `9` | `8` | **114.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `6` | `1` | `0` | `10` | `7` | **100.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `83.79%` | Multi-Object Tracking Accuracy |
| **HOTA** | `33.15%` | Higher Order Tracking Accuracy |
| **IDF1** | `38.29%` | Identification F1-Score |
| **AssA (WSA)** | `18.35%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `60.12%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `67.18%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `20` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `587` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `497` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `6` | `6` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `1` | `1` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `7` | `7` | `100.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 17 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 10 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 7 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#214` | 🔵 Saindo | `246.07 px` | `0.54` | `16.18 px` | `00:00:00.01 -> 00:00:06.91` | 1 -> 829 (829f) | (278.4, 515.0) (Dentro) | (470.7, 668.6) (Fora) |
| `#227` | 🟢 Entrando | `229.04 px` | `0.99` | `81.75 px` | `00:00:18.79 -> 00:00:18.83` | 2255 -> 2260 (6f) | (499.0, 484.4) (Fora) | (270.2, 494.1) (Dentro) |
| `#232` | 🟢 Entrando | `439.58 px` | `0.89` | `132.95 px` | `00:00:35.89 -> 00:00:36.18` | 4307 -> 4342 (36f) | (674.4, 634.7) (Fora) | (257.5, 495.3) (Dentro) |
| `#236` | 🟢 Entrando | `408.76 px` | `0.78` | `114.07 px` | `00:00:44.24 -> 00:00:44.59` | 5309 -> 5351 (43f) | (668.8, 472.6) (Fora) | (260.9, 498.0) (Dentro) |
| `#243` | 🟢 Entrando | `426.53 px` | `0.82` | `129.4 px` | `00:00:50.79 -> 00:00:51.27` | 6095 -> 6153 (59f) | (688.3, 533.1) (Fora) | (262.7, 505.1) (Dentro) |
| `#246` | 🟢 Entrando | `409.87 px` | `0.98` | `138.29 px` | `00:00:52.48 -> 00:00:52.58` | 6298 -> 6309 (12f) | (675.8, 538.7) (Fora) | (267.1, 508.0) (Dentro) |
| `#249` | 🟢 Entrando | `417.93 px` | `0.88` | `102.49 px` | `00:00:58.58 -> 00:00:58.98` | 7030 -> 7078 (49f) | (661.9, 601.3) (Fora) | (257.6, 495.3) (Dentro) |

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

