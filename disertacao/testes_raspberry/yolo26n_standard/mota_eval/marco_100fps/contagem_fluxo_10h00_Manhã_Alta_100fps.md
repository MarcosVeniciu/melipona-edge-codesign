# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `10h00_Manhã_Alta_100fps.mp4`
- **Taxa de Quadros (FPS):** `100.0`
- **Área da Entrada (Original 1280x720):** `(230, 309, 368, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(30, 309, 168, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `1` | `3` | `0` | `2` | `4` | **80.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `1` | `3` | `0` | `2` | `4` | **66.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `1` | `1` | `0` | `4` | `2` | **40.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `55.81%` | Multi-Object Tracking Accuracy |
| **HOTA** | `38.72%` | Higher Order Tracking Accuracy |
| **IDF1** | `53.64%` | Identification F1-Score |
| **AssA (WSA)** | `33.69%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `46.79%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `68.19%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `4` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `140` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `430` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `1` | `2` | `50.0%` |
| 🔵 **Saindo da Colmeia** | `1` | `3` | `33.3%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `2` | `5` | `40.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 6 (Predito) | 8 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 4 (Predito) | 3 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 5 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#751` | 🟢 Entrando | `181.22 px` | `0.44` | `49.6 px` | `00:00:02.34 -> 00:00:04.12` | 234 -> 412 (169f) | (142.0, 538.7) (Fora) | (104.1, 361.5) (Dentro) |
| `#753` | 🔵 Saindo | `145.04 px` | `0.90` | `23.75 px` | `00:00:02.63 -> 00:00:03.82` | 263 -> 382 (65f) | (94.0, 341.0) (Dentro) | (199.7, 440.3) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `655.49 px` | `0.81` | `80.25 px` | `00:00:00.01 -> 00:00:03.95` | 1 -> 395 (372f) | (107.7, 360.0) (Dentro) | (672.4, 692.8) (Fora) |
| `#2` | 🟢 Entrando | `208.49 px` | `0.84` | `63.7 px` | `00:00:02.09 -> 00:00:04.42` | 209 -> 442 (234f) | (114.4, 569.4) (Fora) | (94.7, 361.9) (Dentro) |
| `#3` | 🔵 Saindo | `523.11 px` | `0.99` | `129.79 px` | `00:00:02.21 -> 00:00:02.68` | 221 -> 268 (48f) | (90.9, 343.5) (Dentro) | (465.6, 708.5) (Fora) |
| `#5` | 🟢 Entrando | `613.95 px` | `0.95` | `174.29 px` | `00:00:07.14 -> 00:00:07.68` | 714 -> 768 (55f) | (702.3, 439.4) (Fora) | (95.0, 349.7) (Dentro) |
| `#7` | 🔵 Saindo | `519.97 px` | `0.99` | `94.46 px` | `00:00:07.81 -> 00:00:08.61` | 781 -> 861 (81f) | (92.6, 352.9) (Dentro) | (483.1, 696.2) (Fora) |

