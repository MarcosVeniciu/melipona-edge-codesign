# Relatório Oficial de Teste de Estresse Térmico e Consumo Energético
## Análise Comparativa em Regime Permanente: YOLO26-Custom vs. YOLO26n Standard (Hailo-8L)

* **Data dos Ensaios:** 13 de Outubro de 2026
* **Dispositivo de Teste:** Raspberry Pi 5 (16 GB LPDDR4X, SoC Broadcom BCM2712) + Raspberry Pi M.2 HAT+ (Hailo-8L M.2 2242, PCIe Gen 3.0)
* **Modelos Avaliados:**
  * **YOLO26-Custom P3-Only:** 36 camadas convolucionais, 1.9 GFLOPs, saída em contexto único (`yolo26n_custom_batch1_nivel_3.hef`)
  * **YOLO26n Standard Multi-Scale:** 122 camadas convolucionais, 5.2 GFLOPs, 3 saídas multi-escala desacopladas (`yolo26n_batch1_nivel_3.hef`)
* **Protocolo de Ensaio:** 5 lotes avaliados (`[1, 16, 32, 60, 120]`) com **10 minutos (600 segundos)** de inferência contínua por lote para cada modelo (**50 minutos ininterruptos por modelo**, totalizando **100 minutos de estresse contínuo de regime permanente**).
* **Fail-Safe Térmico de Proteção:** Limiar de corte imediato configurado em $\ge 80.0^\circ\text{C}$.

---

## 1. Formulações Matemáticas e Metodologia de Cálculo

As métricas de desempenho, consumo de energia e dinâmica térmica foram calculadas através das seguintes equações analíticas:

### 1.1. Throughput de Inferência (FPS)
$$\text{FPS} = \frac{N_{\text{frames}}}{\Delta t_{\text{total}}} = \frac{N_{\text{iterações}} \times B}{\Delta t_{\text{total}}}$$
* $N_{\text{frames}}$: Volume total de imagens inferidas pelo pipeline;
* $N_{\text{iterações}}$: Quantidade de ciclos de inferência de lote síncrono;
* $B$: Tamanho do lote (`batch_size` $\in \{1, 16, 32, 60, 120\}$);
* $\Delta t_{\text{total}} = t_{\text{fim}} - t_{\text{início}}$: Duração total cronometrada de inferência contínua do lote ($600{,}0\text{ s}$).

### 1.2. Latência Temporal por Lote e por Imagem
* **Latência por Lote ($\text{Lat}_{\text{batch}}$):**
  $$\text{Lat}_{\text{batch}} = \frac{\Delta t_{\text{total}}}{N_{\text{iterações}}} \times 1000 \quad [\text{ms}]$$
* **Latência Normalizada por Imagem ($\text{Lat}_{\text{frame}}$):**
  $$\text{Lat}_{\text{frame}} = \frac{\text{Lat}_{\text{batch}}}{B} = \frac{\Delta t_{\text{total}}}{N_{\text{frames}}} \times 1000 = \frac{1000}{\text{FPS}} \quad [\text{ms}]$$

### 1.3. Telemetria de Potência Elétrica Instantânea ($P(t)$) e Média ($\bar{P}$)
A potência elétrica foi coletada a cada $\Delta \tau = 100\text{ ms}$ através dos sensores do circuito de gerenciamento integrado de energia (PMIC DA9091) da Raspberry Pi 5 via barramentos `sysfs`:
$$P_{\text{total}}(t_k) = P_{\text{core}}(t_k) + P_{\text{ddr}}(t_k) + P_{\text{pcie}}(t_k) \quad [\text{Watts}]$$
$$\bar{P} = \frac{1}{M} \sum_{k=1}^{M} P_{\text{total}}(t_k) \quad [\text{Watts}]$$
Onde:
* $P_{\text{pcie}}(t_k) = I_{\text{3V3\_SYS}}(t_k) \times V_{\text{3V3\_SYS}}(t_k)$ (alimentação do barramento PCIe onde o HAT Hailo-8L está energizado);
* $P_{\text{core}}(t_k) = I_{\text{VDD\_CORE}}(t_k) \times V_{\text{VDD\_CORE}}(t_k)$ (núcleo da CPU BCM2712);
* $P_{\text{ddr}}(t_k) = I_{\text{DDR\_VDD2}}(t_k) \times V_{\text{DDR\_VDD2}}(t_k)$ (memória LPDDR4X).

### 1.4. Energia Total Consumida ($E_{\text{total}}$)
Integração temporal da potência consumida (onde $1\text{ Joule} = 1\text{ Watt} \cdot \text{segundo}$):
$$E_{\text{total}} = \int_{0}^{\Delta t_{\text{total}}} P(t) \, dt \approx \bar{P} \times \Delta t_{\text{total}} \quad [\text{Joules}]$$

### 1.5. Eficiência Energética ($\eta_{\text{energia}}$)
Quantifica a taxa de quadros processados por Joule extraído da fonte de alimentação:
$$\eta_{\text{energia}} = \frac{N_{\text{frames}}}{E_{\text{total}}} = \frac{N_{\text{frames}}}{\bar{P} \times \Delta t_{\text{total}}} = \frac{\text{FPS}}{\bar{P}} \quad \left[\frac{\text{frames}}{\text{Joule}}\right]$$
*Pela identidade física dimensional, $\frac{\text{frames}}{\text{Joule}} = \frac{\text{frames}/\text{s}}{\text{Joules}/\text{s}} = \frac{\text{FPS}}{\text{Watt}}$, tornando $\eta_{\text{energia}} \equiv \eta_{\text{FPS/W}}$.*

### 1.6. Variação Térmica ($\Delta T$)
Aferida nos dois sensores integrados no silício da NPU (`TS0` e `TS1`) e no SoC ARM:
$$T_{\text{NPU}}(t_k) = \max\left( T_{\text{TS0}}(t_k), T_{\text{TS1}}(t_k) \right)$$
$$\Delta T_{\text{NPU}} = T_{\text{NPU}}^{\max} - T_{\text{NPU}}^{\text{inicial}} \quad [^\circ\text{C}]$$
$$\Delta T_{\text{SoC}} = T_{\text{SoC}}^{\max} - T_{\text{SoC}}^{\text{inicial}} \quad [^\circ\text{C}]$$

---

## 2. Condições Iniciais de Temperatura (Repouso Pré-Teste)

Ambos os ensaios partiram de um estado de repouso frio após período de resfriamento estático:

| Parâmetro / Sensor | YOLO26-Custom (Ensaio 1) | YOLO26n Standard (Ensaio 2) |
| :--- | :---: | :---: |
| **NPU Hailo-8L TS0 (Repouso Frio)** | **33.5 °C** | **32.7 °C** |
| **NPU Hailo-8L TS1 (Repouso Frio)** | **33.6 °C** | **32.6 °C** |
| **CPU SoC BCM2712 (Repouso Frio)** | **41.7 °C** | **43.9 °C** |
| **NPU no 1º segundo do Lote 1** | 36.7 °C | 33.5 °C |
| **SoC no 1º segundo do Lote 1** | 48.8 °C | 45.0 °C |

---

## 3. Resultados Individuais dos Ensaios

### 3.1. Ensaio 1: YOLO26-Custom P3-Only (36 camadas, 1.9 GFLOPs)

| Batch | Frames Processados | Tempo Total | FPS | Latência / Frame | Temp NPU Inicial | Temp NPU Média | Temp NPU Máx | Temp SoC Média | Temp SoC Máx | Potência Média | Energia Total | Eficiência (Frames/J) | Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | 126.805 | 600,0 s | **211,34** | 4,73 ms | 36,7 °C | 42,4 °C | **43,4 °C** | 47,8 °C | 51,6 °C | 2,11 W | 1.264,1 J | **100,31** | ✅ OK |
| **16** | 219.504 | 600,0 s | **365,84** | 2,73 ms | 43,0 °C | 49,7 °C | **51,6 °C** | 52,6 °C | 56,5 °C | 3,14 W | 1.886,2 J | **116,37** | ✅ OK |
| **32** | 232.416 | 600,0 s | **387,34** | 2,58 ms | 50,4 °C | 51,3 °C | **51,9 °C** | 54,7 °C | 57,6 °C | 3,09 W | 1.851,8 J | **125,51** 🏆 | ✅ OK |
| **60** | 225.600 | 600,1 s | **375,95** | 2,66 ms | 51,4 °C | 52,4 °C | **53,0 °C** | 56,2 °C | 58,7 °C | 3,45 W | 2.068,0 J | **109,09** | ✅ OK |
| **120** | 227.640 | 600,2 s | **379,27** | 2,64 ms | 52,1 °C | 52,6 °C | **52,9 °C** | 56,5 °C | 59,8 °C | 3,50 W | 2.101,0 J | **108,35** | ✅ OK |

* **Total de Frames Processados:** **1.031.965 frames** em 50 minutos.
* **Energia Total Consumida:** **9.171,1 Joules** (~2,55 Wh).
* **Taxa de Cortes Térmicos:** **0%** (Nenhum incidente térmico).

---

### 3.2. Ensaio 2: YOLO26n Standard Multi-Scale (122 camadas, 5.2 GFLOPs)

| Batch | Frames Processados | Tempo Total | FPS | Latência / Frame | Temp NPU Inicial | Temp NPU Média | Temp NPU Máx | Temp SoC Média | Temp SoC Máx | Potência Média | Energia Total | Eficiência (Frames/J) | Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | 32.688 | 600,0 s | **54,48** | 18,36 ms | 33,5 °C | 42,5 °C | **44,9 °C** | 46,8 °C | 51,0 °C | 2,46 W | 1.475,4 J | **22,16** | ✅ OK |
| **16** | 38.752 | 600,1 s | **64,58** | 15,48 ms | 44,4 °C | 44,8 °C | **45,4 °C** | 47,7 °C | 50,5 °C | 2,14 W | 1.282,5 J | **30,22** 🏆 | ✅ OK |
| **32** | 39.040 | 600,2 s | **65,05** | 15,37 ms | 44,2 °C | 44,3 °C | **45,0 °C** | 47,3 °C | 49,9 °C | 2,18 W | 1.309,2 J | **29,82** | ✅ OK |
| **60** | 37.140 | 600,4 s | **61,86** | 16,17 ms | 42,8 °C | 42,9 °C | **43,3 °C** | 48,0 °C | 50,5 °C | 2,71 W | 1.628,0 J | **22,81** | ✅ OK |
| **120** | 37.200 | 600,6 s | **61,94** | 16,14 ms | 43,0 °C | 42,6 °C | **43,2 °C** | 47,7 °C | 49,9 °C | 2,65 W | 1.592,4 J | **23,36** | ✅ OK |

* **Total de Frames Processados:** **184.820 frames** em 50 minutos.
* **Energia Total Consumida:** **7.287,3 Joules** (~2,02 Wh).
* **Taxa de Cortes Térmicos:** **0%** (Nenhum incidente térmico).

---

## 4. Comparativo Direto: YOLO26-Custom vs. YOLO26n Standard

| Batch | Throughput Custom (FPS) | Throughput Standard (FPS) | **Speedup Custom** | Latência Custom (ms) | Latência Standard (ms) | **Redução Latência** | Eficiência Custom (Frames/J) | Eficiência Standard (Frames/J) | **Ganho Eficiência** | Temp NPU Máx Custom | Temp NPU Máx Standard |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | 211,34 | 54,48 | **3,88×** | 4,73 ms | 18,36 ms | **-74,2%** | 100,31 | 22,16 | **4,53×** | 43,4 °C | 44,9 °C |
| **16** | 365,84 | 64,58 | **5,66×** | 2,73 ms | 15,48 ms | **-82,4%** | 116,37 | 30,22 | **3,85×** | 51,6 °C | 45,4 °C |
| **32** | **387,34** | **65,05** | **5,95×** 🚀 | **2,58 ms** | **15,37 ms** | **-83,2%** | **125,51** 🏆 | 29,82 | **4,21×** | 51,9 °C | 45,0 °C |
| **60** | 375,95 | 61,86 | **6,08×** | 2,66 ms | 16,17 ms | **-83,5%** | 109,09 | 22,81 | **4,78×** | 53,0 °C | 43,3 °C |
| **120** | 379,27 | 61,94 | **6,12×** | 2,64 ms | 16,14 ms | **-83,6%** | 108,35 | 23,36 | **4,64×** | 52,9 °C | 43,2 °C |

---

## 5. Discussão e Conclusões Científicas

### 5.1. Dinâmica Térmica e Taxa de Utilização da NPU
1. **Regime Permanente Estável:** Ambos os modelos estabilizaram assintoticamente a curva térmica a partir do Lote 16 sem nenhum corte térmico (temperaturas máximas muito inferiores ao teto de $80.0^\circ\text{C}$).
2. **Diferencial Térmico NPU ($53.0^\circ\text{C}$ vs. $45.4^\circ\text{C}$):**
   * A NPU operando com o modelo Custom atingiu pico de **$53.0^\circ\text{C}$**, enquanto com o modelo Standard atingiu pico de **$45.4^\circ\text{C}$**.
   * **Causa Física e Computacional:** O modelo Custom sustentou um volume quase **6 vezes superior de inferências por segundo** (**387 FPS vs. 65 FPS**), totalizando mais de **1 milhão de frames** processados contra **184 mil frames** do Standard. Essa densidade contínua de comutações lógicas mantém os *multipliers-accumulators* (MACs) da NPU e os canais DMA PCIe em regime de quase $100\%$ de saturação temporal, resultando em maior dissipação de calor por efeito Joule, porém com folga térmica absoluta de **$27.0^\circ\text{C}$** para o limite crítico.

### 5.2. Sustentabilidade e Eficiência Energética (Frames / Joule)
1. **Eficiência 4 a 4,7 Vezes Superior:**
   * Enquanto o modelo Standard entrega no seu ponto ótimo **30,22 frames/Joule**, o modelo Custom atinge **125,51 frames/Joule** no Lote 32.
   * Em termos de autonomia energética em campo (alimentação por bateria ou painel solar com microcontrolador), o modelo Custom é capaz de processar **4,2 vezes mais frames de vídeo para a mesma quantidade de energia consumida**.
2. **Sweet Spot Arquitetural:**
   * Em ambos os modelos, o **Lote 32** representa o ponto ótimo de saturação do pipeline de streaming PCIe (máximo Throughput e menor latência).

---

## 6. Telemetria Atual Pós-Ensaios

Após o encerramento do segundo teste contínuo:
* **NPU TS0:** **37.4 °C**
* **NPU TS1:** **37.7 °C**
* **CPU SoC:** **48.8 °C**
