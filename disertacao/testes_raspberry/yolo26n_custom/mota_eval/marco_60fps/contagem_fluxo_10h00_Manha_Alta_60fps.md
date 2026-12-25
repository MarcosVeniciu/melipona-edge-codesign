# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `10h00_Manha_Alta_60fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `1` | `0` | `1` | `3` | `2` | **40.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `1` | `0` | `1` | `3` | `2` | **28.6%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `1` | `0` | `0` | `4` | `1` | **20.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `68.98%` | Multi-Object Tracking Accuracy |
| **HOTA** | `43.12%` | Higher Order Tracking Accuracy |
| **IDF1** | `70.82%` | Identification F1-Score |
| **AssA (WSA)** | `39.62%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `47.04%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `61.47%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `2` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `27` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `208` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `1` | `2` | `50.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `3` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `1` | `5` | `20.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 5 (Predito) | 7 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 4 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 1 (Predito) | 5 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1007` | 🟢 Entrando | `159.53 px` | `0.53` | `41.93 px` | `00:00:02.65 -> 00:00:04.25` | 159 -> 255 (89f) | (147.6, 514.0) (Fora) | (103.6, 360.7) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `497.52 px` | `0.84` | `63.94 px` | `00:00:00.02 -> 00:00:02.68` | 1 -> 161 (147f) | (107.0, 365.0) (Dentro) | (472.6, 702.4) (Fora) |
| `#2` | 🟢 Entrando | `197.37 px` | `0.86` | `59.06 px` | `00:00:02.17 -> 00:00:04.30` | 130 -> 258 (129f) | (120.3, 563.3) (Fora) | (103.4, 366.7) (Dentro) |
| `#3` | 🔵 Saindo | `674.81 px` | `0.89` | `112.47 px` | `00:00:02.25 -> 00:00:03.95` | 135 -> 237 (103f) | (92.7, 344.6) (Dentro) | (671.3, 691.9) (Fora) |
| `#5` | 🟢 Entrando | `586.98 px` | `0.98` | `168.3 px` | `00:00:07.15 -> 00:00:07.70` | 429 -> 462 (34f) | (676.6, 432.7) (Fora) | (95.9, 347.4) (Dentro) |
| `#6` | 🔵 Saindo | `519.61 px` | `0.98` | `100.49 px` | `00:00:07.15 -> 00:00:08.62` | 429 -> 517 (54f) | (90.5, 355.0) (Dentro) | (481.3, 697.4) (Fora) |

