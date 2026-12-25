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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `2` | `2` | `2` | `4` | **80.0%** |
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
| **MOTA** | `65.74%` | Multi-Object Tracking Accuracy |
| **HOTA** | `44.93%` | Higher Order Tracking Accuracy |
| **IDF1** | `58.26%` | Identification F1-Score |
| **AssA (WSA)** | `38.73%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `52.6%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `79.21%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `6` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `50` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `389` | Objetos reais não detectados pelo rastreador |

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
> - **Total de IDs Rastreados:** 7 (Predito) | 8 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 4 (Predito) | 3 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 5 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1112` | 🔵 Saindo | `185.74 px` | `0.93` | `35.47 px` | `00:00:02.69 -> 00:00:03.84` | 269 -> 384 (59f) | (95.2, 344.5) (Dentro) | (238.3, 463.0) (Fora) |
| `#1114` | 🟡 Incerto | `56.27 px` | `0.39` | `18.24 px` | `00:00:02.86 -> 00:00:03.80` | 286 -> 380 (89f) | (147.7, 478.4) (Fora) | (160.7, 423.6) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `655.49 px` | `0.81` | `80.25 px` | `00:00:00.01 -> 00:00:03.95` | 1 -> 395 (372f) | (107.7, 360.0) (Dentro) | (672.4, 692.8) (Fora) |
| `#2` | 🟢 Entrando | `208.49 px` | `0.84` | `63.7 px` | `00:00:02.09 -> 00:00:04.42` | 209 -> 442 (234f) | (114.4, 569.4) (Fora) | (94.7, 361.9) (Dentro) |
| `#3` | 🔵 Saindo | `523.11 px` | `0.99` | `129.79 px` | `00:00:02.21 -> 00:00:02.68` | 221 -> 268 (48f) | (90.9, 343.5) (Dentro) | (465.6, 708.5) (Fora) |
| `#5` | 🟢 Entrando | `613.95 px` | `0.95` | `174.29 px` | `00:00:07.14 -> 00:00:07.68` | 714 -> 768 (55f) | (702.3, 439.4) (Fora) | (95.0, 349.7) (Dentro) |
| `#7` | 🔵 Saindo | `519.97 px` | `0.99` | `94.46 px` | `00:00:07.81 -> 00:00:08.61` | 781 -> 861 (81f) | (92.6, 352.9) (Dentro) | (483.1, 696.2) (Fora) |

