# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `15h00_Sol_da_Tarde_60fps.mp4`
- **Taxa de Quadros (FPS):** `60.0`
- **Área da Entrada (Original 1280x720):** `(230, 309, 368, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(30, 309, 168, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `0` | `5` | `0` | **0.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `1` | `4` | `1` | **20.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `0` | `5` | `0` | **0.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `-34.64%` | Multi-Object Tracking Accuracy |
| **HOTA** | `24.16%` | Higher Order Tracking Accuracy |
| **IDF1** | `10.46%` | Identification F1-Score |
| **AssA (WSA)** | `30.88%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `19.91%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `67.31%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `1` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `951` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `1586` | Objetos reais não detectados pelo rastreador |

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
> - **Total de IDs Rastreados:** 5 (Predito) | 7 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 5 (Predito) | 5 (GT)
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
| `#6` | 🟢 Entrando | `600.26 px` | `1.00` | `198.3 px` | `00:00:07.85 -> 00:00:08.23` | 471 -> 494 (24f) | (699.8, 372.8) (Fora) | (100.3, 343.3) (Dentro) |
| `#8` | 🟢 Entrando | `604.49 px` | `0.98` | `178.72 px` | `00:00:09.47 -> 00:00:10.00` | 568 -> 600 (33f) | (689.3, 470.7) (Fora) | (97.7, 346.6) (Dentro) |

