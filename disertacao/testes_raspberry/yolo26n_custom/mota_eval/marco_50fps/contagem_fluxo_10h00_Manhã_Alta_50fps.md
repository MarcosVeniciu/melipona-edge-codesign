# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `10h00_Manhã_Alta_50fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `3` | `1` | `2` | `4` | **80.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `3` | `2` | `1` | `5` | **71.4%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `2` | `1` | `3` | `3` | **60.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `57.43%` | Multi-Object Tracking Accuracy |
| **HOTA** | `44.95%` | Higher Order Tracking Accuracy |
| **IDF1** | `59.19%` | Identification F1-Score |
| **AssA (WSA)** | `42.63%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `47.95%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `76.36%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `4` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `50` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `224` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `2` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `2` | `3` | `66.7%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
| **Total Válido Analisado** | `3` | `5` | `60.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 6 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 3 (Predito) | 4 (GT)
> - **IDs Classificados com Fluxo Válido:** 3 (Predito) | 5 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#989` | 🔵 Saindo | `149.95 px` | `0.62` | `15.7 px` | `00:00:00.02 -> 00:00:03.84` | 1 -> 192 (117f) | (108.8, 361.5) (Dentro) | (223.6, 458.0) (Fora) |
| `#991` | 🔵 Saindo | `137.45 px` | `0.97` | `24.07 px` | `00:00:02.70 -> 00:00:03.82` | 135 -> 191 (30f) | (94.8, 344.2) (Dentro) | (194.5, 438.9) (Fora) |
| `#992` | 🟡 Incerto | `54.59 px` | `0.36` | `20.29 px` | `00:00:02.84 -> 00:00:03.86` | 142 -> 193 (49f) | (148.0, 483.2) (Fora) | (133.2, 430.7) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🟢 Entrando | `211.02 px` | `0.84` | `65.52 px` | `00:00:02.06 -> 00:00:04.42` | 103 -> 221 (119f) | (107.5, 568.4) (Fora) | (94.8, 357.8) (Dentro) |
| `#3` | 🔵 Saindo | `485.76 px` | `0.99` | `120.58 px` | `00:00:02.22 -> 00:00:02.68` | 111 -> 134 (24f) | (90.3, 342.6) (Dentro) | (430.7, 689.2) (Fora) |
| `#4` | 🔵 Saindo | `677.22 px` | `0.91` | `125.71 px` | `00:00:02.58 -> 00:00:03.96` | 129 -> 198 (70f) | (92.9, 339.6) (Dentro) | (670.8, 692.6) (Fora) |
| `#7` | 🟢 Entrando | `596.76 px` | `0.97` | `169.4 px` | `00:00:07.16 -> 00:00:07.68` | 358 -> 384 (27f) | (682.3, 430.8) (Fora) | (91.2, 348.2) (Dentro) |
| `#8` | 🔵 Saindo | `522.98 px` | `0.99` | `103.22 px` | `00:00:07.82 -> 00:00:08.62` | 391 -> 431 (41f) | (92.6, 351.8) (Dentro) | (483.3, 699.5) (Fora) |

