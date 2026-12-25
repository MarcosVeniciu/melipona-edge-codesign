# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `10h00_Manhã_Alta_40fps.mp4`
- **Taxa de Quadros (FPS):** `40.0`
- **Área da Entrada (Original 1280x720):** `(230, 309, 368, 376)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(30, 309, 168, 376)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `1` | `1` | `1` | `1` | `3` | **60.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `1` | `1` | `2` | `0` | `4` | **66.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `1` | `1` | `0` | `2` | `2` | **40.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `55.84%` | Multi-Object Tracking Accuracy |
| **HOTA** | `37.41%` | Higher Order Tracking Accuracy |
| **IDF1** | `56.13%` | Identification F1-Score |
| **AssA (WSA)** | `31.44%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `44.65%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `60.94%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `2` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `51` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `174` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `1` | `2` | `50.0%` |
| 🔵 **Saindo da Colmeia** | `1` | `3` | `33.3%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `2` | `5` | `40.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 5 (Predito) | 7 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 1 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 2 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 5 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#504` | 🔵 Saindo | `113.12 px` | `0.49` | `15.28 px` | `00:00:00.03 -> 00:00:03.83` | 1 -> 153 (89f) | (107.9, 358.4) (Dentro) | (191.2, 434.9) (Fora) |
| `#505` | 🟢 Entrando | `170.35 px` | `0.32` | `53.55 px` | `00:00:02.35 -> 00:00:08.53` | 94 -> 341 (224f) | (144.8, 539.4) (Fora) | (130.4, 369.6) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `406.66 px` | `0.85` | `51.9 px` | `00:00:00.03 -> 00:00:02.67` | 1 -> 107 (98f) | (107.6, 362.2) (Dentro) | (385.2, 659.4) (Fora) |
| `#2` | 🟢 Entrando | `210.89 px` | `0.80` | `64.35 px` | `00:00:02.12 -> 00:00:04.42` | 85 -> 177 (93f) | (111.1, 571.4) (Fora) | (94.3, 361.2) (Dentro) |
| `#3` | 🔵 Saindo | `616.85 px` | `0.91` | `114.25 px` | `00:00:02.60 -> 00:00:03.95` | 104 -> 158 (55f) | (98.3, 342.3) (Dentro) | (622.5, 667.5) (Fora) |
| `#6` | 🔵 Saindo | `519.89 px` | `0.98` | `103.91 px` | `00:00:07.12 -> 00:00:08.62` | 285 -> 345 (38f) | (92.1, 356.6) (Dentro) | (484.5, 697.6) (Fora) |
| `#5` | 🟢 Entrando | `614.98 px` | `0.98` | `186.79 px` | `00:00:07.15 -> 00:00:07.67` | 286 -> 307 (22f) | (701.1, 442.4) (Fora) | (93.6, 346.4) (Dentro) |

