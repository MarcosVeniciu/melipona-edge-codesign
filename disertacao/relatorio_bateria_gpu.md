# 📊 Relatório Técnico Consolidado: Avaliação de Modelos YOLO e RT-DETR na GPU NVIDIA GeForce RTX 5090

- **Data da Avaliação:** 14 de Outubro de 2026
- **Plataforma de Hardware:** Workstation AMD Ryzen 9 7900X 12-Core Processor (24 threads, 64 GB DDR5 RAM @ 5200 MHz)
- **Acelerador de IA / GPU:** NVIDIA GeForce RTX 5090 (32 GB GDDR7 / 32.111 MiB VRAM, Arquitetura Blackwell, CUDA 13.0, PyTorch 2.13.0+cu130)
- **Modelos Avaliados:**
  1. `yolo26n_custom`: Arquitetura compacta single-scale P3-only (36 camadas, 109.5K parâmetros, 1.9 GFLOPs teóricos).
  2. `yolo26n_standard`: Arquitetura multi-escala tradicional YOLOv8/26 P3-P5 (122 camadas, 2.38M parâmetros, 5.2 GFLOPs teóricos).
  3. `rtdetr_l`: Real-Time Detection Transformer Large (310 camadas, 31.99M parâmetros, 103.4 GFLOPs / 110 GOPs teóricos).
  4. `yolo11n`: Baseline geracional YOLO11 nano (101 camadas, 2.58M parâmetros, 6.3 GFLOPs teóricos).
  5. `yolo26x`: Teto de capacidade YOLO26 Extra Large em frame nativo (190 camadas, 55.64M parâmetros, 193.4 GFLOPs teóricos).
  6. `yolo26n_nativo`: YOLO26 nano em resolução nativa total $1280 \times 720$ sem recorte ROI (122 camadas, 2.38M parâmetros, 5.2 GFLOPs).
  7. `yolo26n_sahi`: YOLO26 nano com fatiamento SAHI em 6 fatias $640 \times 640$ com 30% de sobreposição (122 camadas, 2.38M parâmetros, 5.2 GFLOPs).
- **Rastreador:** ByteTrack Otimizado (com parâmetros adaptativos por taxa de quadros e filtragem de objetos estáticos por dispersão espacial RMS $\ge 15.0\text{ px}$).

---

## 📑 Sumário Executivo

1. **Eficiência Computacional e Throughput Máximo:**
   - O modelo **`yolo26n_custom`** atingiu **909.09 FPS** na inferência pura ($1.1\text{ ms}$) e sustentou **242.94 FPS no pipeline online real** (GPU + ByteTrack CPU síncrono a 120 FPS). No estresse de lote, alcançou o recorde da suíte de **1216.93 FPS** (Batch 8, $0.82\text{ ms/frame}$).
   - O modelo **`yolo26n_standard`** atingiu **333.33 FPS** na inferência pura ($3.0\text{ ms}$), sustentando **132.64 FPS no pipeline online real** e pico de **945.97 FPS** em lote.
   - O baseline Transformer **`rtdetr_l`** alcançou **142.86 FPS** na inferência pura ($7.0\text{ ms}$) e **86.24 FPS no pipeline online**, com pico de **233.16 FPS** no estresse, registrando **`Falha (RuntimeError)`** a partir de Batch 256 (sem log preservado da mensagem de exceção).

2. **Acurácia e Detecção no Dataset de Validação:**
   - **Baseline Geracional (`yolo11n`):** Atingiu **94.48% mAP50** e **44.93% mAP50-95**, demonstrando alta consistência para a classe abelha (96.96% mAP50).
   - **Referência Multi-Scale (`yolo26n_standard`):** Atingiu **93.12% mAP50** e **46.04% mAP50-95** (95.11% abelha e 91.13% pólen).
   - **Arquitetura Compacta (`yolo26n_custom`):** Registrou **88.25% mAP50** e **42.08% mAP50-95**, mantendo 94.32% de mAP50 em abelhas com redução de 95.4% no número de parâmetros (~109K vs ~2.38M).
   - **Teto Transformer (`rtdetr_l`):** Liderou em revocação macro (**95.62% Recall**, **93.80% mAP50** e **46.45% mAP50-95**), com destaque para abelhas (98.06% Recall e 97.94% mAP50).
   - **Estratégias de Alta Resolução (`yolo26n_sahi` e `yolo26n_nativo`):** O fatiamento SAHI atingiu **49.71% de mAP50-95** (maior índice da bateria), demonstrando superioridade na preservação de detalhes sub-milimétricos de pólen (39.05% mAP50-95).

3. **Desempenho de Rastreamento (MOTA / HOTA):**
   - **Dezembro (Iluminação Homogênea, 120 FPS):** Todos os 7 modelos apresentaram rastreamento excepcional com MOTA entre **92.13% e 95.64%**. O `yolo26n_standard` obteve o maior MOTA (**95.64%**), seguido por `yolo26x` (**95.23%**), `yolo26n_sahi` (**95.23%**) e `yolo11n` (**95.17%**). O `yolo26n_custom` sustentou **93.63% de MOTA** operando com throughput 83% superior ao standard (242.94 vs 132.64 FPS).
   - **Curva Temporal de FPS (30 a 120 FPS):** A 30 FPS, o `yolo26n_custom` atingiu **HOTA de 52.91%** e **IDF1 de 77.71%**, superando o `yolo26n_standard` (HOTA 46.85%, IDF1 65.71%). Conforme a taxa de amostragem sobe para 120 FPS, ambos convergem em HOTA (~36.6% a 37.1%) e MOTA (~93.6% a 95.6%).
   - **Março (5 Horários do Dia - Sol a Pino, Tarde, Penumbra):**
     - O Transformer `rtdetr_l` destacou-se pela robustez visual sob penumbra extrema (18h00), obtendo MOTA médio de **31.94%**, HOTA médio de **50.75%** e IDF1 médio de **67.88%**.
     - O `yolo26n_custom` alcançou MOTA médio de **28.79%** e HOTA médio de **34.05%** (com destaque para o crepúsculo de 17h com 83.19% de MOTA), superando o `yolo26n_standard` (MOTA médio de **25.99%** e HOTA de **27.14%**).

---

## 🔬 1. Resultados da Avaliação de Inferência Pura (7 Modelos)

*Origem: `disertacao/testes_gpu/*/inferencia/batch_1/metricas_modelos_validacao.csv` e `execucao_suite_gpu.log`*  
*Configuração: `batch_size = 1`, `conf_thres = 0.25`, hardware NVIDIA RTX 5090 (PyTorch FP32/CUDA, Ultralytics 8.4.101, `quantize=None`).*

### 1.1. Desempenho Global Agregado (Classe: TODAS)

| Modelo | Resolução / Modo | Precision | Recall | F1-Score | mAP50 | mAP50-95 | Latência GPU | FPS GPU Isolado |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **rtdetr_l** | $720 \times 720$ ($736$) | 90.12% | **95.62%** | 92.79% | 93.80% | 46.45% | 7.00 ms | 142.86 FPS |
| **yolo11n** | $720 \times 720$ ($736$) | **95.38%** | 92.46% | 93.89% | **94.48%** | 44.93% | 2.50 ms | 400.00 FPS |
| **yolo26n_standard** | $720 \times 720$ ($736$) | 94.38% | 92.24% | 93.30% | 93.12% | 46.04% | 3.00 ms | 333.33 FPS |
| **yolo26n_custom** | $720 \times 720$ ($736$) | 91.28% | 86.30% | 88.72% | 88.25% | 42.08% | **1.10 ms** | **909.09 FPS** |
| **yolo26x** | $1280 \times 720$ ($1280$) | 95.34% | 89.25% | 92.19% | 89.89% | 44.51% | 11.20 ms | 89.29 FPS |
| **yolo26n_nativo** | $1280 \times 720$ ($1280$) | 92.94% | 91.28% | 92.10% | 91.94% | 47.08% | 3.20 ms | 312.50 FPS |
| **yolo26n_sahi** | $640 \times 640$ (Fatias) | 93.44% | 94.47% | **93.96%** | 93.46% | **49.71%** | 3.00 ms | 333.33 FPS |

---

### 1.2. Desempenho na Detecção de Abelhas (Classe: `bee`)

| Modelo | Resolução / Modo | Precision | Recall | F1-Score | mAP50 | mAP50-95 | Latência GPU | FPS GPU Isolado |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **rtdetr_l** | $720 \times 720$ ($736$) | 95.00% | **98.06%** | **96.51%** | **97.94%** | 59.71% | 7.00 ms | 142.86 FPS |
| **yolo11n** | $720 \times 720$ ($736$) | 96.52% | 94.22% | 95.36% | 96.96% | 57.36% | 2.50 ms | 400.00 FPS |
| **yolo26n_standard** | $720 \times 720$ ($736$) | **96.66%** | 93.78% | 95.20% | 95.11% | 57.58% | 3.00 ms | 333.33 FPS |
| **yolo26n_custom** | $720 \times 720$ ($736$) | 93.06% | 91.20% | 92.12% | 94.32% | 55.17% | **1.10 ms** | **909.09 FPS** |
| **yolo26x** | $1280 \times 720$ ($1280$) | 94.91% | 95.68% | 95.29% | 96.91% | 57.68% | 11.20 ms | 89.29 FPS |
| **yolo26n_nativo** | $1280 \times 720$ ($1280$) | 95.41% | 93.52% | 94.46% | 94.88% | 58.52% | 3.20 ms | 312.50 FPS |
| **yolo26n_sahi** | $640 \times 640$ (Fatias) | 93.59% | 96.53% | 95.03% | 96.10% | **60.38%** | 3.00 ms | 333.33 FPS |

---

### 1.3. Desempenho na Detecção de Cargas de Pólen (Classe: `pollen`)

| Modelo | Resolução / Modo | Precision | Recall | F1-Score | mAP50 | mAP50-95 | Latência GPU | FPS GPU Isolado |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **rtdetr_l** | $720 \times 720$ ($736$) | 85.24% | **93.18%** | 89.03% | 89.65% | 33.18% | 7.00 ms | 142.86 FPS |
| **yolo11n** | $720 \times 720$ ($736$) | 94.23% | 90.70% | 92.43% | **92.00%** | 32.50% | 2.50 ms | 400.00 FPS |
| **yolo26n_standard** | $720 \times 720$ ($736$) | 92.10% | 90.70% | 91.39% | 91.13% | 34.50% | 3.00 ms | 333.33 FPS |
| **yolo26n_custom** | $720 \times 720$ ($736$) | 89.50% | 81.40% | 85.25% | 82.17% | 29.00% | **1.10 ms** | **909.09 FPS** |
| **yolo26x** | $1280 \times 720$ ($1280$) | **95.77%** | 82.81% | 88.82% | 82.87% | 31.35% | 11.20 ms | 89.29 FPS |
| **yolo26n_nativo** | $1280 \times 720$ ($1280$) | 90.47% | 89.03% | 89.75% | 89.00% | 35.64% | 3.20 ms | 312.50 FPS |
| **yolo26n_sahi** | $640 \times 640$ (Fatias) | 93.30% | 92.42% | **92.86%** | 90.82% | **39.05%** | 3.00 ms | 333.33 FPS |

---

## 🎯 2. Resultados da Auditoria Forense Frame a Frame

*Origem: `disertacao/testes_gpu/*/auditoria/*/relatorio_auditoria_*.md`*  
*(Auditoria profunda executada com limiar `conf_audit = 0.01` para extração da curva ROC completa e identificação de alucinações residuais).*

| Vídeo de Auditoria | Modelo | Recall Det (0.01) | Prec Det (0.01) | IoU Médio TP | Conf Média TP | Conf Média FP | TP (Tracker) | FP (Tracker) | FN (Tracker) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Dezembro 120 FPS** (6.815 GTs) | **yolo26n_standard** | 99.79% | 92.56% | 0.6905 | 0.7709 | 0.1523 | 6.776 | 103 | 39 |
| | **yolo26n_custom** | 99.79% | 93.28% | 0.6877 | 0.8121 | 0.2549 | 6.767 | 187 | 48 |
| | **rtdetr_l** | **99.88%** | 2.91%* | 0.6896 | 0.8014 | 0.0190 | 6.774 | 285 | 41 |
| **Março 120 FPS** (1.033 GTs) | **yolo26n_custom** | 88.58% | 18.71% | 0.7260 | 0.5200 | 0.0786 | 712 | 335 | 321 |
| | **rtdetr_l** | **98.64%** | 2.26%* | **0.7286** | 0.6863 | 0.0168 | **911** | **6** | 122 |

> **🔬 Destaques Metodológicos da Auditoria Forense:**
>
> 1. **Comportamento das Queries do RT-DETR-L sob Baixa Confiança:**  
>    Em `conf_audit = 0.01`, o `rtdetr_l` gerou 227.149 detecções no vídeo de Dezembro e 44.069 em Março. Como a arquitetura Transformer baseia-se em *Object Queries* fixas decodificadas sem NMS intermediário, o modelo emite dezenas de predições com confiança infinitesimal ($\approx 0.019$). No entanto, ao aplicar o filtro pré-tracking operacional (`min_conf_pre_tracking = 0.15`), a precisão sobe instantaneamente para 93.8% (Dezembro) e 72.5% (Março). Ao final do pipeline, o ByteTrack filtrou **99.98% dos falsos positivos**, resultando em apenas 6 FPs em Março e cobrindo 911 das 1.033 abelhas reais (Recall do Tracker de 88.2%).
>
> 2. **Separação de Confiança (Signal-to-Noise Ratio):**  
>    No `yolo26n_custom` em Dezembro, a confiança média dos True Positives foi de **0.8121** contra **0.2549** nos FPs, conferindo uma margem de segurança de corte de $+0.5572$, comprovando que a rede single-scale P3-only retém excelente capacidade discriminativa quando operando em seu domínio de treino.

---

## 📈 3. Comparativo MOTA / HOTA de Rastreamento

*Origem: `disertacao/testes_gpu/resultado_consolidado_bateria.csv`*

### 3.1. Panorama Geral em Dezembro a 120 FPS (7 Modelos Avaliados)
*Vídeo: `2025_12_12_h14_M59_S50_120FPS.mp4` (7.157 frames, 6.815 instâncias GT, 9 trajetórias).*

| Modelo | Resolução / Modo | HOTA | DETA | ASSA | MOTA | IDF1 | FP | FN | IDSW | FPS GPU Ideal | FPS Online Real | FPS Pipelined Est. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **yolo26n_standard** | $720 \times 720$ (ROI) | 37.07% | 65.41% | 21.12% | **95.64%** | **42.73%** | **168** | 121 | 8 | 142.16 | 132.64 | 142.16 |
| **yolo26x** | $1280 \times 720$ (Nativo) | 37.65% | 67.17% | 21.21% | 95.23% | 42.02% | 232 | **86** | 10 | 85.54 | 81.86 | 85.54 |
| **yolo26n_sahi** | $640 \times 640$ (SAHI 6 fatias) | **38.74%** | **68.85%** | **21.91%** | 95.23% | 42.21% | 205 | 114 | 9 | 695.20* | 109.29 | 115.87 |
| **yolo11n** | $720 \times 720$ (ROI) | 36.41% | 65.44% | 20.37% | 95.17% | 41.47% | 171 | 149 | 9 | 149.52 | 139.01 | 149.52 |
| **yolo26n_nativo** | $1280 \times 720$ (Nativo) | 37.17% | 66.35% | 20.97% | 94.54% | 42.04% | 175 | 192 | 9 | 120.37 | 113.44 | 120.37 |
| **yolo26n_custom** | $720 \times 720$ (ROI) | 36.60% | 64.28% | 20.90% | 93.63% | 42.46% | 276 | 151 | **7** | **276.64** | **242.94** | **276.64** |
| **rtdetr_l** | $720 \times 720$ (ROI) | 36.46% | 63.56% | 21.00% | 92.13% | 42.10% | 384 | 143 | 9 | 90.24 | 86.24 | 90.24 |

*\*Nota: O throughput de 695.20 FPS do SAHI refere-se à taxa de processamento acumulada das fatias enviadas em lote à GPU.*

---

### 3.2. Curva de Sensibilidade Temporal de FPS em Dezembro (Standard vs Custom)
*Avaliação de degradação temporal ao variar a taxa de amostragem de captura de 30 FPS a 120 FPS.*

| Taxa de Captura | Modelo | HOTA | MOTA | IDF1 | FP | FN | IDSW | FPS GPU Ideal | FPS Online Real | FPS Pipelined Est. |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **30 FPS** | Standard | 46.85% | 91.32% | 65.71% | 68 | 77 | 3 | 140.59 | 131.59 | 140.59 |
| | Custom | **52.91%** | 91.27% | **77.71%** | 79 | 68 | **2** | **279.55** | **245.95** | **279.55** |
| **40 FPS** | Standard | 47.03% | **92.36%** | 65.93% | 83 | 87 | 3 | 140.20 | 131.30 | 140.20 |
| | Custom | 46.96% | 91.08% | 65.38% | 112 | 87 | 3 | **277.60** | **244.68** | **277.60** |
| **50 FPS** | Standard | **40.00%** | **93.94%** | **47.22%** | 78 | 89 | 5 | 140.33 | 131.34 | 140.33 |
| | Custom | 38.68% | 92.07% | 47.00% | 126 | 94 | 5 | **279.03** | **245.58** | **279.03** |
| **60 FPS** | Standard | **35.95%** | **93.31%** | 41.42% | 110 | 111 | 7 | 140.27 | 131.20 | 140.27 |
| | Custom | 35.62% | 92.31% | **41.64%** | 146 | 110 | **6** | **279.54** | **245.89** | **279.54** |
| **100 FPS** | Standard | **36.67%** | **95.17%** | **42.47%** | 144 | 121 | 9 | 139.70 | 130.57 | 139.70 |
| | Custom | 36.20% | 93.08% | 42.04% | 244 | 142 | **7** | **280.94** | **246.43** | **280.94** |
| **120 FPS** | Standard | **37.07%** | **95.64%** | **42.73%** | 168 | 121 | 8 | 142.16 | 132.64 | 142.16 |
| | Custom | 36.60% | 93.63% | 42.46% | 276 | 151 | **7** | **276.64** | **242.94** | **276.64** |

---

### 3.3. Março a 120 FPS: Robustez Sazonal nos 5 Horários do Dia
*Vídeos do dataset de teste de Março sob variações térmicas e de luminância extremas (sol a pino, sombras dinâmicas e crepúsculo).*

#### A. Detalhamento por Horário do Dia (Classe TODAS)

| Horário / Cenário | Métrica | `yolo26n_standard` | `yolo26n_custom` | `rtdetr_l` |
| :--- | :--- | :---: | :---: | :---: |
| **10h00 (Manhã Alta)** | HOTA / MOTA | 35.44% / 47.14% | **42.26%** / **60.04%** | 39.82% / 0.32% |
| | IDF1 / FP / FN | 46.82% / 215 / 612 | **57.67%** / **98** / 527 | 48.22% / 1303 / **262** |
| **12h00 (Sol a Pino)** | HOTA / MOTA | 32.75% / 62.63% | 40.27% / 43.95% | **59.05%** / **84.61%** |
| | IDF1 / FP / FN | 45.47% / **15** / 370 | 53.83% / 247 / 329 | **79.24%** / 18 / **133** |
| **15h00 (Sol da Tarde)** | HOTA / MOTA | 22.55% / -48.68% | 27.27% / -43.22% | **55.72%** / **70.15%** |
| | IDF1 / FP / FN | 4.92% / 2077 / 3537 | 14.06% / 2421 / 2987 | **78.52%** / **361** / **761** |
| **17h00 (Crepúsculo Inicial)**| HOTA / MOTA | 44.95% / 68.86% | 60.46% / **83.19%** | **60.90%** / 73.71% |
| | IDF1 / FP / FN | 76.96% / 78 / 211 | **87.97%** / **6** / 150 | 84.36% / 143 / **100** |
| **18h00 (Penumbra Total)** | HOTA / MOTA | 0.00% / 0.00% | 0.00% / 0.00% | **38.24%** / -69.08% |
| | IDF1 / FP / FN | 0.00% / **0** / 996 | 0.00% / **0** / 996 | **49.08%** / 1511 / **170** |

#### B. Médias Consolidadas em Março (Robustez Global)

| Modelo Avaliado | HOTA Médio | MOTA Médio | IDF1 Médio | Falsos Positivos (Total) | Falsos Negativos (Total) | Trocas de ID (Total) | FPS Online Real Médio |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **rtdetr_l** | **50.75%** | **31.94%** | **67.88%** | 3.336 | **1.426** | 21 | 64.11 FPS |
| **yolo26n_custom** | 34.05% | 28.79% | 42.71% | 2.772 | 4.989 | 7 | **213.02 FPS** |
| **yolo26n_standard** | 27.14% | 25.99% | 34.83% | **2.385** | 5.726 | **6** | 110.06 FPS |

> **💡 Conclusão Teórica Sazonal:**  
> A arquitetura Transformer (`rtdetr_l`) provou ser significativamente superior na recuperação de alvos em penumbra e baixa luminância (detectando abelhas nas 18h com apenas 170 misses contra 996 das redes CNN). Por outro lado, o `yolo26n_custom` superou o `yolo26n_standard` em todas as métricas agregadas de rastreamento sazonal (HOTA $+6.91\%$, MOTA $+2.80\%$ e IDF1 $+7.88\%$), ao mesmo tempo em que entregou praticamente o **dobro do throughput online real** (213.02 vs 110.06 FPS).

---

## ⚡ 4. Benchmark de Estresse, Throughput e Escalabilidade de Lote (Batch 1 a 2048)

*Origem: `disertacao/testes_gpu/stress_gpu/throughput/resultado_throughput_gpu.csv`*  
*Ensaio: 256 a 512 quadros sintéticos conforme múltiplo do lote ($300, 296, 288, 256, 512$; $736 \times 736$, PyTorch FP32/CUDA) por tamanho de lote na GPU NVIDIA RTX 5090 (32 GB).*

| Batch Size | `yolo26n_custom` (1.9 GOPs) | | `yolo26n_standard` (5.2 GOPs) | | `rtdetr_l` (103.4 GFLOPs) | |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| | **FPS** | **Latência / Frame** | **FPS** | **Latência / Frame** | **FPS** | **Latência / Frame** |
| **1** | 579.89 | 1.72 ms | 268.09 | 3.73 ms | 127.38 | 7.85 ms |
| **2** | 871.30 | 1.15 ms | 467.96 | 2.14 ms | 178.57 | 5.60 ms |
| **4** | 1176.14 | 0.85 ms | 732.95 | 1.36 ms | 231.30 | 4.32 ms |
| **8** | **1216.93** | **0.82 ms** | **945.97** | **1.06 ms** | **233.16** | **4.29 ms** |
| **16** | 1069.67 | 0.93 ms | 903.60 | 1.11 ms | 194.88 | 5.13 ms |
| **32** | 1029.00 | 0.97 ms | 879.76 | 1.14 ms | 194.23 | 5.15 ms |
| **64** | 922.11 | 1.08 ms | 797.74 | 1.25 ms | 187.90 | 5.32 ms |
| **128** | 934.35 | 1.07 ms | 794.60 | 1.26 ms | 185.80 | 5.38 ms |
| **256** | 927.75 | 1.08 ms | 774.84 | 1.29 ms | *Falha (RuntimeError)* | — |
| **512** | 881.71 | 1.13 ms | 735.49 | 1.36 ms | *Falha (RuntimeError)* | — |
| **1024** | *Falha (RuntimeError)* | — | *Falha (RuntimeError)* | — | *Falha (RuntimeError)* | — |
| **2048** | *Falha (RuntimeError)* | — | *Falha (RuntimeError)* | — | *Falha (RuntimeError)* | — |

### Observações sobre Saturação de Hardware e Memória:
1. **Ponto de Máxima Eficiência (Knee Point):** Para todas as três arquiteturas na RTX 5090, o throughput atinge seu ponto ótimo absoluto em **Batch 8**. Acima de Batch 8, o overhead de sincronização de memória e escalonamento de warps estabiliza a taxa de transferência.
2. **Resiliência a Lotes Extremos:** As redes YOLO baseadas em convoluções puras escalaram com segurança até **Batch 512** (falhando com `RuntimeError` em `B >= 1024`), enquanto o modelo Transformer `rtdetr_l` registrou `Falha (RuntimeError)` a partir de **Batch 256** (sem log preservado do tipo exato de exceção).

---

## ⚖️ 5. Comparativo Transversal: GPU Workstation vs Edge NPU

Abaixo é apresentado o confronto direto entre a execução de referência na Workstation de alta capacidade e o ambiente de borda embarcado no Raspberry Pi 5 com NPU Hailo-8L:

| Dimensão de Comparação | Workstation de Alta Capacidade | Sistema Embarcado de Borda | Relação / Trade-off |
| :--- | :--- | :--- | :--- |
| **Processador Principal (Host)** | AMD Ryzen 9 7900X (12C/24T, até 5.6 GHz) | BCM2712 Quad-Core Cortex-A76 @ 2.4 GHz | $\approx 4.5\times$ mais rápido no ByteTrack CPU |
| **Acelerador de IA** | NVIDIA RTX 5090 (32 GB GDDR7, Blackwell) | Hailo-8L M.2 AI Module (13 TOPS INT8) | Servidor dedicado vs Módulo de 2.8W |
| **Precisão Numérica** | PyTorch FP32 nativo (`quantize=None`) | Quantização INT8 calibrada no DFC | $\Delta \text{mAP50} \le 0.19\%$ no Custom |
| **Inferência Pura (`yolo26n_custom`)**| **909.09 FPS** ($1.10\text{ ms}$) | **228.29 FPS** ($4.38\text{ ms}$) | GPU $3.98\times$ mais rápida |
| **Pipeline Online Real (120 FPS)** | **242.94 FPS** | **174.36 FPS** | Ambos superam 120 FPS com folga |
| **Inferência Pura (`yolo26n_standard`)**| **333.33 FPS** ($3.00\text{ ms}$) | **55.79 FPS** ($17.93\text{ ms}$) | GPU $5.97\times$ mais rápida |
| **Pipeline Online Real (`standard`)** | **132.64 FPS** | **51.29 FPS** | NPU limitada por latência de 17.9 ms |
| **Consumo Elétrico do Acelerador** | $\approx 350\text{ W} - 450\text{ W}$ (Est. TDP nominal) | $\approx 2.11\text{ W} - 3.80\text{ W}$ (PMIC DA9091) | **Borda consome $\approx 124\times$ menos energia** |
| **Eficiência Energética Máxima** | $\approx 2.71\text{ FPS/Watt}$ (Est. TDP nominal) | **169.62 FPS/Watt** | Hailo-8L entrega **62.6x mais FPS/Watt** |

---

## 📂 6. Dicionário de Dados dos Arquivos CSV Gerados

Abaixo está o catálogo completo de todos os arquivos CSV produzidos durante as baterias de teste na GPU, acompanhados da lista de colunas e descrições técnicas.

---

### 6.1. `metricas_modelos_validacao.csv`
*Caminho típico:* `disertacao/testes_gpu/<modelo>/inferencia/batch_1/metricas_modelos_validacao.csv`  
*Finalidade:* Avaliação de métricas de detecção estatística no conjunto oficial de validação em precisão FP32 (PyTorch padrão, `quantize=None`).

| Coluna | Descrição Técnica |
| :--- | :--- |
| `data_execucao` | Data e horário exatos da execução da avaliação. |
| `modelo` | Identificador de treino e data do modelo avaliado. |
| `weights_path` | Caminho do arquivo de pesos PyTorch (`best.pt`) executado na GPU. |
| `classe` | Classe avaliada (`TODAS`, `bee` ou `pollen`). |
| `precision` | Precisão macro ($TP / (TP + FP)$). Proporção de detecções corretas. |
| `recall` | Revocação macro ($TP / (TP + FN)$). Proporção de alvos reais detectados. |
| `f1_score` | Média harmônica balanceada entre precisão e recall ($2 \cdot (P \cdot R) / (P + R)$). |
| `ap50` | Average Precision sob limiar de IoU $\ge 0.50$ (mAP@0.50). |
| `ap50_95` | Average Precision média ponderada no intervalo de IoU de 0.50 a 0.95 (passo 0.05). |
| `batch_size` | Tamanho do lote de imagens enviado à GPU por inferência (1). |
| `imgsz` | Resolução espacial de entrada configurada (ex: 720, 1280, 640). |
| `conf_thres` | Limiar de confiança de corte utilizado na avaliação de validação (0.25). |
| `device` | Identificador do dispositivo de aceleração (`cuda:0`). |

---

### 6.2. `resultado_consolidado_bateria.csv`
*Caminho:* `disertacao/testes_gpu/resultado_consolidado_bateria.csv`  
*Finalidade:* Relatório consolidado master contendo todas as métricas MOT (HOTA, MOTA, IDF1), tempos de forward e tracking para todos os modelos, cenários sazonais e taxas de captura.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `teste_nome` | Identificador da suíte/pasta do teste (ex: `yolo26n_custom/mota_eval/dezembro_120fps`). |
| `model_name` | Nome do arquivo de modelo carregado (`best.pt`). |
| `yaml_config_file` | Arquivo YAML de configuração de rastreamento utilizado. |
| `batch_size` | Batch size de inferência configurado (1 para ROI/Nativo, 6 para SAHI). |
| `imgsz`, `imgsz_w`, `imgsz_h` | Dimensões de entrada de imagem no modelo. |
| `mes` | Mês do dataset avaliado (`dezembro` ou `marco`). |
| `fps` | Taxa de quadros original do vídeo sob teste (`30FPS`, `40FPS`, `50FPS`, `60FPS`, `100FPS`, `120FPS`). |
| `video_name` | Nome do arquivo de vídeo avaliado. |
| `classe` | Classe avaliada (`TODAS`, `bee`, `pollen`). |
| `hota` | Higher Order Tracking Accuracy. Métrica unificada que pondera detecção e associação. |
| `deta` | Detection Accuracy. Precisão e recall geométrico das detecções ao longo do tempo. |
| `assa` | Association Accuracy. Capacidade do rastreador de manter o mesmo ID em um alvo correto. |
| `loca` | Localization Accuracy. Qualidade de sobreposição das caixas preditas com o GT. |
| `mota` | Multiple Object Tracking Accuracy ($1 - (FN + FP + IDSW)/GT$). |
| `idf1` | ID F1-Score. Média harmônica entre identificação correta de IDs e predições espúrias. |
| `motp` | Multiple Object Tracking Precision. Média da sobreposição (IoU) nas associações válidas. |
| `fp` | Número absoluto de detecções falsas (Falsos Positivos) ao longo de todo o vídeo. |
| `fn` | Número de abelhas do GT não detectadas (Falsos Negativos / Misses). |
| `idsw` | Número de trocas de identidade (ID Switches) ocorridas. |
| `total_gt_ids` | Quantidade de trajetórias únicas reais no Ground Truth do vídeo. |
| `total_pred_ids` | Quantidade de identidades distintas criadas pelo rastreador. |
| `mt` | Mostly Tracked. Trajetórias reais rastreadas com sucesso em mais de 80% do seu ciclo de vida. |
| `ml` | Mostly Lost. Trajetórias reais rastreadas em menos de 20% do seu ciclo de vida. |
| `fps_gpu_ideal` | Throughput isolado da inferência na GPU ($\text{frames} / \text{tempo\_gpu}$). |
| `tempo_forward_gpu_sec` | Tempo cumulativo gasto em inferência na GPU para processar o vídeo. |
| `tempo_tracking_sec` | Tempo cumulativo gasto na CPU executando o algoritmo de associação (ByteTrack). |
| `fps_tracking` | Throughput isolado do rastreador na CPU ($\text{frames} / \text{tempo\_tracker}$). |
| `tempo_online_gpu_tracker_sec` | Tempo total do fluxo síncrono online ($\text{tempo\_gpu} + \text{tempo\_tracker}$). |
| `fps_online_tracking` | **Fluxo Online Real (FPS):** Taxa de processamento real obtida somando inferência e rastreamento frame a frame. |
| `fps_pipelined_estimado` | **Fluxo Online Pipelined (Estimado):** Throughput teórico máximo em esteira assíncrona ($\text{frames} / \max(\text{tempo\_gpu}, \text{tempo\_tracker})$). |
| `tempo_total_segundos` | Tempo total de execução do script incluindo decodificação e I/O de disco. |
| `fps_end_to_end` | Throughput ponta a ponta com I/O de disco incluído ($\text{frames} / \text{tempo\_total}$). |
| `gpu_name` / `gpu_vram_*` | Metadados de hardware e telemetria da GPU. |
| `cpu_model`, `cpu_cores`, `ram_total_gb` | Especificações da CPU hospedeira (AMD Ryzen 9 7900X, 24 threads, 62.01 GB utilizáveis). |
| `metodo_pos` | Algoritmo de pós-processamento aplicado (`nms`). |
| `iou_thresh_manual` | Limiar de IoU utilizado no NMS intra-frame (0.60). |
| `min_conf_pre_tracking` | Limiar mínimo de corte de confiança antes de enviar ao rastreador (0.15). |
| `byte_track_thresh` | Limiar de ativação de novas trajetórias de alta confiança no ByteTrack (0.35). |
| `byte_match_thresh` | Limiar de matching de segunda etapa no ByteTrack (0.90). |
| `tracker_name` | Nome do algoritmo de rastreamento (`bytetrack`). |

---

### 6.3. `resultado_throughput_gpu.csv`
*Caminho:* `disertacao/testes_gpu/stress_gpu/throughput/resultado_throughput_gpu.csv`  
*Finalidade:* Avaliação de throughput máximo e latência sob estresse de hardware em matriz de lotes (Batches: 1 a 2048).

| Coluna | Descrição Técnica |
| :--- | :--- |
| `modelo` | Identificador do modelo avaliado (`rtdetr_l`, `yolo26n_standard`, `yolo26n_custom`). |
| `batch_size` | Tamanho do lote de imagens testado (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048). |
| `status` | Status de execução (`OK` ou `Falha (RuntimeError)`). |
| `fps` | Quadros por segundo atingidos pelo hardware sob aquela configuração de lote. |
| `latencia_frame_ms` | Latência média por imagem individual ($\text{tempo} / \text{frames} \cdot 1000$). |
| `latencia_batch_ms` | Latência de entrega do lote completo ($\text{latência\_frame} \cdot \text{batch\_size}$). |
| `frames_processados` | Quantidade total de frames de teste processados naquele ciclo. |
| `tempo_total_s` | Duração total cronometrada da inferência do lote em segundos. |

---

### 6.4. `deteccoes_classificadas.csv`
*Caminho típico:* `disertacao/testes_gpu/<modelo>/auditoria/<cenario>/deteccoes_classificadas.csv`  
*Finalidade:* Registro detalhado de cada caixa predita pela rede na GPU no vídeo auditado, classificada em relação ao Ground Truth pelo algoritmo húngaro sob $\text{IoU} \ge 0.30$.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `frame_id` | Número sequencial do quadro no vídeo (0 a $N-1$). |
| `tipo` | Classificação da predição: `TP` (True Positive - abelha real) ou `FP` (False Positive - alucinação/ruído). |
| `conf` | Nível de confiança retornado pela rede neural (valor entre 0.01 e 1.0). |
| `iou` | Sobreposição Intersection-over-Union com a caixa anotada no GT (para TPs). |
| `gt_id` | ID único da abelha real com a qual a detecção foi associada (ou vazio para FPs). |
| `x1`, `y1`, `x2`, `y2` | Coordenadas em pixels da caixa delimitadora predita na imagem. |

---

### 6.5. `recall_por_confianca.csv`
*Caminho típico:* `disertacao/testes_gpu/<modelo>/auditoria/<cenario>/recall_por_confianca.csv`  
*Finalidade:* Matriz de sensibilidade e precisão variando o limiar de corte de confiança em passos discretos de 0.01 até 0.90.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `threshold` | Limiar de confiança avaliado (ex: 0.01, 0.05, 0.15, 0.25, 0.50). |
| `recall_%` | Percentual de alvos reais detectados mantendo apenas predições $\ge \text{threshold}$. |
| `precision_%` | Percentual de predições que correspondiam a abelhas reais para aquele limiar. |
| `tp` | Quantidade absoluta de True Positives retidos sob aquele limiar. |
| `fp` | Quantidade absoluta de False Positives retidos sob aquele limiar. |

---

### 6.6. `metricas_por_gt_id.csv`
*Caminho típico:* `disertacao/testes_gpu/<modelo>/auditoria/<cenario>/metricas_por_gt_id.csv`  
*Finalidade:* Diagnóstico forense individualizado por abelha real anotada no vídeo.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `gt_id` | Identificador único da abelha real conforme o Ground Truth. |
| `frames_gt` | Quantidade total de frames em que a abelha estava visível no vídeo. |
| `frames_detector` | Quantidade de frames em que o detector gerou caixa válida para essa abelha. |
| `recall_detector_%` | Cobertura do detector para essa abelha ($\text{frames\_detector} / \text{frames\_gt} \cdot 100$). |
| `conf_media`, `conf_min`, `conf_max` | Estatísticas de confiança das detecções dessa abelha. |
| `iou_media` | Qualidade média de enquadramento da caixa predita em relação ao corpo da abelha. |
| `frames_tracker` | Quantidade de frames em que o rastreador manteve rastro ativo na abelha. |
| `recall_tracker_%` | Cobertura temporal entregue pelo rastreador ao final da cadeia. |
| `tracker_ids` | Lista de IDs que o rastreador atribuiu a essa abelha ao longo do tempo (ex: `[0, 1]`). |
| `n_fragmentos` | Número de fragmentos em que a trajetória real foi dividida (1 = integridade perfeita). |

---

### 6.7. `fragmentacao_tracker.csv`
*Caminho típico:* `disertacao/testes_gpu/<modelo>/auditoria/<cenario>/fragmentacao_tracker.csv`  
*Finalidade:* Resumo simplificado de integridade de identidades gerado na auditoria.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `gt_id` | Identificador único da trajetória no Ground Truth. |
| `n_tracker_ids` | Quantidade de identidades distintas associadas a esse alvo. |
| `tracker_ids` | IDs correspondentes gerados pelo ByteTrack. |
