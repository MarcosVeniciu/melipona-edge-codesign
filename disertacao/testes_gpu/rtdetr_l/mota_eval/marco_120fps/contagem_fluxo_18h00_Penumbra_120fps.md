# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `18h00_Penumbra_120fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `2` | `0` | `0` | `7` | `2` | **100.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `2` | `0` | `0` | `7` | `2` | **66.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `2` | `0` | `0` | `7` | `2` | **100.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `-69.08%` | Multi-Object Tracking Accuracy |
| **HOTA** | `38.24%` | Higher Order Tracking Accuracy |
| **IDF1** | `49.08%` | Identification F1-Score |
| **AssA (WSA)** | `62.91%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `23.44%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `57.62%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `3` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `1511` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `170` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `2` | `2` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `2` | `2` | `100.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 10 (Predito) | 5 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 7 (Predito) | 3 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 2 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#6` | 🟢 Entrando | `86.95 px` | `1.00` | `32.59 px` | `00:00:03.15 -> 00:00:03.17` | 378 -> 381 (4f) | (208.8, 352.0) (Fora) | (122.1, 358.9) (Dentro) |
| `#13` | 🟢 Entrando | `128.57 px` | `0.74` | `37.36 px` | `00:00:06.34 -> 00:00:06.49` | 761 -> 779 (19f) | (237.1, 368.3) (Fora) | (108.5, 366.4) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🟢 Entrando | `619.08 px` | `0.99` | `215.95 px` | `00:00:02.98 -> 00:00:03.35` | 357 -> 402 (46f) | (711.7, 401.3) (Fora) | (94.4, 354.3) (Dentro) |
| `#4` | 🟢 Entrando | `616.96 px` | `0.90` | `197.54 px` | `00:00:06.19 -> 00:00:06.58` | 743 -> 790 (48f) | (701.0, 469.7) (Fora) | (94.6, 356.0) (Dentro) |

