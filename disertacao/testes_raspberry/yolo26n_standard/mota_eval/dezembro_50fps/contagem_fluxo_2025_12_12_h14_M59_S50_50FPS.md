# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `2025_12_12_h14_M59_S50_50FPS.mp4`
- **Taxa de Quadros (FPS):** `50.0`
- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `1` | `7` | `1` | **12.5%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `1` | `7` | `1` | **14.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `0` | `8` | `0` | **0.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `82.13%` | Multi-Object Tracking Accuracy |
| **HOTA** | `36.26%` | Higher Order Tracking Accuracy |
| **IDF1** | `43.49%` | Identification F1-Score |
| **AssA (WSA)** | `22.11%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `59.53%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `67.28%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `6` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `253` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `248` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `6` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `1` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `0` | `7` | `0.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 9 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 8 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 0 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| — | Nenhuma abelha atendeu aos critérios de deslocamento e persistência | — | — | — | — | — | — | — |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `291.47 px` | `0.99` | `67.59 px` | `00:00:06.50 -> 00:00:06.92` | 325 -> 346 (22f) | (266.3, 496.2) (Dentro) | (488.8, 684.6) (Fora) |
| `#3` | 🟢 Entrando | `424.9 px` | `0.91` | `124.8 px` | `00:00:18.76 -> 00:00:19.12` | 938 -> 956 (19f) | (687.6, 529.1) (Fora) | (263.3, 506.6) (Dentro) |
| `#4` | 🟢 Entrando | `436.01 px` | `0.98` | `141.93 px` | `00:00:35.90 -> 00:00:36.18` | 1795 -> 1809 (15f) | (672.0, 636.6) (Fora) | (257.3, 502.0) (Dentro) |
| `#5` | 🟢 Entrando | `445.3 px` | `0.86` | `138.16 px` | `00:00:44.24 -> 00:00:44.58` | 2212 -> 2229 (18f) | (705.2, 482.6) (Fora) | (260.5, 505.1) (Dentro) |
| `#7` | 🟢 Entrando | `425.97 px` | `0.91` | `138.8 px` | `00:00:50.80 -> 00:00:51.24` | 2540 -> 2562 (23f) | (688.7, 543.6) (Fora) | (264.9, 500.5) (Dentro) |
| `#8` | 🟢 Entrando | `390.71 px` | `0.97` | `115.61 px` | `00:00:52.50 -> 00:00:52.84` | 2625 -> 2642 (18f) | (651.7, 531.9) (Fora) | (262.5, 498.4) (Dentro) |
| `#9` | 🟢 Entrando | `450.7 px` | `0.98` | `128.6 px` | `00:00:58.58 -> 00:00:58.98` | 2929 -> 2949 (21f) | (694.6, 623.0) (Fora) | (260.4, 502.2) (Dentro) |

