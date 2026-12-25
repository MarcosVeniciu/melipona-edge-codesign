# Relatório Técnico: Plano de Otimizações de Alto Desempenho e Arquitetura de Execução na GPU (vs NPU Hailo-8L)

**Projeto:** Monitoramento e Rastreamento Biológico Automatizado da Abelha Capixaba (*Melipona capixaba*)  
**Autor:** Marcos Venícius (com suporte Antigravity AI)  
**Data:** 12 de Outubro de 2026  
**Ambiente de Execução:** Workstation Desktop (NVIDIA RTX / CUDA / Tensor Cores / PCIe Gen 4.0 x16) vs Raspberry Pi 5 + Hailo-8L (13 TOPS / PCIe Gen 3.0 x1)  
**Branch Ativa:** `feature/execucao-baterias-hef`  
**Diretório Oficial:** `disertacao/otimizacoes_gpu`  

---

## 1. Visão Geral: O Paradigma de Execução NPU vs. GPU

Na computação de borda embarcada com a NPU **Hailo-8L**, o acelerador é conectado ao Raspberry Pi 5 via uma única pista PCIe Gen 3.0 ($1\text{ GB/s}$) e depende fortemente do processador central ARM Cortex-A76 para ingestão e decodificação. Por essa razão, foi necessário estruturar intervenções manuais em nível de software (como *Early Masking SIMD* e *pre-resizing* em RAM) para que a CPU não limitasse a vazão da NPU.

Por outro lado, no ecossistema de **GPU** (NVIDIA CUDA / PyTorch / Ultralytics / TensorRT), a arquitetura é intrinsecamente orientada a **paralelismo massivo de dados (SIMT)** em um barramento de altíssima largura de banda (PCIe Gen 4.0/5.0 x16, $32\text{ a }64\text{ GB/s}$). Portanto, as otimizações na GPU atacam outros pontos e se apoiam em primitivas nativas de baixo nível compiladas diretamente para o hardware.

---

## 2. 📊 Resumo Comparativo Direto: NPU Hailo-8L vs. GPU (CUDA)

| Dimensão de Otimização | Estratégia na NPU Hailo-8L | Estratégia Equivalente na GPU (CUDA) | Componente / Implementação no Código | Status no Repositório |
| :--- | :--- | :--- | :--- | :---: |
| **1. Desacoplamento de I/O (Produtor-Consumidor)** | Fila contígua em RAM (`FrameMemoryQueue`) e *Double Buffering* manual via thread (`prefetch_worker`). | `torch.utils.data.DataLoader` com processos paralelos de pré-busca (`num_workers=2`) e memória travada (`pin_memory=True`). | [src/mota_eval/src_mota/inference.py](file:///home/marcos.veniciu/melipona-tracking/src/mota_eval/src_mota/inference.py#L27-L33) | 🟢 **Implementado** |
| **2. Redimensionamento de Imagens** | `cv2.resize` executado previamente na montagem da fila ou dentro do thread background do prefetch. | Fatiamento SAHI, padding e conformação de resolução executados pelos processos *workers* do `DataLoader` em segundo plano. | [src/mota_eval/src_mota/dataset.py](file:///home/marcos.veniciu/melipona-tracking/src/mota_eval/src_mota/dataset.py#L141-L151) | 🟢 **Implementado** |
| **3. Pós-Processamento e NMS** | **CPU ARM:** *Early Masking SIMD* vetorizado (descarte de >98% das âncoras) seguido de `cv2.dnn.NMSBoxes` em C++ com ARM NEON. | **GPU VRAM:** Kernels nativos CUDA massivamente paralelos (`torchvision.ops.nms` / Ultralytics CUDA C++). | [src/mota_eval/src_mota/inference.py](file:///home/marcos.veniciu/melipona-tracking/src/mota_eval/src_mota/inference.py#L51) | 🟢 **Implementado (Nativo)** |
| **4. Largura de Banda de Barramento** | Forçamento de link PCIe Gen 3.0 x1 (8 GT/s $\approx 1.000\text{ MB/s}$) via `HailoStreamInterface.PCIe` no Raspberry Pi 5. | Barramento de placa-mãe nativo PCIe Gen 4.0/5.0 x16 ($32\text{ a }64\text{ GB/s}$) com DMA assíncrono direto Host $\to$ Device. | Hardware Host / Workstation | 🟢 **Nativo de Hardware** |
| **5. Formato de Tensores e Precisão** | Inteiros `FormatType.UINT8` contíguos $[0, 255]$ direto no DMA (quantização de entrada no silício da NPU). | Ponto flutuante **FP16 (Half Precision)** e quantização **INT8 via TensorRT**, operando nos **Tensor Cores**. | [cenarios_gpu.yaml](file:///home/marcos.veniciu/melipona-tracking/cenarios_gpu.yaml#L23) | 🟢 **Implementado (.engine / FP16)** |
| **6. Medição Estrita de Hardware** | Temporizador cercado estritamente em torno da chamada de driver `pipeline.infer(...)` descontando overhead de I/O. | `torch.cuda.synchronize()` antes e após `model.predict(...)` com `time.perf_counter()`, isolando o tempo puro de GPU. | [src/mota_eval/src_mota/inference.py](file:///home/marcos.veniciu/melipona-tracking/src/mota_eval/src_mota/inference.py#L46-L56) | 🟢 **Implementado** |

---

## 3. As 5 Otimizações Arquiteturais Específicas da GPU

### 1. Pós-Processamento e NMS Massivamente Paralelo na VRAM (CUDA C++)
* **Gargalo Mitigado:** Custo de decodificação de 8.464 âncoras na CPU e overhead de serialização de memória.
* **Implementação na GPU:**
  Ao contrário do modelo compilado `.hef` que expõe tensores brutos para a CPU, o modelo YOLO na GPU executa o pós-processamento diretamente na VRAM:
  1. A decodificação de caixas e classes é computada por centenas de threads CUDA rodando simultaneamente.
  2. O algoritmo de *Non-Maximum Suppression* (NMS) utiliza o kernel compilado `torchvision.ops.nms` (ou a implementação nativa CUDA da Ultralytics), que calcula matrizes de IoU e supressão de caixas sem nunca transferir os tensores intermediários para a CPU.
  3. O tempo de NMS na GPU é tipicamente inferior a **$0.15\text{ ms}$**, tornando desnecessária a aplicação de filtros manuais na CPU como o Early Masking.

### 2. Pipeline Assíncrono com Multiprocessing e Pinned Memory (`pin_memory=True`)
* **Gargalo Mitigado:** Latência de I/O de disco e cópia bloqueante de memória Host $\to$ Device.
* **Implementação no Código (`src/mota_eval/src_mota/inference.py`):**
  ```python
  data_loader = DataLoader(
      dataset,
      batch_size=batch_size,
      shuffle=False,
      num_workers=0 if "cpu" in device_str.lower() else 2,
      pin_memory=True if "cuda" in device_str else False,
  )
  ```
  1. **`num_workers=2`:** Cria processos bifurcados (*forked worker processes*) que executam a leitura de frames e recorte SAHI em paralelo em núcleos independentes da CPU enquanto a GPU computa o lote corrente.
  2. **`pin_memory=True`:** Força a alocação dos tensores em memória física bloqueada (*page-locked/pinned host memory*). Isso habilita transferências DMA assíncronas de altíssima velocidade direto para a memória de vídeo da GPU (`cudaMemcpyAsync`), sem precisar passar pelo buffer do kernel do sistema operacional.

### 3. Fatiamento SAHI e Redimensionamento Antecipado em Background Workers
* **Gargalo Mitigado:** Carga computacional morta de `cv2.resize` e fatiamento síncrono.
* **Implementação no Código (`src/mota_eval/src_mota/dataset.py`):**
  * Toda a trigonometria de fatias SAHI, recorte BGR, padding com dimensões compatíveis com stride 32 (ex: $736 \times 736$) e conversão para tensor CHW normalizado é realizada no método `__getitem__`.
  * Como esse método é invocado exclusivamente dentro dos processos *workers* do `DataLoader`, a GPU recebe tensores já conformados e normalizados, prontos para execução imediata.

### 4. Precisão Mista e Aceleração por Tensor Cores (FP16 / Half Precision)
* **Gargalo Mitigado:** Gargalo de largura de banda de memória de vídeo e throughput de operações FP32 tradicionais.
* **Mecanismo:**
  * Modelos YOLO executados em GPUs modernas (NVIDIA Volta, Turing, Ampere, Ada Lovelace e Blackwell) tiram proveito dos **Tensor Cores**, unidades especializadas em multiplicação e acumulação de matrizes de alta densidade ($4 \times 4$ e $16 \times 16$).
  * A execução em **FP16** corta o consumo de VRAM pela metade e dobra a taxa de FLOPS teórica em comparação com FP32, permitindo lotes maiores (ex: `batch_size: 128` em [cenarios_gpu.yaml](file:///home/marcos.veniciu/melipona-tracking/cenarios_gpu.yaml#L14)).

### 5. Compilação e Otimização Extrema via NVIDIA TensorRT (`.engine` INT8/FP16)
* **Gargalo Mitigado:** Overhead do runtime interpretado do PyTorch e grafo de computação não otimizado.
* **Mapeamento no Repositório (`cenarios_gpu.yaml`):**
  ```yaml
  model_path: "Modelos/dataset_v15/yolo26n/treino_normal/2026-07-18-H12-M59/weights/engine_models/best_int8.engine"
  ```
  * O ecossistema suporta modelos exportados para o formato **TensorRT (`.engine`)**, que aplicam:
    1. **Fusão de Camadas (*Kernel Fusion*):** Camadas de Convolução, Batch Normalization e Ativação (SiLU) são fundidas em um único kernel de execução CUDA.
    2. **Eliminação de Operações Redundantes:** Poda nós estáticos do grafo de computação.
    3. **Quantização INT8 Calibrada:** Mapeia pesos e ativações para 8 bits inteiros, atingindo o ápice de throughput de silício suportado pela GPU.

---

## 4. Medição Estrita e Isolamento de Throughput na GPU

Para que as comparações de FPS entre a NPU Hailo-8L e a GPU sejam cientificamente válidas, ambas as implementações adotam a mesma metodologia de cronometragem estrita:

* **Na NPU:** O tempo é aferido exclusivamente durante a chamada de DMA `pipeline.infer(...)`.
* **Na GPU:** Como as chamadas CUDA são assíncronas por padrão, o módulo `executar_inferencia_batch_gpu` utiliza barreiras de sincronização explícitas via hardware:
  ```python
  if torch.cuda.is_available() and "cuda" in device_str:
      torch.cuda.synchronize()
  start_gpu = time.perf_counter()

  results = model.predict(images, verbose=False, conf=conf_thresh, device=device_str)

  if torch.cuda.is_available() and "cuda" in device_str:
      torch.cuda.synchronize()
  end_gpu = time.perf_counter()
  tempo_forward_gpu_sec += (end_gpu - start_gpu)
  ```
  Isso garante que **apenas o tempo de silício da GPU** seja contabilizado, eliminando tempos de leitura de disco ou serialização em CPU.

---

## 5. 🚀 Recomendações e Oportunidades de Otimização Adicionais para a GPU

Embora o pipeline de GPU já conte com aceleração de alto nível, identificam-se duas intervenções simples que podem elevar ainda mais o desempenho nos testes em lote:

1. **Ativação Explícita de Caching em RAM na Validação (`cache='ram'`):**
   * No script [avaliar_modelo_validacao.py](file:///home/marcos.veniciu/melipona-tracking/src/inferencia/avaliar_modelo_validacao.py#L156-L164), incluir o parâmetro `cache='ram'` na chamada de `model.val(...)`. Isso replica na GPU o mesmo comportamento que aplicamos na NPU (`dados_validacao` 100% residente na memória RAM), eliminando qualquer latência residual do disco em baterias longas de teste.
2. **Flag Explícita `half=True` em Inferências `.pt`:**
   * No método `model.predict(...)` de [inference.py](file:///home/marcos.veniciu/melipona-tracking/src/mota_eval/src_mota/inference.py#L51), parametrizar `half=True` quando `device_str` for CUDA, assegurando que o modelo PyTorch use integralmente os Tensor Cores mesmo se os pesos originais estiverem salvos em FP32.
