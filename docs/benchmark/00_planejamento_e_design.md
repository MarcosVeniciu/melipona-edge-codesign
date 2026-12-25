# 📑 Planejamento e Design Arquitetural do Benchmark

Este documento descreve o plano de implementação original, a motivação, as premissas e as decisões de design consolidadas para o benchmark de pipeline de rastreamento do projeto Melipona Tracking.

---

## 🎯 Motivação e Objetivos

O objetivo principal do benchmark é simular e avaliar o desempenho em tempo real do sistema de rastreamento em dois ambientes distintos:
1. **Nuvem / Servidor GPU**: Processar fluxos de vídeos gravados recebendo imagens em alta taxa de quadros (30 a 120 FPS) usando placas GPU dedicadas (CUDA).
2. **Dispositivo de Borda (Raspberry Pi + Hailo)**: Processar o fluxo vindo diretamente da câmera conectada via pipeline fatiado com o acelerador de IA NPU Hailo-8/8L.

### Premissa Fundamental
Os scripts de avaliação de qualidade ([`avaliar_modelo_validacao.py`](file:///home/marcos.veniciu/melipona-tracking/src/inferencia/avaliar_modelo_validacao.py) e [`avaliar_mota_teste.py`](file:///home/marcos.veniciu/melipona-tracking/src/mota_eval/avaliar_mota_teste.py)) **permanecem inalterados**. Eles medem exclusivamente a precisão das detecções e rastreamento (mAP, MOTA, HOTA, IDF1). 

O módulo de benchmark é **um sistema independente** focado em medir **throughput (FPS de cada nó), latência ponta a ponta, uso de RAM/GPU/CPU e comportamento das filas sob restrição de memória**.

---

## 🏗️ Diagrama do Pipeline Concorrente

```mermaid
graph LR
    A["🎥 Nó 1: Produtor\n(simula câmera\n120 FPS)"] -->|"grava frame em\nRing Buffer A"| RBA["💾 Ring Buffer A\n(frames 1280x720)\n30% da cota RAM"]
    RBA -->|"lê frame por slot_id"| B["🔪 Nó 2: Slicer\n(fatiamento SAHI\nmanual)"]
    B -->|"grava 12 fatias em\nRing Buffer B"| RBB["💾 Ring Buffer B\n(fatias 416x416)\n70% da cota RAM"]
    RBB -->|"lê batch de N fatias\npor slot_ids"| C["🧠 Nó 3: Inferência\n(GPU/Hailo\nmicro-batching)"]

    A -->|"fila_idx_1 (slot_id)"| B
    B -->|"fila_idx_2 (slot_ids[])"| C
    C -->|"fila_3 (mp.Queue)\n(detecções)"| D["🔧 Nó 4: Reconstrução\n(remap boxes +\nNMS/WBF + limpeza)"]
    D -->|"fila_4 (mp.Queue)\n(boxes globais)"| E["📍 Nó 5: Tracker\n(ByteTrack\nframe-a-frame)"]

    F["📊 Monitor\n(1s interval)"] -.->|"observa ocupação"| RBA
    F -.->|"observa ocupação"| RBB
    F -.->|"observa qsize"| D
    F -.->|"observa qsize"| E
```

---

## 📋 Tabela de Decisões Arquiteturais

| Decisão | Escolha Adotada | Racional Técnico |
|---|---|---|
| **Concorrência** | `multiprocessing` com processos separados e Ring Buffers | Evita o GIL do Python e permite paralelismo real em nós CPU-bound com transferência IPC Zero-Copy. |
| **Transferência de Imagens** | `SharedRingBuffer` (`multiprocessing.shared_memory`) | Elimina o overhead de serialização (*pickle*) do `mp.Queue`. Imagens moram em RAM física compartilhada. |
| **Start Method** | `mp.set_start_method("spawn")` | Evita corrupção de contextos CUDA compartilhados entre o processo pai e processos filhos forked. |
| **Limite de RAM** | Ring Buffers alocados com `ring_buffer_ram_pct` (default: 70%) | Garante limite físico cravado de consumo de RAM. Produtor bloqueia se Ring Buffer A encher (backpressure). |
| **Limite de GPU** | `set_per_process_memory_fraction()` + Pre-flight test descendente | Limita VRAM no PyTorch e descobre o batch size máximo testando de 8192 até 1. |
| **Batching na GPU** | Micro-batching com timeout (5ms) | Aguarda acumular fatias no Ring Buffer B até `max_batch` ou timeout curto, alimentando a GPU com batches gigantes de forma instantânea. |
| **Notificação Slicer** | Mensagem agrupada por frame na fila de índices 2 | O Slicer grava 12 fatias no Ring Buffer B e envia 1 única mensagem na fila, reduzindo o tráfego IPC em 12x. |
| **Limite de CPU** | `os.sched_setaffinity()` | Restringe os processos a um conjunto específico de CPU cores configurado no cenário. |
| **SAHI Desacoplado** | Fatiamento manual (Numpy/OpenCV) | Elimina a dependência e o overhead da lib `sahi` externa, permitindo enviar fatias individuais diretamente para a GPU. |
| **Abstração Hardware** | `InferenceBackend` (OOP) | Permite trocar de forma transparente entre PyTorch (CUDA) e o acelerador Hailo (HailoRT SDK). |
| **Tracker** | ByteTrack incremental frame a frame | O nó do tracker processa sequencialmente para medir latência e throughput, descartando a gravação de arquivos de vídeo/métricas. |
| **Loop de Vídeo** | Reutilização de frames em RAM | Mantém o `frame_id` incremental para garantir a continuidade temporal do rastreador durante testes estendidos. |
