# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `10h00_Manhã_Alta_30fps.mp4`
- **Taxa de Quadros (FPS):** `30.0`
- **Área da Entrada (Original 1280x720):** `(230, 309, 368, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(30, 309, 168, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `1` | `0` | `0` | `2` | `1` | **20.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `1` | `0` | `0` | `2` | `1` | **16.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `1` | `0` | `0` | `2` | `1` | **20.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `47.52%` | Multi-Object Tracking Accuracy |
| **HOTA** | `35.61%` | Higher Order Tracking Accuracy |
| **IDF1** | `52.88%` | Identification F1-Score |
| **AssA (WSA)** | `30.08%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `42.53%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `55.12%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `56` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `145` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `1` | `2` | `50.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `3` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `1` | `5` | `20.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 3 (Predito) | 7 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 2 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 1 (Predito) | 5 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#490` | 🟢 Entrando | `169.04 px` | `0.35` | `53.12 px` | `00:00:02.37 -> 00:00:08.53` | 71 -> 256 (167f) | (144.8, 539.4) (Fora) | (126.9, 371.3) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `496.15 px` | `0.88` | `70.03 px` | `00:00:00.03 -> 00:00:02.70` | 1 -> 81 (75f) | (106.1, 360.3) (Dentro) | (466.5, 701.4) (Fora) |
| `#2` | 🟢 Entrando | `200.79 px` | `0.79` | `61.99 px` | `00:00:02.17 -> 00:00:04.43` | 65 -> 133 (69f) | (120.1, 562.7) (Fora) | (98.3, 363.1) (Dentro) |
| `#3` | 🔵 Saindo | `672.54 px` | `0.90` | `129.73 px` | `00:00:02.60 -> 00:00:03.97` | 78 -> 119 (42f) | (96.2, 343.8) (Dentro) | (671.0, 692.9) (Fora) |
| `#6` | 🔵 Saindo | `521.29 px` | `0.97` | `108.25 px` | `00:00:07.10 -> 00:00:08.63` | 213 -> 259 (30f) | (93.1, 359.4) (Dentro) | (489.4, 697.9) (Fora) |
| `#5` | 🟢 Entrando | `597.69 px` | `0.99` | `180.06 px` | `00:00:07.17 -> 00:00:07.70` | 215 -> 231 (17f) | (682.1, 433.1) (Fora) | (90.5, 347.9) (Dentro) |

