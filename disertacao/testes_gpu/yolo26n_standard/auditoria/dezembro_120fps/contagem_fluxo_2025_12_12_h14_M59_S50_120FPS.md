# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `2025_12_12_h14_M59_S50_120FPS.mp4`
- **Taxa de Quadros (FPS):** `120.0`
- **Área da Entrada (Original 1280x720):** `(413, 413, 551, 551)`
- **Recorte ROI (x0, y0):** `(200, 0)`
- **Área da Entrada (Efetiva no Frame):** `(213, 413, 351, 551)`
- **Método de Filtragem Estática:** `dispersao` (Raio de Dispersão RMS Mínimo: `15.0 px`)
- **Persistência Mínima:** `3 frames`

---

## 🔬 Comparativo das 3 Técnicas de Filtragem Estática

| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Euclidiano** | Deslocamento >= 30.0 px | `5` | `1` | `0` | `3` | `6` | **75.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `5` | `1` | `1` | `2` | `7` | **100.0%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `5` | `1` | `0` | `3` | `6` | **85.7%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `5` | `6` | `83.3%` |
| 🔵 **Saindo da Colmeia** | `1` | `1` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `0` | `0` | — |
| **Total Válido Analisado** | `6` | `7` | `85.7%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 9 (Predito) | 9 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 0 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 3 (Predito) | 2 (GT)
> - **IDs Classificados com Fluxo Válido:** 6 (Predito) | 7 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#0` | 🔵 Saindo | `252.38 px` | `0.60` | `15.8 px` | `00:00:00.01 -> 00:00:06.91` | 1 -> 829 (829f) | (278.2, 516.5) (Dentro) | (476.5, 672.6) (Fora) |
| `#3` | 🟢 Entrando | `375.12 px` | `0.99` | `124.43 px` | `00:00:18.77 -> 00:00:18.83` | 2252 -> 2260 (9f) | (643.8, 505.7) (Fora) | (268.7, 498.6) (Dentro) |
| `#4` | 🟢 Entrando | `412.57 px` | `0.60` | `26.43 px` | `00:00:35.90 -> 00:00:44.31` | 4308 -> 5317 (943f) | (651.1, 627.2) (Fora) | (260.1, 495.7) (Dentro) |
| `#5` | 🟢 Entrando | `414.71 px` | `0.66` | `41.78 px` | `00:00:44.24 -> 00:00:47.62` | 5309 -> 5714 (363f) | (672.0, 478.7) (Fora) | (258.5, 510.0) (Dentro) |
| `#7` | 🟢 Entrando | `426.8 px` | `0.56` | `35.55 px` | `00:00:50.80 -> 00:00:58.56` | 6096 -> 7027 (870f) | (683.2, 539.5) (Fora) | (258.5, 497.4) (Dentro) |
| `#8` | 🟢 Entrando | `418.29 px` | `0.99` | `140.68 px` | `00:00:52.48 -> 00:00:52.58` | 6298 -> 6309 (12f) | (682.9, 542.5) (Fora) | (266.0, 508.2) (Dentro) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🔵 Saindo | `325.55 px` | `0.99` | `69.94 px` | `00:00:06.49 -> 00:00:06.92` | 779 -> 830 (52f) | (266.3, 496.2) (Dentro) | (518.1, 702.6) (Fora) |
| `#3` | 🟢 Entrando | `424.9 px` | `0.89` | `115.94 px` | `00:00:18.75 -> 00:00:19.12` | 2250 -> 2294 (45f) | (687.6, 529.1) (Fora) | (263.3, 506.6) (Dentro) |
| `#4` | 🟢 Entrando | `471.64 px` | `0.97` | `151.52 px` | `00:00:35.88 -> 00:00:36.17` | 4305 -> 4341 (37f) | (700.9, 656.4) (Fora) | (255.5, 501.3) (Dentro) |
| `#5` | 🟢 Entrando | `446.44 px` | `0.84` | `134.02 px` | `00:00:44.23 -> 00:00:44.58` | 5307 -> 5350 (44f) | (705.2, 482.6) (Fora) | (259.2, 503.3) (Dentro) |
| `#7` | 🟢 Entrando | `446.42 px` | `0.90` | `144.0 px` | `00:00:50.77 -> 00:00:51.24` | 6093 -> 6149 (57f) | (709.0, 544.1) (Fora) | (264.8, 500.3) (Dentro) |
| `#8` | 🟢 Entrando | `436.87 px` | `0.95` | `127.84 px` | `00:00:52.48 -> 00:00:52.83` | 6297 -> 6339 (43f) | (696.4, 549.0) (Fora) | (262.5, 498.4) (Dentro) |
| `#9` | 🟢 Entrando | `451.15 px` | `0.96` | `123.73 px` | `00:00:58.57 -> 00:00:58.98` | 7028 -> 7077 (50f) | (694.6, 623.0) (Fora) | (260.1, 501.7) (Dentro) |

