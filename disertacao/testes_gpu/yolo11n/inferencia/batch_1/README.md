# 📊 Relatório de Avaliação do Modelo no Dataset de Validação

- **Data da Execução:** 2026-10-14 01:50:39
- **Modelo Utilizado:** `yolo11n/treino_normal/2026-10-09-H09-M03`
- **Caminho dos Pesos:** `Modelos/dataset_v20/yolo11n/treino_normal/2026-10-09-H09-M03/weights/best.pt`
- **Dataset de Validação:** `data.yaml` (`/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/data.yaml`)

---

## ⚙️ Parâmetros de Validação

- **Dispositivo (device):** `cuda:0`
- **Batch Size:** `1`
- **Resolução de Entrada (imgsz):** `720x720`
- **Limiar de Confiança (conf_thres):** `0.25`
- **Tempo Total de Avaliação:** `2.93s`

---

## 📈 Tabela Resumo de Métricas por Classe

| classe | precision | recall | f1_score | ap50 | ap50_95 |
| --- | --- | --- | --- | --- | ---|
| TODAS | 0.9538 | 0.9246 | 0.9389 | 0.9448 | 0.4493 |
| bee | 0.9652 | 0.9422 | 0.9536 | 0.9696 | 0.5736 |
| pollen | 0.9423 | 0.907 | 0.9243 | 0.92 | 0.325 |

---
*Gerado automaticamente pelo script `src/inferencia/avaliar_modelo_validacao.py`.*
