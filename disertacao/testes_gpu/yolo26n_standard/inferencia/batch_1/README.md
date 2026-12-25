# 📊 Relatório de Avaliação do Modelo no Dataset de Validação

- **Data da Execução:** 2026-10-14 01:51:08
- **Modelo Utilizado:** `yolo26n/treino_normal/2026-10-09-H02-M52`
- **Caminho dos Pesos:** `Modelos/dataset_v20/yolo26n/treino_normal/2026-10-09-H02-M52/weights/best.pt`
- **Dataset de Validação:** `data.yaml` (`/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml`)

---

## ⚙️ Parâmetros de Validação

- **Dispositivo (device):** `cuda:0`
- **Batch Size:** `1`
- **Resolução de Entrada (imgsz):** `720x720`
- **Limiar de Confiança (conf_thres):** `0.25`
- **Tempo Total de Avaliação:** `3.10s`

---

## 📈 Tabela Resumo de Métricas por Classe

| classe | precision | recall | f1_score | ap50 | ap50_95 |
| --- | --- | --- | --- | --- | ---|
| TODAS | 0.9438 | 0.9224 | 0.933 | 0.9312 | 0.4604 |
| bee | 0.9666 | 0.9378 | 0.952 | 0.9511 | 0.5758 |
| pollen | 0.921 | 0.907 | 0.9139 | 0.9113 | 0.345 |

---
*Gerado automaticamente pelo script `src/inferencia/avaliar_modelo_validacao.py`.*
