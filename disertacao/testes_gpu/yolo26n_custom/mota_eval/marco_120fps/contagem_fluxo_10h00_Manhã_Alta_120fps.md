# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `10h00_Manhã_Alta_120fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `1` | `2` | `1` | `2` | `4` | **80.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `1` | `2` | `2` | `1` | `5` | **83.3%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `1` | `0` | `1` | `4` | `2` | **40.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `60.04%` | Multi-Object Tracking Accuracy |
| **HOTA** | `42.26%` | Higher Order Tracking Accuracy |
| **IDF1** | `57.67%` | Identification F1-Score |
| **AssA (WSA)** | `36.9%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `49.06%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `77.11%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `4` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `98` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `527` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `1` | `2` | `50.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `3` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
| **Total Válido Analisado** | `2` | `5` | `40.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 6 (Predito) | 8 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 4 (Predito) | 3 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 5 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#6` | 🟡 Incerto | `90.44 px` | `0.35` | `30.45 px` | `00:00:02.67 -> 00:00:03.83` | 320 -> 459 (109f) | (151.0, 513.6) (Fora) | (219.8, 454.9) (Fora) |
| `#8` | 🟢 Entrando | `73.48 px` | `0.47` | `24.64 px` | `00:00:03.83 -> 00:00:04.25` | 460 -> 510 (38f) | (128.8, 430.3) (Fora) | (104.0, 361.1) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `698.95 px` | `0.83` | `84.47 px` | `00:00:00.01 -> 00:00:03.95` | 1 -> 474 (448f) | (107.7, 360.3) (Dentro) | (712.7, 710.2) (Fora) |
| `#2` | 🟢 Entrando | `212.2 px` | `0.85` | `64.08 px` | `00:00:02.12 -> 00:00:04.46` | 255 -> 535 (281f) | (113.4, 570.1) (Fora) | (94.1, 358.8) (Dentro) |
| `#3` | 🔵 Saindo | `527.62 px` | `0.99` | `127.66 px` | `00:00:02.21 -> 00:00:02.67` | 265 -> 321 (57f) | (90.4, 345.2) (Dentro) | (472.7, 708.8) (Fora) |
| `#6` | 🟢 Entrando | `618.32 px` | `0.96` | `175.26 px` | `00:00:07.13 -> 00:00:07.68` | 856 -> 922 (67f) | (702.1, 441.9) (Fora) | (90.9, 348.7) (Dentro) |
| `#7` | 🔵 Saindo | `525.77 px` | `1.00` | `98.05 px` | `00:00:07.80 -> 00:00:08.61` | 936 -> 1033 (98f) | (92.1, 350.7) (Dentro) | (484.9, 700.1) (Fora) |

