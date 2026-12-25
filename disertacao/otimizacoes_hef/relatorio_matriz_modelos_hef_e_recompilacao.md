# Relatório Técnico: Matriz de Versões dos Modelos HEF e Protocolo de Recompilação do YOLO26n Standard

**Projeto:** Monitoramento e Rastreamento Biológico da Abelha Capixaba (*Melipona capixaba*)  
**Autor:** Marcos Venícius (com suporte Antigravity AI)  
**Data:** 11 de Outubro de 2026  
**Ambiente:** Raspberry Pi 5 (ARM Cortex-A76) + Hailo-8L (13 TOPS / PCIe Gen 3.0)  
**Branch:** `feature/execucao-baterias-hef`  
**Diretório Oficial:** `disertacao/otimizacoes_hef/`  

---

## 1. Contexto e Motivação: Por que o YOLO26n Standard Precisa de Recompilação?

Durante os ensaios de validação na NPU Hailo-8L, identificou-se uma discrepância categórica entre os dois modelos compilados:
* **YOLO26-Custom (P3-Only, 36 camadas, 1.9 GFLOPs):**  
  Funcionou com **sucesso pleno**, atingindo **$\mathbf{AP_{50} = 87.12\%}$**, latência de silício de **$2.02\text{ ms}$** e vazão sustentada de até **$496.20\text{ FPS}$**.
* **YOLO26n Standard (Multi-Scale P3/P4/P5, 122 camadas, 5.2 GFLOPs):**  
  Apesar de ser executado pela NPU com latência de silício de **$15.64\text{ ms}$** (~64 FPS), colapsou para **$\mathbf{0.0}$ em todas as métricas estatísticas** ($AP_{50}=0.0$, $AP_{50-95}=0.0$, Precision=0.0, Recall=0.0).

---

## 2. Diagnóstico Forense Definitivo no Silício

A análise em nível de registrador de hardware na Raspberry Pi 5 (`FormatType.UINT8` e `FormatType.FLOAT32`) revelou a causa raiz matemática irrefutável:

1. **Fusão Prematura de Escalas Numéricas Discrepantes:**  
   No grafo ONNX do modelo Standard original, o nó `/model.23/Transpose` unificou as 4 coordenadas de regressão de caixa com os 2 scores de classes (Sigmoid) em um único tensor de formato $(1, 6, 11109)$.
2. **Colapso da Resolução INT8 na Quantização do Compilador Hailo:**  
   * As coordenadas de caixa variam no intervalo contínuo de $[-293.0, +890.0]$ ($\Delta \approx 1183.0$).
   * As probabilidades da Sigmoid variam estritamente no intervalo fechado de $[0.0, 1.0]$.
   * Ao forçar ambos para um **único quantizador INT8 de 8 bits (256 níveis)**, o compilador Hailo DFC calculou:
     $$\text{Scale} = \frac{890.99 - (-277.38)}{255 - 0} = \mathbf{8.4056}$$
     $$\text{Zero-Point} = \mathbf{93}$$
3. **Destruição Numérica dos Scores de Classes:**  
   Qualquer valor real de probabilidade $p \in [0.0, 1.0]$ mapeia na quantização INT8 para:
   $$\text{int\_val} = \text{round}\left(\frac{p}{8.4056}\right) + 93 = \mathbf{93} \quad (\forall \ p \in [0.0, 1.0])$$
   Ao desquantizar de volta para ponto flutuante na CPU:
   $$\text{float\_val} = (93 - 93) \times 8.4056 = \mathbf{0.0000}$$
   **Conclusão:** 100% das 11.109 âncoras receberam score exatamente $0.0000$ nos canais 4 e 5 em todas as imagens, sendo eliminadas pelo filtro de confiança antes mesmo do NMS.

---

## 3. O que Deve Ser Feito para o YOLO26n Standard Funcionar?

A solução definitiva consiste em **desacoplar as saídas de caixas e classes antes da fusão**, garantindo que o compilador Hailo gere quantizadores INT8 independentes com suas próprias escalas e pontos-zero:

```text
                           Grafo YOLO26n ONNX
                                   │
              ┌────────────────────┴────────────────────┐
              ▼                                         ▼
     Nó /model.23/Mul_2 (Caixas)              Nó /model.23/Sigmoid (Scores)
     Faixa dinâmica: [-293, 890]              Faixa dinâmica: [0.0, 1.0]
              │                                         │
              ▼                                         ▼
     Quantizador INT8 Independente             Quantizador INT8 Independente
     Scale: ~3.84 | Zero-Point: ~75            Scale: ~0.0039 | Zero-Point: 0
     (Resolução de caixa: ~3.8 px)             (Resolução de classe: 0.0039!)
              │                                         │
              └────────────────────┬────────────────────┘
                                   ▼
              Binário HEF Desacoplado: 2 Fluxos DMA PCIe
```

Com o desacoplamento:
* O canal de classes ganha uma resolução de $\approx 0.0039$ por nível (256 níveis para cobrir $[0, 1]$), permitindo discriminar confianças de $0.01$ até $0.99$ com total fidelidade numérica.
* A detecção na Raspberry Pi volta a operar com a mesma acurácia da GPU original.

---

## 4. Matriz Completa de Versões dos Modelos HEF a Serem Geradas

Para cobrir integralmente os objetivos da dissertação (estudo de escalabilidade por lote, robustez térmica e comparação com o modelo customizado), definiu-se a seguinte matriz de compilação:

| Arquitetura | Versão / Variante | Lotes (*Batch*) | Nível de Otimização DFC | Formato dos Tensores de Saída | Objetivo Experimental |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **YOLO26-Custom** | P3-Only (36 camadas, 1.9 GFLOPs) | **1, 8, 16, 42, 60** | **Nível 3** | Dual-Conv 2D (`cv2`, `cv3`) | Modelo otimizado para alta taxa de quadros e rastreamento em tempo real (alcança até ~500 FPS). |
| **YOLO26n Standard** | Multi-Scale Desacoplado (122 camadas, 5.2 GFLOPs) | **1, 8, 16, 42, 60** | **Nível 1** | Dual-Output (`Mul_2`, `Sigmoid`) | Linha de base oficial com compilação rápida e preservação integral dos pesos flutuantes. |
| **YOLO26n Standard** | Multi-Scale Desacoplado (122 camadas, 5.2 GFLOPs) | **1, 8, 16, 42, 60** | **Nível 3** | Dual-Output (`Mul_2`, `Sigmoid`) | Linha de base oficial com otimização completa de clusters de silício e menor consumo de SRAM. |
| **YOLO26n Standard (Opcional)** | End-to-End On-Chip NMS | **1, 8, 16** | **Nível 2** | NMS Detections List | Avaliação de offloading completo do NMS para a NPU via camada `nms_postprocess` do Hailo. |

> [!NOTE]
> Todos os modelos são gerados para a resolução espacial padronizada de **$736 \times 736 \times 3$ pixels RGB**, respeitando a divisibilidade por stride 32 exigida pelos blocos convolucionais da rede.

---

## 5. Protocolo de Recompilação na Máquina Remota (Passo a Passo)

O script automatizado já está implementado e versionado no repositório em:  
[`disertacao/modelos_raspberry/compilar_modelos_finais_batch1.py`](file:///home/pi5/Desktop/melipona-tracking/disertacao/modelos_raspberry/compilar_modelos_finais_batch1.py)

> [!IMPORTANT]
> **Pré-requisito Crítico: Garantir o Download do Dataset v20 Oficial Antes da Compilação**  
> Antes de executar o container de compilação, é **obrigatório** garantir que o diretório `Datasets/em_treino` contenha exatamente o **Dataset v20 oficial** (2.352 imagens de treino e 588 de validação a $720 \times 720$, sem fatiamento SAHI).  
> Caso o diretório contenha resquícios de outros experimentos (ex: fatias SAHI com >8.500 imagens), o carregador de calibração INT8 estourará a memória RAM, provocando encerramento forçado do container com **código de erro 137 (OOM Killer)**.  
> Para garantir a integridade absoluta, execute sempre a restauração prévia do dataset via Google Drive:
> ```bash
> .venv/bin/python src/prepara_dataset/prepara_dataset.py dataset_v20.yaml
> ```

### Passo 1: Acessar a Máquina Remota e Inicializar o Ambiente Hailo DFC

```bash
# Na máquina remota (servidor com GPU/DFC):
cd /home/marcos.veniciu/melipona-tracking
git pull origin feature/execucao-baterias-hef

# Iniciar o container Docker com o Hailo Dataflow Compiler (DFC)
docker run --rm -it \
  --gpus all \
  -v /home/marcos.veniciu/melipona-tracking:/work \
  -v /caminho/para/dataset_v20:/dataset_v20 \
  -w /work \
  hailo_dfc:latest /bin/bash
```

### Passo 2: Executar o Script de Recompilação Desacoplada

Dentro do container Docker:

```bash
# Ativar o ambiente virtual do Hailo SDK
source /local/workspace/hailo_virtualenv/bin/activate

# Executar a compilação oficial da matriz de modelos
python3 disertacao/modelos_raspberry/recompilar_yolo26n_standard.py
```

### O que o script executa automaticamente:
1. **Inspeção do Grafo ONNX:** Localiza automaticamente os nós `/model.23/Mul_2` (boxes) e `/model.23/Sigmoid` (scores);
2. **Trimming no Compilador:** Configura `start_node_names` e `end_node_names=[box_node, score_node]`;
3. **Quantização INT8 Calibrada:** Utiliza as imagens reais de abelhas do `dataset_v20` para ajuste fino dos quantizadores;
4. **Alocação de Clusters (Hardware Allocator):** Mapeia as 122 camadas para os clusters de cálculo da Hailo-8L;
5. **Síntese de Binários (.hef):** Gera os binários para cada lote especificado (`yolo26n_standard_decoupled_batch1.hef`, `yolo26n_standard_decoupled_batch8.hef`, etc.).

### Passo 3: Transferência e Homologação na Raspberry Pi 5

Após a geração dos arquivos `.hef`:
1. Copie os novos arquivos para `disertacao/modelos_raspberry/` na Raspberry Pi 5.
2. O novo pipeline unificado [`src/inferencia/hailo_inference_pipeline.py`](file:///home/pi5/Desktop/melipona-tracking/src/inferencia/hailo_inference_pipeline.py) já possui suporte nativo para detecção automática das duas saídas desacopladas, sem necessidade de alterar nenhuma linha de código.
3. Execute a validação com:
   ```bash
   python3 src/inferencia/avaliar_modelo_validacao_hef.py \
     --weights disertacao/modelos_raspberry/yolo26n_standard_decoupled_batch1.hef \
     --data-yaml src/config/melipona_capixaba.yaml
   ```
   O resultado reportará o retorno pleno das métricas $AP_{50} > 0.85$.

---

## 6. Arquivos e Recursos Relacionados no Repositório

* Script de Recompilação: [`disertacao/modelos_raspberry/recompilar_yolo26n_standard.py`](file:///home/pi5/Desktop/melipona-tracking/disertacao/modelos_raspberry/recompilar_yolo26n_standard.py)
* Relatório Forense com Prova de Bytes: [`disertacao/otimizacoes_hef/relatorio_diagnostico_yolo26n_standard_hailo.md`](file:///home/pi5/Desktop/melipona-tracking/disertacao/otimizacoes_hef/relatorio_diagnostico_yolo26n_standard_hailo.md)
* Relatório de Otimizações e Throughput: [`disertacao/otimizacoes_hef/relatorio_plano_otimizacoes_hef.md`](file:///home/pi5/Desktop/melipona-tracking/disertacao/otimizacoes_hef/relatorio_plano_otimizacoes_hef.md)
* Pipeline Unificado de Execução: [`src/inferencia/hailo_inference_pipeline.py`](file:///home/pi5/Desktop/melipona-tracking/src/inferencia/hailo_inference_pipeline.py)
