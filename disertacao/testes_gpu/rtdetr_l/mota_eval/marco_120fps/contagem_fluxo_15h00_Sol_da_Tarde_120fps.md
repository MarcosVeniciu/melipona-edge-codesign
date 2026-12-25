# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `15h00_Sol_da_Tarde_120fps.mp4`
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
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `2` | `0` | `1` | `6` | `3` | **50.0%** |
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
| **MOTA** | `70.15%` | Multi-Object Tracking Accuracy |
| **HOTA** | `55.72%` | Higher Order Tracking Accuracy |
| **IDF1** | `78.52%` | Identification F1-Score |
| **AssA (WSA)** | `54.79%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `57.22%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `64.1%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `5` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `361` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `761` | Objetos reais não detectados pelo rastreador |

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
> - **Total de IDs Rastreados:** 9 (Predito) | 8 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 7 (Predito) | 6 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 2 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#5` | 🟢 Entrando | `581.18 px` | `0.99` | `192.34 px` | `00:00:07.85 -> 00:00:07.98` | 942 -> 958 (15f) | (684.9, 363.1) (Fora) | (104.0, 345.4) (Dentro) |
| `#7` | 🟢 Entrando | `556.4 px` | `0.95` | `179.72 px` | `00:00:09.47 -> 00:00:09.79` | 1137 -> 1175 (36f) | (646.7, 452.7) (Fora) | (100.7, 346.0) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#8` | 🟢 Entrando | `624.02 px` | `0.99` | `204.99 px` | `00:00:07.83 -> 00:00:08.22` | 940 -> 987 (48f) | (713.9, 373.1) (Fora) | (90.5, 345.4) (Dentro) |
| `#10` | 🟢 Entrando | `627.55 px` | `0.97` | `183.47 px` | `00:00:09.45 -> 00:00:10.00` | 1134 -> 1200 (67f) | (708.8, 479.5) (Fora) | (95.9, 344.8) (Dentro) |

