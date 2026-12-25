# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `2025_12_12_h14_M59_S50_120FPS.mp4`
- **Taxa de Quadros (FPS):** `120.0`
- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `euclidiano` (Deslocamento Mínimo: `30.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `3` | `0` | `1` | `3` | `4` | **100.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `3` | `0` | `1` | `3` | `4` | **80.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `3` | `0` | `0` | `4` | `3` | **100.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `3` | `3` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `1` | — |
| **Total Válido Analisado** | `4` | `4` | `100.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 8 (Predito) | 5 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 3 (Predito) | 1 (GT)
> - **IDs Classificados com Fluxo Válido:** 4 (Predito) | 4 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🟢 Entrando | `425.66 px` | `0.99` | `145.49 px` | `00:00:00.23 -> 00:00:00.33` | 28 -> 39 (12f) | (693.8, 475.0) (Fora) | (269.0, 502.6) (Dentro) |
| `#2` | 🟡 Incerto | `36.9 px` | `0.19` | `8.81 px` | `00:00:00.34 -> 00:00:03.64` | 41 -> 437 (357f) | (278.1, 537.8) (Dentro) | (254.9, 509.1) (Dentro) |
| `#5` | 🟢 Entrando | `431.56 px` | `0.61` | `56.47 px` | `00:00:06.78 -> 00:00:11.00` | 814 -> 1320 (459f) | (703.2, 538.5) (Fora) | (273.6, 497.6) (Dentro) |
| `#10` | 🟢 Entrando | `417.51 px` | `0.99` | `140.01 px` | `00:00:08.48 -> 00:00:08.57` | 1018 -> 1029 (12f) | (683.2, 541.8) (Fora) | (267.0, 508.5) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#5` | 🟢 Entrando | `485.97 px` | `0.86` | `138.21 px` | `00:00:00.23 -> 00:00:00.58` | 27 -> 70 (44f) | (744.8, 482.6) (Fora) | (259.2, 503.3) (Dentro) |
| `#6` | 🟡 Incerto | `33.57 px` | `0.26` | `8.37 px` | `00:00:03.49 -> 00:00:11.00` | 419 -> 1320 (741f) | (266.8, 471.4) (Dentro) | (273.2, 504.3) (Dentro) |
| `#7` | 🟢 Entrando | `494.56 px` | `0.91` | `155.62 px` | `00:00:06.77 -> 00:00:07.24` | 812 -> 869 (58f) | (757.3, 545.0) (Fora) | (264.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `504.17 px` | `0.96` | `144.06 px` | `00:00:08.47 -> 00:00:08.82` | 1016 -> 1059 (44f) | (763.6, 553.5) (Fora) | (262.5, 498.4) (Dentro) |

