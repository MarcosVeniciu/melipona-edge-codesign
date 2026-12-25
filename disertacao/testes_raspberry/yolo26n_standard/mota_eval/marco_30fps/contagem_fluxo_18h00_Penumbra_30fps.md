# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `18h00_Penumbra_30fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `0` | `0` | `0` | **0.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `0` | `0` | `0` | **0.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `0` | `0` | `0` | **0.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `0.0%` | Multi-Object Tracking Accuracy |
| **HOTA** | `0.0%` | Higher Order Tracking Accuracy |
| **IDF1** | `0.0%` | Identification F1-Score |
| **AssA (WSA)** | `0.0%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `0.0%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `0.0%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `0` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `237` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `2` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `0` | `2` | `0.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 0 (Predito) | 4 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 0 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 0 (Predito) | 2 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| — | Nenhuma abelha atendeu aos critérios de deslocamento e persistência | — | — | — | — | — | — | — |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🟢 Entrando | `617.75 px` | `0.99` | `223.74 px` | `00:00:03.00 -> 00:00:03.37` | 90 -> 101 (12f) | (710.4, 401.0) (Fora) | (94.6, 351.6) (Dentro) |
| `#3` | 🟢 Entrando | `562.91 px` | `0.97` | `193.48 px` | `00:00:06.23 -> 00:00:06.60` | 187 -> 198 (12f) | (648.3, 463.2) (Fora) | (96.2, 353.5) (Dentro) |

