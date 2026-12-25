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
| **Euclidiano** | Deslocamento >= 30.0 px | `5` | `1` | `4` | `8` | `10` | **125.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `5` | `1` | `5` | `7` | `11` | **157.1%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `5` | `1` | `1` | `11` | `7` | **100.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `92.13%` | Multi-Object Tracking Accuracy |
| **HOTA** | `36.46%` | Higher Order Tracking Accuracy |
| **IDF1** | `42.1%` | Identification F1-Score |
| **AssA (WSA)** | `21.0%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `63.56%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `69.51%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `9` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `384` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `143` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `5` | `6` | `83.3%` |
| 🔵 **Saindo da Colmeia** | `1` | `1` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
| **Total Válido Analisado** | `7` | `7` | `100.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 19 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 11 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 7 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#0` | 🔵 Saindo | `293.77 px` | `0.61` | `19.11 px` | `00:00:00.01 -> 00:00:06.92` | 1 -> 830 (830f) | (278.4, 518.2) (Dentro) | (509.4, 699.7) (Fora) |
| `#5` | 🟢 Entrando | `407.28 px` | `0.99` | `134.03 px` | `00:00:18.76 -> 00:00:18.83` | 2251 -> 2260 (10f) | (677.3, 507.4) (Fora) | (270.2, 494.9) (Dentro) |
| `#11` | 🟢 Entrando | `447.23 px` | `0.93` | `133.99 px` | `00:00:35.89 -> 00:00:36.19` | 4307 -> 4343 (37f) | (679.5, 640.2) (Fora) | (255.2, 498.8) (Dentro) |
| `#13` | 🟢 Entrando | `425.66 px` | `0.99` | `145.49 px` | `00:00:44.23 -> 00:00:44.33` | 5308 -> 5319 (12f) | (693.8, 475.0) (Fora) | (269.0, 502.6) (Dentro) |
| `#14` | 🟡 Incerto | `45.7 px` | `0.62` | `16.42 px` | `00:00:44.34 -> 00:00:44.60` | 5321 -> 5352 (32f) | (278.1, 537.8) (Dentro) | (258.0, 496.8) (Dentro) |
| `#18` | 🟢 Entrando | `447.97 px` | `0.89` | `137.08 px` | `00:00:50.78 -> 00:00:51.28` | 6094 -> 6154 (61f) | (703.2, 538.5) (Fora) | (256.5, 505.1) (Dentro) |
| `#24` | 🟢 Entrando | `417.5 px` | `0.99` | `140.01 px` | `00:00:52.48 -> 00:00:52.58` | 6298 -> 6309 (12f) | (683.2, 541.8) (Fora) | (267.0, 508.5) (Dentro) |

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

