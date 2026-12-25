# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `2025_12_12_h14_M59_S50_60FPS.mp4`
- **Taxa de Quadros (FPS):** `60.0`
- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `1` | `0` | `2` | `8` | `3` | **37.5%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `1` | `0` | `1` | `9` | `2` | **28.6%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `1` | `0` | `0` | `10` | `1` | **14.3%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `82.01%` | Multi-Object Tracking Accuracy |
| **HOTA** | `32.35%` | Higher Order Tracking Accuracy |
| **IDF1** | `37.12%` | Identification F1-Score |
| **AssA (WSA)** | `17.67%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `59.46%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `67.24%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `8` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `303` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `302` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `1` | `6` | `16.7%` |
| 🔵 **Saindo da Colmeia** | `0` | `1` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `1` | `7` | `14.3%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 12 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 10 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 1 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#145` | 🟢 Entrando | `369.89 px` | `1.00` | `126.03 px` | `00:00:50.82 -> 00:00:50.92` | 3049 -> 3055 (7f) | (674.4, 532.4) (Fora) | (306.9, 490.2) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `291.47 px` | `0.99` | `64.15 px` | `00:00:06.50 -> 00:00:06.92` | 390 -> 415 (26f) | (266.3, 496.2) (Dentro) | (488.8, 684.6) (Fora) |
| `#3` | 🟢 Entrando | `401.17 px` | `0.92` | `110.67 px` | `00:00:18.77 -> 00:00:19.12` | 1126 -> 1147 (22f) | (664.3, 520.4) (Fora) | (263.3, 506.6) (Dentro) |
| `#4` | 🟢 Entrando | `471.64 px` | `0.98` | `155.71 px` | `00:00:35.88 -> 00:00:36.18` | 2153 -> 2171 (19f) | (700.9, 656.4) (Fora) | (255.5, 501.3) (Dentro) |
| `#5` | 🟢 Entrando | `445.61 px` | `0.85` | `139.78 px` | `00:00:44.23 -> 00:00:44.58` | 2654 -> 2675 (22f) | (705.2, 482.6) (Fora) | (260.1, 504.9) (Dentro) |
| `#7` | 🟢 Entrando | `446.42 px` | `0.91` | `146.88 px` | `00:00:50.78 -> 00:00:51.25` | 3047 -> 3075 (29f) | (709.0, 544.1) (Fora) | (264.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `436.87 px` | `0.96` | `132.83 px` | `00:00:52.48 -> 00:00:52.83` | 3149 -> 3170 (22f) | (696.4, 549.0) (Fora) | (262.5, 498.4) (Dentro) |
| `#9` | 🟢 Entrando | `431.52 px` | `0.97` | `117.65 px` | `00:00:58.58 -> 00:00:58.98` | 3515 -> 3539 (25f) | (677.9, 609.5) (Fora) | (260.1, 501.7) (Dentro) |

