# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `10h00_Manhã_Alta_120fps.mp4`
- **Taxa de Quadros (FPS):** `120.0`
- **Área da Entrada (Original 1280x720):** `(230, 309, 368, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(30, 309, 168, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `2` | `1` | `3` | `3` | **60.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `2` | `2` | `2` | `4` | **66.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `1` | `1` | `4` | `2` | **40.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `39.33%` | Multi-Object Tracking Accuracy |
| **HOTA** | `31.12%` | Higher Order Tracking Accuracy |
| **IDF1** | `38.02%` | Identification F1-Score |
| **AssA (WSA)** | `26.62%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `40.41%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `65.08%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `6` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `292` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `657` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `2` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `1` | `3` | `33.3%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
| **Total Válido Analisado** | `2` | `5` | `40.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 8 (Predito) | 8 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 2 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 4 (Predito) | 3 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 5 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#777` | 🟡 Incerto | `123.97 px` | `0.12` | `55.76 px` | `00:00:02.32 -> 00:00:08.54` | 278 -> 1025 (686f) | (139.2, 539.4) (Fora) | (204.2, 433.8) (Fora) |
| `#778` | 🔵 Saindo | `254.47 px` | `0.87` | `50.1 px` | `00:00:02.62 -> 00:00:03.86` | 315 -> 463 (80f) | (94.0, 341.0) (Dentro) | (301.1, 488.9) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `698.95 px` | `0.83` | `84.47 px` | `00:00:00.01 -> 00:00:03.95` | 1 -> 474 (448f) | (107.7, 360.3) (Dentro) | (712.7, 710.2) (Fora) |
| `#2` | 🟢 Entrando | `212.2 px` | `0.85` | `64.08 px` | `00:00:02.12 -> 00:00:04.46` | 255 -> 535 (281f) | (113.4, 570.1) (Fora) | (94.1, 358.8) (Dentro) |
| `#3` | 🔵 Saindo | `527.62 px` | `0.99` | `127.66 px` | `00:00:02.21 -> 00:00:02.67` | 265 -> 321 (57f) | (90.4, 345.2) (Dentro) | (472.7, 708.8) (Fora) |
| `#6` | 🟢 Entrando | `618.32 px` | `0.96` | `175.26 px` | `00:00:07.13 -> 00:00:07.68` | 856 -> 922 (67f) | (702.1, 441.9) (Fora) | (90.9, 348.7) (Dentro) |
| `#7` | 🔵 Saindo | `525.77 px` | `1.00` | `98.05 px` | `00:00:07.80 -> 00:00:08.61` | 936 -> 1033 (98f) | (92.1, 350.7) (Dentro) | (484.9, 700.1) (Fora) |

