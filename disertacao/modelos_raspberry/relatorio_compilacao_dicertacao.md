# Relatório de Compilação Hailo-8L — Modelos Oficiais de Dissertação (Batch 1)

- **Hardware Alvo:** Hailo-8L (13 TOPS / Raspberry Pi 5 AI HAT+)
- **Nível de Otimização DFC:** Nível 3 (Full / Máximo — Nível 2 do compilador)
- **Dataset de Calibração:** `dataset_v20` oficial (100% das 2.352 imagens de treino a $736 \times 736$)
- **Data da Síntese:** 12 de Outubro de 2026
- **Diretório dos Modelos:** `disertacao/modelos_raspberry/`

---

## Status da Matriz de Compilação Oficial (Batch 1)

| Modelo | Arquitetura / End-Nodes | Batch Size | Status | Arquivo HEF | Tamanho | Características de Hardware |
| :--- | :--- | :---: | :---: | :--- | :---: | :--- |
| **YOLO26n Standard** | Multi-Scale Desacoplado (`Mul_2` + `Sigmoid`) | **1** | **SUCESSO** | `yolo26n_batch1_nivel_3.hef` | **12,83 MiB (13,45 MB)** | **4 contextos** em hardware (SRAM média 47,6%, pico 72,7%; 9,30 Mbps DDR); quantizadores INT8 independentes preservam acurácia ($AP_{50}$). |
| **YOLO26-Custom** | P3-Only Native Conv Heads (`one2one_cv2` + `one2one_cv3`) | **1** | **SUCESSO** | `yolo26n_custom_batch1_nivel_3.hef` | **2,87 MiB (3,01 MB)** | Síntese em **1 contexto** (Contexto Único), 27,9% SRAM, 0,0 Mbps DDR, latência ultrabaixa (4,38 ms). |
| **YOLO11n Baseline** | DFL Channel Shuffle | 1 | FALHA REGISTRADA (Esperada) | `erro_compilacao_yolo11n_batch1.log` | - | Incompatibilidade de parsing ONNX (`UnsupportedShuffleLayerError`). |

---

## Observações Técnicas

1. **YOLO26n Standard:** A separação cirúrgica dos fluxos de caixas e classes antes da fusão eliminou 100% do erro de *Quantization Scale Squashing*, garantindo resolução de $0.0039$ para a classe de abelhas e pólen.
2. **YOLO26-Custom:** O corte nas cabeças convolucionais puras 2D permitiu alocação em contexto único sem chaveamento de contexto ou estouro de partições SRAM.
3. **Calibração com 100% do Dataset v20:** Foram integradas todas as 80 amostras sazonais de Março, todas as 441 amostras com pólen e a totalidade das amostras de Dezembro por horário, utilizando alocação contígua em RAM sem estouro de memória.
