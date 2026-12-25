# 📊 Relatório de Avaliação do Modelo no Dataset de Validação

- **Data da Execução:** 2026-10-14 01:50:08
- **Modelo Utilizado:** `rtdetr-l/treino_normal/2026-09-25-H04-M39`
- **Caminho dos Pesos:** `Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/weights/best.pt`
- **Dataset de Validação:** `data.yaml` (`/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml`)

---

## ⚙️ Parâmetros de Validação

- **Dispositivo (device):** `cuda:0`
- **Batch Size:** `1`
- **Resolução de Entrada (imgsz):** `720x720`
- **Limiar de Confiança (conf_thres):** `0.25`
- **Tempo Total de Avaliação:** `7.89s`

---

## 📈 Tabela Resumo de Métricas por Classe

| classe | precision | recall | f1_score | ap50 | ap50_95 |
| --- | --- | --- | --- | --- | ---|
| TODAS | 0.9012 | 0.9562 | 0.9279 | 0.938 | 0.4645 |
| bee | 0.95 | 0.9806 | 0.9651 | 0.9794 | 0.5971 |
| pollen | 0.8524 | 0.9318 | 0.8903 | 0.8965 | 0.3318 |

---
*Gerado automaticamente pelo script `src/inferencia/avaliar_modelo_validacao.py`.*
