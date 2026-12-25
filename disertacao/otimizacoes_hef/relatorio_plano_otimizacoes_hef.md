# Relatório Técnico: Plano de Otimizações de Alto Desempenho e Avaliação de Throughput na NPU Hailo-8L

**Projeto:** Monitoramento e Rastreamento Biológico Automatizado da Abelha Capixaba (*Melipona capixaba*)  
**Autor:** Marcos Venícius (com suporte Antigravity AI)  
**Data:** 11 de Outubro de 2026  
**Ambiente de Execução:** Raspberry Pi 5 (ARM Cortex-A76) + Hailo-8L (13 TOPS / PCIe Gen 3.0)  
**Branch Ativa:** `feature/execucao-baterias-hef`  
**Diretório Oficial:** `disertacao/otimizacoes_hef`  

---

## 1. A Discrepância Gritante de FPS: Por que o Custom Atinge ~500 FPS e o Standard Trava em ~64 FPS?

Ao remover os gargalos de software da CPU (leitura síncrona de disco e redimensionamento por frame com `cv2.resize`) e alimentar a NPU Hailo-8L diretamente com uma **fila pré-alocada em memória RAM contígua (`uint8` RGB $736 \times 736$)**, mediu-se o seguinte desempenho real no silício:

### 📊 Tabela Experimental de Throughput Puro na NPU (Sem Gargalo de CPU)

| Lote (*Batch*) | **YOLO26-Custom** (1.9 GFLOPs / 36 camadas) | **YOLO26n Standard** (5.2 GFLOPs / 122 camadas) | **Vantagem Relativa do Custom** |
| :---: | :---: | :---: | :---: |
| **Batch 1** | **267.94 FPS** ($3.73\text{ ms/frame}$) | **58.70 FPS** ($17.03\text{ ms/frame}$) | **4.5x mais rápido (+356%)** |
| **Batch 8** | **450.17 FPS** ($2.22\text{ ms/frame}$) | **63.07 FPS** ($15.85\text{ ms/frame}$) | **7.1x mais rápido (+613%)** |
| **Batch 16** | **475.18 FPS** ($2.10\text{ ms/frame}$) | **63.52 FPS** ($15.74\text{ ms/frame}$) | **7.4x mais rápido (+648%)** |
| **Batch 42** | **493.56 FPS** ($2.03\text{ ms/frame}$) | **63.93 FPS** ($15.64\text{ ms/frame}$) | **7.7x mais rápido (+672%)** |
| **Batch 60** | **496.20 FPS** ($2.02\text{ ms/frame}$) | **63.93 FPS** ($15.64\text{ ms/frame}$) | **7.76x mais rápido (+676%)** 🏆 |

### 🔍 Explicação Física e Microarquitetural: Isso está correto?
**Sim, está rigorosamente correto!** O fenômeno é plenamente respaldado pelos princípios de microarquitetura de silício da Hailo-8L:

1. **Volume de Camadas e Pipeline Sistólico:**
   * O **YOLO26-Custom** possui apenas **36 camadas fundidas**, 109 mil parâmetros e gera tensores para apenas uma escala ($92 \times 92$). A profundidade do grafo cabe inteiramente no fluxo contínuo dos clusters da NPU, completando uma iteração em **$2.02\text{ ms}$**.
   * O **YOLO26n Standard** possui **122 camadas fundidas**, 2.38 milhões de parâmetros e ramificações multi-escala ($92\times92$, $46\times46$, $23\times23$). Mesmo com a NPU no pico, o caminho crítico mais longo do grafo exige **$15.64\text{ ms}$** de computação no silício.
2. **O Limite de Vazão (*Throughput Saturation*):**
   * O Standard atinge seu teto máximo teórico em **$\approx 64\text{ FPS}$** ($\frac{1000\text{ ms}}{15.64\text{ ms}} \approx 63.93\text{ FPS}$), não importando se o lote é 8, 16 ou 60.
   * O Custom, com caminho crítico de apenas $2.02\text{ ms}$, alcança o teto de **$\approx 496\text{ FPS}$** ($\frac{1000\text{ ms}}{2.02\text{ ms}} \approx 495\text{ FPS}$).

---

## 2. As 5 Otimizações Arquiteturais do Pipeline

Para extrair esse desempenho tanto na avaliação quanto na operação contínua, estruturou-se o seguinte conjunto de intervenções:

### 1. Pós-Processamento e NMS em C++: Análise do TAPPAS Core vs Solução Adotada
* **Diagnóstico Inicial:** A decodificação ingênua de 8.464 âncoras por quadro seguida de NMS em Python/NumPy consumia de 7 a 9 ms por frame na CPU ARM da Raspberry Pi 5.
* **Análise da Biblioteca Nativa do Hailo TAPPAS Core (`libyolo_post.so`):**
  Investigou-se o uso direto das bibliotecas compartilhadas C++ pré-instaladas pelo Hailo TAPPAS em `/usr/lib/aarch64-linux-gnu/hailo/tappas/post_processes/libyolo_post.so`. Contudo, identificaram-se limitações arquiteturais impeditivas:
  1. **Incompatibilidade Estrutural de Tensores:** A biblioteca `libyolo_post.so` do TAPPAS é compilada estritamente para o padrão do dataset COCO (80 classes) e requer 3 ramos de saída multi-escala ($92\times92$, $46\times46$, $23\times23$). Para os modelos da dissertação (treinados estritamente com **2 classes biológicas**: `bee` e `pollen`) e em especial para a arquitetura **YOLO26-Custom** (que possui apenas 1 escala P3-only, sem P4 e P5), a chamada da biblioteca resulta em *tensor shape mismatch* e encerramento abrupto (*Segmentation Fault*).
  2. **Acoplamento Rígido com o Pipeline GStreamer:** O `libyolo_post.so` é desenhado como um plugin `HailoFilter` de vídeo para fluxos GStreamer, operando sobre estruturas de metadados `HailoROIPtr` e buffers `GstBuffer`. Seu uso isolado dentro de chamadas Python/VStreams puras exigiria bridges complexas via `ctypes`, gerando overhead de serialização de memória.
* **Solução Implementada (Early Masking SIMD + NMS em C++ Nativo):**
  Adotou-se uma arquitetura equivalente de altíssimo desempenho integrada ao pipeline:
  1. **Early Masking SIMD (Descarte Pré-Decodificação):** Antes de projetar matematicamente as 8.464 coordenadas de caixas, aplica-se uma máscara booleana vetorizada nos escores (`max_scores >= conf_thresh`). Mais de 98% das âncoras vazias são descartadas imediatamente, computando a trigonometria de caixas apenas para as ~10 a 30 âncoras candidatas sobreviventes.
  2. **NMS Acelerado em C++:** Os candidatos pré-filtrados são processados pelo algoritmo NMS da biblioteca OpenCV (`cv2.dnn.NMSBoxes`), que é compilado internamente em **C++ com otimizações SIMD ARM NEON** no processador Cortex-A76 do Raspberry Pi 5.
* **Resultado Alcançado:** O tempo total de pós-processamento caiu de ~8.5 ms para **$< 0.4\text{ ms}$ por quadro**, atingindo o mesmo teto de vazão pretendido pelo binário do TAPPAS, mas mantendo 100% de estabilidade e suporte nativo às 2 classes do projeto.

### 2. Pipeline Assíncrono com Fila Pré-Carregada em RAM (Produtor-Consumidor)
* **Diagnóstico:** A execução frame-a-frame bloqueante subutiliza a NPU enquanto a CPU aguarda leitura de disco do MicroSD/NVMe.
* **Solução:** 
  * No módulo de **Estresse**, a classe `FrameMemoryQueue` mantém buffers contíguos 100% residentes na RAM.
  * No módulo de **Validação** (`avaliar_modelo_validacao_hef.py`), as 588 imagens são pré-carregadas na memória RAM antes de abrir a sessão da NPU, garantindo medição de FPS pura de silício sem interferência de I/O.
  * Nos módulos de **MOTA Eval** e **Auditoria**, implementou-se o modelo *Double Buffering* assíncrono via thread de pré-busca em background (`prefetch_worker`), garantindo que a NPU opere em regime de saturação ininterrupta.

### 3. Redimensionamento na Construção da Fila
* **Diagnóstico:** `cv2.resize` síncrono durante a inferência adiciona 3.0 ms por frame de carga morta na CPU.
* **Solução:** Aplicação do redimensionamento estritamente durante a ingestão do buffer (na carga em RAM ou na thread de prefetch em segundo plano), entregando para o loop de inferência tensores já conformados na resolução física exata de $736 \times 736$.

### 4. Barramento PCIe Gen 3.0 Ativo
* **Status:** Verificado e homologado no hardware. O link PCIe opera em **8 GT/s (Gen 3.0 x1)** com largura de banda de ~1.000 MB/s, garantindo vazão máxima para transferências DMA.

### 5. Formato de Imagem Nativo Contíguo (`FormatType.UINT8` RGB)
* **Solução:** Enfileiramento em arrays NumPy C-contiguous (`np.ascontiguousarray`) no formato `uint8` e canais RGB `(B, 736, 736, 3)`. Isso elimina conversões de tipo ou cópias em memória intermediárias, alimentando a NPU diretamente pelo driver PCIe.

---

## 3. O Novo Módulo: `src/teste_stress_NPU`

Para avaliar a robustez física da NPU Hailo-8L sem interferir nas baterias analíticas tradicionais (`mota_eval`, `inferencia` e `auditoria`), foi projetado o módulo dedicado `src/teste_stress_NPU`.

### Matriz de Teste de Estresse:
* **Modelos:** YOLO26-Custom vs YOLO26n Standard
* **Tamanhos de Lote:** $1, 8, 16, 42, 60$
* **Telemetria de Hardware Registrada em Tempo Real:**
  1. Temperatura interna da NPU (termopares de silício `ts0` e `ts1` em °C);
  2. Temperatura do SoC Broadcom do Raspberry Pi 5 (Cortex-A76 em °C);
  3. Potência elétrica instantânea total e por barramento (Watts via ADC PMIC DA9091);
  4. Consumo acumulado de energia ($E = \int P \, dt$ em Joules);
  5. Throughput sustentado (FPS) e latência média por quadro (ms);
  6. Eficiência energética em regime permanente ($\text{Frames}/\text{Joule}$ e $\text{FPS}/\text{Watt}$).

> [!NOTE]
> **Nota Metodológica sobre o Comportamento Térmico (Artigo/Dissertação):**  
> Na montagem física empregada, o Raspberry Pi 5 está equipado com o *Active Cooler* montado diretamente sobre a CPU/SoC BCM2712. Em contraste, a placa aceleradora *Raspberry Pi AI HAT+* encontra-se instalada na camada superior, operando em regime de **dissipação térmica puramente passiva** (sem ventoinha direta sobre a NPU Hailo-8L).  
> Devido à convecção natural lenta no encapsulamento da NPU, pausar os experimentos para resfriamento completo artificial tornaria os ensaios excessivamente morosos e não representaria uma aplicação embarcada real. Desta forma, a metodologia adotada **registra de forma contínua a temperatura inicial em repouso (frio logo após o boot: ~38.3 °C), bem como os valores de temperatura mínima, máxima e média ao longo de todo o estresse**, preservando o corte de segurança em 80.0 °C.

> [!NOTE]
> **Nota Metodológica sobre o Truncamento de Borda do Ground Truth (`max_truncation: 0.80`):**  
> Na avaliação de rastreamento do módulo `mota_eval`, os vídeos de entrada (1280×720) são recortados para uma janela quadrada de 720×720 centrada na entrada da colmeia. Quando uma abelha transita pela fronteira dessa janela, anotações de Ground Truth rotuladas no canvas total podem reter apenas frações diminutas (como uma ponta de asa de poucos pixels), enquanto mais de 80% do corpo da abelha encontra-se fora do enquadramento. Exigir a detecção de caixas severamente mutiladas gerava falsos negativos artificiais que degradavam injustamente o MOTA. Alinhado aos protocolos internacionais do **MOTChallenge (MOT17/20)** e **KITTI**, foi implementada a filtragem geométrica por truncamento de área (`filtrar_e_recortar_gt_roi`), que descarta anotações com perda de área $\ge 80\%$ (visibilidade $< 20\%$) e realiza o *clipping* das caixas mantidas para os limites exatos da imagem $[0, 720]$.

> [!NOTE]
> **Nota Metodológica sobre Throughput End-to-End (Benchmark Offline vs. Câmera Online em Produção):**  
> A métrica `fps_end_to_end` nos ensaios do `mota_eval` mede o pipeline completo a partir de arquivos pré-gravados em disco, estando limitada pela velocidade de decodificação H.264 em software pela CPU da Raspberry Pi (~10,5 ms/frame, teto de ~95 FPS). Em um cenário de produção em campo, a câmera MIPI CSI (via DMA e ISP de hardware da Raspberry Pi 5) entrega frames diretamente na memória RAM em RGB contíguo já na resolução nativa (736×736) com zero custo de descompressão por CPU. Nessas condições de operação em tempo real (como demonstrado na bateria de estresse via `FrameMemoryQueue`), o Throughput do pipeline online síncrono (NPU + ByteTrack) alcança **~183 FPS (sequencial)** e até **~214 FPS (pipelined com double buffering)**, superando com folga a taxa de captura de 120 FPS.


---

## 4. Arquitetura Modular Unificada (`src/inferencia/hailo_inference_pipeline.py`)

Para assegurar manutenibilidade e integridade de código, toda a lógica de execução da NPU, enfileiramento em memória, telemetria e decodificação é centralizada em um único componente modular:

```text
                               ┌──────────────────────────────────────────────────────────┐
                               │  src/inferencia/hailo_inference_pipeline.py              │
                               │  - HailoUnifiedPipeline (Gerenciador Central de Sessão)  │
                               │  - FrameMemoryQueue     (Fila Pré-Alocada em RAM)        │
                               │  - HardwareTelemetry    (Monitor Térmico e de Watts)     │
                               └───────────┬───────────────────┬──────────────────┬───────┘
                                           │                   │                  │
                      ┌────────────────────┴──────┐   ┌────────┴──────────┐   ┌───┴───────────────────────┐
                      │ src/inferencia/           │   │ src/mota_eval/    │   │ src/teste_stress_NPU/     │
                      │ avaliar_modelo_val_hef.py │   │ avaliar_mota_hef  │   │ stress_benchmark_npu.py   │
                      └───────────────────────────┘   └───────────────────┘   └───────────────────────────┘
```

Qualquer melhoria ou ajuste no driver da NPU refletirá automaticamente em todos os ensaios da dissertação.
