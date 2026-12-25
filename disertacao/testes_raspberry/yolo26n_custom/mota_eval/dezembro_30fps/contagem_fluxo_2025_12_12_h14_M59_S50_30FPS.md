# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `2025_12_12_h14_M59_S50_30FPS.mp4`
- **Taxa de Quadros (FPS):** `30.0`
- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `1` | `4` | `1` | **14.3%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `1` | `4` | `1` | **14.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `1` | `4` | `1` | **14.3%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `90.5%` | Multi-Object Tracking Accuracy |
| **HOTA** | `52.75%` | Higher Order Tracking Accuracy |
| **IDF1** | `77.39%` | Identification F1-Score |
| **AssA (WSA)** | `43.82%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `63.51%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `69.52%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `2` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `86` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `74` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `6` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `1` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
| **Total Válido Analisado** | `1` | `7` | `14.3%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 5 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 4 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 1 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#263` | 🟡 Incerto | `42.43 px` | `0.92` | `15.38 px` | `00:00:44.40 -> 00:00:44.60` | 1332 -> 1338 (7f) | (271.5, 544.0) (Dentro) | (262.1, 502.6) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `289.03 px` | `0.99` | `75.42 px` | `00:00:06.53 -> 00:00:06.93` | 196 -> 208 (13f) | (268.9, 497.0) (Dentro) | (488.8, 684.6) (Fora) |
| `#3` | 🟢 Entrando | `329.28 px` | `0.91` | `95.73 px` | `00:00:18.80 -> 00:00:19.13` | 564 -> 574 (11f) | (592.6, 503.9) (Fora) | (263.3, 506.6) (Dentro) |
| `#4` | 🟢 Entrando | `471.64 px` | `0.98` | `163.19 px` | `00:00:35.90 -> 00:00:36.20` | 1077 -> 1086 (10f) | (700.9, 656.4) (Fora) | (255.5, 501.3) (Dentro) |
| `#5` | 🟢 Entrando | `409.23 px` | `0.88` | `128.45 px` | `00:00:44.27 -> 00:00:44.60` | 1328 -> 1338 (11f) | (668.4, 476.9) (Fora) | (260.1, 504.9) (Dentro) |
| `#7` | 🟢 Entrando | `446.42 px` | `0.92` | `152.6 px` | `00:00:50.80 -> 00:00:51.27` | 1524 -> 1538 (15f) | (709.0, 544.1) (Fora) | (264.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `435.01 px` | `0.97` | `143.23 px` | `00:00:52.50 -> 00:00:52.83` | 1575 -> 1585 (11f) | (696.4, 549.0) (Fora) | (264.3, 499.1) (Dentro) |
| `#9` | 🟢 Entrando | `431.52 px` | `0.98` | `127.81 px` | `00:00:58.60 -> 00:00:59.00` | 1758 -> 1770 (13f) | (677.9, 609.5) (Fora) | (260.1, 501.7) (Dentro) |

