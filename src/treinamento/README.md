---
project: "melipona-tracking"
branch: "refactor/organize-training-artifacts"
version: "1.1.0"
date: "2026-07-15"
status: "Active"
type: "docs"
tags:
  - "documentacao"
---
# 📁 src/treinamento

---

## 🎯 Visão Geral (The Blueprint)

Este módulo é responsável por orquestrar em lote (batch orchestration) o pipeline de preparação, treinamento e inferência pós-treino de modelos YOLO para detecção de abelhas sem ferrão *Melipona*. Ele automatiza o ciclo completo de treinamento ponta a ponta de maneira robusta, realizando a limpeza preventiva de memória GPU/RAM pós-treinamento e organizando os artefatos gerados pelo YOLO de acordo com os padrões definidos pelo projeto.

---

## 🏗️ Arquitetura e Fluxo de Dados

O fluxo operacional do script de treinamento ocorre da seguinte forma:

* **Entrada:** 
  * Nomes dos datasets passados por parâmetro (que devem existir como arquivos YAML em `Datasets/criados/`).
  * Nome do modelo YOLO base a ser treinado.
  * (Opcional) Arquivo de hiperparâmetros YAML de tuning.
* **Saída:** Pesos do modelo treinados (`best.pt`, `last.pt` salvos em `Modelos/<nome_modelo>/weights/`), relatórios de métricas (`results.csv`, `results.png`), hiperparâmetros (`args.yaml`), dados de inferência/gráficos (`confusion_matrix.png`, etc.) organizados em subdiretórios específicos e relatório de métricas em PDF (`relatorio_metricas.pdf`).

**Reference Note:** [[meliponatracking_2026-07-02_organize-training-artifacts-adr]]

```mermaid
graph TD
    A["CLI Args (-dataset, -model, -hp)"] --> B["carregar_lista_treinamentos()"]
    B -->|"TreinoConfig DTOs"| C["Loop de Execução (main)"]
    C --> D["preparar_dataset()"]
    D -->|"Extrai arquivos"| E["preparar_data_yaml_val_key()"]
    E --> F["YOLO.train() & YOLO.val()"]
    F -->|"Artefatos brutos"| G["organizar_artefatos()"]
    G -->|"hyperparameters/ metrics/ train_inference/"| H["run_inference_pipeline()"]
    H -->|"relatorio_metricas.pdf"| I["Limpeza de Memória GPU/RAM"]
```

---

## 🗂️ Mapeamento de Componentes

### 📄 Arquivos Chave

#### `📄 treinamento.py`

* **Responsabilidade:** Arquivo central de orquestração que processa os pipelines de treinamento YOLO.
* **Principais Funções/Classes:**
    * `TreinoConfig`: DTO (DataClass) que define e tipifica os parâmetros de um treinamento configurado.
    * `carregar_lista_treinamentos()`: Valida os datasets fornecidos por argumento e retorna a lista de DTOs dos datasets válidos existentes em `Datasets/criados/`.
    * `organizar_artefatos()`: Organiza os arquivos gerados pelo Ultralytics pós-treino em subdiretórios dedicados.
    * `executar_treinamento_yolo()`: Configura parâmetros avançados de reproduzibilidade científica, executa treino, validação, gera curvas de loss e executa auditoria final gerando o PDF de métricas. Suporta tanto modelos padrão (`.pt`) quanto arquiteturas customizadas (`.yaml`) com transferência de pesos compatíveis.
* **Dependências Críticas:** `ultralytics` (YOLO), `torch`, `PyYAML`.

#### `📄 bateria_treinamento.py`

* **Responsabilidade:** Orquestra a execução sequencial em lote de múltiplos treinamentos a partir de fila declarativa em YAML ou bateria padrão de artigos, garantindo resiliência a falhas, validação prévia e registro cumulativo (modo append) dos resultados em Markdown.
* **Principais Funcionalidades:**
    * **Fila Declarativa YAML (`--config` / `-c`):** Lê uma lista customizada de treinamentos onde cada item define explicitamente seu modelo, dataset, hiperparâmetros, épocas e batch size.
    * **Validação Estática de Pré-voo (Nível 1):** Valida antes de alocar GPU se todos os datasets em `Datasets/criados`, modelos e caminhos de hiperparâmetros existem no disco.
    * **Smoke Test Dinâmico (Nível 2 - `--smoke-test N`):** Roda um mini-treino rápido de $N$ épocas em diretório temporário descartável para estressar CUDA/VRAM antes de iniciar o lote longo.
    * **Execução Resiliente a Falhas:** Se um modelo falhar no meio da fila (ex: OOM), registra o erro no relatório Markdown, força a limpeza de VRAM (`torch.cuda.empty_cache()`) e prossegue para os próximos treinos da lista.
    * **Relatório Cumulativo Markdown (`--relatorio` / `-r`):** Registra ou anexa os treinamentos (sucessos e falhas) no arquivo especificado sem sobrescrever histórico prévio.
    * **Limpeza Preventiva de Memória:** Executa `gc.collect()` e `torch.cuda.empty_cache()` obrigatoriamente entre cada treinamento.



---

## 🚀 Como Executar o Treinamento

O script exige a especificação dos datasets, do modelo base e do arquivo de hiperparâmetros a ser utilizado.

### 🖥️ Execução via tmux (Recomendado para Servidores)

Para executar o treinamento em segundo plano no servidor remoto, permitindo desconectar a sessão SSH sem interromper o processo:

1. **Criar uma sessão do tmux**:
   ```bash
   tmux new -s treino_abelhas
   ```
2. **Ativar o ambiente virtual e iniciar o treinamento** (usando um dos comandos da seção de Exemplos abaixo).
3. **Desconectar da sessão (Detach)**:
   Aperte a combinação `Ctrl + B` e em seguida a tecla `D`. O processo continuará rodando normalmente em segundo plano.
4. **Reconectar à sessão (Attach)**:
   ```bash
   tmux attach -t treino_abelhas
   ```
5. **Ver o Histórico / Rolar a Tela (Copy Mode)**:
   O scroll do mouse fica bloqueado por padrão para não quebrar a interface do terminal. Para rolar para cima e ver o histórico de logs:
   - Aperte **`Ctrl + B`**, solte as teclas e aperte **`[`** (colchete esquerdo).
   - Agora você pode usar a **roda do mouse**, **setas do teclado** ou **Page Up / Page Down** para navegar pelo histórico.
   - Para sair desse modo e voltar a digitar, aperte **`q`** ou **`Esc`**.
6. **Fechar / Encerrar a sessão (Kill)**:
   Quando o processo terminar e você não precisar mais daquela janela:
   - Estando **dentro** do tmux, basta digitar `exit` e apertar Enter.
   - Ou, de **fora** do tmux, digite: `tmux kill-session -t treino_abelhas`

---

### Parâmetros Suportados

* **`-dataset`**: Lista de datasets a serem treinados.
  * *Exemplo:* `-dataset dataset_v11` ou `-dataset [dataset_v11, dataset_v12]`
* **`-model`**: Nome do modelo base a ser usado (famílias YOLO e RT-DETR).
  * *Exemplo:* `-model yolo26n`, `-model yolo26x`, `-model rtdetr-l` ou `-model rtdetr-l.pt`
* **`--hyperparameters` ou `-hp`**: (**Obrigatório**) Caminho para o arquivo YAML contendo os hiperparâmetros. O tipo de arquivo passado define o comportamento do script:
  * **Iniciar Novo Treinamento**: Passe o arquivo gerado ao final do Tuning (ex: `best_hyperparameters.yaml`) ou arquivo de argumentos customizados (ex: `args_rt_dert.yaml`). O script irá gerar uma nova pasta com timestamp e iniciará o treinamento do zero.
  * **Retomar Treinamento Anterior (Resume)**: Passe o arquivo de argumentos gerado em um treino prévio (ex: `args.yaml`). O script lerá a pasta e o nome originais e continuará o treinamento a partir do último estado salvo (`last.pt`).
* **`--epochs`**: (Opcional) Sobrescreve o número de épocas de treinamento (ex: `--epochs 1` para teste de memória/tempo ou `--epochs 50`).
* **`--batch`**: (Opcional) Sobrescreve o tamanho do lote de treinamento (ex: `--batch 12`).
* **`--dry-run`**: (Opcional) Simula a execução sem rodar o treinamento propriamente dito.

### Exemplos de Comando

**1. Iniciar Novo Treinamento com Hiperparâmetros de Tuning:**
```bash
python src/treinamento/treinamento.py -dataset dataset_v15 -model yolo26n -hp experimentos/dataset_v15/yolo26n/2026-07-18-H11-M45/best_hyperparameters.yaml
```

**2. Retomar Treinamento Anterior (Resume):**
```bash
python src/treinamento/treinamento.py -dataset dataset_v15 -model yolo26l -hp Modelos/dataset_v15/yolo26l/treino_normal/2026-07-18-H12-M59/hyperparameters/args.yaml
```

**3. Executar Bateria Completa de Modelos (Artigo) via tmux:**
```bash
python src/treinamento/bateria_treinamento.py -r relatorio_artigo.md
```

**4. Validar Bateria sem Treinar (Dry-Run):**
```bash
python src/treinamento/bateria_treinamento.py -r relatorio_artigo.md --dry-run
```

**5. Executar Fila Customizada via Arquivo YAML:**
```bash
python src/treinamento/bateria_treinamento.py -c fila_treinamentos.yaml -r relatorio_experimento.md
```

**6. Executar Fila com Pré-voo Dinâmico (Smoke Test de 1 época por modelo):**
```bash
python src/treinamento/bateria_treinamento.py -c fila_treinamentos.yaml --smoke-test 1 -r relatorio_experimento.md
```

#### Exemplo de Arquivo YAML de Fila (`fila_treinamentos.yaml`):
```yaml
treinamentos:
  - modelo: yolo26n
    dataset: dataset_v19
    parametros: melipona-tracking/experimentos/dataset_v17/yolo26n/2026-08-26-H20-M23/best_hyperparameters.yaml
    epochs: 100
    batch: 16
    nome_exibicao: "YOLO26n Baseline"

  - modelo: rtdetr-l
    dataset: dataset_v19
    parametros: melipona-tracking/experimentos/dataset_v17/rtdetr-l/2026-09-21-H03-M24/best_hyperparameters.yaml
    epochs: 100
    batch: 8
    nome_exibicao: "RT-DETR Otimizado"
```


## 🧠 Decisões de Design & Trade-offs

* **Decisão:** Injeção de dependências via parâmetros opcionais nas funções de ciclo de execução (`preparar_dataset_fn`, `yolo_class`).
* **Motivo:** Evita o acoplamento forte com os pacotes externos e facilita a simulação e o mock em testes unitários.
* **Trade-off:** Adiciona uma pequena complexidade nas assinaturas das funções internas da camada de script de orquestração.

* **Decisão:** Remoção do cálculo de MOTA e da flag `treinado_antes` do arquivo YAML.
* **Motivo:** Aplicação do princípio de responsabilidade única (SRP), tornando o processo de treinamento limpo e independente de estados gravados. A avaliação de rastreamento (tracking) agora ocorre de maneira isolada.

---

## 🧪 Estratégia de Testes

* **Tipo de Teste dominante:** Testes unitários utilizando o framework `Pytest` localizado em `tests/test_treinamento.py`.
* **Cenários Críticos:**
    * Organização de artefatos estruturada e resiliente na presença ou ausência de arquivos específicos.
    * Tratamento correto de exceções em caminhos de arquivo inexistentes.
* **Estratégia de Mocking:** Utilização do fixture `tmp_path` do pytest para emulação isolada do sistema de arquivos físico.
