# 🛠️ Fase 5: CLI, Ambiente Virtual e Arquivos YAML

Esta fase centraliza a interface de execução em linha de comando (CLI) e a especificação declarativa dos cenários de teste através de arquivos YAML.

---

## 📁 Arquivos Implementados

- [`src/benchmark/run_benchmark.py`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/run_benchmark.py)
- [`cenarios_gpu.yaml`](file:///home/marcos.veniciu/melipona-tracking/cenarios_gpu.yaml)
- [`cenarios_raspberry.yaml`](file:///home/marcos.veniciu/melipona-tracking/cenarios_raspberry.yaml)
- [`src/benchmark/README.md`](file:///home/marcos.veniciu/melipona-tracking/src/benchmark/README.md)

---

## 🐍 Ambiente Virtual Obligatório (`.venv_mota`)

Todo o ciclo de benchmark exige o ambiente Python com as dependências do ecossistema MOTA pré-instaladas.

### Ativação:
```bash
cd /home/marcos.veniciu/melipona-tracking
source ./.venv_mota/bin/activate
```

### Instalação (se recriado do zero):
```bash
python -m venv .venv_mota
source ./.venv_mota/bin/activate
pip install -r /home/marcos.veniciu/melipona-tracking/requirements_mota.txt
```

---

## ⚙️ Estrutura do Arquivo YAML de Cenários

Exemplo de estrutura suportada pelo `run_benchmark.py`:

```yaml
cenarios:
  - nome: "GPU_120FPS_SimulandoRPi_2GB"
    frame_rate: 120           # FPS desejado da câmera
    ram_limite_mb: 2048       # Limite de RAM simulado (2GB)
    gpu_memoria_mb: 4096      # Limite de VRAM GPU (0 = ilimitado)
    cpu_cores: 4              # Núcleos de CPU alocados
    duracao_stress_segundos: 60  # Duração da execução do teste
    video_loop: true          # Se true, repete o vídeo
    video_path: "mota_videos/marco/test/120FPS/.../video.mp4"
    sahi:
      slice_size: 416         # Resolução da fatia
      overlap_ratio: 0.3      # % de sobreposição
    tracker_yaml: "mota_videos/marco/validation/120FPS/tracker_120FPS_marco.yaml"
    model_path: "Modelos/dataset_v15/.../best.pt"
    device: "cuda:0"           # "cuda:0" ou "hailo"
```

---

## 💻 Ponto de Entrada CLI (`run_benchmark.py`)

O orquestrador de bateria de testes realiza as seguintes operações:
1. Valida preventivamente a existência de todos os arquivos de vídeos, modelos `.pt`/`.hef` e arquivos de configuração `.yaml` declarados antes de iniciar a bateria.
2. Cria uma pasta de resultados com marcação de data e hora em `resultados_benchmark/YYYY-MM-DD_HHhMM/`.
3. Executa cada cenário sequencialmente.
4. Gera um arquivo `{Nome_Cenario}_timeseries.csv` contendo as métricas amostradas a cada 1 segundo.
5. Gera o arquivo de consolidação global `benchmark_resumo.csv`.
