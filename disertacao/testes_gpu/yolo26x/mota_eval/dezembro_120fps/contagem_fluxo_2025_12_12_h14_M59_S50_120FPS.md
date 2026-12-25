# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `2025_12_12_h14_M59_S50_120FPS.mp4`
- **Taxa de Quadros (FPS):** `120.0`
- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `Nenhum (Vídeo Completo)`
- **Área da Entrada (Efetiva no Frame):** `(413, 413, 551, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `6` | `1` | `0` | `8` | `7` | **87.5%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `6` | `1` | `1` | `7` | `8` | **114.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `6` | `1` | `0` | `8` | `7` | **100.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `95.23%` | Multi-Object Tracking Accuracy |
| **HOTA** | `37.65%` | Higher Order Tracking Accuracy |
| **IDF1** | `42.02%` | Identification F1-Score |
| **AssA (WSA)** | `21.21%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `67.17%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `76.12%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `10` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `232` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `86` | Objetos reais não detectados pelo rastreador |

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
> - **Total de IDs Rastreados:** 15 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 8 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 7 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#0` | 🔵 Saindo | `251.04 px` | `0.60` | `15.88 px` | `00:00:00.01 -> 00:00:06.91` | 1 -> 829 (822f) | (478.0, 516.0) (Dentro) | (674.5, 672.2) (Fora) |
| `#4` | 🟢 Entrando | `708.16 px` | `1.00` | `219.49 px` | `00:00:18.70 -> 00:00:18.82` | 2244 -> 2259 (16f) | (1212.8, 582.6) (Fora) | (511.0, 487.3) (Dentro) |
| `#6` | 🟢 Entrando | `608.61 px` | `0.94` | `196.32 px` | `00:00:35.85 -> 00:00:36.18` | 4302 -> 4342 (41f) | (1035.4, 690.9) (Fora) | (457.1, 501.1) (Dentro) |
| `#8` | 🟢 Entrando | `761.97 px` | `1.00` | `234.89 px` | `00:00:44.13 -> 00:00:44.32` | 5296 -> 5318 (23f) | (1246.3, 506.0) (Fora) | (484.5, 489.4) (Dentro) |
| `#11` | 🟢 Entrando | `794.45 px` | `0.91` | `293.17 px` | `00:00:50.56 -> 00:00:51.27` | 6067 -> 6153 (87f) | (1240.0, 657.2) (Fora) | (460.0, 506.4) (Dentro) |
| `#14` | 🟢 Entrando | `761.06 px` | `0.99` | `236.25 px` | `00:00:52.38 -> 00:00:52.57` | 6286 -> 6308 (23f) | (1245.1, 555.1) (Fora) | (486.1, 499.1) (Dentro) |
| `#17` | 🟢 Entrando | `667.0 px` | `0.95` | `196.91 px` | `00:00:58.52 -> 00:00:58.98` | 7023 -> 7078 (56f) | (1100.7, 687.0) (Fora) | (459.9, 502.0) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `325.55 px` | `0.99` | `69.94 px` | `00:00:06.49 -> 00:00:06.92` | 779 -> 830 (52f) | (466.3, 496.2) (Dentro) | (718.1, 702.6) (Fora) |
| `#3` | 🟢 Entrando | `797.61 px` | `0.93` | `245.11 px` | `00:00:18.68 -> 00:00:19.12` | 2242 -> 2294 (53f) | (1256.8, 587.4) (Fora) | (463.3, 506.6) (Dentro) |
| `#4` | 🟢 Entrando | `633.9 px` | `0.98` | `204.56 px` | `00:00:35.84 -> 00:00:36.17` | 4301 -> 4341 (41f) | (1060.0, 692.0) (Fora) | (455.5, 501.3) (Dentro) |
| `#5` | 🟢 Entrando | `794.9 px` | `0.90` | `276.91 px` | `00:00:44.12 -> 00:00:44.58` | 5295 -> 5350 (56f) | (1254.1, 508.9) (Fora) | (459.2, 503.3) (Dentro) |
| `#7` | 🟢 Entrando | `803.52 px` | `0.92` | `299.33 px` | `00:00:50.54 -> 00:00:51.24` | 6065 -> 6149 (85f) | (1249.2, 674.5) (Fora) | (464.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `791.99 px` | `0.96` | `272.73 px` | `00:00:52.38 -> 00:00:52.83` | 6285 -> 6339 (55f) | (1253.2, 542.3) (Fora) | (462.5, 498.4) (Dentro) |
| `#9` | 🟢 Entrando | `718.08 px` | `0.98` | `218.79 px` | `00:00:58.51 -> 00:00:58.98` | 7021 -> 7077 (57f) | (1150.7, 698.4) (Fora) | (460.1, 501.7) (Dentro) |

