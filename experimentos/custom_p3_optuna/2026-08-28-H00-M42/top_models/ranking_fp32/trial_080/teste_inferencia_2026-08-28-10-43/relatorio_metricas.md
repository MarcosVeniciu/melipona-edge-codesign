# Relatório de Métricas e Validação do Modelo

Gerado em: teste_inferencia_2026-08-28-10-43

## Estatísticas do Dataset de Validação

- **Total de Imagens:** 588

### Objetos Anotados (Ground Truth) por Classe

| ID da Classe | Nome da Classe | Quantidade de Objetos |
| --- | --- | --- |
| 0 | bee | 618 |
| 1 | pollen | 0 |
| **Total** | **Geral** | **618** |


## Métricas Gerais do Modelo

| Métrica | Valor |
| --- | --- |
| Precision | 0.904317 |
| Recall | 0.894822 |
| mAP50 | 0.960666 |
| mAP50-95 | 0.534906 |


## Métricas por Classe

| ID Classe | Nome da Classe | Precision | Recall | F1-Score | AP50 | AP50-95 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | bee | 0.904317 | 0.894822 | 0.899544 | 0.960666 | 0.534906 |
| 1 | pollen | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |


## Matriz de Confusão (Frequências Absolutas)

| Real \ Predito | bee | pollen | background |
| --- | --- | --- | --- |
| **bee** | 568 | 0 | 64 |
| **pollen** | 0 | 0 | 0 |
| **background** | 50 | 0 | 0 |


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

