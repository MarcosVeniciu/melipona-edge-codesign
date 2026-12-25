# Documentação Técnica e Fundamentação Científica: Avaliação de Modelos HEF (Hailo NPU em Raspberry Pi 5)

## 📌 Contexto e Motivação Científica

Em sistemas embarcados de borda (*Edge AI*), como o Raspberry Pi 5 acoplado ao acelerador de redes neurais **Hailo-8 / Hailo-8L NPU**, a execução de modelos de detecção de objetos passa por um processo de compilação proprietário que gera arquivos binários otimizados no formato `.hef` (*Hailo Executable Format*).

Diferente do ambiente de treinamento baseado em GPUs Nvidia e no framework PyTorch/Ultralytics (onde ferramentas integradas realizam o cálculo automático de métricas de validação durante e após o treino), **os acionadores da NPU Hailo operam exclusivamente na camada de inferência bruta de tensores**. O chip Hailo-8L recebe o frame pré-processado (640x640 uint8) e retorna os arrays de predição com bounding boxes e confianças, sem qualquer acoplamento com estruturas de datasets ou cálculo de desempenho.

Para viabilizar a comparação justa e reprodutível de acurácia e eficiência energética entre modelos executados em GPU vs. Edge NPU em trabalhos acadêmicos e artigos científicos, desenvolveu-se um módulo desacoplado e autônomo de cálculo de métricas em **Python/NumPy**.

---

## 🏗️ Arq```mermaid
graph TD
    A["Dataset de Validação (data.yaml)"] --> B["Carregador de Imagens & GTs YOLO (.txt)"]
    B --> C["Raspberry Pi 5 + Hailo-8/8L NPU (InferVStreams)"]
    C --> D["Predições Brutas (.hef Output)"]
    D --> E["Módulo de Métricas Autônomo (src/utils/eval_metrics_calculator.py)"]
    B --> E
    E --> F["Métricas COCO: Precision, Recall, F1, AP50, AP50-95"]
    E --> G["Telemetria de Hardware: Latência (ms) & FPS"]
    F --> H["Relatório de Saída (CSV & README.md)"]
    G --> H
```

---

## 🧮 Formalização Matemática dos Cálculos Manuais

O cálculo das métricas de desempenho segue estritamente o padrão internacional do **COCO Evaluation Benchmark**, implementado do zero utilizando primitivas do NumPy em `src/utils/eval_metrics_calculator.py` para máxima velocidade e interoperabilidade em hardware ARM.

---

### 1. Interseção sobre União (IoU - Intersection over Union)

Dados dois retângulos $B_p = [x_{1p}, y_{1p}, x_{2p}, y_{2p}]$ (Caixa Predita) e $B_{gt} = [x_{1g}, y_{1g}, x_{2g}, y_{2g}]$ (Ground Truth):

$$ \text{Área}(B_p) = (x_{2p} - x_{1p}) \times (y_{2p} - y_{1p}) $$
$$ \text{Área}(B_{gt}) = (x_{2g} - x_{1g}) \times (y_{2g} - y_{1g}) $$

A interseção $B_p \cap B_{gt}$ é dada por:

$$ x_{1i} = \max(x_{1p}, x_{1g}), \quad y_{1i} = \max(y_{1p}, y_{1g}) $$
$$ x_{2i} = \min(x_{2p}, x_{2g}), \quad y_{2i} = \min(y_{2p}, y_{2g}) $$

$$ \text{Área}(B_p \cap B_{gt}) = \max(0, x_{2i} - x_{1i}) \times \max(0, y_{2i} - y_{1i}) $$

O valor de IoU é definido por:

$$ \text{IoU}(B_p, B_{gt}) = \frac{\text{Área}(B_p \cap B_{gt})}{\text{Área}(B_p) + \text{Área}(B_{gt}) - \text{Área}(B_p \cap B_{gt})} $$

---

### 2. Classificação de Verdadeiros Positivos (TP) e Falsos Positivos (FP)

Para cada classe $c$:
1. As predições $\hat{Y}_c$ são ordenadas por ordem decrescente do score de confiança $S$.
2. Para cada predição $p \in \hat{Y}_c$ na imagem $i$:
   - Encontra-se a caixa $gt \in Y_{c,i}$ que maximiza o $\text{IoU}(p, gt)$.
   - Se $\text{IoU}(p, gt) \ge \tau$ (onde $\tau$ é o limiar de IoU) e a caixa $gt$ ainda não foi associada a nenhuma outra predição de maior confiança:
     - Marca-se a predição como **True Positive (TP)** e a caixa $gt$ como pareada.
   - Caso contrário:
     - Marca-se a predição como **False Positive (FP)**.
3. As caixas Ground Truth não pareadas ao final do processo contabilizam os **False Negatives (FN)**.

---

### 3. Precision, Recall e F1-Score

Para um determinado número acumulado de TP e FP até a $k$-ésima predição:

$$ \text{Precision}(k) = \frac{\text{TP}(k)}{\text{TP}(k) + \text{FP}(k)} $$

$$ \text{Recall}(k) = \frac{\text{TP}(k)}{N_{gt}} $$

Oonde $N_{gt}$ é o número total de alvos reais (Ground Truths) daquela classe. O **F1-Score** é a média harmônica entre a Precisão e o Recall finais:

$$ \text{F1-Score} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall} + \epsilon} $$

---

### 4. Average Precision ($AP_{50}$ e $AP_{50-95}$)

O Average Precision ($AP$) de uma classe é calculado como a área sob a curva Precision-Recall interpolada $p_{interp}(r)$:

$$ AP = \sum_{k} (r_{k+1} - r_k) \cdot p_{interp}(r_{k+1}) $$

onde a precisão interpolada a um nível de recall $r$ é a máxima precisão obtida para qualquer recall $r' \ge r$:

$$ p_{interp}(r) = \max_{\tilde{r} \ge r} p(\tilde{r}) $$

* **$AP_{50}$ ($mAP_{50}$):** Corresponde ao valor de $AP$ calculado estritamente no limiar de $\text{IoU} \ge 0.50$.
* **$AP_{50-95}$ ($mAP_{50-95}$):** Corresponde à média aritmética do $AP$ calculado em 10 limiares de IoU distintos uniformemente espaçados entre $0.50$ e $0.95$ com passo de $0.05$:

$$ AP_{50-95} = \frac{1}{10} \sum_{j=0}^{9} AP_{\tau = 0.50 + 0.05 \times j} $$

---

## ⚡ Medição de Telemetria de Hardware

Além das métricas de detecção, o script registra o desempenho em tempo de execução da NPU no Raspberry Pi 5:

1. **Latência Média de Inferência ($L_{inf}$):** Tempo decorrido (em milissegundos) exclusivamente dentro da chamada `infer_pipeline.infer(...)`:

$$ L_{inf} = \frac{1}{N} \sum_{i=1}^{N} (t_{fim, i} - t_{inicio, i}) \times 1000 \quad [\text{ms}] $$

2. **Taxa de Quadros por Segundo (FPS):** Estimador de throughput de inferência contínua:

$$ \text{FPS} = \frac{1000}{L_{inf}} $$

---

## 📁 Estrutura de Arquivos Criados

| Arquivo | Descrição |
| :--- | :--- |
| `src/utils/eval_metrics_calculator.py` | Módulo centralizado em NumPy puro para cálculo de IoU, Precision, Recall, F1, $AP_{50}$ e $AP_{50-95}$. |
| `src/inferencia/eval_metrics_calculator.py` | Alias de compatibilidade que re-exporta as funções de `src.utils.eval_metrics_calculator`. |
| `src/inferencia/avaliar_modelo_validacao_hef.py` | Script de execução de avaliação no Raspberry Pi via Hailo SDK com salvamento em CSV e `README.md`. |
| `tests/test_avaliar_modelo_validacao_hef.py` | Suíte de testes unitários com Mocks para validar a corretude dos cálculos em ambientes sem NPU. |ADME.md`. |
| `tests/test_avaliar_modelo_validacao_hef.py` | Suíte de testes unitários com Mocks para validar a corretude dos cálculos em ambientes sem NPU. |
