# 📊 Relatório de Avaliação do Modelo no Dataset de Validação

- **Data da Execução:** 2026-10-14 01:51:51
- **Modelo Utilizado:** `yolo26x/treino_normal/2026-10-09-H04-M13`
- **Caminho dos Pesos:** `Modelos/dataset_v16/yolo26x/treino_normal/2026-10-09-H04-M13/weights/best.pt`
- **Dataset de Validação:** `data.yaml` (`/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml`)

---

## ⚙️ Parâmetros de Validação

- **Dispositivo (device):** `cuda:0`
- **Batch Size:** `1`
- **Resolução de Entrada (imgsz):** `1280x1280`
- **Limiar de Confiança (conf_thres):** `0.25`
- **Tempo Total de Avaliação:** `10.68s`

---

## 📈 Tabela Resumo de Métricas por Classe

| classe | precision | recall | f1_score | ap50 | ap50_95 |
| --- | --- | --- | --- | --- | ---|
| TODAS | 0.9534 | 0.8925 | 0.9219 | 0.8989 | 0.4451 |
| bee | 0.9491 | 0.9568 | 0.9529 | 0.9691 | 0.5768 |
| pollen | 0.9577 | 0.8281 | 0.8882 | 0.8287 | 0.3135 |

---
*Gerado automaticamente pelo script `src/inferencia/avaliar_modelo_validacao.py`.*
