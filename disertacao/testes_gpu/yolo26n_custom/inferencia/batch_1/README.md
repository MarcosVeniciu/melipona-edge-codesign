# 📊 Relatório de Avaliação do Modelo no Dataset de Validação

- **Data da Execução:** 2026-10-14 01:51:30
- **Modelo Utilizado:** `yolo26n_custon_28082026/treino_normal/2026-10-09-H03-M04`
- **Caminho dos Pesos:** `Modelos/dataset_v20/yolo26n_custon_28082026/treino_normal/2026-10-09-H03-M04/weights/best.pt`
- **Dataset de Validação:** `data.yaml` (`/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml`)

---

## ⚙️ Parâmetros de Validação

- **Dispositivo (device):** `cuda:0`
- **Batch Size:** `1`
- **Resolução de Entrada (imgsz):** `720x720`
- **Limiar de Confiança (conf_thres):** `0.25`
- **Tempo Total de Avaliação:** `1.90s`

---

## 📈 Tabela Resumo de Métricas por Classe

| classe | precision | recall | f1_score | ap50 | ap50_95 |
| --- | --- | --- | --- | --- | ---|
| TODAS | 0.9128 | 0.863 | 0.8872 | 0.8825 | 0.4208 |
| bee | 0.9306 | 0.912 | 0.9212 | 0.9432 | 0.5517 |
| pollen | 0.895 | 0.814 | 0.8525 | 0.8217 | 0.29 |

---
*Gerado automaticamente pelo script `src/inferencia/avaliar_modelo_validacao.py`.*
