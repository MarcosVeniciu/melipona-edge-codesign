# 📊 Relatório Técnico Consolidado: Avaliação de Modelos YOLO26 HEF no Raspberry Pi 5 com Hailo-8L

- **Data da Avaliação:** 13 de Outubro de 2026
- **Plataforma de Hardware:** Raspberry Pi 5 (16 GB LPDDR4X, Broadcom BCM2712 Quad-Core Cortex-A76 @ 2.4 GHz)
- **Acelerador de IA:** Raspberry Pi M.2 HAT+ (Hailo-8L M.2 2242 AI Acceleration Module, NPU de até 13 TOPS em INT8 via PCIe Gen 3.0)
- **Modelos Avaliados:**
  1. `yolo26n_standard` (`yolo26n_batch1_nivel_3.hef`): Arquitetura multi-escala tradicional YOLOv8/26 (122 camadas, ~2.38M parâmetros, 5.2 GOPs teóricos).
  2. `yolo26n_custom` (`yolo26n_custom_batch1_nivel_3.hef`): Arquitetura simplificada single-scale P3-only (36 camadas, ~109K parâmetros, 1.9 GOPs teóricos).
- **Rastreador:** ByteTrack Otimizado (com parâmetros adaptativos por taxa de quadros e filtragem de objetos estáticos por dispersão espacial).

---

## 📑 Sumário Executivo

1. **Eficiência Computacional e Throughput:**
   - O modelo **`yolo26n_custom`** atingiu **228.29 FPS** na inferência isolada e sustentou **174.36 FPS no pipeline online real** (NPU + Tracker CPU em modo síncrono).
   - O modelo **`yolo26n_standard`** atingiu **55.79 FPS** na inferência e sustentou **51.29 FPS no pipeline online real**.
   - Em eficiência energética, o `yolo26n_custom` alcançou até **169.62 FPS/Watt** (Batch 90) e **72.86 FPS/Watt** (Batch 1 streaming), consumindo apenas ~2.84 W na NPU Hailo-8L e mantendo a temperatura abaixo de 42.5 °C.

2. **Acurácia e Detecção (Dataset de Validação):**
   - O `yolo26n_custom` obteve **mAP50 de 88.44%** e **mAP50-95 de 40.59%**, superando o padrão em +12.2% e +15.0%, respectivamente, com destaque na detecção de pólen (+25.0% no mAP50).

3. **Desempenho de Rastreamento (MOTA / HOTA):**
   - **Dezembro (Iluminação Homogênea):** O `custom` atingiu MOTA médio de **91.72%** contra **83.37%** do padrão.
   - **Março (5 Horários do Dia - Sol a Pino até Penumbra):** O `custom` atingiu MOTA médio de **32.20%** contra **20.17%** do padrão, com quedas severas do padrão em 30 FPS (9.86%) e 120 FPS (9.83%).

---

## 🔬 1. Resultados da Avaliação de Inferência Pura

*Origem: `disertacao/testes_raspberry/*/inferencia/batch_1/metricas_modelos_validacao_hef.csv`*

| Modelo | Classe | Precision | Recall | F1-Score | mAP50 | mAP50-95 | Latência NPU | FPS NPU |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **yolo26n_standard** | **TODAS** | **81.84%** | **83.94%** | **82.88%** | **76.24%** | **25.57%** | **17.93 ms** | **55.79 FPS** |
| yolo26n_standard | *bee* | 93.23% | 95.79% | 94.49% | 94.60% | 39.51% | 17.93 ms | 55.79 FPS |
| yolo26n_standard | *pollen* | 70.45% | 72.09% | 71.26% | 57.88% | 11.64% | 17.93 ms | 55.79 FPS |
| **yolo26n_custom** | **TODAS** | **91.30%** | **90.35%** | **90.82%** | **88.44%** | **40.59%** | **4.38 ms** | **228.29 FPS** |
| yolo26n_custom | *bee* | 94.51% | 94.66% | 94.58% | 93.94% | 54.14% | 4.38 ms | 228.29 FPS |
| yolo26n_custom | *pollen* | 88.10% | 86.05% | 87.06% | 82.94% | 27.04% | 4.38 ms | 228.29 FPS |

---

## 🎯 2. Resultados da Auditoria Forense Frame a Frame

*Origem: `disertacao/testes_raspberry/*/auditoria/*/relatorio_auditoria_*.md`*  
*(Auditoria executada com limiar `conf_audit = 0.01` para mapeamento de sensibilidade residual profunda).*

| Vídeo de Auditoria | Modelo | Recall Det (0.01) | Prec Det (0.01) | IoU Médio TP | TP (Tracker) | FP (Tracker) | FN (Tracker) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Dezembro 120 FPS** (6.815 GTs) | **yolo26n_standard** | 99.81% | 91.47% | 0.6483 | 6.781 | 129 | 34 |
| | **yolo26n_custom** | 99.79% | 94.29% | 0.6851 | 6.770 | 173 | 45 |
| **Março 120 FPS** (1.033 GTs) | **yolo26n_standard** | 88.87% | 95.23% | 0.6198 | 728 | 0 | 305 |
| | **yolo26n_custom** | 89.06% | 24.78%* | 0.7222 | 714 | 153 | 319 |

> **Nota Metodológica sobre o Vídeo de Março:**  
> Sob iluminação de sol a pino e sombras duras, a rede compacta `custom` produz alucinações com confiança muito baixa ($< 0.15$). No entanto, ao subir o limiar para os valores operacionais do ByteTrack (`min_conf_pre_tracking = 0.15` e `byte_track_thresh = 0.35`), a precisão do detector sobe de 24.8% para 92.1%, e a consistência espaço-temporal do ByteTrack elimina as alucinações residuais, reduzindo falsos positivos de 2.793 para apenas 153.

---

## 📈 3. Comparativo MOTA / HOTA por Taxa de Captura (FPS do Vídeo)

*Origem: `disertacao/testes_raspberry/resultado_consolidado_bateria_hef.csv`*

### 3.1. Dezembro (Vídeo Único de Alta Densidade - 14h59)

| Taxa de Captura | Modelo | HOTA | MOTA | IDF1 | FPS Online Real | FPS Pipelined Est. |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **30 FPS** | Standard | 51.40% | 82.36% | 77.20% | 50.42 | 53.80 |
| | Custom | **52.75%** | **90.50%** | **77.39%** | **173.92** | **222.22** |
| **40 FPS** | Standard | 43.13% | 84.55% | 60.70% | 50.72 | 54.21 |
| | Custom | **46.57%** | **90.82%** | **65.06%** | **170.31** | **220.12** |
| **50 FPS** | Standard | 36.26% | 82.13% | 43.49% | 50.28 | 53.92 |
| | Custom | **38.68%** | **91.40%** | **47.06%** | **173.22** | **217.40** |
| **60 FPS** | Standard | 32.35% | 82.01% | 37.12% | 51.08 | 54.70 |
| | Custom | **38.48%** | **91.93%** | **46.86%** | **169.68** | **213.91** |
| **100 FPS** | Standard | 33.29% | 83.39% | 37.96% | 51.17 | 54.96 |
| | Custom | **36.19%** | **92.58%** | **42.14%** | **172.86** | **217.20** |
| **120 FPS** | Standard | 33.15% | 83.79% | 38.29% | 51.32 | 55.00 |
| | Custom | **36.43%** | **93.08%** | **42.33%** | **173.01** | **216.70** |

### 3.2. Março (Média dos 5 Horários do Dia: 10h, 12h, 15h, 17h e 18h)

| Taxa de Captura | Modelo | HOTA | MOTA | IDF1 | FPS Online Real | FPS Pipelined Est. |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **30 FPS** | Standard | 30.41% | 9.86% | 31.74% | 51.10 | 54.07 |
| | Custom | **34.91%** | **36.38%** | **44.81%** | **172.83** | **208.15** |
| **40 FPS** | Standard | 28.30% | **28.86%** | 34.07% | 51.21 | 53.91 |
| | Custom | **33.75%** | 27.36% | **40.67%** | **178.42** | **218.33** |
| **50 FPS** | Standard | 27.56% | 15.39% | 32.85% | 51.90 | 54.69 |
| | Custom | **34.07%** | **33.89%** | **41.99%** | **173.22** | **211.19** |
| **60 FPS** | Standard | 30.41% | 31.40% | 36.81% | 51.36 | 54.21 |
| | Custom | **33.26%** | **35.04%** | **43.99%** | **174.04** | **214.56** |
| **100 FPS** | Standard | 29.07% | 25.70% | 37.54% | 51.22 | 54.01 |
| | Custom | **31.99%** | **27.38%** | **39.08%** | **173.60** | **211.60** |
| **120 FPS** | Standard | 25.61% | 9.83% | 30.10% | 51.53 | 54.38 |
| | Custom | **34.41%** | **33.14%** | **43.50%** | **176.71** | **217.97** |

---

## ⚡ 4. Benchmark de Estresse, Throughput e Eficiência Térmica

*Origem: `disertacao/testes_raspberry/stress_npu/throughput/metricas_stress_*.csv`*

### 4.1. `yolo26n_custom_batch1_nivel_3.hef`
| Batch | FPS | Latência / Frame | Temp NPU | Temp SoC | Potência Total | Frames / Joule | FPS / Watt |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **206.61** | **4.84 ms** | 40.1 °C | 56.5 °C | 2.84 W | 79.07 | 72.86 |
| **8** | 344.00 | 2.91 ms | 40.6 °C | 55.4 °C | 2.94 W | 117.90 | 116.88 |
| **16** | 377.42 | 2.65 ms | 40.9 °C | 54.3 °C | 3.46 W | 117.73 | 108.92 |
| **32** | 388.86 | 2.57 ms | 41.2 °C | 54.3 °C | 3.06 W | 161.59 | 126.98 |
| **60** | 370.17 | 2.70 ms | 41.6 °C | 54.3 °C | 3.22 W | 121.45 | 115.09 |
| **90** | **479.58** | **2.09 ms** | 41.9 °C | 53.8 °C | 2.83 W | 308.04 | **169.62** |
| **120** | 373.74 | 2.68 ms | 42.1 °C | 55.4 °C | 3.29 W | 130.00 | 113.57 |

### 4.2. `yolo26n_batch1_nivel_3.hef` (Standard)
| Batch | FPS | Latência / Frame | Temp NPU | Temp SoC | Potência Total | Frames / Joule | FPS / Watt |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **56.73** | **17.63 ms** | 41.7 °C | 54.9 °C | 2.49 W | 22.95 | 22.80 |
| **8** | 60.93 | 16.41 ms | 42.0 °C | 54.3 °C | 3.07 W | 19.88 | 19.86 |
| **16** | 64.77 | 15.44 ms | 42.2 °C | 53.2 °C | 3.00 W | 23.04 | 21.57 |
| **32** | 65.42 | 15.29 ms | 42.2 °C | 53.2 °C | 2.88 W | 22.82 | 22.72 |
| **60** | 61.94 | 16.14 ms | 42.3 °C | 53.2 °C | 2.97 W | 21.01 | 20.85 |
| **90** | **79.60** | **12.56 ms** | 42.4 °C | 51.6 °C | 2.43 W | 57.71 | **32.72** |
| **120** | 61.55 | 16.25 ms | 42.4 °C | 52.7 °C | 2.48 W | 25.45 | 24.79 |

---

## 📂 5. Dicionário de Dados dos Arquivos CSV Gerados

Abaixo está o catálogo completo de todos os tipos de arquivos CSV produzidos durante as baterias de teste, acompanhados da lista de colunas e de sua respectiva descrição técnica.

---

### 5.1. `metricas_modelos_validacao_hef.csv`
*Caminho típico:* `disertacao/testes_raspberry/<modelo>/inferencia/batch_1/metricas_modelos_validacao_hef.csv`  
*Finalidade:* Avaliação de métricas de detecção estatística no conjunto oficial de validação anotado.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `data_execucao` | Data e hora exata em que a avaliação foi executada. |
| `modelo` | Identificador de pasta ou categoria do modelo testado. |
| `weights_path` | Caminho do arquivo binário compilado `.hef` executado na NPU. |
| `classe` | Classe de objeto avaliada (`TODAS`, `bee` ou `pollen`). |
| `precision` | Precisão macro ($TP / (TP + FP)$). Proporção de detecções corretas. |
| `recall` | Revocação macro ($TP / (TP + FN)$). Proporção de alvos reais detectados. |
| `f1_score` | Média harmônica balanceada entre precisão e recall ($2 \cdot (P \cdot R) / (P + R)$). |
| `ap50` | Average Precision calculada sob limiar de IoU $\ge 0.50$ (mAP@0.50). |
| `ap50_95` | Average Precision média ponderada no intervalo de IoU de 0.50 a 0.95 (passo 0.05). |
| `batch_size` | Tamanho do lote de imagens enviado à NPU por inferência (ex: 1). |
| `imgsz` | Resolução espacial de entrada do modelo expressa em string (ex: `736x736`). |
| `imgsz_w` | Largura da imagem de entrada da NPU em pixels (736). |
| `imgsz_h` | Altura da imagem de entrada da NPU em pixels (736). |
| `device` | Dispositivo de inferência utilizado (`hailo`). |
| `tempo_medio_inf_ms` | Latência média puramente da NPU por frame em milissegundos. |
| `fps` | Throughput correspondente apenas à inferência NPU ($1000 / \text{latência\_ms}$). |

---

### 5.2. `resultado_consolidado_bateria_hef.csv`
*Caminho:* `disertacao/testes_raspberry/resultado_consolidado_bateria_hef.csv`  
*Finalidade:* Relatório consolidado master contendo todas as métricas MOT (HOTA, MOTA, IDF1), tempos e parâmetros para todos os modelos, meses, resoluções temporais (FPS) e vídeos.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `teste_nome` | Identificador da suíte/pasta do teste (ex: `yolo26n_custom/mota_eval/marco_40fps`). |
| `model_name` | Nome do arquivo de modelo `.hef` carregado. |
| `yaml_config_file` | Arquivo YAML de configuração de rastreamento utilizado. |
| `batch_size` | Batch size de inferência configurado. |
| `imgsz`, `imgsz_w`, `imgsz_h` | Dimensões de entrada de imagem no modelo. |
| `mes` | Mês do dataset avaliado (`dezembro` ou `marco`). |
| `fps` | Taxa de quadros original do vídeo sob teste (`30FPS`, `40FPS`, `50FPS`, `60FPS`, `100FPS`, `120FPS`). |
| `video_name` | Nome do arquivo de vídeo avaliado. |
| `classe` | Classe avaliada (`TODAS`, `bee`, `pollen`). |
| `hota` | Higher Order Tracking Accuracy. Métrica que pondera conjuntamente detecção e associação. |
| `deta` | Detection Accuracy. Precisão e recall geométrico das detecções ao longo do tempo. |
| `assa` | Association Accuracy. Capacidade do rastreador de manter o mesmo ID em um alvo correto. |
| `loca` | Localization Accuracy. Qualidade de sobreposição das caixas preditas com o GT. |
| `mota` | Multiple Object Tracking Accuracy. Penaliza Falsos Positivos, Falsos Negativos e ID Switches ($1 - (FN + FP + IDSW)/GT$). |
| `idf1` | ID F1-Score. Média harmônica entre identificação correta de IDs e predições espúrias. |
| `motp` | Multiple Object Tracking Precision. Média da sobreposição (IoU) nas associações válidas. |
| `fp` | Número absoluto de detecções falsas (Falsos Positivos) ao longo de todo o vídeo. |
| `fn` | Número de abelhas do GT não detectadas (Falsos Negativos/Misses). |
| `idsw` | Número de trocas de identidade (ID Switches) ocorridas. |
| `total_gt_ids` | Quantidade de trajetórias únicas reais no Ground Truth do vídeo. |
| `total_pred_ids` | Quantidade de identidades distintas criadas pelo rastreador. |
| `mt` | Mostly Tracked. Trajetórias reais rastreadas com sucesso em mais de 80% do seu ciclo de vida. |
| `ml` | Mostly Lost. Trajetórias reais rastreadas em menos de 20% do seu ciclo de vida. |
| `fps_gpu_ideal` | Throughput isolado da NPU Hailo-8L ($\text{frames} / \text{tempo\_npu}$). |
| `tempo_forward_gpu_sec` | Tempo cumulativo gasto em chamadas à NPU para processar o vídeo. |
| `tempo_tracking_sec` | Tempo cumulativo gasto na CPU executando o algoritmo de associação (ByteTrack). |
| `fps_tracking` | Throughput isolado do rastreador na CPU ($\text{frames} / \text{tempo\_tracker}$). |
| `tempo_online_npu_tracker_sec` | Tempo do fluxo síncrono online ($\text{tempo\_npu} + \text{tempo\_tracker}$). |
| `fps_online_tracking` | **Fluxo Online Real (FPS):** Taxa de processamento real obtida somando a inferência na NPU e o rastreamento na CPU frame a frame. |
| `fps_pipelined_estimado` | **Fluxo Online Pipelined (Estimado):** Throughput teórico máximo em uma esteira assíncrona ($\text{frames} / \max(\text{tempo\_npu}, \text{tempo\_tracker})$). |
| `tempo_total_segundos` | Tempo total de execução do script incluindo leitura e decodificação do MP4 no cartão SD. |
| `fps_end_to_end` | Throughput com I/O de disco incluído ($\text{frames} / \text{tempo\_total}$). |
| `gpu_name` / `gpu_vram_*` | Informações de hardware GPU (campos preservados para compatibilidade com logs de CUDA). |
| `cpu_model`, `cpu_cores`, `ram_total_gb` | Especificações da CPU hospedeira (ARM aarch64, 4 núcleos, 16GB totais do Pi 5). |
| `metodo_pos` | Algoritmo de pós-processamento aplicado (`nms`). |
| `iou_thresh_manual` | Limiar de IoU utilizado no NMS intra-frame (0.60). |
| `min_conf_pre_tracking` | Limiar mínimo de corte de confiança antes de enviar ao rastreador (0.15). |
| `byte_track_thresh` | Limiar de ativação de novas trajetórias de alta confiança no ByteTrack (0.35). |
| `byte_match_thresh` | Limiar de matching de segunda etapa no ByteTrack (0.90). |
| `tracker_name` | Nome do algoritmo de rastreamento (`bytetrack`). |

---

### 5.3. `metricas_stress_<modelo>.csv`
*Caminho típico:* `disertacao/testes_raspberry/stress_npu/throughput/metricas_stress_yolo26n_custom_batch1_nivel_3.csv`  
*Finalidade:* Avaliação de throughput máximo, latência e comportamento térmico sob estresse de hardware em matriz de lotes (Batches: 1 a 120).

| Coluna | Descrição Técnica |
| :--- | :--- |
| `modelo` | Identificador do modelo compilado testado. |
| `batch_size` | Tamanho do lote de imagens testado (1, 8, 16, 32, 42, 60, 90, 120). |
| `frames_processados` | Quantidade total de frames de estresse processados (300 frames por lote). |
| `tempo_total_s` | Duração total cronometrada da inferência do lote em segundos. |
| `fps` | Quadros por segundo atingidos pelo hardware sob aquela configuração de lote. |
| `latencia_frame_ms` | Latência média por imagem individual ($\text{tempo} / \text{frames} \cdot 1000$). |
| `latencia_batch_ms` | Latência de entrega do lote completo ($\text{latência\_frame} \cdot \text{batch\_size}$). |
| `npu_temp_inicial_c` | Temperatura do sensor térmico da NPU Hailo-8L antes de disparar o teste (°C). |
| `npu_temp_min_c` / `max_c` / `media_c` | Temperaturas mínima, máxima e média registradas na NPU durante o teste (°C). |
| `npu_delta_temp_c` | Aquecimento relativo sofrido pela NPU ($\text{max} - \text{inicial}$). |
| `soc_temp_inicial_c` / `media_c` / `delta_temp_c` | Temperaturas e variação térmica registradas no SoC BCM2712 do Raspberry Pi 5. |
| `potencia_media_w` | Potência elétrica média consumida no barramento durante a inferência (Watts). |
| `potencia_pico_w` | Pico instantâneo de potência medido no hardware (Watts). |
| `energia_total_j` | Energia cumulativa total consumida ($\text{potência} \cdot \text{tempo}$ em Joules). |
| `frames_por_joule` | Métrica de eficiência energética: quantidade de frames inferidos por Joule de energia gasto. |
| `fps_por_watt` | Throughput ponderado pela potência elétrica consumida ($\text{FPS} / \text{Watts}$). |
| `corte_seguranca` | Indicador se o circuito de segurança térmica foi acionado (`False`). |
| `temp_corte_c` | Limiar de corte de emergência configurado para proteção de hardware (80.0 °C). |

---

### 5.4. `telemetria_temporal_<modelo>_batch_<B>.csv`
*Caminho típico:* `disertacao/testes_raspberry/stress_npu/throughput/telemetria_temporal_yolo26n_custom_batch1_nivel_3_batch_1.csv`  
*Finalidade:* Log temporal segundo a segundo de sinais vitais de hardware durante o estresse.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `timestamp_s` | Tempo decorrido desde o início daquele ciclo de lote em segundos. |
| `datetime` | Data e horário absoluto ISO com precisão de milissegundos. |
| `npu_temp_ts0_c` | Leitura do sensor de temperatura 0 integrado no chip Hailo-8L (°C). |
| `npu_temp_ts1_c` | Leitura do sensor de temperatura 1 integrado no chip Hailo-8L (°C). |
| `npu_throttling` | Indicador booleano de estrangulamento térmico (thermal throttling) da NPU. |
| `soc_temp_c` | Leitura da temperatura interna da CPU do Raspberry Pi 5 via `/sys/class/thermal`. |
| `potencia_total_w` | Potência total estimada consumida pelo subsistema de inferência. |
| `potencia_cpu_w` / `ddr_w` / `pcie_w` | Estimativas decompostas de consumo elétrico da CPU, memória LPDDR4X e barramento PCIe. |
| `energia_acumulada_j` | Integral de potência ao longo do tempo (energia consumida acumulada em Joules). |

---

### 5.5. `deteccoes_classificadas.csv`
*Caminho típico:* `disertacao/testes_raspberry/<modelo>/auditoria/<cenario>/deteccoes_classificadas.csv`  
*Finalidade:* Registro detalhado de cada caixa predita pela NPU no vídeo auditado, classificada em relação ao Ground Truth pelo algoritmo húngaro.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `frame_id` | Número sequencial do quadro no vídeo (0 a $N-1$). |
| `tipo` | Classificação da predição: `TP` (True Positive - acertou uma abelha real) ou `FP` (False Positive - alucinação/ruído). |
| `conf` | Nível de confiança retornado pela rede neural (valor entre 0.01 e 1.0). |
| `iou` | Sobreposição Intersection-over-Union com a caixa real anotada no GT (para TPs). |
| `gt_id` | ID único da abelha real com a qual a detecção foi associada (ou vazio para FPs). |
| `x1`, `y1`, `x2`, `y2` | Coordenadas em pixels da caixa delimitadora predita na imagem. |

---

### 5.6. `recall_por_confianca.csv`
*Caminho típico:* `disertacao/testes_raspberry/<modelo>/auditoria/<cenario>/recall_por_confianca.csv`  
*Finalidade:* Matriz de sensibilidade e precisão variando o limiar de corte de confiança em passos discretos de 0.01 até 0.90.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `threshold` | Limiar de confiança avaliado (ex: 0.01, 0.05, 0.15, 0.25, 0.50). |
| `recall_%` | Percentual de alvos reais detectados mantendo apenas predições $\ge \text{threshold}$. |
| `precision_%` | Percentual de predições que correspondiam a abelhas reais para aquele limiar. |
| `tp` | Quantidade absoluta de True Positives retidos sob aquele limiar. |
| `fp` | Quantidade absoluta de False Positives retidos sob aquele limiar. |

---

### 5.7. `metricas_por_gt_id.csv`
*Caminho típico:* `disertacao/testes_raspberry/<modelo>/auditoria/<cenario>/metricas_por_gt_id.csv`  
*Finalidade:* Diagnóstico forense individualizado por abelha real no vídeo.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `gt_id` | Identificador único da abelha real conforme anotado pelos especialistas humanos. |
| `frames_gt` | Quantidade total de frames em que a abelha estava visível no vídeo. |
| `frames_detector` | Quantidade de frames em que o detector gerou caixa válida para essa abelha. |
| `recall_detector_%` | Cobertura do detector para essa abelha ($\text{frames\_detector} / \text{frames\_gt} \cdot 100$). |
| `conf_media`, `conf_min`, `conf_max` | Estatísticas de confiança das detecções dessa abelha. |
| `iou_media` | Qualidade média de enquadramento da caixa predita em relação ao corpo da abelha. |
| `frames_tracker` | Quantidade de frames em que o rastreador manteve rastro ativo na abelha. |
| `recall_tracker_%` | Cobertura temporal entregue pelo rastreador ao final da cadeia. |
| `tracker_ids` | Lista de IDs que o rastreador atribuiu a essa abelha ao longo do tempo (ex: `[108]`). |
| `n_fragmentos` | Número de fragmentos em que a trajetória real foi dividida (1 = trajetória íntegra e contínua). |

---

### 5.8. `fragmentacao_tracker.csv`
*Caminho típico:* `disertacao/testes_raspberry/<modelo>/auditoria/<cenario>/fragmentacao_tracker.csv`  
*Finalidade:* Resumo simplificado de integridade de identidades gerado na auditoria.

| Coluna | Descrição Técnica |
| :--- | :--- |
| `gt_id` | Identificador único da trajetória no Ground Truth. |
| `n_tracker_ids` | Quantidade de identidades distintas associadas a esse alvo. |
| `tracker_ids` | IDs correspondentes gerados pelo ByteTrack. |
