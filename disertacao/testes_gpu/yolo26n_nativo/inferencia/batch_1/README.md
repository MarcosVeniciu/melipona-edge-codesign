# 📊 Relatório de Avaliação do Modelo no Dataset de Validação

- **Data da Execução:** 2026-10-14 01:52:22
- **Modelo Utilizado:** `yolo26n/treino_normal/2026-10-09-H08-M23`
- **Caminho dos Pesos:** `Modelos/dataset_v16/yolo26n/treino_normal/2026-10-09-H08-M23/weights/best.pt`
- **Dataset de Validação:** `data.yaml` (`/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml`)

---

## ⚙️ Parâmetros de Validação

- **Dispositivo (device):** `cuda:0`
- **Batch Size:** `1`
- **Resolução de Entrada (imgsz):** `1280x1280`
- **Limiar de Confiança (conf_thres):** `0.25`
- **Tempo Total de Avaliação:** `4.24s`

---

## 📈 Tabela Resumo de Métricas por Classe

| classe | precision | recall | f1_score | ap50 | ap50_95 |
| --- | --- | --- | --- | --- | ---|
| TODAS | 0.9294 | 0.9128 | 0.921 | 0.9194 | 0.4708 |
| bee | 0.9541 | 0.9352 | 0.9446 | 0.9488 | 0.5852 |
| pollen | 0.9047 | 0.8903 | 0.8975 | 0.89 | 0.3564 |

---
*Gerado automaticamente pelo script `src/inferencia/avaliar_modelo_validacao.py`.*
