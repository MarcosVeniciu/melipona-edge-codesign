# Relatório de Métricas e Validação do Modelo

Gerado em: teste_inferencia_2026-10-09-08-23

## Estatísticas do Dataset de Validação

- **Total de Imagens:** 744

### Objetos Anotados (Ground Truth) por Classe

| ID da Classe | Nome da Classe | Quantidade de Objetos |
| --- | --- | --- |
| 0 | bee | 741 |
| 1 | pollen | 64 |
| **Total** | **Geral** | **805** |


## Métricas Gerais do Modelo

| Métrica | Valor |
| --- | --- |
| Precision | 0.953756 |
| Recall | 0.891795 |
| mAP50 | 0.945370 |
| mAP50-95 | 0.474055 |


## Métricas por Classe

| ID Classe | Nome da Classe | Precision | Recall | F1-Score | AP50 | AP50-95 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | bee | 0.949557 | 0.955466 | 0.952502 | 0.984456 | 0.586931 |
| 1 | pollen | 0.957956 | 0.828125 | 0.888322 | 0.906284 | 0.361180 |


## Matriz de Confusão (Frequências Absolutas)

| Real \ Predito | bee | pollen | background |
| --- | --- | --- | --- |
| **bee** | 723 | 0 | 61 |
| **pollen** | 0 | 54 | 9 |
| **background** | 18 | 10 | 0 |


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
