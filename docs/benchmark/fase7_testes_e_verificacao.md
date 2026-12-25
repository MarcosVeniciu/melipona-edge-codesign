# 🧪 Fase 7: Testes, Verificação e Análise de Resultados

Este documento apresenta os resultados da verificação experimental do sistema de benchmark e oferece um guia prático para futuros pesquisadores que utilizarem este repositório.

---

## 🔬 Resultados da Bateria Inicial (`cenarios_gpu.yaml`)

A primeira bateria completa foi executada com o modelo `yolo26n` (dataset_v15) em um ambiente com GPU de alta performance (NVIDIA RTX 5090).

### Tabela de Resumo Consolidado

| Cenário | FPS Média (Tracker) | FPS Máx (Tracker) | Fila 1 Máx | Fila 2 Máx | RAM Máx (MB) | Latência Média (ms) |
|---|---|---|---|---|---|---|
| **GPU_120FPS_SemRestricoes** | 22.88 | 25.0 | 2455 | 5000 | 8944.59 | 62130.50 |
| **GPU_120FPS_SimulandoRPi_2GB** | 26.61 | 31.0 | 310 | 1239 | 7003.57 | 11010.62 |
| **GPU_60FPS_SemRestricoes** | 23.57 | 27.0 | 707 | 5000 | 8896.50 | 22285.24 |
| **GPU_30FPS_SemRestricoes** | 21.38 | 25.0 | 1 | 2782 | 7674.98 | 5423.15 |

---

## 📈 Análise dos Principais Fenômenos Observados

### 1. O Mecanismo de Backpressure
No cenário `GPU_120FPS_SimulandoRPi_2GB`, o limite de memória RAM foi restrito a **2048 MB**, o que reduziu automaticamente a capacidade da `fila_1` de 2485 para **310 quadros**.
- **Comportamento Observado**: Quando a `fila_1` encheu, a chamada `put()` do nó Produtor bloqueou, impedindo a injeção desenfreada de novos frames.
- **Resultado Prático**: A latência ponta a ponta caiu drasticamente de **62,1 segundos** (no teste sem restrição) para apenas **11,0 segundos**, pois o sistema não acumulou milhares de quadros pendentes na memória.

### 2. Gargalo no Fatiamento SAHI
Mesmo com uma GPU ultra-rápida, o throughput do tracker estabilizou entre **21 e 26 FPS**, demonstrando que a reconstrução e o fatiamento de 12 a 15 fatias por imagem na CPU são o gargalo primário antes da inferência na GPU.

---

## 📘 Guia para Futuros Pesquisadores

### Como Adicionar Novos Cenários?
1. Abra o arquivo [`cenarios_gpu.yaml`](file:///home/marcos.veniciu/melipona-tracking/cenarios_gpu.yaml) ou [`cenarios_raspberry.yaml`](file:///home/marcos.veniciu/melipona-tracking/cenarios_raspberry.yaml).
2. Adicione um novo bloco com o parâmetro `nome` único.
3. Configure a combinação de `ram_limite_mb`, `gpu_memoria_mb`, `cpu_cores` e `frame_rate` que deseja investigar no seu artigo.

### Onde Ler os Dados de Saída?
Após executar o comando de benchmark, acesse a pasta `resultados_benchmark/`:
- **Gráficos Temporais**: Abra os arquivos `{Nome_Cenario}_timeseries.csv` em ferramentas como Pandas, Seaborn ou Matplotlib para plotar gráficos de linha mostrando o crescimento das filas e o uso de memória ao longo do tempo.
- **Tabelas para Artigo**: Use o arquivo `benchmark_resumo.csv` para construir as tabelas comparativas finais da sua publicação.
