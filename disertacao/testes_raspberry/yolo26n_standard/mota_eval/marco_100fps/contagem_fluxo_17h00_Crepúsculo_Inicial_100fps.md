# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `17h00_Crepúsculo_Inicial_100fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `0` | `2` | `0` | `1` | `2` | **100.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `0` | `2` | `0` | `1` | `2` | **66.7%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `0` | `0` | `0` | `3` | `0` | **0.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `51.6%` | Multi-Object Tracking Accuracy |
| **HOTA** | `46.38%` | Higher Order Tracking Accuracy |
| **IDF1** | `70.34%` | Identification F1-Score |
| **AssA (WSA)** | `46.04%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `46.99%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `47.44%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `0` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `138` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `226` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `0` | `0` | `100.0%` |
| 🔵 **Saindo da Colmeia** | `0` | `2` | `0.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `0` | `2` | `0.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 3 (Predito) | 5 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 3 (Predito) | 3 (GT)
> - **IDs Classificados com Fluxo Válido:** 0 (Predito) | 2 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| — | Nenhuma abelha atendeu aos critérios de deslocamento e persistência | — | — | — | — | — | — | — |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `639.28 px` | `0.98` | `181.4 px` | `00:00:04.11 -> 00:00:04.57` | 411 -> 457 (47f) | (92.4, 345.4) (Dentro) | (713.8, 495.5) (Fora) |
| `#4` | 🔵 Saindo | `595.4 px` | `0.99` | `161.63 px` | `00:00:06.39 -> 00:00:06.80` | 639 -> 680 (42f) | (92.4, 356.3) (Dentro) | (670.4, 499.3) (Fora) |

