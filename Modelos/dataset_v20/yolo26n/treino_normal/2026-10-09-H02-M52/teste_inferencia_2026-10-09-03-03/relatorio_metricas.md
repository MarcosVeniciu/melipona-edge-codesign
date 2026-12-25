# Relatório de Métricas e Validação do Modelo

Gerado em: teste_inferencia_2026-10-09-03-03

## Estatísticas do Dataset de Validação

- **Total de Imagens:** 588

### Objetos Anotados (Ground Truth) por Classe

| ID da Classe | Nome da Classe | Quantidade de Objetos |
| --- | --- | --- |
| 0 | bee | 618 |
| 1 | pollen | 43 |
| **Total** | **Geral** | **661** |


## Métricas Gerais do Modelo

| Métrica | Valor |
| --- | --- |
| Precision | 0.943840 |
| Recall | 0.922472 |
| mAP50 | 0.950700 |
| mAP50-95 | 0.477804 |


## Métricas por Classe

| ID Classe | Nome da Classe | Precision | Recall | F1-Score | AP50 | AP50-95 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | bee | 0.966648 | 0.937966 | 0.952091 | 0.982301 | 0.598019 |
| 1 | pollen | 0.921033 | 0.906977 | 0.913951 | 0.919099 | 0.357588 |


## Matriz de Confusão (Frequências Absolutas)

| Real \ Predito | bee | pollen | background |
| --- | --- | --- | --- |
| **bee** | 593 | 0 | 46 |
| **pollen** | 0 | 40 | 14 |
| **background** | 25 | 3 | 0 |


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
