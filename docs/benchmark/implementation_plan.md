# Benchmark de Pipeline de Tracking com Simulação de Recursos

Sistema de benchmark que simula o pipeline completo de tracking (câmera → SAHI → GPU → reconstrução → tracker) com filas entre cada nó, permitindo medir throughput, gargalos e estabilidade sob restrições de hardware (RAM, GPU, CPU) em cenários de borda (Raspberry Pi + Hailo) e nuvem (GPU CUDA).

## Contexto

Os scripts existentes ([avaliar_modelo_validacao.py](file:///home/marcos.veniciu/melipona-tracking/src/inferencia/avaliar_modelo_validacao.py) e [avaliar_mota_teste.py](file:///home/marcos.veniciu/melipona-tracking/src/mota_eval/avaliar_mota_teste.py)) **não serão alterados** — eles continuam responsáveis exclusivamente pelas métricas de qualidade (mAP, MOTA, HOTA, etc.). O benchmark é um sistema **novo e independente** focado em métricas de **throughput e utilização de recursos**.

---

## Arquitetura do Pipeline

```mermaid
graph LR
    A["🎥 Nó 1: Produtor\n(simula câmera\n120 FPS)"] -->|fila_1| B["🔪 Nó 2: Slicer\n(fatiamento SAHI\nmanual)"]
    B -->|fila_2| C["🧠 Nó 3: Inferência\n(GPU/Hailo\nbatch N)"]
    C -->|fila_3| D["🔧 Nó 4: Reconstrução\n(remap boxes +\nNMS/WBF + limpeza)"]
    D -->|fila_4| E["📍 Nó 5: Tracker\n(ByteTrack\nframe-a-frame)"]
    
    F["📊 Monitor\n(1s interval)"] -.->|observa| A
    F -.->|observa| B
    F -.->|observa| C
    F -.->|observa| D
    F -.->|observa| E
```

### Decisões de Design Consolidadas

| Decisão | Escolha |
|---|---|
| **Concorrência** | `multiprocessing` com processos separados e `multiprocessing.Queue` |
| **Limite de RAM** | `Queue(maxsize=N)` onde N é calculado a partir do limite de RAM do cenário ÷ tamanho estimado de um frame. Produtor bloqueia quando a fila enche (backpressure natural) |
| **Limite de GPU** | `torch.cuda.set_per_process_memory_fraction()` para limitar memória GPU. Pre-flight test com batch sizes crescentes até ~80% da memória configurada |
| **Limite de CPU** | `os.sched_setaffinity(pid, {0, 1, ...N})` — processos filhos herdam a afinidade |
| **SAHI** | Implementação manual do fatiamento (numpy/cv2), sem dependência da lib `sahi` |
| **Inferência** | Interface abstrata `InferenceBackend` com `PyTorchBackend` e `HailoBackend` |
| **Tracker** | ByteTrack frame-a-frame incremental. Roda no benchmark (mede throughput) mas **descarta** os resultados — sem métricas de qualidade |
| **Loop de vídeo** | Frames extraídos uma vez, loop em memória. `frame_id` incrementa continuamente entre loops |
| **Reconstrução** | Apenas remap de coordenadas + NMS/WBF + filtros de limpeza (sem reconstrução visual de pixels) |
| **Monitoramento** | Processo separado amostrando a cada 1 segundo |
| **Cenários** | Dois YAMLs: `cenarios_raspberry.yaml` e `cenarios_gpu.yaml`. Todos cenários executados sequencialmente |
| **Saída** | Timeseries CSV por cenário + resumo CSV consolidado, em `resultados_benchmark/{timestamp}/` |

---

## Decisões que Requerem Revisão do Usuário

> [!IMPORTANT]
> **Sobre o cálculo do `maxsize` das filas:** O limite de RAM do cenário será dividido entre as 4 filas. Sugiro dividir proporcionalmente ao tamanho dos itens:
> - **fila_1**: itens são frames completos (~2.7MB cada para 1280x720x3) → recebe ~40% da RAM
> - **fila_2**: itens são fatias (~0.5MB cada para 416x416x3), mas há ~12 fatias por frame → recebe ~30% da RAM  
> - **fila_3**: itens são fatias + detecções (fatia + lista de boxes, ~0.5MB) → recebe ~20% da RAM
> - **fila_4**: itens são detecções consolidadas por frame (apenas números, ~KB) → recebe ~10% da RAM
>
> Essa distribuição pode ser configurável no YAML se necessário.

> [!IMPORTANT]
> **Sobre o `time.sleep()` no Nó Produtor:** Para simular 120 FPS, o produtor insere um frame na fila a cada ~8.33ms. O `time.sleep()` no Linux tem precisão de ~1ms, o que é suficiente. Na Raspberry Pi, a precisão pode ser menor — mas como estamos simulando, pequenas variações são aceitáveis. Alternativa: usar `time.perf_counter()` com busy-wait para maior precisão (mais CPU).

---

## Questões em Aberto

> [!NOTE]
> **1. Hailo SDK:** Ainda não existe código Hailo no projeto. O `HailoBackend` será implementado como um placeholder (interface definida, mas implementação real depende do HailoRT SDK estar instalado na Raspberry Pi). Posso criar a interface agora e a implementação real depois, quando testarmos na RPi. Concorda?

> [!NOTE]
> **2. Qual vídeo usar para o benchmark?** O benchmark precisa de um vídeo de teste com GT (Ground Truth). Usaremos os mesmos vídeos do diretório `mota_videos/marco/test/`? Ou um vídeo específico configurado no YAML de cenários?

> [!NOTE]
> **3. O pre-flight test de batch size deve rodar ANTES de iniciar o pipeline ou pode rodar como parte do warm-up do nó de inferência?** Minha sugestão: rodar antes, como etapa separada, e logar o batch máximo encontrado no resumo do cenário.

---

## Proposta de Mudanças

### Novo Módulo: `src/benchmark/`

#### [NEW] [__init__.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/__init__.py)
Inicialização do módulo.

---

#### [NEW] [run_benchmark.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/run_benchmark.py)
**CLI entrypoint.** Recebe `--config cenarios_raspberry.yaml` e executa todos os cenários sequencialmente.
- Carrega o YAML de cenários
- Para cada cenário: configura limites de CPU/GPU/RAM, executa o pipeline, salva timeseries e atualiza resumo
- No final: gera `benchmark_resumo.csv` consolidado
- Cria diretório de saída `resultados_benchmark/{timestamp}/`

---

#### [NEW] [pipeline.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/pipeline.py)
**Orquestrador de um cenário único.**
- Cria as 4 `multiprocessing.Queue(maxsize=N)` com limites calculados a partir da RAM do cenário
- Lança os 5 processos-nó + 1 processo monitor
- Configura afinidade de CPU via `os.sched_setaffinity()`
- Configura memória GPU via `torch.cuda.set_per_process_memory_fraction()`
- Executa o pre-flight test de batch size
- Aguarda término (duração configurada ou fim do vídeo)
- Coleta resultados do monitor e retorna DataFrame de timeseries

---

#### [NEW] [nodes/frame_producer.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/frame_producer.py)
**Nó 1: Simulação de câmera.**
- Extrai todos os frames do vídeo com `cv2.VideoCapture` uma vez
- Insere frames na `fila_1` respeitando o frame rate configurado (ex: 120 FPS → `time.sleep(1/120)`)
- Quando chega ao final do vídeo, faz loop (se `video_loop: true`)
- `frame_id` incrementa continuamente
- Expõe contador atômico de frames enviados para o monitor

---

#### [NEW] [nodes/slicer.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/slicer.py)
**Nó 2: Fatiamento SAHI manual.**
- Consome frames da `fila_1`
- Implementa fatiamento com numpy/cv2 usando `slice_size` e `overlap_ratio` do cenário
- Para cada fatia, cria um dict com metadados: `frame_id`, `slice_index`, `total_slices`, `slice_coords`, `image`
- Insere fatias na `fila_2`
- Parâmetro configurável: quantos frames processar por vez (1 a N)

---

#### [NEW] [nodes/inference.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/inference.py)
**Nó 3: Inferência GPU/Hailo.**
- Consome fatias da `fila_2` em batches de até N (determinado pelo pre-flight test)
- Coleta fatias disponíveis na fila (até N ou até esvaziar) e processa em batch
- Usa o `InferenceBackend` abstrato (PyTorch ou Hailo)
- Para cada fatia, adiciona as detecções (bounding boxes + scores + classes) ao dict
- Insere fatias com detecções na `fila_3`

---

#### [NEW] [nodes/reconstructor.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/reconstructor.py)
**Nó 4: Reconstrução + Limpeza.**
- Consome fatias com detecções da `fila_3`
- Agrupa fatias por `frame_id` (buffer interno por frame)
- Quando todas as `total_slices` fatias de um frame chegam:
  1. Remapeia coordenadas das boxes (fatia → frame original)
  2. Aplica NMS/WBF para eliminar duplicatas nas áreas de overlap
  3. Aplica filtros de limpeza (confiança, tamanho, proporção)
  4. Insere detecções consolidadas do frame na `fila_4`

---

#### [NEW] [nodes/tracker.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/tracker.py)
**Nó 5: ByteTrack.**
- Consome detecções frame-a-frame da `fila_4` na ordem correta
- Chama `tracker.update(dets, frame_dummy)` para cada frame
- **Descarta** os tracks resultantes (benchmark mede apenas throughput)
- Usa parâmetros do tracker YAML existente (`byte_track_thresh`, `byte_match_thresh`, etc.)

---

#### [NEW] [backends/base.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/backends/base.py)
**Interface abstrata `InferenceBackend`.**
```python
class InferenceBackend(ABC):
    @abstractmethod
    def load_model(self, model_path: str, device: str) -> None: ...
    
    @abstractmethod
    def predict_batch(self, images: List[np.ndarray]) -> List[List[Detection]]: ...
    
    @abstractmethod
    def max_batch_size(self) -> int: ...
```

---

#### [NEW] [backends/pytorch_backend.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/backends/pytorch_backend.py)
**Backend PyTorch/CUDA.**
- Carrega modelo YOLO com `ultralytics.YOLO`
- `predict_batch`: usa `model.predict(batch)` com GPU
- `max_batch_size`: determinado pelo pre-flight test

---

#### [NEW] [backends/hailo_backend.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/backends/hailo_backend.py)
**Backend Hailo (placeholder inicial).**
- Interface definida, implementação real quando o HailoRT estiver disponível
- Carrega modelo `.hef`
- `predict_batch`: usa HailoRT inference API

---

#### [NEW] [monitor.py](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/monitor.py)
**Coletor de métricas periódico.**
- Processo separado que a cada 1 segundo coleta:
  - Tamanho instantâneo de cada fila (`qsize()`)
  - Throughput de cada nó (frames/segundo, via contadores atômicos compartilhados)
  - Uso de memória RAM (`psutil.Process().memory_info().rss`)
  - Uso de memória GPU (`torch.cuda.memory_allocated()`)
  - Uso de CPU por core (`psutil.cpu_percent(percpu=True)`)
  - Latência ponta-a-ponta (timestamp na fila_1 → saída do tracker)
  - Batch size efetivo médio da GPU
- Salva cada amostra em um buffer e no final exporta como timeseries CSV

---

#### [NEW] [README.md](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/README.md)
Documentação do módulo com diagramas, exemplos de uso e formato dos cenários YAML.

---

### Novos Arquivos de Configuração

#### [NEW] cenarios_raspberry.yaml
Cenários para a Raspberry Pi (6 cenários, variando apenas frame rate):
```yaml
cenarios:
  - nome: "RPi_120FPS"
    frame_rate: 120
    ram_limite_mb: 8192     # RAM disponível na RPi
    gpu_memoria_mb: 0       # sem GPU CUDA
    cpu_cores: 4            # cores da RPi
    duracao_stress_segundos: 120
    video_loop: true
    video_path: "mota_videos/marco/test/120FPS/..."
    sahi:
      slice_size: 416
      overlap_ratio: 0.3
    tracker_yaml: "mota_videos/marco/validation/120FPS/tracker_120FPS_marco.yaml"
    model_path: "modelo.hef"
    device: "hailo"
  
  - nome: "RPi_100FPS"
    frame_rate: 100
    # ... mesmos recursos, apenas frame_rate diferente
```

#### [NEW] cenarios_gpu.yaml
Cenários para a GPU desktop (RTX 5090), com mais variações:
```yaml
cenarios:
  - nome: "GPU_120FPS_full"
    frame_rate: 120
    ram_limite_mb: 32768
    gpu_memoria_mb: 32768   # memória total da RTX 5090
    cpu_cores: 16
    duracao_stress_segundos: 120
    video_loop: true
    video_path: "mota_videos/marco/test/120FPS/..."
    sahi:
      slice_size: 416
      overlap_ratio: 0.3
    tracker_yaml: "mota_videos/marco/validation/120FPS/tracker_120FPS_marco.yaml"
    model_path: "Modelos/.../best.pt"
    device: "cuda:0"
  
  - nome: "GPU_120FPS_2GB_RAM"
    frame_rate: 120
    ram_limite_mb: 2048     # simular RPi
    gpu_memoria_mb: 4096    # limitar GPU artificialmente
    cpu_cores: 4            # limitar cores
    # ...
```

---

## Plano de Verificação

### Testes Manuais
1. **Teste unitário por nó:** Rodar cada nó isoladamente com uma fila de entrada e verificar que a saída está correta
2. **Teste de integração:** Rodar o pipeline completo com um vídeo curto (10 frames) e verificar que todos os nós processam e as métricas são coletadas
3. **Teste de backpressure:** Configurar `ram_limite_mb` muito baixo e verificar que as filas bloqueiam o produtor (sem crash por OOM)
4. **Teste de stress:** Rodar com loop de vídeo por 60 segundos e verificar estabilidade

### Verificação de Saída
- O timeseries CSV deve ter ~60 linhas (1 por segundo) com todas as métricas preenchidas
- O resumo CSV deve ter 1 linha por cenário
- Os scripts existentes (`avaliar_modelo_validacao.py` e `avaliar_mota_teste.py`) devem continuar funcionando sem alterações
