# Relatório de Métricas e Validação do Modelo

Gerado em: teste_inferencia_2026-10-09-09-34

## Estatísticas do Dataset de Validação

- **Total de Imagens:** 2004

### Objetos Anotados (Ground Truth) por Classe

| ID da Classe | Nome da Classe | Quantidade de Objetos |
| --- | --- | --- |
| 0 | bee | 2161 |
| 1 | pollen | 211 |
| **Total** | **Geral** | **2372** |


## Métricas Gerais do Modelo

| Métrica | Valor |
| --- | --- |
| Precision | 0.935884 |
| Recall | 0.944262 |
| mAP50 | 0.960767 |
| mAP50-95 | 0.510807 |


## Métricas por Classe

| ID Classe | Nome da Classe | Precision | Recall | F1-Score | AP50 | AP50-95 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | bee | 0.938818 | 0.965294 | 0.951872 | 0.984246 | 0.619247 |
| 1 | pollen | 0.932951 | 0.923231 | 0.928065 | 0.937288 | 0.402368 |


## Matriz de Confusão (Frequências Absolutas)

| Real \ Predito | bee | pollen | background |
| --- | --- | --- | --- |
| **bee** | 2100 | 0 | 149 |
| **pollen** | 0 | 195 | 14 |
| **background** | 61 | 16 | 0 |


## Gráficos de Validação (Anexos)

Abaixo estão os gráficos gerados pelo processo de validação nativo do YOLO:

### Matrizes de Confusão

![Confusion Matrix](metricas/confusion_matrix.png)

![Confusion Matrix Normalized](metricas/confusion_matrix_normalized.png)

### Curvas de Métricas

- **Curva F1-Recall:**
  ![F1 Curve](metricas/BoxF1_curve.png)

- **Curva Precision-Recall:**
  ![PR Curve](metricas/BoxPR_curve.png)

- **Curva Precision-Confidence:**
  ![Precision Curve](metricas/BoxP_curve.png)

- **Curva Recall-Confidence:**
  ![Recall Curve](metricas/BoxR_curve.png)


### Histórico de Treinamento e Validação

![Curvas de Treinamento](metricas/curvas_treinamento.png)
