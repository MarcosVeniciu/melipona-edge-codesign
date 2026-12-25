# 🐝 Relatório de Contagem, Fluxo e Métricas MOT

- **Vídeo Analisado:** `12h00_Sol_a_Pino_120fps.mp4`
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
| **Euclidiano** | Deslocamento >= 30.0 px | `1` | `0` | `1` | `4` | `2` | **25.0%** |
| **Odometria** | Retidão >= 0.25 & Desloc >= 10.0 px | `1` | `0` | `1` | `4` | `2` | **22.2%** |
| **Dispersao** | Raio Dispersão RMS >= 15.0 px | `1` | `0` | `1` | `4` | `2` | **25.0%** |

> [!TIP]
> **Interpretação das Técnicas:**
> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\|P_N - P_1\|$). Rápido, mas sensível a jitter em sentinelas longas.
> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.
> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.

---

## 🎯 Métricas de Rastreamento (MOT Benchmark)

| Métrica | Valor | Definição / Significado |
| :--- | :---: | :--- |
| **MOTA** | `49.85%` | Multi-Object Tracking Accuracy |
| **HOTA** | `35.75%` | Higher Order Tracking Accuracy |
| **IDF1** | `56.42%` | Identification F1-Score |
| **AssA (WSA)** | `32.74%` | Association Accuracy (Precisão de Associação) |
| **DetA** | `39.27%` | Detection Accuracy (Precisão de Detecção) |
| **LocA** | `65.29%` | Localization Accuracy (Precisão de Localização) |
| **ID Switches (IDSW)** | `4` | Trocas de Identidade durante o Rastreamento |
| **Falsos Positivos (FP)** | `89` | Detecções espúrias sem objeto real correspondente |
| **Falsos Negativos (FN)** | `425` | Objetos reais não detectados pelo rastreador |

---

## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)

| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |
| :--- | :---: | :---: | :---: |
| 🟢 **Entrando na Colmeia** | `1` | `7` | `14.3%` |
| 🔵 **Saindo da Colmeia** | `0` | `0` | `100.0%` |
| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `1` | `1` | — |
| **Total Válido Analisado** | `2` | `8` | `25.0%` |

> [!NOTE]
> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**
> - **Total de IDs Rastreados:** 9 (Predito) | 14 (Ground Truth Real)
> - **Descartados por Poucos Frames (< 3f):** 3 (Predito) | 0 (GT)
> - **Descartados por Movimento Estático:** 4 (Predito) | 6 (GT)
> - **IDs Classificados com Fluxo Válido:** 2 (Predito) | 8 (GT)

---

## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)

| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#810` | 🟢 Entrando | `96.52 px` | `0.74` | `18.54 px` | `00:00:01.46 -> 00:00:01.76` | 175 -> 211 (37f) | (190.0, 348.0) (Fora) | (93.7, 354.9) (Dentro) |
| `#835` | 🟡 Incerto | `94.08 px` | `1.00` | `34.6 px` | `00:00:07.10 -> 00:00:07.12` | 852 -> 855 (4f) | (645.2, 320.8) (Fora) | (551.1, 323.1) (Fora) |

---

## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)

| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `#2` | 🟢 Entrando | `615.02 px` | `0.97` | `212.2 px` | `00:00:00.43 -> 00:00:00.76` | 52 -> 91 (40f) | (706.2, 346.1) (Fora) | (91.2, 353.4) (Dentro) |
| `#4` | 🟢 Entrando | `636.5 px` | `0.97` | `187.52 px` | `00:00:01.31 -> 00:00:01.83` | 157 -> 220 (64f) | (713.4, 488.1) (Fora) | (90.9, 355.6) (Dentro) |
| `#5` | 🟡 Incerto | `79.65 px` | `0.36` | `43.77 px` | `00:00:01.39 -> 00:00:01.48` | 167 -> 177 (11f) | (708.0, 500.4) (Fora) | (712.4, 420.8) (Fora) |
| `#6` | 🟢 Entrando | `613.33 px` | `0.96` | `225.26 px` | `00:00:01.99 -> 00:00:02.26` | 239 -> 271 (33f) | (708.8, 403.7) (Fora) | (97.7, 351.3) (Dentro) |
| `#7` | 🟢 Entrando | `615.75 px` | `0.95` | `180.22 px` | `00:00:02.09 -> 00:00:02.66` | 251 -> 319 (69f) | (708.9, 367.0) (Fora) | (93.3, 355.9) (Dentro) |
| `#9` | 🟢 Entrando | `619.64 px` | `0.98` | `214.32 px` | `00:00:05.38 -> 00:00:05.78` | 645 -> 694 (50f) | (708.3, 380.2) (Fora) | (89.0, 359.5) (Dentro) |
| `#11` | 🟢 Entrando | `621.8 px` | `0.99` | `220.04 px` | `00:00:07.08 -> 00:00:07.33` | 849 -> 880 (32f) | (710.4, 335.2) (Fora) | (89.0, 358.1) (Dentro) |
| `#13` | 🟢 Entrando | `626.52 px` | `0.99` | `197.76 px` | `00:00:09.19 -> 00:00:09.66` | 1103 -> 1159 (57f) | (709.1, 466.1) (Fora) | (92.9, 352.9) (Dentro) |

