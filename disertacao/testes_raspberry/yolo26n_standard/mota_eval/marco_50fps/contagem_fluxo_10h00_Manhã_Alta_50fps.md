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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `2` | `1` | `2` | `3` | **60.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `1` | `1` | `3` | `2` | **28.6%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `1` | `1` | `3` | `2` | **40.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `41.81%` | Multi-Object Tracking Accuracy |
| **HOTA** | `37.35%` | Higher Order Tracking Accuracy |
| **IDF1** | `57.39%` | Identification F1-Score |
| **AssA (WSA)** | `35.23%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `39.97%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `54.35%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `1` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `108` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `271` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `2` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `1` | `3` | `33.3%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
| **Total Válido Analisado** | `2` | `5` | `40.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 5 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 3 (Predito) | 4 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 5 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#601` | 🟡 Incerto | `109.49 px` | `0.49` | `40.68 px` | `00:00:02.36 -> 00:00:03.86` | 118 -> 193 (76f) | (142.7, 540.1) (Fora) | (129.8, 431.3) (Fora) |
| `#603` | 🔵 Saindo | `135.27 px` | `0.88` | `23.8 px` | `00:00:02.66 -> 00:00:03.82` | 133 -> 191 (31f) | (94.0, 341.0) (Dentro) | (191.4, 434.8) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🟢 Entrando | `211.02 px` | `0.84` | `65.52 px` | `00:00:02.06 -> 00:00:04.42` | 103 -> 221 (119f) | (107.5, 568.4) (Fora) | (94.8, 357.8) (Dentro) |
| `#3` | 🔵 Saindo | `485.76 px` | `0.99` | `120.58 px` | `00:00:02.22 -> 00:00:02.68` | 111 -> 134 (24f) | (90.3, 342.6) (Dentro) | (430.7, 689.2) (Fora) |
| `#4` | 🔵 Saindo | `677.22 px` | `0.91` | `125.71 px` | `00:00:02.58 -> 00:00:03.96` | 129 -> 198 (70f) | (92.9, 339.6) (Dentro) | (670.8, 692.6) (Fora) |
| `#7` | 🟢 Entrando | `596.76 px` | `0.97` | `169.4 px` | `00:00:07.16 -> 00:00:07.68` | 358 -> 384 (27f) | (682.3, 430.8) (Fora) | (91.2, 348.2) (Dentro) |
| `#8` | 🔵 Saindo | `522.98 px` | `0.99` | `103.22 px` | `00:00:07.82 -> 00:00:08.62` | 391 -> 431 (41f) | (92.6, 351.8) (Dentro) | (483.3, 699.5) (Fora) |

