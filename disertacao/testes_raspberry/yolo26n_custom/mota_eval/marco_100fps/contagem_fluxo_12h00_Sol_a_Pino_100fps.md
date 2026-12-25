# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `12h00_Sol_a_Pino_100fps.mp4`
- **Taxa de Quadros (FPS):** `100.0`
- **Área da Entrada (Original 1280x720):** `(230, 309, 368, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(30, 309, 168, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `1` | `5` | `1` | **14.3%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `3` | `3` | `3` | **33.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `1` | `5` | `1` | **14.3%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `37.29%` | Multi-Object Tracking Accuracy |
| **HOTA** | `35.59%` | Higher Order Tracking Accuracy |
| **IDF1** | `43.47%` | Identification F1-Score |
| **AssA (WSA)** | `34.09%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `37.46%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `71.69%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `247` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `286` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `7` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
| **Total Válido Analisado** | `1` | `7` | `14.3%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 6 (Predito) | 13 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 5 (Predito) | 6 (GT)
> - **IDs Classificados com Fluxo Válido:** 1 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1080` | 🟡 Incerto | `39.13 px` | `0.99` | `16.04 px` | `00:00:05.42 -> 00:00:05.44` | 542 -> 544 (3f) | (602.2, 355.6) (Fora) | (563.9, 347.7) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🟢 Entrando | `608.92 px` | `0.96` | `211.41 px` | `00:00:00.44 -> 00:00:00.75` | 44 -> 75 (32f) | (704.2, 345.7) (Fora) | (95.3, 353.3) (Dentro) |
| `#4` | 🟢 Entrando | `637.15 px` | `0.96` | `190.85 px` | `00:00:01.31 -> 00:00:01.85` | 131 -> 185 (55f) | (713.5, 486.2) (Fora) | (90.8, 351.3) (Dentro) |
| `#5` | 🟢 Entrando | `614.02 px` | `0.97` | `222.74 px` | `00:00:02.00 -> 00:00:02.26` | 200 -> 226 (27f) | (709.8, 402.6) (Fora) | (98.0, 350.3) (Dentro) |
| `#6` | 🟢 Entrando | `614.71 px` | `0.93` | `176.85 px` | `00:00:02.10 -> 00:00:02.66` | 210 -> 266 (57f) | (705.4, 364.7) (Fora) | (90.8, 354.3) (Dentro) |
| `#8` | 🟢 Entrando | `618.51 px` | `0.97` | `215.42 px` | `00:00:05.38 -> 00:00:05.78` | 538 -> 578 (41f) | (709.5, 380.5) (Fora) | (91.5, 355.3) (Dentro) |
| `#10` | 🟢 Entrando | `618.49 px` | `0.99` | `221.52 px` | `00:00:07.08 -> 00:00:07.34` | 708 -> 734 (27f) | (710.1, 332.7) (Fora) | (92.1, 357.8) (Dentro) |
| `#12` | 🟢 Entrando | `623.92 px` | `0.99` | `194.34 px` | `00:00:09.20 -> 00:00:09.66` | 920 -> 966 (47f) | (708.1, 466.0) (Fora) | (94.8, 351.0) (Dentro) |

