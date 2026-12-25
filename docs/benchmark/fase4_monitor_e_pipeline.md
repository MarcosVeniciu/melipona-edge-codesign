# 📊 Fase 4: Monitoramento e Orquestração do Pipeline

Esta fase implementa os componentes de controle, gerenciamento de limites de RAM/CPU e amostragem de dados temporais.

---

## 📁 Arquivos Implementados

- [`src/benchmark/monitor.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/monitor.py)
- [`src/benchmark/pipeline.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/pipeline.py)

---

## 📊 Coletor de Métricas (`monitor.py`)

O monitor é um processo desacoplado que acorda periodicamente (ex: a cada 1,0s) para registrar o estado de saúde do sistema.

### Métricas Coletadas:
1. **Ocupação das Filas e Ring Buffers**: Número de elementos retidos em `fila_3` e `fila_4` (`mp.Queue`), além das métricas de ocupação percentual e slots em uso dos Ring Buffers A (frames) e B (fatias) (`ring_a_occupancy`, `ring_b_occupancy`).
2. **Vazão Instantânea (FPS)**: Calculada pela variação (delta) dos contadores atômicos de cada nó dividida pelo intervalo decorrido.
3. **Consumo de Memória RAM**: Soma do RSS (*Resident Set Size*) do processo pai e de todos os seus processos filhos usando `psutil`.
4. **Consumo de VRAM**: Leitura via `torch.cuda.mem_get_info()`.
   > [!NOTE]
   > O processo do monitor (`monitor.py`) aloca aproximadamente **~500 MB de VRAM da GPU**. Isso ocorre porque a chamada `torch.cuda.mem_get_info()` em um processo filho multiprocessing inicializa um contexto CUDA primário no PyTorch para esse processo.

5. **Carga da CPU**: Percentual de uso por núcleo alocado (`psutil.cpu_percent`).
6. **Latência Média**: Média móvel da latência ponta a ponta em milissegundos.
7. **Batch Size Médio**: Tamanho médio efetivo dos lotes de inferência processados pela GPU no intervalo.

---

## 🚀 Orquestrador do Pipeline (`pipeline.py`)

A função `executar_cenario()` é o coração da execução do benchmark.

### 1. Alocação Ficha de RAM e Ring Buffers Zero-Copy
Para evitar o colapso de memória e eliminar o overhead de IPC por *pickle*, o orquestrador divide a cota de RAM do cenário (`ram_limite_mb`):

- **Cota Ring Buffers (`ring_buffer_ram_pct`, default: 70%)**:
  - **Ring Buffer A (Frames completas BGR)**: 30% da cota de Ring Buffers.
  - **Ring Buffer B (Fatias SAHI BGR)**: 70% da cota de Ring Buffers.
- **Cota Restante (30%)**: Destinada para a execução dos modelos na GPU/NPU, processos auxiliares e filas leves `fila_3` e `fila_4` (`mp.Queue`).

```python
# Quando o Ring Buffer A atinge o número máximo de slots alocados,
# a chamada acquire_slot() no Produtor bloqueia automaticamente.
# Isso reduz o FPS do produtor para coincidir com a velocidade de processamento (Backpressure).
```

### 2. Afinidade de Processador (CPU Affinity)
Restringe quais núcleos de processamento da CPU o processo do benchmark e seus filhos podem utilizar:

```python
cores_disponiveis = os.sched_setaffinity(0, set(range(cpu_cores)))
```
Isso simula com fidelidade um ambiente limitado como o da Raspberry Pi 5 (4 núcleos ARM Cortex-A76).
