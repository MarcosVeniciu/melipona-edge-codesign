# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `17h00_Crepúsculo_Inicial_50fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `2` | `2` | `2` | **100.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `3` | `1` | `3` | **100.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `1` | `3` | `1` | **50.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `15.95%` | Multi-Object Tracking Accuracy |
| **HOTA** | `51.81%` | Higher Order Tracking Accuracy |
| **IDF1** | `54.62%` | Identification F1-Score |
| **AssA (WSA)** | `56.65%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `48.85%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `49.63%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `137` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `174` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `0` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `2` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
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
| `#560` | 🟡 Incerto | `60.11 px` | `0.90` | `16.67 px` | `00:00:04.24 -> 00:00:04.44` | 212 -> 222 (11f) | (107.9, 351.5) (Dentro) | (166.6, 364.5) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `641.18 px` | `0.98` | `186.58 px` | `00:00:04.12 -> 00:00:04.58` | 206 -> 229 (24f) | (90.9, 343.8) (Dentro) | (714.1, 494.3) (Fora) |
| `#4` | 🔵 Saindo | `539.38 px` | `1.00` | `154.57 px` | `00:00:06.44 -> 00:00:06.80` | 322 -> 340 (19f) | (94.6, 351.6) (Dentro) | (615.9, 490.0) (Fora) |

