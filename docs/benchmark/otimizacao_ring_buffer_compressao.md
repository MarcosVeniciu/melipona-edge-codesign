# Otimização do Ring Buffer A: Compressão de Frames & Decodificação por Hardware

## 1. Visão Geral

No pipeline de benchmark do rastreador, o **Ring Buffer A** atua como uma fila circular em memória compartilhada entre o nó **Produtor** (simulador de câmera) e o nó **Slicer** (fatiador SAHI).

Originalmente, os frames eram armazenados no Ring Buffer A como matrizes NumPy brutas não compactadas (`uint8` BGR 1280x720x3). 
Para um cenário de 1186 slots (visando absorver variações de latência), o consumo de RAM bruta do Ring Buffer A atingia **~3.127 MB (3,05 GB)**.

A otimização de **Ring Buffer A Compactado** reduz a pegada de memória em até **95%**, armazenando frames codificados em formato **JPEG** (ou payloads compactados H.264/HEVC), permitindo alocar milhares de slots na memória compartilhada com um consumo inferior a **150-200 MB**.

---

## 2. Seleção Automática de Aceleração por Hardware

O pipeline seleciona automaticamente o mecanismo de compressão/decodificação ideal com base na plataforma detectada e no arquivo de configuração:

```
                      [ Autodetecção de Plataforma ]
                                    │
           ┌────────────────────────┴────────────────────────┐
           ▼                                                 ▼
   [ NVIDIA GPU Detectada / ]                       [ ARM / Raspberry Pi ]
   [   cenarios_gpu.yaml    ]                       [ cenarios_raspberry.yaml ]
           │                                                 │
           ▼                                                 ▼
[ PyTurboJPEG (AVX2/CUDA) / NVDEC ]             [ PyTurboJPEG (ARM NEON) / V4L2 M2M ]
           │                                                 │
           └────────────────────────┬────────────────────────┘
                                    ▼
                         [ Fallback: OpenCV CPU ]
```

### Regras de Resolução:
1. **NVIDIA / GPU (PC de Alto Desempenho):**
   - Usa `PyTurboJPEG` (acelerado por instruções AVX2/CUDA) ou `NVDEC` para decodificar frames no Slicer em **~0.8 a 1.5 ms**.
2. **Raspberry Pi 4 / 5 (NPU Hailo-8 / Hailo-8L):**
   - Usa `PyTurboJPEG` (otimizado com vetores **ARM NEON** no Cortex-A76) ou decodificador por hardware **V4L2 M2M** (Video for Linux 2 Memory-to-Memory) em **~1.5 a 2.5 ms**.
3. **Fallback Automático:**
   - Se nenhuma biblioteca nativa de aceleração estiver disponível, utiliza OpenCV (`cv2.imencode` / `cv2.imdecode`) de forma transparente.

---

## 3. Análise Detalhada dos Trade-offs

| Métrica | Ring Buffer A Bruto (Uncompressed) | Ring Buffer A Compactado (Compressed JPEG) |
| :--- | :--- | :--- |
| **Tamanho por Frame (720p)** | 2,70 MB (2764 KB) | ~80 KB a 150 KB |
| **Memória RAM (1186 slots)** | **~3.127 MB (3,05 GB)** 🔴 | **~120 MB a 180 MB** 🟢 (~95% de economia) |
| **Uso de CPU / GPU** | Mínimo (apenas cópia de memória) 🟢 | Baixo/Médio (overhead de encode/decode) 🟡 |
| **Overhead de Latência por Frame** | 0 ms | **~1.0 a 2.5 ms** (com aceleração) 🟡 |
| **Capacidade de Backpressure** | Alta (limitada pela RAM) | Altíssima (milhares de quadros em pouca RAM) 🟢 |

### Quando usar cada abordagem?

* **Usar Modo Compactado (`ring_buffer_compress: true` - Recomendado):**
  - Ambientes com memória RAM limitada (Raspberry Pi com 4GB/8GB RAM, computadores com pouca memória).
  - Testes com taxas de quadros altas (120 FPS+) onde é necessário armazenar um histórico longo de quadros na RAM para absorver surtos de inferência sem estourar o limite de memória do sistema.

* **Usar Modo Bruto (`ring_buffer_compress: false`):**
  - Servidores e workstations com grande quantidade de RAM sobressalente (32GB+ RAM).
  - Situações onde cada fração de milissegundo de CPU é crítica e o consumo de memória RAM não é uma restrição.

---

## 4. Estrutura do Arquivo de Configuração YAML

No arquivo de configuração do cenário (`cenarios_gpu.yaml` ou `cenarios_raspberry.yaml`), a compressão pode ser configurada da seguinte forma:

```yaml
cenarios:
  - nome: GPU_120FPS_SemRestricoes
    frame_rate: 120
    ram_limite_mb: 16384
    ring_buffer_ram_pct: 0.70
    ring_buffer_compress: true     # Habilita compressão de quadros (default: true)
    compress_quality: 90           # Qualidade JPEG (1 a 100, default: 90)
    decoder_backend: auto          # 'auto', 'nvidia', 'raspberry', ou 'opencv'
```
