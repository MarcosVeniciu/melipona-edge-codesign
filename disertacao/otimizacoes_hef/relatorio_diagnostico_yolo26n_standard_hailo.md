# Relatório Técnico-Científico: Diagnóstico Forense do Colapso do YOLO26n Standard na NPU Hailo-8L e Protocolo de Recompilação

**Projeto:** Monitoramento e Rastreamento Biológico Automatizado da Abelha Capixaba (*Melipona capixaba*)  
**Autor:** Marcos Venícius (com suporte Antigravity AI)  
**Data:** 11 de Outubro de 2026  
**Ambiente de Execução:** Raspberry Pi 5 + Hailo-8L (13 TOPS / PCIe AI HAT+)  
**Branch Ativa:** `feature/execucao-baterias-hef`  
**Dataset de Referência:** `dataset_v20` (588 imagens de validação a $736 \times 736$)  

---

## 1. Resumo Executivo e Definição da Anomalia

Durante a execução da bateria de validação experimental de inferência na NPU Hailo-8L (`bateria_hef_inferencia.yaml`), observou-se uma discrepância categórica entre os dois modelos avaliados:

* **YOLO26-Custom (P3-Only, Lotes 1, 2, 4 e 8):**  
  Apresentou **sucesso pleno**, atingindo **52 a 62 FPS**, latência de **16.1 ms a 19.1 ms**, e métricas de detecção sólidas:
  $$\mathbf{AP_{50} = 0.8712 \ (87.12\%)}, \quad \mathbf{Precision = 0.738}, \quad \mathbf{Recall = 0.8932} \quad (\text{classe } bee)$$
* **YOLO26n Standard (Multi-Scale P3/P4/P5, Lotes 1, 2, 4 e 8):**  
  Apesar de ser executado pela NPU com latência equivalente (~19.0 ms / 52 FPS), colapsou para **zero absoluto** em todos os indicadores estatísticos:
  $$\mathbf{Precision = 0.0}, \quad \mathbf{Recall = 0.0}, \quad \mathbf{F1 = 0.0}, \quad \mathbf{AP_{50} = 0.0}, \quad \mathbf{AP_{50-95} = 0.0}$$

Este documento formaliza as provas empíricas obtidas no silício da NPU, a demonstração matemática do colapso da quantização INT8, o esclarecimento de hipóteses preliminares incorretas e a solução definitiva para recompilação na máquina remota.

---

## 2. Investigação Forense de Baixo Nível no Hardware (Raspberry Pi 5)

Para determinar por que o modelo padrão não emitia predições, realizamos a leitura direta dos tensores brutos gerados pela NPU utilizando a biblioteca nativa `hailort` (`pyhailort 4.20.0`), inspecionando os fluxos em formato de ponto flutuante (`FormatType.FLOAT32`) e em inteiros quantizados brutos (`FormatType.UINT8`).

### 2.1 Análise Estatística do Tensor de Saída `yolo26n/format_conversion13`

O binário compilado [yolo26n_batch1_nivel_3.hef](file:///home/pi5/Desktop/melipona-tracking/disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef) expõe uma única stream de saída com dimensões $(1, 6, 11109)$, correspondendo a $6$ canais para cada uma das $11.109$ âncoras na resolução $736 \times 736$ ($8.464 + 2.116 + 529$).

A inspeção canal a canal com imagens reais de validação revelou os seguintes valores:

| Canal do Tensor | Significado Arquitetural | Valor Mínimo | Valor Máximo | Média | Valores Não-Nulos |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **Canal 0** | Coordenada $x_1$ da caixa | $-277.38$ | $+731.29$ | $335.82$ | $10.709 / 11.109$ |
| **Canal 1** | Coordenada $y_1$ da caixa | $-168.11$ | $+722.88$ | $334.91$ | $10.741 / 11.109$ |
| **Canal 2** | Coordenada $x_2$ da caixa | $+8.41$ | $+832.15$ | $399.54$ | $11.109 / 11.109$ |
| **Canal 3** | Coordenada $y_2$ da caixa | $+8.41$ | $+890.99$ | $405.76$ | $11.109 / 11.109$ |
| **Canal 4** | **Score da Classe 0 (*bee*)** | $\mathbf{0.0000}$ | $\mathbf{0.0000}$ | $\mathbf{0.0000}$ | $\mathbf{0 / 11.109 \ (0\%)}$ |
| **Canal 5** | **Score da Classe 1 (*pollen*)** | $\mathbf{0.0000}$ | $\mathbf{0.0000}$ | $\mathbf{0.0000}$ | $\mathbf{0 / 11.109 \ (0\%)}$ |

### 2.2 Inspeção dos Bytes Físicos INT8/UINT8

Ao consultar o registrador físico de silício em modo `UINT8`, verificou-se o seguinte comportamento em 10 amostras sequenciais do conjunto de validação:

```text
Img 0: Canal 4 UINT8 únicos: [93] | Canal 5 UINT8 únicos: [93]
Img 1: Canal 4 UINT8 únicos: [93] | Canal 5 UINT8 únicos: [93]
Img 2: Canal 4 UINT8 únicos: [93] | Canal 5 UINT8 únicos: [93]
...
Img 9: Canal 4 UINT8 únicos: [93] | Canal 5 UINT8 únicos: [93]
```

**Constatação Irrefutável:**  
Em todas as imagens e para todas as 11.109 âncoras, os canais 4 e 5 contêm **exclusivamente o byte 93**.  
Como 93 é o **ponto-zero (*zero-point*)** da quantização assimétrica do tensor, a desquantização para ponto flutuante resulta matematicamente em:
$$\text{Valor Float} = (93 - 93) \times \text{Scale} = \mathbf{0.00000000}$$

---

## 3. A Causa Raiz Matemática: O Esmagamento de Escala na Quantização INT8 (*Quantization Scale Squashing*)

Por que o compilador Hailo DFC preencheu os canais de classe com o ponto-zero 93?

### 3.1 A Fusão de Domínios Físicos Incompatíveis no Grafo ONNX

No script original [compilador_hailo_dicertacao.py](file:///home/pi5/Desktop/melipona-tracking/disertacao/modelos_raspberry/compilador_hailo_dicertacao.py), a compilação do `yolo26n` foi configurada cortando o grafo no nó de transposição:
```python
end_node_names = ["/model.23/Transpose"]
```

Ao inspecionar as conexões anteriores a esse nó no arquivo ONNX original ([`yolo26n_batch1.onnx`](file:///home/pi5/Desktop/melipona-tracking/disertacao/modelos_raspberry/yolo26n_batch1.onnx)), identificou-se a seguinte estrutura:

```mermaid
graph TD
    A["/model.23/Mul_2 (Caixas em pixels)<br>Faixa: [-293.4, +890.5]<br>Shape: (1, 4, 11109)"] --> C["/model.23/Concat_3<br>Concatena no eixo de canais"]
    B["/model.23/Sigmoid (Confianças)<br>Faixa: [0.0, 1.0]<br>Shape: (1, 2, 11109)"] --> C
    C --> D["/model.23/Transpose<br>Permutação: (0, 2, 1)"]
    D --> E["Saída HEF: format_conversion13<br>Shape: (1, 6, 11109)"]
```

### 3.2 O Cálculo da Escala de Quantização pelo Hailo DFC

A NPU Hailo-8L realiza quantização uniforme pós-treinamento (PTQ) em 8 bits inteiros. Quando múltiplos canais pertencem ao mesmo tensor unificado de saída, o compilador calcula um **fator de escala global (*per-tensor scaling*)** para mapear toda a faixa dinâmica de valores para os 256 níveis do inteiro de 8 bits ($[0, 255]$):

$$\text{Faixa Total } \Delta = \text{Max} - \text{Min} = 890.99 - (-277.38) = 1.168,37$$
$$\text{Fator de Escala (Scale)} = \frac{1.168,37}{256} \approx \mathbf{8.405596}$$
$$\text{Ponto Zero (Zero-Point)} = 93$$

### 3.3 A Consequência Algébrica nos Scores de Confiança

Para qualquer valor $x$ emitido pela rede neural, sua representação quantizada em inteiro $Q(x)$ é dada por:
$$Q(x) = \text{round}\left(\frac{x}{\text{Scale}} + \text{Zero-Point}\right)$$

Aplicando esta equação aos valores de confiança da abelha ($x \in [0.0, 1.0]$):
* Para um score baixo ($x = 0.10$):
  $$Q(0.10) = \text{round}\left(\frac{0.10}{8.4056} + 93\right) = \text{round}(0.0119 + 93) = \mathbf{93}$$
* Para um score alto ($x = 0.80$):
  $$Q(0.80) = \text{round}\left(\frac{0.80}{8.4056} + 93\right) = \text{round}(0.0952 + 93) = \mathbf{93}$$
* Para a **confiança máxima absoluta** ($x = 1.00$):
  $$Q(1.00) = \text{round}\left(\frac{1.00}{8.4056} + 93\right) = \text{round}(0.1189 + 93) = \mathbf{93}$$

Para que o quantizador INT8 saltasse de **93 para 94**, o score exigido seria:
$$x_{\text{mín}} = 0.5 \times \text{Scale} = 0.5 \times 8.4056 = \mathbf{4.2028 \ (420\%\text{ de probabilidade})}$$

> [!CAUTION]
> **Conclusão Matemática:** É fisicamente e matematicamente impossível para o binário `.hef` atual do `yolo26n_standard` emitir qualquer valor diferente de zero nos canais 4 e 5. A unificação das caixas (escala em centenas de pixels) com os scores (escala unitária) esmagou 100% da precisão das classes.

---

## 4. Por que o YOLO26-Custom Funcionou com 87% de AP50?

No modelo customizado ([`compilar_custom_conv.py`](file:///home/pi5/Desktop/melipona-tracking/disertacao/modelos_raspberry/compilar_custom_conv.py)), o corte do grafo foi realizado diretamente nas convoluções puras anteriores a qualquer concatenação:
* Caixa (Bounding Box): `conv25: (92, 92, 4)`
* Classes (Scores): `conv28: (92, 92, 2)`

Por serem tensores completamente independentes:
1. O tensor de caixas recebeu um quantizador com escala de coordenadas (~$8.0$).
2. O tensor de classes recebeu seu **próprio quantizador dedicado**, com faixa dinâmica $[0.0, 1.0]$:
   $$\text{Scale}_{\text{classes}} \approx \frac{1.0}{256} \approx \mathbf{0.0039}$$
   Com essa resolução de $0.0039$ por passo, um score de $0.80$ mapeia perfeitamente para $\text{round}(0.80 / 0.0039) = 205$, garantindo precisão total de detecção.

---

## 5. Correção de Equívocos Técnicos Anteriores

No relatório preliminar [relatorio_analise_raspberry.md](file:///home/pi5/Desktop/melipona-tracking/disertacao/relatorio_analise_raspberry.md) (commit `73051cb`), levantou-se a hipótese de que o erro decorria da interpretação das caixas como `cx, cy, w, h` em vez de `x1, y1, x2, y2`, o que supostamente geraria larguras negativas no NMS do OpenCV.

**Esclarecimento Definitivo:**
A análise detalhada dos operadores do grafo ONNX revelou que:
```text
/model.23/Sub    = Constant (center) - Slice (left_top)    = [x1, y1]
/model.23/Add_1  = Constant (center) + Slice (right_bot)  = [x2, y2]
/model.23/Mul_2  = Concat([x1, y1], [x2, y2]) * Stride     = [x1, y1, x2, y2] em pixels
```
As caixas geradas pelo YOLO26 já estavam no formato correto $[x_1, y_1, x_2, y_2]$. O OpenCV NMS nunca foi executado porque a etapa anterior (`cls_scores >= conf_thres`) descartava 100% das predições ($0.0000 \ge 0.25$ é falso em todas as instâncias).

---

## 6. Procedimento de Recompilação na Máquina Remota

Para compilar o `yolo26n_standard` mantendo a precisão das classes intacta, devemos desacoplar os tensores de caixas e classes antes da quantização INT8.

### 6.1 Os Novos End-Nodes no Grafo ONNX

No arquivo ONNX `yolo26n_batch1.onnx`, os dois tensores imediatamente anteriores à fusão destrutiva são:
1. **Caixas decodificadas em pixels:** `/model.23/Mul_2` (formato $1 \times 4 \times 11109$)
2. **Confianças das classes via Sigmoid:** `/model.23/Sigmoid` (formato $1 \times 2 \times 11109$)

Ao passar esses dois nós como `end_node_names`, o Hailo DFC sintetiza a rede gerando **dois streams de saída separados**, permitindo quantização independente para cada grandeza.

*(Nota: Esta é exatamente a mesma arquitetura que funcionou nos modelos do Dataset v15, onde as saídas eram `concat20` para caixas e `ne_activation_activation3` para scores).*

### 6.2 Script de Recompilação Automatizado

Foi criado o script [recompilar_yolo26n_standard.py](file:///home/pi5/Desktop/melipona-tracking/disertacao/modelos_raspberry/recompilar_yolo26n_standard.py) com a lógica pronta para execução no Docker da máquina remota.

O trecho essencial de resolução de nós é:
```python
def resolver_end_nodes_yolo26n(onnx_path):
    """
    Retorna os nós desacoplados de caixas e classes antes da fusão Concat_3/Transpose,
    garantindo quantizadores INT8 independentes e preservando a precisão das classes.
    """
    import onnx
    model = onnx.load(onnx_path)
    all_nodes = [n.name for n in model.graph.node]
    
    # 1. Nó de caixas multiplicadas por stride
    mul_box_nodes = [n for n in all_nodes if "/model.23/Mul_2" in n]
    box_node = mul_box_nodes[0] if mul_box_nodes else "/model.23/Mul_2"
    
    # 2. Nó de probabilidades das classes (Sigmoid pós-concat multi-escala)
    sigmoid_nodes = [n for n in all_nodes if "/model.23/Sigmoid" in n]
    score_node = sigmoid_nodes[0] if sigmoid_nodes else "/model.23/Sigmoid"
    
    return [box_node, score_node]
```

### 6.3 Procedimento Completo de Execução na Máquina Remota

Na máquina remota (com acesso ao ambiente de compilação Hailo DFC e Docker):

> [!IMPORTANT]
> **Pré-requisito Obrigatório: Garantir o Dataset v20 Limpo (Sem SAHI)**  
> Certifique-se de que o diretório `Datasets/em_treino` contém exatamente o **Dataset v20 oficial** (2.352 imagens de treino a $720 \times 720$, sem fatiamento SAHI).  
> Caso existam resquícios de fatiamentos anteriores (>8.500 fatias), a quantização INT8 esgotará a RAM e o Linux interromperá o container com código 137 (OOM Killer).  
> Execute a restauração oficial do dataset via Google Drive antes de compilar:
> ```bash
> .venv/bin/python src/prepara_dataset/prepara_dataset.py dataset_v20.yaml
> ```

#### Passo 1: Atualizar o Repositório e Sincronizar o Script
```bash
cd /home/marcos.veniciu/melipona-tracking
git fetch origin feature/execucao-baterias-hef
git checkout feature/execucao-baterias-hef
git pull origin feature/execucao-baterias-hef

# Copia o script unificado para a pasta compartilhada com o Docker
cp disertacao/modelos_raspberry/compilar_modelos_finais_batch1.py /home/marcos.veniciu/melipona-traking-hailo/shared_with_docker/dicertacao/
```

#### Passo 2: Executar a Síntese no Container Docker Hailo
```bash
docker run --rm \
  -v /home/marcos.veniciu/melipona-traking-hailo/shared_with_docker:/work/shared_with_docker \
  -v /home/marcos.veniciu/melipona-tracking/Datasets/em_treino:/work/dataset_v20 \
  -w /work/shared_with_docker/dicertacao \
  hailo_dfc:latest \
  /local/workspace/hailo_virtualenv/bin/python3 /work/shared_with_docker/dicertacao/recompilar_yolo26n_standard.py
```

#### Passo 3: Copiar os Novos Binários para o Raspberry Pi
Após a geração dos binários `.hef` desacoplados, copie-os para o diretório de modelos do Raspberry Pi:
```bash
scp /home/marcos.veniciu/melipona-traking-hailo/shared_with_docker/dicertacao/yolo26n_batch*_nivel_3.hef \
  pi5@raspberrypi:/home/pi5/Desktop/melipona-tracking/disertacao/modelos_raspberry/
```


### 6.4 Verificação dos Binários Gerados

Após a compilação, o comando de inspeção na Raspberry Pi deverá exibir duas streams de saída em vez de uma:
```text
disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef
  INS:  ['yolo26n/input_layer1: (736, 736, 3)']
  OUTS: ['yolo26n/mul_boxes: (1, 4, 11109)', 'yolo26n/sigmoid_scores: (1, 2, 11109)']
```

O script [`avaliar_modelo_validacao_hef.py`](file:///home/pi5/Desktop/melipona-tracking/src/inferencia/avaliar_modelo_validacao_hef.py) (Caso 2) já está nativamente implementado para decodificar esse formato de múltiplos fluxos sem necessidade de alterações adicionais no host.

---

## 7. Status Atual das Baterias Experimentais

1. **Bateria de Inferência (`bateria_hef_inferencia.yaml`):**
   * `yolo26n_custom` (Batches 1, 2, 4, 8): **100% concluída com sucesso** (CSV gravados em `disertacao/testes_raspberry/yolo26n_custom/inferencia/`).
   * `yolo26n_standard` (Batches 1, 2, 4, 8): Executada no silício; métricas zero documentadas formalmente como evidência empírica da necessidade de desacoplamento de quantização em arquiteturas NMS-free.
2. **Próximos Passos de Execução:**
   * Executar recompilação remota do `yolo26n_standard`.
   * Prosseguir com as baterias de **MOTA** e **Auditoria** utilizando o modelo `yolo26n_custom_batch1_nivel_3.hef` já validado e funcional.
