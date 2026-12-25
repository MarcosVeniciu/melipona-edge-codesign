# 📚 Documentação Técnica do Benchmark de Pipeline de Tracking

Esta pasta contém a documentação completa do **Módulo de Benchmark Concorrente com Simulação de Recursos** para o projeto Melipona Tracking.

O sistema permite avaliar o desempenho de ponta a ponta (throughput em FPS, latência ponta a ponta, acúmulo de filas e uso de RAM/GPU/CPU) em dois cenários principais de implantação:
1. **Nuvem / Desktop (GPU CUDA)**: Servidor de alta performance com placas como NVIDIA RTX 5090.
2. **Borda (Edge / Raspberry Pi + Hailo)**: Computação embarcada na Raspberry Pi acelerada com o chip NPU Hailo-8/8L.

---

## 🗺️ Índice da Documentação

| Arquivo | Descrição |
|---|---|
| 📑 [00_planejamento_e_design.md](file:///home/marcos.veniciu/melipona-tracking/docs/benchmark/00_planejamento_e_design.md) | Plano de implementação original, requisitos, premissas arquiteturais e decisões tomadas durante o design. |
| 🏗️ [fase1_estrutura_base.md](file:///home/marcos.veniciu/melipona-tracking/docs/benchmark/fase1_estrutura_base.md) | Arquitetura de concorrência com `multiprocessing`, isolamento de processos, IPC e inicialização com `spawn`. |
| 🧠 [fase2_backends_inferencia.md](file:///home/marcos.veniciu/melipona-tracking/docs/benchmark/fase2_backends_inferencia.md) | Camada de abstração de inferência (`InferenceBackend`), backend PyTorch/CUDA com pre-flight test e backend Hailo-8. |
| ⚙️ [fase3_nos_do_pipeline.md](file:///home/marcos.veniciu/melipona-tracking/docs/benchmark/fase3_nos_do_pipeline.md) | Detalhamento técnico dos 5 nós concorrentes (`Produtor`, `Slicer`, `Inferência`, `Reconstrução`, `Tracker`). |
| 📊 [fase4_monitor_e_pipeline.md](file:///home/marcos.veniciu/melipona-tracking/docs/benchmark/fase4_monitor_e_pipeline.md) | Orquestrador (`pipeline.py`), cálculo de `maxsize` das filas para controle de RAM, backpressure e monitoramento peridico. |
| 🛠️ [fase5_cli_e_configuracao.md](file:///home/marcos.veniciu/melipona-tracking/docs/benchmark/fase5_cli_e_configuracao.md) | Interface de linha de comando (`run_benchmark.py`), ambiente virtual `.venv_mota` e sintaxe dos arquivos YAML de cenários. |
| 🧪 [fase7_testes_e_verificacao.md](file:///home/marcos.veniciu/melipona-tracking/docs/benchmark/fase7_testes_e_verificacao.md) | Resultados experimentais do primeiro benchmark, análise do efeito de backpressure e guia para novos pesquisadores. |

---

## 🚀 Guia Rápido de Execução

### Ativação do Ambiente
```bash
cd /home/marcos.veniciu/melipona-tracking
source ./.venv_mota/bin/activate
```

### Executar bateria em GPU
```bash
python -m src.benchmark.run_benchmark --config cenarios_gpu.yaml
```

### Executar bateria na Raspberry Pi
```bash
python -m src.benchmark.run_benchmark --config cenarios_raspberry.yaml
```

Os resultados são salvos automaticamente em `resultados_benchmark/YYYY-MM-DD_HHhMM/`.
