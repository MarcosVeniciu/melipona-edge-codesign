# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `17h00_Crepúsculo_Inicial_120fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `2` | `0` | `5` | `2` | **100.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `2` | `1` | `4` | `3` | **100.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `2` | `0` | `5` | `2` | **100.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `73.71%` | Multi-Object Tracking Accuracy |
| **HOTA** | `60.9%` | Higher Order Tracking Accuracy |
| **IDF1** | `84.36%` | Identification F1-Score |
| **AssA (WSA)** | `64.17%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `57.91%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `68.47%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `1` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `143` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `100` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `0` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `2` | `2` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `2` | `2` | `100.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 7 (Predito) | 5 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 5 (Predito) | 3 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 2 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `165.08 px` | `0.75` | `33.38 px` | `00:00:03.62 -> 00:00:04.46` | 434 -> 535 (67f) | (97.2, 350.1) (Dentro) | (254.0, 401.8) (Fora) |
| `#10` | 🔵 Saindo | `149.71 px` | `0.95` | `37.15 px` | `00:00:06.45 -> 00:00:06.72` | 774 -> 806 (33f) | (96.6, 352.4) (Dentro) | (240.2, 394.6) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `637.74 px` | `0.99` | `184.07 px` | `00:00:04.12 -> 00:00:04.57` | 494 -> 548 (55f) | (93.0, 345.9) (Dentro) | (713.4, 493.5) (Fora) |
| `#4` | 🔵 Saindo | `634.35 px` | `0.99` | `174.08 px` | `00:00:06.41 -> 00:00:06.80` | 769 -> 816 (48f) | (95.2, 354.3) (Dentro) | (710.2, 509.9) (Fora) |

