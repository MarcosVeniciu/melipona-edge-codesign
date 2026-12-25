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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `1` | `1` | `3` | `2` | **40.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `1` | `3` | `1` | `4` | **66.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `1` | `4` | `1` | **20.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `61.67%` | Multi-Object Tracking Accuracy |
| **HOTA** | `42.96%` | Higher Order Tracking Accuracy |
| **IDF1** | `58.27%` | Identification F1-Score |
| **AssA (WSA)** | `38.32%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `48.9%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `71.2%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `4` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `27` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `166` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `2` | `0.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `3` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `0` | — |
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
| `#903` | 🟡 Incerto | `54.55 px` | `0.46` | `19.52 px` | `00:00:02.85 -> 00:00:03.88` | 114 -> 155 (40f) | (148.2, 479.9) (Fora) | (131.5, 427.9) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#1` | 🔵 Saindo | `406.66 px` | `0.85` | `51.9 px` | `00:00:00.03 -> 00:00:02.67` | 1 -> 107 (98f) | (107.6, 362.2) (Dentro) | (385.2, 659.4) (Fora) |
| `#2` | 🟢 Entrando | `210.89 px` | `0.80` | `64.35 px` | `00:00:02.12 -> 00:00:04.42` | 85 -> 177 (93f) | (111.1, 571.4) (Fora) | (94.3, 361.2) (Dentro) |
| `#3` | 🔵 Saindo | `616.85 px` | `0.91` | `114.25 px` | `00:00:02.60 -> 00:00:03.95` | 104 -> 158 (55f) | (98.3, 342.3) (Dentro) | (622.5, 667.5) (Fora) |
| `#6` | 🔵 Saindo | `519.89 px` | `0.98` | `103.91 px` | `00:00:07.12 -> 00:00:08.62` | 285 -> 345 (38f) | (92.1, 356.6) (Dentro) | (484.5, 697.6) (Fora) |
| `#5` | 🟢 Entrando | `614.98 px` | `0.98` | `186.79 px` | `00:00:07.15 -> 00:00:07.67` | 286 -> 307 (22f) | (701.1, 442.4) (Fora) | (93.6, 346.4) (Dentro) |

