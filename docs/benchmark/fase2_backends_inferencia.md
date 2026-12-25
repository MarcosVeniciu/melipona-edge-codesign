# 🧠 Fase 2: Backends de Inferência

A camada de backends isola o hardware de aceleração do restante da aplicação através do padrão de projeto *Strategy* (orientado a objetos).

---

## 📁 Arquivos Implementados

- [`src/benchmark/backends/base.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/backends/base.py)
- [`src/benchmark/backends/pytorch_backend.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/backends/pytorch_backend.py)
- [`src/benchmark/backends/hailo_backend.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/backends/hailo_backend.py)

---

## 🧩 Dataclasses e Contrato (`base.py`)

As estruturas de dados que fluem pelo sistema são padronizadas:

```python
@dataclass
class Detection:
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_id: int

@dataclass
class SliceDetections:
    frame_id: int
    slice_index: int
    total_slices: int
    slice_coords: tuple  # (x_offset, y_offset, width, height)
    detections: List[Detection]
```

### Interface Abstrata `InferenceBackend`
Define os métodos que todo backend deve fornecer:
1. `load_model(model_path, device, **kwargs)`: Carrega pesos e configura o acelerador.
2. `predict_batch(images)`: Recebe uma lista de recortes NumPy (H, W, 3) BGR e retorna a lista de detecções para cada fatia.
3. `get_max_batch_size()`: Retorna o maior batch size viável.
4. `warmup(imgsz)`: Realiza 3 inferências de aquecimento para evitar picos de latência iniciais.
5. `release()`: Desaloca buffers da GPU/NPU ao encerrar.

---

## ⚡ PyTorch CUDA Backend (`pytorch_backend.py`)

Implementado utilizando a biblioteca Ultralytics YOLO sobre PyTorch.

### Principais Recursos:
1. **Restrição de Memória VRAM**:
   Usa `torch.cuda.set_per_process_memory_fraction(fraction, dev_obj)` para limitar dinamicamente quanto da memória da GPU o PyTorch pode alocar (ex: limitar a 4GB em uma placa de 32GB).
2. **Pre-flight Batch Test**:
   Ao iniciar o nó, o backend realiza um teste automático aumentando progressivamente o batch size (1, 2, 4, 8, 16, 32) até encontrar o maior tamanho de batch que cabe na VRAM permitida sem causar estouro (`OutOfMemoryError`).

---

## 🍓 Hailo NPU Backend (`hailo_backend.py`)

Implementado como um **Backend Placeholder** completo. 
- Mantém rigorosamente a mesma interface do PyTorch Backend.
- Permite rodar e testar todo o fluxo do pipeline no ambiente de desenvolvimento antes da compilação e transferência final dos arquivos `.hef` para a placa Raspberry Pi.
- Na Raspberry Pi com a biblioteca `hailo_platform` (HailoRT SDK), a chamada `predict_batch` executa as inferências diretamente nos coprocessadores Hailo-8 (26 TOPS) ou Hailo-8L (13 TOPS).
