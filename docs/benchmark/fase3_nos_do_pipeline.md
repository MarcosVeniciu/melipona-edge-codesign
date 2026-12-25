# ⚙️ Fase 3: Nós do Pipeline

Esta fase implementa os 5 processos principais que compõem o pipeline concorrente de processamento.

---

- [`src/benchmark/shared_ring_buffer.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/shared_ring_buffer.py) (Ring Buffer IPC Zero-Copy)
- [`src/benchmark/nodes/frame_producer.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/frame_producer.py) (Nó 1)
- [`src/benchmark/nodes/slicer.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/slicer.py) (Nó 2)
- [`src/benchmark/nodes/inference.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/inference.py) (Nó 3)
- [`src/benchmark/nodes/reconstructor.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/reconstructor.py) (Nó 4)
- [`src/benchmark/nodes/tracker.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/tracker.py) (Nó 5)

---

## 💾 Memória Compartilhada: `SharedRingBuffer` (`shared_ring_buffer.py`)

Gerencia a alocação de blocos contíguos de memória compartilhada (`multiprocessing.shared_memory`) para trocas de arrays NumPy entre processos sem cópia (*Zero-Copy*).

- **Ring Buffer A**: Armazena frames completos BGR (1280x720x3) entre Produtor e Slicer. Recebe 30% da cota alocada para os Ring Buffers.
- **Ring Buffer B**: Armazena fatias SAHI BGR (416x416x3) entre Slicer e Inferência. Recebe 70% da cota alocada para os Ring Buffers.
- **Sincronização**: Usa `mp.Semaphore` de slots livres para aplicar *backpressure* imediato quando o buffer enche.

---

## 🎥 Nó 1: Produtor de Frames (`frame_producer.py`)

Simula a entrada de quadros de uma câmera de alta velocidade (ex: 120 FPS).

- **Mecanismo de Carregamento**:
  Lê todos os quadros do arquivo de vídeo uma única vez usando OpenCV (`cv2.VideoCapture`) para a memória RAM. Isso garante que a velocidade do disco não limite o teste de estresse.
- **Armazenamento Zero-Copy**:
  Aloca um slot no **Ring Buffer A** via `acquire_slot()` (bloqueia se cheio = *backpressure*) e grava o frame diretamente no buffer de memória compartilhada.
- **Notificação Leve**:
  Envia apenas o `slot_id` e metadados leves (poucos bytes) na fila de índices 1.
- **Suporte a Loop**:
  Se `video_loop` estiver ativo, ao atingir o fim do vídeo o nó reinicia do primeiro quadro, incrementando o `frame_id` continuamente (ex: 0..1199, 1200..2399).

---

## 🔪 Nó 2: Slicer SAHI Manual (`slicer.py`)

Realiza o fatiamento de alta resolução sem depender da biblioteca pesada `sahi`.

- **Cálculo de Fatias**:
  Recebe o parâmetro `slice_size` (ex: 416px) e `overlap_ratio` (ex: 0.3 = 30%).
- **Leitura Zero-Copy**:
  Consome metadados da fila de índices 1 e lê a imagem diretamente do **Ring Buffer A** por `slot_id`. Ao terminar de fatiar, libera a posição no Ring Buffer A via `release_slot()`.
- **Gravação em Lote**:
  Grava cada uma das 12 fatias no **Ring Buffer B** e envia **uma única mensagem agrupada** na fila de índices 2 com a lista de `slot_ids` e coordenadas relativas `slice_coords`, reduzindo o tráfego IPC em 12x.

---

## 🧠 Nó 3: Processador de Inferência (`inference.py`)

Responsável por alimentar o hardware de inferência (GPU/Hailo).

- **Factory Pattern**:
  Instancia o `InferenceBackend` **dentro** do processo filho para garantir a inicialização limpa no contexto de hardware do processo `spawn`.
- **Micro-Batching com Timeout**:
  Aguarda acumular mensagens da fila de índices 2 até atingir `max_batch_size` (ex: centenas ou milhares de fatias) ou até estourar um timeout curto de **5 milissegundos**, o que vier primeiro.
- **Leitura em Massa no Ring Buffer B**:
  Lê todas as fatias do **Ring Buffer B** pelos `slot_ids` acumulados (Zero-Copy) e libera os slots imediatamente para reutilização pelo Slicer.
- **Disparo da GPU**:
  Executa a inferência PyTorch/Hailo em lote gigante. Envia detecções e metadados numéricos leves para a `fila_3` (mp.Queue padrão) sem enviar matrizes de imagens.

---

## 🔧 Nó 4: Reconstrução e Limpeza (`reconstructor.py`)

Recombina as fatias e restaura a visão global da imagem original.

- **Buffer por Frame**:
  Agrupa as fatias em um dicionário interno indexado por `frame_id`. A reconstrução só inicia quando todas as `total_slices` fatias daquele quadro chegam.
- **Remapeamento Espacial**:
  Soma as coordenadas relativas da fatia (`x1 + x_offset`, `y1 + y_offset`) para reposicionar as bounding boxes no espaço original (ex: 1280x720).
- **NMS em NumPy**:
  Executa o algoritmo Non-Maximum Suppression (NMS) otimizado em NumPy puro por classe, eliminando detecções duplicadas nas regiões de sobreposição entre fatias.
- **Limpeza Pré-Tracking**:
  Aplica os filtros de área (mínima/máxima), proporção de aspecto (aspect ratio) e limiar de confiança.

---

## 📍 Nó 5: Tracker ByteTrack (`tracker.py`)

Aplica o rastreamento temporal sobre as caixas limpas.

- **Compatibilidade**:
  Possui fallback resiliente para lidar com diferentes versões do pacote `boxmot`.
- **Medição de Latência**:
  Ao receber cada quadro reconstruído da `fila_4`, calcula o tempo decorrido desde o momento em que o frame deu entrada no Nó 1 (`time.perf_counter() - timestamp_entrada`), gerando a métrica de **latência ponta a ponta**.
- **Descarte Consciente**:
  Diferente da avaliação MOTA tradicional, o nó de benchmark descarta a gravação de arquivos de trajetórias e vídeos para focar 100% da CPU na medição de vazão máxima (throughput).
