# Scripts de Diagnóstico e Depuração de Hardware (Hailo-8L / Raspberry Pi 5)

Este diretório contém os scripts utilitários desenvolvidos durante a fase experimental de integração e depuração dos modelos `.hef` sintetizados para a NPU Hailo-8L (13 TOPS) no Raspberry Pi 5.

---

## 🎯 Objetivo dos Scripts

Durante a compilação do modelo **YOLO26n** (arquitetura *end-to-end* com supressão dinâmica) e do **YOLO26-Custom** (escala única P3) para a NPU Hailo-8L, a matriz de silício e o particionador de memória SRAM exigiram cortes específicos no grafo computacional (`/model.23/Transpose` e pontas convolucionais `cv2/cv3`).

Estes scripts serviram para realizar a engenharia reversa e inspeção dos tensores emitidos diretamente pela ponte PCIe do HailoRT na Raspberry Pi, diagnosticando a forma das saídas e a integridade dos pesos.

---

## 📋 Catálogo dos Scripts

| Script | Finalidade Principal |
| :--- | :--- |
| `inspect_pt.py` | Carrega o checkpoint PyTorch (`best.pt`) via Ultralytics e inspeciona os atributos da cabeça de detecção (`nc`, `nl`, `stride`). |
| `inspect_onnx.py` | Inspeciona os nós finais e formatos de saída do grafo ONNX (`yolo26n_batch1.onnx`). |
| `inspect_onnx_raw.py` | Realiza varredura binária direta no arquivo ONNX em busca de nós da camada `/model.23/`. |
| `trace_concat.py` | Rastreia a árvore de dependências de nós `Concat`, `Split`, `Transpose` e `Reshape`. |
| `trace_inputs.py` | Analisa os nós de entrada associados a `/model.23/Concat_3` e `/model.23/Split`. |
| `check_transpose.py` | Verifica nós consumidores da saída `/model.23/Transpose` no grafo intermediário. |
| `test_hef_output.py` | Executa inferência básica no `.hef` via HailoRT e inspeciona o shape e estatísticas brutas do tensor de saída. |
| `test_channels.py` | Analisa a distribuição estatística de valores (mínimo, máximo, não-zeros) por canal de predição (C0 a C5). |
| `test_reshape.py` | Testa hipóteses de transposição e desdobramento dimensional do tensor único de 6 canais (`(11109, 6)` vs `(6, 11109)`). |
| `test_both_models.py` | Executa inferência comparativa lado a lado entre o `yolo26n_standard` e o `yolo26n_custom` no mesmo frame de teste. |

---

> [!NOTE]
> **Status:** Arquivo de referência histórica e diagnóstica.  
> As correções validadas por esses scripts foram incorporadas de forma definitiva e universal no módulo principal de execução em [`src/inferencia/avaliar_modelo_validacao_hef.py`](file:///home/marcos.veniciu/melipona-tracking/src/inferencia/avaliar_modelo_validacao_hef.py) e [`src/mota_eval/avaliar_mota_hef.py`](file:///home/marcos.veniciu/melipona-tracking/src/mota_eval/avaliar_mota_hef.py).
