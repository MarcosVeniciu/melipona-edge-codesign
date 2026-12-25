# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `12h00_Sol_a_Pino_50fps.mp4`
- **Taxa de Quadros (FPS):** `50.0`
- **Área da Entrada (Original 1280x720):** `(230, 309, 368, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(30, 309, 168, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `0` | `2` | `0` | **0.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `0` | `2` | `0` | **0.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `0` | `2` | `0` | **0.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `52.25%` | Multi-Object Tracking Accuracy |
| **HOTA** | `28.63%` | Higher Order Tracking Accuracy |
| **IDF1** | `39.15%` | Identification F1-Score |
| **AssA (WSA)** | `21.31%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `38.56%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `64.53%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `33` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `169` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `7` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `1` | — |
| **Total Válido Analisado** | `0` | `8` | `0.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 2 (Predito) | 11 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 2 (Predito) | 3 (GT)
> - **IDs Classificados com Fluxo Válido:** 0 (Predito) | 8 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| — | Nenhuma abelha atendeu aos critérios de deslocamento e persistência | — | — | — | — | — | — | — |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🟢 Entrando | `599.09 px` | `0.98` | `205.98 px` | `00:00:00.46 -> 00:00:00.76` | 23 -> 38 (16f) | (691.5, 339.3) (Fora) | (92.5, 353.1) (Dentro) |
| `#3` | 🟢 Entrando | `638.69 px` | `0.97` | `198.43 px` | `00:00:01.32 -> 00:00:01.84` | 66 -> 92 (27f) | (713.4, 489.2) (Fora) | (89.9, 351.0) (Dentro) |
| `#4` | 🟡 Incerto | `52.46 px` | `0.48` | `29.81 px` | `00:00:01.42 -> 00:00:01.48` | 71 -> 74 (4f) | (641.7, 465.6) (Fora) | (672.7, 423.2) (Fora) |
| `#5` | 🟢 Entrando | `581.39 px` | `0.97` | `217.87 px` | `00:00:02.02 -> 00:00:02.26` | 101 -> 113 (13f) | (676.2, 395.3) (Fora) | (96.4, 353.3) (Dentro) |
| `#6` | 🟢 Entrando | `566.32 px` | `0.95` | `175.24 px` | `00:00:02.12 -> 00:00:02.62` | 106 -> 131 (26f) | (659.7, 350.5) (Fora) | (93.4, 353.7) (Dentro) |
| `#8` | 🟢 Entrando | `608.34 px` | `0.98` | `211.99 px` | `00:00:05.40 -> 00:00:05.78` | 270 -> 289 (20f) | (697.2, 374.1) (Fora) | (89.0, 358.1) (Dentro) |
| `#9` | 🟢 Entrando | `604.06 px` | `0.99` | `215.91 px` | `00:00:07.10 -> 00:00:07.34` | 355 -> 367 (13f) | (696.3, 329.6) (Fora) | (93.0, 358.9) (Dentro) |
| `#11` | 🟢 Entrando | `589.57 px` | `0.99` | `188.93 px` | `00:00:09.22 -> 00:00:09.66` | 461 -> 483 (23f) | (674.6, 449.3) (Fora) | (93.1, 352.4) (Dentro) |

