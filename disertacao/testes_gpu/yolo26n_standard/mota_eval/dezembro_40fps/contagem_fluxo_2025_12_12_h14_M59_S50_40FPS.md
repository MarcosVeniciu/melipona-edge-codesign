# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `2025_12_12_h14_M59_S50_40FPS.mp4`
- **Taxa de Quadros (FPS):** `40.0`
- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `3` | `4` | `3` | **42.9%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `3` | `4` | `3` | **42.9%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `1` | `6` | `1` | **14.3%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `92.36%` | Multi-Object Tracking Accuracy |
| **HOTA** | `47.03%` | Higher Order Tracking Accuracy |
| **IDF1** | `65.93%` | Identification F1-Score |
| **AssA (WSA)** | `34.41%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `64.4%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `69.34%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `3` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `83` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `87` | Objetos reais não detectados pelo rastreador |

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
> - **Total de IDs Rastreados:** 7 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 6 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 1 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#17` | 🟡 Incerto | `46.02 px` | `0.95` | `16.13 px` | `00:00:44.38 -> 00:00:44.60` | 1775 -> 1784 (10f) | (277.4, 542.3) (Dentro) | (261.2, 499.3) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `289.03 px` | `0.99` | `70.28 px` | `00:00:06.53 -> 00:00:06.92` | 261 -> 277 (17f) | (268.9, 497.0) (Dentro) | (488.8, 684.6) (Fora) |
| `#3` | 🟢 Entrando | `401.17 px` | `0.93` | `115.56 px` | `00:00:18.77 -> 00:00:19.12` | 751 -> 765 (15f) | (664.3, 520.4) (Fora) | (263.3, 506.6) (Dentro) |
| `#4` | 🟢 Entrando | `452.33 px` | `0.98` | `152.04 px` | `00:00:35.90 -> 00:00:36.17` | 1436 -> 1447 (12f) | (688.2, 645.6) (Fora) | (259.1, 502.6) (Dentro) |
| `#5` | 🟢 Entrando | `428.21 px` | `0.86` | `132.19 px` | `00:00:44.25 -> 00:00:44.60` | 1770 -> 1784 (15f) | (686.8, 479.8) (Fora) | (259.2, 503.3) (Dentro) |
| `#7` | 🟢 Entrando | `437.67 px` | `0.92` | `144.48 px` | `00:00:50.80 -> 00:00:51.25` | 2032 -> 2050 (19f) | (700.0, 546.3) (Fora) | (264.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `416.28 px` | `0.97` | `128.64 px` | `00:00:52.50 -> 00:00:52.83` | 2100 -> 2113 (14f) | (678.3, 541.8) (Fora) | (264.3, 499.1) (Dentro) |
| `#9` | 🟢 Entrando | `401.42 px` | `0.97` | `112.99 px` | `00:00:58.60 -> 00:00:58.98` | 2344 -> 2359 (16f) | (652.0, 592.4) (Fora) | (260.7, 502.6) (Dentro) |

