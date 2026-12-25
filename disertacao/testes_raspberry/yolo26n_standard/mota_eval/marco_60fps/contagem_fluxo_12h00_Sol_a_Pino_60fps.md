# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `12h00_Sol_a_Pino_60fps.mp4`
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
| **MOTA** | `61.69%` | Multi-Object Tracking Accuracy |
| **HOTA** | `26.45%` | Higher Order Tracking Accuracy |
| **IDF1** | `32.04%` | Identification F1-Score |
| **AssA (WSA)** | `16.61%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `42.36%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `62.38%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `15` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `185` | Objetos reais não detectados pelo rastreador |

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
> - **Total de IDs Rastreados:** 2 (Predito) | 13 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 2 (Predito) | 5 (GT)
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
| `#2` | 🟢 Entrando | `598.59 px` | `0.95` | `205.59 px` | `00:00:00.45 -> 00:00:00.77` | 27 -> 46 (20f) | (690.5, 340.1) (Fora) | (92.0, 350.7) (Dentro) |
| `#3` | 🟢 Entrando | `636.71 px` | `0.98` | `190.55 px` | `00:00:01.32 -> 00:00:01.85` | 79 -> 111 (33f) | (713.5, 489.0) (Fora) | (91.1, 354.7) (Dentro) |
| `#4` | 🟡 Incerto | `80.54 px` | `0.36` | `50.01 px` | `00:00:01.40 -> 00:00:01.48` | 84 -> 89 (6f) | (708.5, 501.2) (Fora) | (711.0, 420.7) (Fora) |
| `#5` | 🟢 Entrando | `617.02 px` | `0.97` | `229.24 px` | `00:00:02.00 -> 00:00:02.27` | 120 -> 136 (17f) | (708.9, 401.7) (Fora) | (94.0, 350.7) (Dentro) |
| `#6` | 🟢 Entrando | `617.99 px` | `0.94` | `182.16 px` | `00:00:02.10 -> 00:00:02.68` | 126 -> 161 (36f) | (708.9, 365.3) (Fora) | (91.0, 351.0) (Dentro) |
| `#8` | 🟢 Entrando | `616.82 px` | `0.98` | `217.61 px` | `00:00:05.38 -> 00:00:05.78` | 323 -> 347 (25f) | (709.5, 382.7) (Fora) | (93.3, 355.6) (Dentro) |
| `#10` | 🟢 Entrando | `615.04 px` | `0.99` | `223.34 px` | `00:00:07.08 -> 00:00:07.33` | 425 -> 440 (16f) | (708.9, 334.9) (Fora) | (94.2, 357.2) (Dentro) |
| `#12` | 🟢 Entrando | `624.07 px` | `0.99` | `203.18 px` | `00:00:09.20 -> 00:00:09.65` | 552 -> 579 (28f) | (708.5, 470.3) (Fora) | (96.1, 350.3) (Dentro) |

