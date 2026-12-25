# 📁 src/tuning_model

---

## 🎯 Visão Geral (The Blueprint)

Este módulo é responsável por executar o *hyperparameter tuning* (ajuste fino) de modelos **YOLO** (ex: `yolo26n`, `yolo26x`, `yolo11`) e **RT-DETR** (ex: `rtdetr-l`, `rtdetr-x`) para mitigar o *overfitting* e encontrar as melhores combinações de regularização e *data augmentation*.

Ele orquestra o processo reaproveitando a infraestrutura de extração do dataset, detecta dinamicamente a classe de arquitetura correta (`YOLO` ou `RTDETR` da Ultralytics), e executa a busca Bayesiana com Ray Tune com suporte a fallback de algoritmo genético. Ao final, exporta estruturadamente os hiperparâmetros ótimos, relatórios e métricas de inferência.

---

## 🏗️ Arquitetura e Fluxo de Dados

O fluxo operacional do script de tuning ocorre da seguinte forma:

* **Entrada:** Um dataset referenciado no script (`DATASET_ALVO`) ou via CLI (`-dataset`), e os pesos base de um modelo pré-treinado YOLO ou RT-DETR (`MODELO_BASE` ou via `-model`).
* **Processamento:** 
  1. Extração do dataset usando a função `preparar_dataset`.
  2. Resolução dinâmica da classe do modelo (`RTDETR` se houver `"rtdetr"` no identificador, senão `YOLO`).
  3. Seleção dinâmica do espaço de busca (`ESPACO_DE_BUSCA_RTDETR` vs `ESPACO_DE_BUSCA_YOLO`) e pontos iniciais (`PONTOS_INICIAIS_RTDETR` vs `PONTOS_INICIAIS_YOLO`) baseando-se no modelo especificado (`-model`).
  4. Execução da busca Bayesiana via `model.tune()` com espaço de busca otimizado e pontos iniciais priorizados.
* **Saída:** Organizada estruturadamente na seguinte hierarquia:
  ```text
  experimentos/
  └── {dataset}/                          # ex: dataset_v17
      └── {modelo}/                       # ex: yolo26n ou rtdetr-l
          └── {ano}-{mes}-{dia}-H{hora}-M{minuto}/  # ex: 2026-09-19-H16-M55
              ├── best_hyperparameters.yaml
              ├── args.yaml
              ├── progress.csv
              ├── relatorio_metricas.pdf   # Relatório de inferência do melhor modelo
              └── relatorio_tuning.pdf     # Relatório em PDF do processo de tuning
  ```
* **Limpeza Automática:** O diretório temporário do Ultralytics (`runs/`) é removido automaticamente ao término da cópia dos artefatos.

**Reference Note:** [[meliponatracking_2026-07-14_yolo-tuning-sdd]]

```mermaid
sequenceDiagram
    participant User as Desenvolvedor
    participant Compose as Docker Compose
    participant Script as Script executar_tuning
    participant Prepara as Funcao prepara_dataset
    participant Model as Ultralytics (YOLO / RT-DETR)

    User->>Compose: docker compose run --rm melipona-tuner
    Compose->>Script: Inicializa Python Script
    Script->>Prepara: prepara_dataset(DATASET_ALVO)
    Prepara-->>Script: Dataset (data.yaml) em em_treino/
    Script->>Model: model.tune(epochs, patience, iter, space)
    Model-->>Script: Gera resultados temporarios
    Script->>Script: Organiza hiperparametros finais
    Script->>Script: Remove pasta temporaria
    Script-->>Compose: Finaliza conteiner
    Compose-->>User: Processo Concluido com Sucesso
```

---

## 🚀 Como Executar

### ⚙️ Opções de Linha de Comando (CLI)

O script suporta passagem de argumentos via CLI para flexibilidade total de execução:

| Parâmetro | Flag Curta | Padrão | Descrição |
| :--- | :--- | :--- | :--- |
| `--model` | `-m` | `yolo26n.pt` | Modelo base (`yolo26n`, `yolo26x`, `rtdetr-l`, `rtdetr-x.pt`, etc.) |
| `--dataset` | `-d` | `dataset_v17.yaml` | Nome do dataset YAML a ser preparado e utilizado |
| `--epochs` | `-e` | `50` | Número de épocas de treino por trial |
| `--batch` | `-b` | `16` | Tamanho do lote (batch size) por trial |
| `--imgsz` | | `720` | Resolução das imagens de entrada |
| `--iterations` | `-i` | `100` | Número total de trials a avaliar no tuning |

---

### 🖥️ Via tmux (Recomendado para Execução no Servidor Sem Docker)

Para executar o tuning em segundo plano no servidor remoto, permitindo desconectar a sessão SSH ou fechar o computador sem interromper o processo:

1. **Criar uma sessão do tmux**:
   ```bash
   tmux new -s tuning_abelhas
   ```
2. **Ativar o ambiente virtual e iniciar o tuning**:
   ```bash
   source .venv/bin/activate

   # Exemplo 1: Tuning com RT-DETR-L
   python -m src.tuning_model.executar_tuning -model rtdetr-l -dataset dataset_v17.yaml

   # Exemplo 2: Tuning com YOLO26n (padrão)
   python -m src.tuning_model.executar_tuning

   # Exemplo 3: Tuning customizado com batch menor para GPUs com menos VRAM
   python -m src.tuning_model.executar_tuning -model rtdetr-l -b 16 -e 40 -i 50
   ```
3. **Desconectar da sessão (Detach)**:
   Aperte a combinação `Ctrl + B` e em seguida a tecla `D`. O processo continuará rodando normalmente em segundo plano e você poderá fechar a conexão SSH.

4. **Reconectar à sessão (Attach)**:
   Para acompanhar a saída do tuning a qualquer momento ao retornar ao servidor:
   ```bash
   tmux attach -t tuning_abelhas
   ```

5. **Ver o Histórico / Rolar a Tela (Copy Mode)**:
   - Aperte **`Ctrl + B`**, solte as teclas e aperte **`[`** (colchete esquerdo).
   - Use a **roda do mouse**, **setas do teclado** ou **Page Up / Page Down** para navegar pelo histórico.
   - Para sair desse modo e voltar a digitar, aperte **`q`** ou **`Esc`**.

6. **Fechar / Encerrar a sessão (Kill)**:
   - Estando **dentro** do tmux: digite `exit` e tecle Enter.
   - De **fora** do tmux: `tmux kill-session -t tuning_abelhas`

---

### 🐳 Via Docker Compose

Caso o ambiente Docker possua o `nvidia-container-toolkit` configurado com acesso à GPU:

```bash
docker compose run --rm melipona-tuner
```

---

### 💻 Via Ambiente Virtual Local (Venv em primeiro plano)

Caso necessite debugar o tuning localmente de forma síncrona:

1. Ative sua venv:
   ```bash
   source .venv/bin/activate
   ```
2. Execute o script com os argumentos desejados:
   ```bash
   python -m src.tuning_model.executar_tuning -model rtdetr-l -dataset dataset_v17.yaml
   ```
