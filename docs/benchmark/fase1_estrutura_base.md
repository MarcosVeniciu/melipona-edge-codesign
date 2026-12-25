# 🏗️ Fase 1: Estrutura Base e Concorrência

Esta fase estabeleceu a estrutura de pacotes Python do benchmark e definiu as diretrizes cruciais de concorrência e gerenciamento de processos.

---

## 📁 Arquivos Implementados

- [`src/benchmark/__init__.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/__init__.py): Inicializador do pacote principal.
- [`src/benchmark/nodes/__init__.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/nodes/__init__.py): Inicializador do sub-pacote de nós do pipeline.
- [`src/benchmark/backends/__init__.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/backends/__init__.py): Inicializador do sub-pacote de backends de inferência.

---

## 💡 Princípios da Arquitetura Concorrente

### 1. Por que usar `multiprocessing` em vez de `threading`?
Em Python, o **Global Interpreter Lock (GIL)** impede que múltiplas threads executem código Python em paralelo no mesmo núcleo de CPU. Como a etapa de fatiamento SAHI e a reconstrução de bounding boxes realizam operações intensivas em matrizes NumPy (CPU-bound), o uso de threads deixaria o sistema travado em um único núcleo.

Ao usar `multiprocessing.Process`:
- Cada nó é um processo Python totalmente isolado.
- Cada nó utiliza um núcleo de CPU independente.
- A memória é isolada, evitando condições de corrida perigosas.

### 2. O Método de Inicialização `spawn`
No Linux, o padrão do `multiprocessing` é o `fork`. No entanto, **chamar `fork` após a biblioteca PyTorch/CUDA ter sido importada provoca travamentos silenciosos (deadlocks) ou exceções `RuntimeError: Invalid device argument`**.

Para resolver isso, a CLI obriga o método `spawn`:
```python
import multiprocessing as mp

mp.set_start_method("spawn", force=True)
```
Com `spawn`, cada nó inicia um interpretador Python do zero, recarregando os módulos necessários sem herdar handles corrompidos de GPU ou arquivos.

---

## 🔄 Comunicação Inter-Processos (IPC)

A comunicação entre os nós é feita exclusivamente via `multiprocessing.Queue`. 
- **Filas de Comunicação**:
  - `fila_1`: Produtor → Slicer (Frames completos BGR)
  - `fila_2`: Slicer → Inferência (Fatias 416x416 BGR)
  - `fila_3`: Inferência → Reconstrução (Fatias + Lista de Detecções)
  - `fila_4`: Reconstrução → Tracker (Array de detecções remapeadas do frame)

- **Propagação de Término (Sentinela)**:
  Quando um nó conclui suas tarefas (ou a duração estipulada expira), ele envia o objeto especial `SENTINEL = None` para a fila de saída. O nó seguinte ao ler `SENTINEL` encerra seu loop e propaga o `SENTINEL` para a próxima fila.
