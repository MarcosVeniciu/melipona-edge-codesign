# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `2025_12_12_h14_M59_S50_100FPS.mp4`
- **Taxa de Quadros (FPS):** `100.0`
- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `4` | `1` | `2` | `9` | `7` | **87.5%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `4` | `1` | `2` | `9` | `7` | **100.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `4` | `0` | `1` | `11` | `5` | **71.4%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `83.39%` | Multi-Object Tracking Accuracy |
| **HOTA** | `33.29%` | Higher Order Tracking Accuracy |
| **IDF1** | `37.96%` | Identification F1-Score |
| **AssA (WSA)** | `18.51%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `60.1%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `67.3%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `9` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `502` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `432` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `4` | `6` | `66.7%` |
| 🔵 **Saindo da Colmeia** | `0` | `1` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
| **Total Válido Analisado** | `5` | `7` | `71.4%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 17 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 11 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 5 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#176` | 🟡 Incerto | `73.04 px` | `1.00` | `30.16 px` | `00:00:18.76 -> 00:00:18.78` | 1876 -> 1878 (3f) | (670.2, 509.4) (Fora) | (598.2, 497.1) (Fora) |
| `#189` | 🟢 Entrando | `413.09 px` | `0.92` | `125.39 px` | `00:00:35.90 -> 00:00:36.18` | 3590 -> 3618 (29f) | (649.3, 622.2) (Fora) | (256.1, 495.5) (Dentro) |
| `#193` | 🟢 Entrando | `358.69 px` | `1.00` | `125.74 px` | `00:00:44.25 -> 00:00:44.32` | 4425 -> 4432 (8f) | (639.6, 473.3) (Fora) | (281.1, 486.1) (Dentro) |
| `#197` | 🟢 Entrando | `423.1 px` | `0.85` | `124.92 px` | `00:00:50.80 -> 00:00:51.28` | 5080 -> 5128 (49f) | (680.0, 532.4) (Fora) | (258.1, 500.6) (Dentro) |
| `#201` | 🟢 Entrando | `364.87 px` | `0.99` | `130.74 px` | `00:00:52.50 -> 00:00:52.60` | 5250 -> 5260 (11f) | (614.5, 526.2) (Fora) | (250.0, 510.8) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `325.55 px` | `0.99` | `73.34 px` | `00:00:06.49 -> 00:00:06.92` | 649 -> 692 (44f) | (266.3, 496.2) (Dentro) | (518.1, 702.6) (Fora) |
| `#3` | 🟢 Entrando | `424.9 px` | `0.90` | `119.5 px` | `00:00:18.75 -> 00:00:19.12` | 1875 -> 1912 (38f) | (687.6, 529.1) (Fora) | (263.3, 506.6) (Dentro) |
| `#4` | 🟢 Entrando | `471.64 px` | `0.97` | `147.78 px` | `00:00:35.88 -> 00:00:36.18` | 3588 -> 3618 (31f) | (700.9, 656.4) (Fora) | (255.5, 501.3) (Dentro) |
| `#5` | 🟢 Entrando | `445.61 px` | `0.85` | `131.3 px` | `00:00:44.23 -> 00:00:44.58` | 4423 -> 4458 (36f) | (705.2, 482.6) (Fora) | (260.1, 504.9) (Dentro) |
| `#7` | 🟢 Entrando | `446.42 px` | `0.90` | `142.4 px` | `00:00:50.78 -> 00:00:51.24` | 5078 -> 5124 (47f) | (709.0, 544.1) (Fora) | (264.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `436.87 px` | `0.95` | `123.52 px` | `00:00:52.48 -> 00:00:52.83` | 5248 -> 5283 (36f) | (696.4, 549.0) (Fora) | (262.5, 498.4) (Dentro) |
| `#9` | 🟢 Entrando | `451.15 px` | `0.96` | `122.23 px` | `00:00:58.57 -> 00:00:58.98` | 5857 -> 5898 (42f) | (694.6, 623.0) (Fora) | (260.1, 501.7) (Dentro) |

