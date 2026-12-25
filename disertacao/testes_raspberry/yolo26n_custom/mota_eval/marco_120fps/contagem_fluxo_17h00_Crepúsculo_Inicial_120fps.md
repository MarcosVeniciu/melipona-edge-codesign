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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `2` | `0` | `2` | `2` | **100.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `2` | `0` | `2` | `2` | **66.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `1` | `0` | `3` | `1` | **50.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `80.39%` | Multi-Object Tracking Accuracy |
| **HOTA** | `58.46%` | Higher Order Tracking Accuracy |
| **IDF1** | `86.37%` | Identification F1-Score |
| **AssA (WSA)** | `58.61%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `58.4%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `71.83%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `7` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `175` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `0` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `1` | `2` | `50.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `1` | `2` | `50.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 4 (Predito) | 5 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 3 (Predito) | 3 (GT)
> - **IDs Classificados com Fluxo Válido:** 1 (Predito) | 2 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1197` | 🔵 Saindo | `102.78 px` | `0.93` | `24.25 px` | `00:00:06.45 -> 00:00:06.70` | 774 -> 804 (29f) | (97.5, 353.4) (Dentro) | (196.7, 380.2) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `637.74 px` | `0.99` | `184.07 px` | `00:00:04.12 -> 00:00:04.57` | 494 -> 548 (55f) | (93.0, 345.9) (Dentro) | (713.4, 493.5) (Fora) |
| `#4` | 🔵 Saindo | `634.35 px` | `0.99` | `174.08 px` | `00:00:06.41 -> 00:00:06.80` | 769 -> 816 (48f) | (95.2, 354.3) (Dentro) | (710.2, 509.9) (Fora) |

