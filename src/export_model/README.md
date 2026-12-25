# Exportador de Modelos YOLO para TensorRT

Este módulo é responsável por exportar os modelos YOLO treinados (formato `.pt` do PyTorch) para arquivos otimizados do **TensorRT (`.engine`)**, permitindo inferências de altíssima performance em GPUs NVIDIA (usando Tensor Cores).

O script realiza exportações automáticas em três formatos/precisões:
1. **FP32** (`best_fp32.engine`): Precisão total de ponto flutuante de 32 bits.
2. **FP16** (`best_fp16.engine`): Ponto flutuante de 16 bits. Reduz pela metade o tamanho do modelo e acelera drasticamente a inferência na GPU sem perdas significativas de precisão.
3. **INT8** (`best_int8.engine`): Quantização inteira de 8 bits. Executa inferência ultrarrápida usando calibração pós-treino a partir das imagens de validação do dataset.

---

## 🚀 Como Usar

### Pré-requisitos
Certifique-se de que está utilizando o ambiente virtual correto (**`.venv_mota`**), pois é ele quem possui as bibliotecas necessárias instaladas (incluindo `ultralytics` e dependências do TensorRT).

Para ativá-lo:
```bash
source .venv_mota/bin/activate
```

### Comando de Execução
Execute o script a partir da raiz do projeto:

```bash
python src/export_model/export_model.py -model <caminho_do_modelo_pt> -dataset <nome_do_dataset>
```

#### Parâmetros:
* `-model` ou `--model` (Obrigatório): Caminho absoluto ou relativo para o arquivo de pesos do modelo do PyTorch (`.pt`).
* `-dataset` ou `--dataset` (Obrigatório): Nome do arquivo do dataset (ex: `dataset_v15` ou `dataset_v15.yaml`) usado para calibrar e obter a acurácia correta do modelo quantizado em INT8.
* `-batch` ou `--batch` (Opcional): Batch size máximo otimizado para o perfil dinâmico da engine TensorRT (default: `128`). Permite a inferência dinâmica com qualquer batch size menor ou igual a este valor.

### Exemplo Prático:
```bash
python src/export_model/export_model.py \
  -model Modelos/dataset_v15/yolo26n/treino_normal/2026-07-18-H12-M59/weights/best.pt \
  -dataset dataset_v15
```

---

## 📂 Estrutura de Saída

Os modelos exportados serão salvos em um diretório chamado `engine_models` criado no mesmo local do arquivo `.pt` original:

```text
/caminho/do/modelo/weights/
├── best.pt
└── engine_models/
    ├── best_fp32.engine
    ├── best_fp16.engine
    └── best_int8.engine
```

---

## 🧠 Por que usar o TensorRT (`.engine`) em vez do ONNX (`.onnx`) na GPU?

* **Otimização de Grafo e Fusão de Camadas:** O TensorRT analisa e reconstrói o grafo da rede neural, fundindo operações redundantes (ex: Convolução + Ativação) em um único kernel de execução física na GPU.
* **Aproveitamento Nativo de INT8:** Ao contrário de runtimes ONNX genéricos que frequentemente sofrem overhead enviando dados para processamento em CPU (fallbacks de `Memcpy`), o TensorRT executa INT8 totalmente nos Tensor Cores de forma nativa e paralela.
* **Compatibilidade Dinâmica:** Os modelos são compilados com suporte a formatos dinâmicos de entrada, adequando-se perfeitamente a estratégias de fatiamento como o SAHI.
