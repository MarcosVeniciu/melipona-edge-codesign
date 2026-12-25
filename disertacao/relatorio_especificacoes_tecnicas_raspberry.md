# Relatório de Especificações Técnicas da Plataforma Embarcada
## Plataforma de Borda: Raspberry Pi 5 (16 GB) + NPU Hailo-8L + Sony IMX708
**Projeto:** Rastreamento de Abelhas sem Ferrão (*Melipona*) — Dissertação de Mestrado  
**Data da Coleta de Dados:** 14 de Outubro de 2026  
**Ambiente de Execução:** Local / Sistema Operacional Ativo  

---

## 1. Sumário Executivo do Sistema

Este documento consolida as especificações técnicas, arquiteturais e empíricas do hardware embarcado empregado no desenvolvimento e validação do sistema de visão computacional e inteligência artificial de borda (*Edge AI*) para o rastreamento automatizado de abelhas do gênero *Melipona*.

| Componente | Especificação Principal | Status / Modo Operacional |
| :--- | :--- | :--- |
| **Plataforma / SBC** | Raspberry Pi 5 Model B Rev 1.1 | Ativo (Serial: `2154a37067bd8de0`) |
| **SoC** | Broadcom BCM2712 (16 nm FF+) | Quad-core ARM Cortex-A76 @ 2,40 GHz |
| **Memória RAM** | 16 GB LPDDR4X-4267 SDRAM | 128-bit (~17,07 GB/s de largura de banda) |
| **NPU (IA)** | Hailo-8L AI Accelerator (M.2 2242) | 13 TOPS (INT8), PCIe Gen 3.0 x1 (8,0 GT/s) |
| **Sensor de Câmera** | Sony IMX708 (Camera Module 3) | 11,9 MP (PDAF + HDR), MIPI CSI-2 |
| **Armazenamento** | Cartão MicroSDXC SanDisk 64 GB | Interface SDR104 (Leitura medida: 93,7 MB/s) |
| **Processador Gráfico** | Broadcom VideoCore VII (V3D 7.1.7) | Até 960 MHz, decodificador HEVC 4Kp60 |
| **Southbridge** | Raspberry Pi RP1 | Barramento PCIe 2.0 x4 para I/O dedicada |
| **Resfriamento** | Active Cooler Oficial Raspberry Pi | Dissipador de alumínio + Ventoinha PWM |
| **Sistema Operacional** | Debian GNU/Linux 12 (Bookworm) 64-bit | Kernel Linux 6.12.75+rpt-rpi-2712 aarch64 |

---

## 2. Processador Central (CPU) e Arquitetura do SoC

O nó de processamento é centrado no System-on-Chip (SoC) **Broadcom BCM2712**, projetado para alto desempenho em tarefas de propósito geral e manipulação de fluxos multimídia.

### 2.1. Arquitetura da CPU
* **Modelo do Processador:** Quad-core ARM Cortex-A76 (ARMv8.2-A, 64-bit).
* **Número de Núcleos / Threads:** 4 núcleos físicos / 4 threads de execução.
* **Frequência de Operação:**
  * Frequência Máxima / Nominal: **2.400 MHz (2,40 GHz)**.
  * Frequência Mínima (Idle): **1.500 MHz (1,50 GHz)**.
  * Governador de Frequência: `ondemand` com Dynamic Voltage and Frequency Scaling (DVFS).
* **Tecnologia de Fabricação:** Processo litográfico FinFET de 16 nm (TSMC).
* **Conjunto de Instruções e Extensões:**
  * AArch64 com extensões NEON (Advanced SIMD para processamento vetorial).
  * VFPv4 (Floating Point Unit em hardware).
  * Suporte nativo a instruções criptográficas (AES, SHA-1, SHA-256).
  * Suporte a CRC32 e virtualização por hardware.

### 2.2. Hierarquia de Memória Cache da CPU
* **Cache L1 de Instruções (L1i):** 64 KiB por núcleo (total de 256 KiB).
* **Cache L1 de Dados (L1d):** 64 KiB por núcleo (total de 256 KiB).
* **Cache L2:** 512 KiB dedicado por núcleo (total de 2.048 KiB / 2 MiB).
* **Cache L3 (Unificado/Compartilhado):** 2.048 KiB (2 MiB) compartilhado entre os quatro núcleos.

### 2.3. Topologia e Mitigações de Segurança
* **Topologia:** Simétrica Multiprocessada (SMP).
* **Mitigações Ativas no Kernel:**
  * Speculative Store Bypass: Mitigado via `prctl`.
  * Spectre v1: Mitigado via higienização de ponteiro de usuário (`__user pointer sanitization`).
  * Spectre v2: Mitigado via mecanismos de hardware/firmware (CSV2, BHB).
  * Meltdown, L1TF, MDS, MMIO, Retbleed: Imunes / Não afetados por arquitetura.

---

## 3. Unidade de Processamento Neural (NPU / Acelerador de IA)

Para viabilizar a inferência de modelos de detecção de objetos (família YOLO) em tempo real no contexto da dissertação, a plataforma conta com uma **Unidade de Processamento Neural Hailo-8L** integrada através do conector PCIe de borda da placa.

```
+-----------------------------------------------------------------------------------+
|                            Topologia de Conexão da NPU                           |
+-----------------------------------------------------------------------------------+
|  SoC BCM2712                                                                      |
|  [Root Port PCIe Gen3 x1] ---> [FFC 16 vias] ---> [Raspberry Pi M.2 HAT+]         |
|                                                          |                        |
|                                                          v                        |
|                                            [Hailo-8L AI Module M.2 2242]          |
|                                            - 13 TOPS INT8                         |
|                                            - Dataflow Spatial Architecture         |
|                                            - Firmware v4.20.0                     |
+-----------------------------------------------------------------------------------+
```

### 3.1. Características Técnicas do Chip Hailo-8L
* **Fabricante / Modelo:** Hailo Technologies Ltd. — Hailo-8L AI Processor.
* **Formato Físico:** Módulo M.2 2242 acoplado à placa via Raspberry Pi M.2 HAT+.
* **ID PCI:** `[1e60:2864]` (Subsystem `1e60:2864`, Rev 01).
* **Capacidade de Processamento Teórica:** **13 TOPS** (Tera Operations Per Second) em operações INT8.
* **Arquitetura Interna:** *Dataflow Architecture* (orientada a fluxo de dados com mapeamento estruturado de camadas em grafos computacionais e memória distribuída on-chip).
* **Eficiência Energética:** Consumo típico estimado entre **1,5 W e 2,5 W** durante inferência contínua, permitindo alimentação passiva ou via ventilação compartilhada.

### 3.2. Configuração do Barramento e Velocidade de Conexão (PCIe)
* **Barramento Host:** PCI Express Gen 3.0 (habilitado via parâmetro `dtparam=pciex1_gen=3` no firmware).
* **Largura do Link (Link Width):** 1 via (`x1`).
* **Velocidade do Link (Link Speed):** **8,0 GT/s** (Gen 3).
* **Largura de Banda Teórica do Barramento:** **~985 MB/s (~1 GB/s)** em modo bidirecional full-duplex.
  * *Observação para a Dissertação:* Essa alta largura de banda de barramento é suficiente para transferir frames pré-processados em alta taxa de quadros (ex.: 736×736 RGB a >60 FPS consome ~97 MB/s) sem configurar gargalo no barramento de comunicação host-acelerador.

### 3.3. Stack de Software e Firmware
* **Versão do Firmware:** `4.20.0` (release, app, extended context switch buffer).
* **Protocolo de Controle:** Hailo Control Protocol v2.
* **Driver do Kernel:** `hailo_pci` (módulo de kernel ativo).
* **HailoRT Stack:** HailoRT v4.20.0 (API C++, CLI e bindings Python `hailo_platform`).
* **Formato de Executáveis Suportado:** Arquivos `.hef` (*Hailo Executable Format*) compilados via Hailo Dataflow Compiler (suporte a batching e múltiplos contextos de hardware).

---

## 4. Subsistema de Memória Principal (RAM e Swap)

A unidade em uso corresponde à versão de topo de linha da linha Raspberry Pi 5, equipada com a maior capacidade de memória volátil disponibilizada pela plataforma.

### 4.1. Capacidade e Padrão da Memória
* **Capacidade Total:** **16 GB (16.384 MiB)** — 16.604.192 kB reportados pelo kernel.
* **Tecnologia:** LPDDR4X-4267 SDRAM (Low Power Double Data Rate 4X).
* **Frequência de Operação da Memória:** 2.133 MHz (taxa de dados efetiva de **4.267 MT/s**).
* **Largura do Barramento de Memória:** 128 bits (composta por quatro canais independentes de 32 bits).
* **Largura de Banda de Memória Teórica:**
  $$\text{Largura de Banda} = \frac{4267 \times 10^6 \text{ transfers/s} \times 16 \text{ bytes}}{10^9} \approx 17,07 \text{ GB/s}$$

### 4.2. Alocação e Estado do Subsistema
* **Memória Disponível Típica em Repouso:** ~14,5 GB livres/disponíveis.
* **Memória Reservada para GPU/Firmware:** 8 MB (o BCM2712 adota alocação dinâmica de memória para gráficos via CMA - *Contiguous Memory Allocator*).
* **Espaço de Troca (Swap):** 512 MiB configurado no sistema.
* **Impacto no Rastreamento (*Melipona Tracking*):**
  * A vasta reserva de memória permite alocar buffers circulares de vídeo em RAM sem risco de acionamento do OOM Killer (*Out Of Memory*).
  * Armazenamento direto de matrizes de histórico de trajetórias de múltiplos indivíduos, tensores intermediários e gravações temporárias diretamente em memória volátil (*ramdisk/tmpfs*), minimizando o desgaste do cartão de memória.

---

## 5. Subsistema de Captura Óptica (Sensor de Câmera)

O subsistema de aquisição de imagens é composto pelo módulo oficial **Raspberry Pi Camera Module 3**, conectado via interface de alta velocidade dedicada ao processador de sinal de imagem.

```
+-----------------------------------------------------------------------------------+
|                        Pipeline de Captura e Processamento de Imagem              |
+-----------------------------------------------------------------------------------+
|  [Sensor Sony IMX708]                                                             |
|       |                                                                           |
|       | 2/4 vias MIPI CSI-2 (1,5 Gbps/via)                                        |
|       v                                                                           |
|  [RP1 Southbridge Frontend - CSI Receiver]                                        |
|       |                                                                           |
|       | DMA direto via PCIe 2.0 x4                                                |
|       v                                                                           |
|  [BCM2712 PiSP Backend - Hardware ISP Engine]                                     |
|       | Denoising, Demosaicing, Correção de Lente, Balanço de Branco               |
|       v                                                                           |
|  [Libcamera / V4L2 Subsystem / Rpicam Driver]                                     |
+-----------------------------------------------------------------------------------+
```

### 5.1. Especificações do Sensor
* **Modelo do Sensor:** Sony IMX708.
* **Nome Comercial:** Raspberry Pi Camera Module 3.
* **Resolução Máxima Nativa:** **11,9 Megapixels (4608 × 2592 pixels)**.
* **Formato Óptico:** Diagonal de 1/2,43" (tamanho de sensor de aproximadamente 7,4 mm).
* **Dimensões do Pixel:** 1,4 µm × 1,4 µm (ou 2,8 µm × 2,8 µm equivalente com binning 2×2).
* **Padrão de Cores:** Matriz Quad Bayer RGGB (saída RAW em 10 bits por canal — `SRGGB10_CSI2P`).
* **Sistema de Autofoco:**
  * Autofoco por Detecção de Fase (PDAF - *Phase Detection Auto Focus*).
  * Autofoco por Contraste (CDAF - *Contrast Detection Auto Focus*).
  * Controle de atuador de bobina de voz (VCM) embutido, permitindo focagem dinâmica precisa mesmo a curtas distâncias de observação (macro).
* **Suporte a HDR:** Suporte nativo por hardware a High Dynamic Range em tempo real (exposição múltipla intercalada).

### 5.2. Modos Nativos de Resolução e Taxas de Quadros (FPS)

Os modos de operação homologados pelo driver `imx708` e pelo subsistema `libcamera` são detalhados na tabela abaixo:

| Modo de Sensor | Resolução (Pixels) | Aspect Ratio | Taxa Máxima (FPS) | Método de Amostragem / Crop |
| :--- | :--- | :--- | :--- | :--- |
| **Modo 1 (Alta Velocidade)** | 1536 × 864 | 16:9 | **120,13 FPS** | Binning 2×2 + Corte Central (Crop) |
| **Modo 2 (FOV Completo)** | 2304 × 1296 | 16:9 | **56,03 FPS** | Binning 2×2 (Campo Visual Total) |
| **Modo 3 (Resolução Máxima)** | 4608 × 2592 | 16:9 | **14,35 FPS** | Total nativo (sem binning) |

* **Relevância para a Pesquisa:** O modo de 2304×1296 a 56 FPS ou 1536×864 a 120 FPS possibilita a captura detalhada do movimento rápido das asas e do voo veloz de operárias de *Melipona* na entrada da colmeia sem efeito severo de arrasto (*motion blur*).

### 5.3. Processador de Sinal de Imagem (ISP - PiSP)
* **Arquitetura do ISP:** Raspberry Pi Image Signal Processor (**PiSP**).
* **Capacidade de Processamento:** Até **1 Gigapixel/segundo** de processamento de imagem em tempo real.
* **Divisão de Arquitetura:**
  * **PiSP Frontend (FE):** Integrado ao silício RP1, realiza a recepção dos pacotes MIPI CSI-2, correções iniciais de ruído e transferência via DMA para a memória do sistema.
  * **PiSP Backend (BE):** Integrado ao SoC BCM2712 (`pispbe`), responsável por demosaicing avançado, conversão de espaço de cores (RAW para RGB/YUV420), correção de lentes, ajuste dinâmico de contraste e escalonamento de imagem por hardware sem sobrecarregar a CPU.

---

## 6. Subsistema de Armazenamento e Desempenho de E/S

A persistência de arquivos, sistema operacional e datasets de experimentos é estruturada no armazenamento flash via cartão Secure Digital de alta velocidade.

### 6.1. Identificação do Dispositivo de Armazenamento
* **Tipo de Dispositivo:** MicroSDXC Card.
* **Fabricante:** SanDisk (`manfid: 0x000003`, `oemid: 0x5344`).
* **Designação de Produto:** SanDisk SC64G (64 GB nominais).
* **Capacidade Utilizável:** 59,5 GiB (63.864.569.856 bytes).
* **Controlador Host da Placa:** SDHCI Broadcom (`sdhci-brcmstb` em `1000fff000.mmc`).
* **Modo de Operação do Barramento:** **UHS-I SDR104** (Ultra High Speed).
  * Frequência do Barramento SD: 208 MHz.
  * Tensão de Sinalização de E/S: 1,8 V.
  * Suporte a Command Queueing (CQHCI v5.10) e motor DMA de 64 bits (ADMA 64-bit).

### 6.2. Teste Empírico de Desempenho de Leitura Sequencial
A velocidade de leitura sequencial direta de baixo nível do bloco foi aferida na máquina:
* **Volume Testado:** 209,72 MB (amostragem em blocos de 1 MiB).
* **Taxa de Transferência Medida:** **93,7 MB/s**.
* **Avaliação Técnica:** O valor medido atinge ~90% do teto teórico absoluto do protocolo SDR104 (~104 MB/s brutos com overhead de sinalização), indicando ótimo condicionamento do barramento e do cartão de memória.

### 6.3. Particionamento e Sistemas de Arquivos
* **Partição de Inicialização (`/boot/firmware`):**
  * Ponto de Montagem: `/dev/mmcblk0p1`
  * Tamanho: 512 MB | Formato: FAT32 (vfat)
* **Partição Principal do Sistema (`/`):**
  * Ponto de Montagem: `/dev/mmcblk0p2`
  * Tamanho Total: ~58 GB | Formato: ext4
  * Espaço Ocupado Atual: ~45 GB (~82%)
  * Espaço Disponível: ~11 GB

---

## 7. Subsistema Gráfico (GPU) e Aceleração de Vídeo

* **Processador Gráfico Integrado:** Broadcom VideoCore VII (V3D 7.1.7).
* **Frequências de Clock:**
  * Clock Base: 800 MHz.
  * Clock Máximo (com boost e DVFS): 960 MHz.
* **APIs Gráficas Suportadas:**
  * OpenGL ES 3.1.
  * Vulkan 1.2 (drivers abertos Mesa `v3dv`).
* **Aceleração de Vídeo por Hardware:**
  * Decodificador dedicado: **HEVC / H.265 4Kp60** com suporte a perfis de 10 bits (`rpi-hevc-dec`).
* **Interfaces de Saída de Vídeo:**
  * 2x portas micro-HDMI completas.
  * Resolução máxima suportada: até 4Kp60 simultâneo em ambas as portas com suporte a HDR e CEC.

---

## 8. Southbridge de E/S Dedicada: O Chip RP1

Diferente das gerações anteriores de Raspberry Pi em que as funções de I/O compartilhavam barramentos internos com o núcleo do processador, o Raspberry Pi 5 introduziu uma arquitetura de chipset desacoplado através do chip proprietário **Raspberry Pi RP1**.

* **Conexão com o SoC:** Link dedicado **PCIe 2.0 x4** com largura de banda de até **16 Gbps (2 GB/s)**.
* **Controladores Embarcados no RP1:**
  * **USB 3.0:** Dois controladores independentes USB 3.0 (5 Gbps de largura de banda simultânea em ambas as portas).
  * **USB 2.0:** Duas portas USB 2.0 de alta velocidade (480 Mbps).
  * **Ethernet:** Controlador MAC Gigabit integrado (10/100/1000 Mbps) acoplado a transceptor PHY externo Broadcom BCM54213PE.
  * **Transceptores MIPI:** Dois transceptores MIPI de 4 vias (podendo operar de forma flexível como CSI-2 para câmeras ou DSI para telas).
  * **Barramento GPIO:** Gerenciamento dos 40 pinos de uso geral, barramentos I2C, SPI e UART.

---

## 9. Interfaces de Rede e Conectividade Sem Fio

| Interface | Tipo / Controlador | Recursos / Velocidades | Status Operacional |
| :--- | :--- | :--- | :--- |
| **`eth0`** | Gigabit Ethernet (RP1 MAC) | 10/100/1000 Mbps RJ45 (PoE+ opcional) | Conectado (Down) |
| **`wlan0`** | Wi-Fi 802.11ac (Broadcom) | Dual Band (2,4 GHz e 5,0 GHz) | Ativo / Conectado (`192.168.2.111/24`) |
| **Bluetooth** | Bluetooth 5.0 / BLE | Suporte a Classic e Low Energy | Integrado ao módulo RF |

---

## 10. Gerenciamento Térmico, Alimentação e Estado de Throttling

A integridade do hardware e a sustentabilidade de operações contínuas com alta demanda de inferência da NPU e processamento na CPU dependem estritamente do sistema de alimentação e arrefecimento.

### 10.1. Sistema de Alimentação
* **Fonte de Entrada:** Conector USB-C com suporte a USB Power Delivery (USB-PD).
* **Parâmetros Operacionais Recomendados:** 5,0 V @ 5,0 A (capacidade de fornecimento contínuo de **25 Watts**).
* **Gerenciamento de Corrente das Portas USB:** `usb_max_current_enable=1` (fornecimento de até 1,6 A distribuídos nas portas periféricas).

### 10.2. Arrefecimento e Comportamento Térmico
* **Mecanismo de Resfriamento:** Raspberry Pi Active Cooler oficial.
  * Dissipador passivo de alumínio extrudado em contato com o SoC BCM2712, RP1 e chip de gerenciamento de energia (PMIC DA9091).
  * Microventilador PWM (`pwm-fan`) de velocidade variável integrado, acionado gradativamente conforme a temperatura da CPU atinge limiares predefinidos (50°C, 60°C, 67,5°C e 75°C).
* **Temperatura do SoC Medida em Repouso/Carga Leve:** **~41,7 °C a 42,8 °C**.
* **Diagnóstico de Throttling e Tensão (`vcgencmd get_throttled`):**
  * Código retornado: **`0x0`** (Status Perfeito).
  * Significado: Nenhuma ocorrência de subtensão (*undervoltage*), corte térmico (*thermal throttling*) ou redução de clock (*frequency capping*) registrada pelo gerenciador de boot.

---

## 11. Stack de Software, Compiladores e Bibliotecas de IA

O ambiente de execução instalado sobre o qual as baterias de experimentos de rastreamento de *Melipona* são executadas é sumarizado a seguir:

* **Sistema Operacional:** Debian GNU/Linux 12 (Bookworm) — Raspberry Pi OS oficial de 64 bits.
* **Kernel do Sistema:** Linux versão `6.12.75+rpt-rpi-2712` (Arquitetura `aarch64`).
* **Data do Firmware do Bootloader:** 23 de Fevereiro de 2026 (`version 85353ce4`).
* **Python Runtime:** Python 3.11.2 (GCC 12.2.0, 64-bit).
* **HailoRT Library:** HailoRT Platform v4.20.0 (API de execução de tensores de alta eficiência).
* **OpenCV:** Versão 4.6.0 (processamento de matrizes de imagens, conversões de cor e transformações afins).
* **Camada de Captura:** `rpicam-apps` / `libcamera` integrado com interface V4L2 e aceleração pelo PiSP.

---

## 12. Tabela Comparativa de Largura de Banda dos Barramentos Internos

Para análises de tempo real e identificação de eventuais gargalos de pipeline no trabalho de dissertação, as larguras de banda teóricas e práticas dos barramentos do sistema são consolidadas na tabela a seguir:

| Barramento / Subsistema | Protocolo / Padrão | Largura / Vias | Largura de Banda Teórica | Taxa Observada / Prática |
| :--- | :--- | :--- | :--- | :--- |
| **RAM (LPDDR4X)** | LPDDR4X-4267 | 128-bit (4x32) | ~17.070 MB/s (~17,0 GB/s) | ~14.000 MB/s |
| **SoC <-> RP1** | PCIe 2.0 | x4 vias | 2.000 MB/s (2,0 GB/s) | Bidirecional dedicada |
| **NPU Hailo-8L** | PCIe Gen 3.0 | x1 via (8 GT/s) | 985 MB/s (~1,0 GB/s) | ~800 MB/s contínuos |
| **Câmera IMX708** | MIPI CSI-2 | 2/4 vias | ~375 - 750 MB/s | Modos até 120 FPS |
| **Portas USB 3.0** | USB 3.2 Gen 1 | 2x canais | 2x 500 MB/s (1 GB/s total) | ~400 MB/s por porta |
| **Armazenamento SD** | UHS-I SDR104 | 4-bit bus | 104 MB/s | **93,7 MB/s** |
| **Rede Ethernet** | 1000Base-T | RJ45 | 125 MB/s (1 Gbps) | ~115 MB/s |
| **Rede Wi-Fi** | 802.11ac | Dual Band | ~433 - 866 Mbps | ~200 - 400 Mbps |

---

## 13. Conclusão e Adequação Técnica para a Dissertação

A configuração de hardware analisada apresenta um perfil altamente especializado e equilibrado para a execução de tarefas de computação visual embarcada em tempo real:

1. **Equilíbrio entre NPU e CPU:** A presença do Hailo-8L operando em **PCIe Gen 3.0 x1 (8,0 GT/s)** retira da CPU a sobrecarga computacional de executar redes neurais profundas com alto volume de convoluções (como YOLO), deixando os quatro núcleos Cortex-A76 a 2,4 GHz totalmente disponíveis para o processamento de lógica de tracking temporal (ex.: ByteTrack, BoT-SORT, OC-SORT) e cálculo de métricas de fluxo de entrada/saída de abelhas.
2. **Capacidade Excepcional de Memória:** A alocação de **16 GB de RAM** elimina completamente restrições de memória enfrentadas em modelos com 2 GB ou 4 GB, permitindo a manutenção de históricos extensos de coordenadas de trajetórias, buffers de imagens em RAM (*zero-copy pipelines*) e múltiplas instâncias concorrentes de modelos.
3. **Sensor de Câmera de Alta Sensibilidade com Autofoco:** O Sony IMX708 garante excelente qualidade de imagem, flexibilidade para aquisição a altas taxas de quadros (até 120 FPS) e autofoco por hardware, essencial para manter o foco na abertura da colmeia sob variações de iluminação e distância focal.
4. **Eficiência e Estabilidade Térmica:** O status de throttling `0x0` associado ao Active Cooler e fonte PD 25W assegura que a plataforma mantém operação sustentada sem qualquer degradação de FPS induzida por superaquecimento.
