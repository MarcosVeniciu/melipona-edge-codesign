# 📊 Módulo de Benchmark de Pipeline de Tracking

Este módulo implementa uma suíte de benchmark que simula e monitora a execução concorrente do pipeline de rastreamento de abelhas (Multi-Object Tracking) sob restrições de hardware (RAM, GPU e CPU).

---

## 🎯 Arquitetura do Pipeline

```
[🎥 Nó 1: Câmera] ──(fila_1)──> [🔪 Nó 2: SAHI] ──(fila_2)──> [🧠 Nó 3: Inferência] ──(fila_3)──> [🔧 Nó 4: Reconstrução] ──(fila_4)──> [📍 Nó 5: Tracker]
```

1. **Nó 1 (Produtor):** Simula o envio de quadros por uma câmera em uma frequência específica (ex: 120 FPS).
2. **Nó 2 (Slicer):** Realiza o fatiamento manual SAHI com sobreposição.
3. **Nó 3 (Inferência):** Executa a predição das fatias em lote (batching dinâmico) usando PyTorch (CUDA) ou Hailo-8/8L (acelerador).
4. **Nó 4 (Reconstrução):** Agrupa as fatias do frame, remapeia coordenadas para a imagem original, executa NMS/WBF e aplica filtros de limpeza pré-tracking.
5. **Nó 5 (Tracker):** Executa o rastreador ByteTrack frame a frame e mede a latência ponta a ponta.

---

## 📌 Ambiente Virtual (`.venv_mota`)

Este benchmark deve ser executado utilizando o ambiente virtual `.venv_mota`:

```bash
source ./.venv_mota/bin/activate
```

Caso precise criar o ambiente virtual do zero e instalar as dependências necessárias para o MOTA:

```bash
python -m venv .venv_mota
source ./.venv_mota/bin/activate
pip install -r requirements_mota.txt
```

---

## 🚀 Como Executar

### 1. Benchmark para GPU (Desktop / Nuvem)
```bash
python -m src.benchmark.run_benchmark --config cenarios_gpu.yaml
```

### 2. Benchmark para Raspberry Pi + Hailo
```bash
python -m src.benchmark.run_benchmark --config cenarios_raspberry.yaml
```

---

## 📊 Arquivos de Saída

Cada execução gera uma pasta timestamped em `resultados_benchmark/YYYY-MM-DD_HHhMM/` contendo:
- `{Nome_Cenario}_timeseries.csv`: Amostragem segundo a segundo do tamanho de filas, FPS instantâneo de cada nó, RAM (MB), GPU (MB), CPU (%) e latência.
- `benchmark_resumo.csv`: Tabela consolidada comparando a média, máximo, mínimo e P95 das métricas entre todos os cenários testados.
- `benchmark_gpu_resumo.csv`: Tabela de estatísticas da GPU com tempos médio, mínimo e máximo de inferência por batch.
- `benchmark.log`: Log detalhado da execução.

---

## 💡 Observações de Recursos GPU
- **Overhead do Monitor GPU:** O processo do monitor (`monitor.py`) consome aproximadamente **~500 MB de VRAM** da GPU para inicializar o contexto CUDA do PyTorch ao amostrar periodicamente a memória com `torch.cuda.mem_get_info()`.

