# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `12h00_Sol_a_Pino_40fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `0` | `0` | `6` | `0` | **0.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `0` | `1` | `5` | `1` | **10.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `0` | `6` | `0` | **0.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `26.55%` | Multi-Object Tracking Accuracy |
| **HOTA** | `38.58%` | Higher Order Tracking Accuracy |
| **IDF1** | `48.48%` | Identification F1-Score |
| **AssA (WSA)** | `42.48%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `35.31%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `72.78%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `130` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `119` | Objetos reais não detectados pelo rastreador |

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
> - **Total de IDs Rastreados:** 6 (Predito) | 13 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 6 (Predito) | 5 (GT)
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
| `#2` | 🟢 Entrando | `616.11 px` | `0.98` | `219.69 px` | `00:00:00.45 -> 00:00:00.78` | 18 -> 31 (14f) | (705.7, 348.8) (Fora) | (89.6, 351.9) (Dentro) |
| `#4` | 🟢 Entrando | `553.07 px` | `0.97` | `164.48 px` | `00:00:01.35 -> 00:00:01.85` | 54 -> 74 (21f) | (634.3, 449.9) (Fora) | (90.2, 350.7) (Dentro) |
| `#5` | 🟡 Incerto | `42.68 px` | `0.61` | `22.02 px` | `00:00:01.43 -> 00:00:01.48` | 57 -> 59 (3f) | (643.9, 466.3) (Fora) | (633.4, 425.0) (Fora) |
| `#6` | 🟢 Entrando | `581.58 px` | `0.97` | `215.68 px` | `00:00:02.02 -> 00:00:02.27` | 81 -> 91 (11f) | (676.5, 396.3) (Fora) | (96.7, 351.0) (Dentro) |
| `#7` | 🟢 Entrando | `565.58 px` | `0.95` | `171.23 px` | `00:00:02.12 -> 00:00:02.65` | 85 -> 106 (22f) | (657.3, 348.5) (Fora) | (91.7, 354.1) (Dentro) |
| `#9` | 🟢 Entrando | `602.94 px` | `0.98` | `216.53 px` | `00:00:05.40 -> 00:00:05.75` | 216 -> 230 (15f) | (696.1, 373.4) (Fora) | (93.4, 356.6) (Dentro) |
| `#11` | 🟢 Entrando | `602.73 px` | `0.99` | `219.75 px` | `00:00:07.10 -> 00:00:07.35` | 284 -> 294 (11f) | (696.4, 332.0) (Fora) | (94.3, 359.7) (Dentro) |
| `#13` | 🟢 Entrando | `589.34 px` | `0.99` | `190.08 px` | `00:00:09.22 -> 00:00:09.65` | 369 -> 386 (18f) | (675.2, 449.2) (Fora) | (94.2, 350.7) (Dentro) |

