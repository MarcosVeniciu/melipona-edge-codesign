# Módulo de Ajuste de Hiperparâmetros de Tracking (`src/mota_tuning`)

Este módulo é responsável pela **otimização automatizada de hiperparâmetros** de rastreamento por taxa de quadros (FPS) utilizando **Otimização Bayesiana** (`scikit-optimize`).

---

## 📌 Por que usar um ambiente isolado (`mota_venv`)?

O cálculo do MOTA exige bibliotecas científicas e de rastreamento com restrições rígidas de versão:
- **`numpy>=2.2.0,<2.3.0`**: Versão específica compatível com a `numba` e a `ensemble-boxes`.
- **`motmetrics`**: Exige patch de compatibilidade para `np.asfarray`.
- **`boxmot`**: Gerenciador de trackers (ByteTrack, BoT-SORT, OC-SORT) com dependências específicas de rastreamento.

Para evitar conflitos com as dependências globais de treinamento do projeto, **utilizamos um ambiente isolado (`mota_venv`) com `requirements_mota.txt`**.

> 📌 **Nota sobre alinhamento de rótulos do MOT (`labels.txt`):** O script `ajuste_parametros_mota.py` lê dinamicamente o arquivo `labels.txt` associado ao Ground Truth de cada vídeo para mapear as classes 1-based do formato MOT (onde a linha 1 representa `class_id 1` e a linha 2 representa `class_id 2`) para o índice 0-based do modelo YOLO (`0: bee`, `1: pollen`), assegurando que variações na ordem dos rótulos em `labels.txt` entre diferentes vídeos de validação não afetem a otimização dos hiperparâmetros.


---

## 🚀 Configuração do Ambiente

Execute uma única vez no terminal a partir da raiz do repositório:

```powershell
# 1. Criar o ambiente isolado com Python 3.13
py -3.13 -m venv mota_venv

# 2. Instalar as dependências do MOTA
.\mota_venv\Scripts\python.exe -m pip install -r requirements_mota.txt
```

> 💡 **Nota sobre GPU (CUDA):** Caso sua GPU seja uma geração recente (ex: série RTX 50xx Blackwell), o PyTorch pode utilizar fallback automático para CPU (`os.environ["CUDA_VISIBLE_DEVICES"] = ""`) para evitar exceções de kernels CUDA não compilados.

---

## 💻 Script `ajuste_parametros_mota.py` e Otimização Multi-Cenas / Multi-Horários

O script lê os vídeos da pasta de validação (`validation`), agrupados por taxas de quadros (`30FPS`, `40FPS`, `50FPS`, `60FPS`, `100FPS`, `120FPS`).

> 🌟 **Estratégia de Otimização Robusta e Estável (Média Penalizada pela Variância + Trava MOTA):**
> Cada vídeo do diretório FPS (ex: `11h/`, `14h/`, `16h/`, `17h/`) é rastreado e avaliado de forma **100% independente**.
> Para evitar que uma boa performance na manhã disfarce alucinações (falsos positivos em massa) à tarde:
> 1. **Trava Punitiva por Vídeo:** $\text{Score}_i = \max(0.0, \text{HOTA}_i + \text{MOTA}_i)$. Se o MOTA for negativo (excesso de alucinações), o score do vídeo é penalizado ou zerado.
> 2. **Média Penalizada pela Variância (Estabilidade Temporal):** O Otimizador Bayesiano (`gp_minimize`) maximiza o **Score Robusto**:
>    $$\text{Score}_{\text{Robusto}} = \mu_{\text{Score}} - (1.0 \times \sigma_{\text{Score}})$$
>    Isso força a escolha de parâmetros que entreguem **alta performance média ($\mu$) com baixa variância ($\sigma$) entre todos os horários**.

Os espaços de busca dos hiperparâmetros são definidos em **`src/mota_tuning/tracker_search_spaces.yaml`**. Ao final da otimização de cada FPS, são gerados no mesmo diretório de saída:
1. **Arquivo YAML (`bytetrack_30FPS_marco.yaml`):** Contém os melhores parâmetros encontrados, métricas médias (`metrics`), pontuação robusta (`score_robust`, `mu_score`, `std_score`) e o detalhamento individual por horário (`metrics_por_cena`).
2. **Arquivo CSV de Trials (`bytetrack_30FPS_marco_trials.csv`):** Registra o histórico completo de convergência de cada iteração da Otimização Bayesiana (`trial`, `score_robust`, `mu_score`, `std_score`, `hota_med`, `mota_med`, `idf1_med` e o valor exato de cada hiperparâmetro testado), permitindo a plotagem imediata de gráficos de aprendizado/convergência.





> **Nota sobre o Norfair:** O algoritmo Norfair foi descontinuado e removido do pipeline de tuning devido a exigências rígidas de dependências legadas (`numpy<2.0.0` e `rich<15.0.0`), que conflitam diretamente com o ecossistema moderno do BoxMOT, CuPy CUDA 12.x e NumPy 2.x.

> 💡 **Decisão de Projeto sobre o BoTSORT:**
> - `use_cmc=False`: A câmera do experimento é estática e fixada na entrada da colmeia. Desativar a compensação de movimento da câmera (*Camera Motion Compensation* via algoritmo ECC) elimina avisos de não-convergência (`ECC did not converge`) e reduz drasticamente o tempo de processamento por frame.
> - `with_reid=False`: Rastreamento configurado de forma exclusivamente geométrica (IoU + Filtro de Kalman), sem dependência de extração de embeddings ou modelo ReID.

---

## ⚙️ Argumentos da CLI

| Argumento | Tipo | Obrigatório | Padrão | Descrição / Referência no Código |
| :--- | :---: | :---: | :---: | :--- |
| `--limpeza` / `-limpeza` | `bool` | Não | `False` | Se `True`, ativa o pipeline de limpeza pré-tracking (`executar_pipeline_limpeza_deteccoes`). Padrão: `False` (linha 910 em [ajuste_parametros_mota.py](file:///home/marcos.veniciu/melipona-tracking/src/mota_tuning/ajuste_parametros_mota.py#L910), implementado nas linhas 423-449 e aplicado na linha 718 de [ajuste_parametros_mota.py](file:///home/marcos.veniciu/melipona-tracking/src/mota_tuning/ajuste_parametros_mota.py#L718)). |
| `--validation_dir` | `str` | **Sim** | — | Diretório dos vídeos de validação (ex: `mota_videos/marco/validation`). |
| `--model_path` | `str` | **Sim** | — | Caminho para o modelo YOLO treinado (arquivo `.pt`). |
| `--trackers` | `str` | Não | `all` | Lista de trackers a otimizar (`all`, `bytetrack`, `ocsort`, `botsort`, `sort`, `hydatabytetrack`). |
| `--n_calls` | `int` | Não | `50` | Quantidade total de iterações do `gp_minimize` por tracker. |
| `--n_random_starts` | `int` | Não | `15` | Número de explorações aleatórias iniciais por tracker. |
| `--slice_size` | `int` | Não | `416` | Tamanho do slice do SAHI em pixels. |
| `--batch_size` | `int` | Não | `32` | Tamanho do lote para inferência do SAHI. |
| `--device` | `str` | Não | `GPU` | Dispositivo de inferência (`GPU`, `CPU`, `gpu` ou `cpu`). Caso escolha `GPU`, mapeia para `cuda:0` internamente. |
| `--output_temp_dir` | `str` | Não | `./temp_sahi_tuning` | Diretório temporário para armazenamento dos arquivos `.pickle` de predição fatiada (excluído automaticamente ao fim do processo). |


---

## 📝 Exemplos de Uso

### Teste rápido de verificação para todos os trackers usando CPU (2 iterações)
```bash
.venv_mota/bin/python src/mota_tuning/ajuste_parametros_mota.py \
  --validation_dir "mota_videos/marco/validation" \
  --model_path "Modelos/dataset_v15/yolo26n/treino_normal/2026-07-17-H22-M21/weights/best.pt" \
  --trackers all \
  --device CPU \
  --n_calls 2 --n_random_starts 1
```

### Execução oficial de ajuste para todos os trackers (Março)
```bash
.venv_mota/bin/python src/mota_tuning/ajuste_parametros_mota.py \
  --validation_dir "mota_videos/marco/validation" \
  --model_path "Modelos/dataset_v15/yolo26n/treino_normal/2026-07-17-H22-M21/weights/best.pt" \
  --trackers all \
  --n_calls 50 --n_random_starts 15 \
  --output_temp_dir "./temp_sahi_marco"
```

### Execução de ajuste especificamente para ByteTrack e Norfair
```bash
.venv_mota/bin/python src/mota_tuning/ajuste_parametros_mota.py \
  --validation_dir "mota_videos/dezembro/validation" \
  --model_path "Modelos/dataset_v15/yolo26n/treino_normal/2026-07-17-H22-M21/weights/best.pt" \
  --trackers bytetrack norfair \
  --n_calls 50 --n_random_starts 15 
```
