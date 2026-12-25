# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `12h00_Sol_a_Pino_30fps.mp4`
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
| **MOTA** | `50.59%` | Multi-Object Tracking Accuracy |
| **HOTA** | `37.84%` | Higher Order Tracking Accuracy |
| **IDF1** | `56.74%` | Identification F1-Score |
| **AssA (WSA)** | `34.87%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `41.13%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `60.66%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `23` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `103` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `7` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `0` | `7` | `0.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 2 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 2 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 0 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| — | Nenhuma abelha atendeu aos critérios de deslocamento e persistência | — | — | — | — | — | — | — |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🟢 Entrando | `598.8 px` | `0.98` | `217.03 px` | `00:00:00.47 -> 00:00:00.77` | 14 -> 23 (10f) | (690.4, 340.4) (Fora) | (91.7, 353.2) (Dentro) |
| `#3` | 🟢 Entrando | `636.6 px` | `0.98` | `200.01 px` | `00:00:01.33 -> 00:00:01.87` | 40 -> 56 (17f) | (713.4, 490.3) (Fora) | (91.8, 352.9) (Dentro) |
| `#4` | 🟢 Entrando | `579.52 px` | `0.98` | `221.26 px` | `00:00:02.03 -> 00:00:02.27` | 61 -> 68 (8f) | (675.0, 395.8) (Fora) | (97.3, 349.1) (Dentro) |
| `#5` | 🟢 Entrando | `566.41 px` | `0.94` | `170.75 px` | `00:00:02.13 -> 00:00:02.70` | 64 -> 81 (18f) | (658.5, 351.0) (Fora) | (92.1, 353.9) (Dentro) |
| `#7` | 🟢 Entrando | `616.09 px` | `0.99` | `222.82 px` | `00:00:05.40 -> 00:00:05.80` | 162 -> 174 (13f) | (706.2, 379.0) (Fora) | (90.5, 356.9) (Dentro) |
| `#8` | 🟢 Entrando | `611.79 px` | `0.99` | `230.13 px` | `00:00:07.10 -> 00:00:07.33` | 213 -> 220 (8f) | (708.4, 336.1) (Fora) | (96.9, 353.9) (Dentro) |
| `#9` | 🟢 Entrando | `585.66 px` | `0.99` | `192.16 px` | `00:00:09.23 -> 00:00:09.67` | 277 -> 290 (14f) | (673.6, 448.3) (Fora) | (95.7, 353.2) (Dentro) |

