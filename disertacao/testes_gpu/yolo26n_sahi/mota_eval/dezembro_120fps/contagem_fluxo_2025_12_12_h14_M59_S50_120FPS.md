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
| **Euclidiano** | Deslocamento >= 30.0 px | `6` | `1` | `0` | `9` | `7` | **87.5%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `6` | `1` | `1` | `8` | `8` | **114.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `6` | `0` | `0` | `10` | `6` | **85.7%** |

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
| **HOTA** | `38.74%` | Higher Order Tracking Accuracy |
| **IDF1** | `42.21%` | Identification F1-Score |
| **AssA (WSA)** | `21.91%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `68.85%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `77.11%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `9` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `205` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `114` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `6` | `6` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `1` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `6` | `7` | `85.7%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 18 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 2 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 10 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 6 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#5` | 🟢 Entrando | `770.35 px` | `0.99` | `245.18 px` | `00:00:18.69 -> 00:00:18.83` | 2243 -> 2260 (18f) | (1240.0, 590.7) (Fora) | (475.9, 493.1) (Dentro) |
| `#9` | 🟢 Entrando | `661.28 px` | `0.95` | `221.04 px` | `00:00:35.83 -> 00:00:36.18` | 4300 -> 4342 (43f) | (1089.1, 700.3) (Fora) | (458.4, 501.7) (Dentro) |
| `#15` | 🟢 Entrando | `799.07 px` | `0.88` | `279.04 px` | `00:00:44.12 -> 00:00:44.59` | 5295 -> 5351 (57f) | (1258.6, 522.5) (Fora) | (459.8, 500.2) (Dentro) |
| `#20` | 🟢 Entrando | `815.54 px` | `0.90` | `304.68 px` | `00:00:50.53 -> 00:00:51.27` | 6064 -> 6153 (90f) | (1256.2, 684.6) (Fora) | (460.4, 506.4) (Dentro) |
| `#26` | 🟢 Entrando | `790.65 px` | `0.99` | `253.21 px` | `00:00:52.38 -> 00:00:52.58` | 6285 -> 6309 (25f) | (1257.1, 552.9) (Fora) | (467.6, 510.4) (Dentro) |
| `#30` | 🟢 Entrando | `698.46 px` | `0.95` | `209.76 px` | `00:00:58.52 -> 00:00:58.98` | 7022 -> 7078 (57f) | (1132.0, 693.6) (Fora) | (460.7, 500.8) (Dentro) |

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

