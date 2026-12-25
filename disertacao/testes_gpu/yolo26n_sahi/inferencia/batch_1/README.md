# 📊 Relatório de Avaliação do Modelo no Dataset de Validação

- **Data da Execução:** 2026-10-14 01:52:57
- **Modelo Utilizado:** `yolo26n/treino_normal/2026-10-09-H09-M11`
- **Caminho dos Pesos:** `Modelos/dataset_v15/yolo26n/treino_normal/2026-10-09-H09-M11/weights/best.pt`
- **Dataset de Validação:** `data.yaml` (`/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml`)

---

## ⚙️ Parâmetros de Validação

- **Dispositivo (device):** `cuda:0`
- **Batch Size:** `1`
- **Resolução de Entrada (imgsz):** `640x640`
- **Limiar de Confiança (conf_thres):** `0.25`
- **Tempo Total de Avaliação:** `9.71s`

---

## 📈 Tabela Resumo de Métricas por Classe

| classe | precision | recall | f1_score | ap50 | ap50_95 |
| --- | --- | --- | --- | --- | ---|
| TODAS | 0.9344 | 0.9447 | 0.9396 | 0.9346 | 0.4971 |
| bee | 0.9359 | 0.9653 | 0.9503 | 0.961 | 0.6038 |
| pollen | 0.933 | 0.9242 | 0.9286 | 0.9082 | 0.3905 |

---
*Gerado automaticamente pelo script `src/inferencia/avaliar_modelo_validacao.py`.*
