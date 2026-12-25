# Relatório de Métricas e Validação do Modelo

Gerado em: teste_inferencia_2026-09-25-05-02

## Estatísticas do Dataset de Validação

- **Total de Imagens:** 588

### Objetos Anotados (Ground Truth) por Classe

| ID da Classe | Nome da Classe | Quantidade de Objetos |
| --- | --- | --- |
| 0 | bee | 618 |
| 1 | pollen | 44 |
| **Total** | **Geral** | **662** |


## Métricas Gerais do Modelo

| Métrica | Valor |
| --- | --- |
| Precision | 0.901956 |
| Recall | 0.956200 |
| mAP50 | 0.948893 |
| mAP50-95 | 0.478521 |


## Métricas por Classe

| ID Classe | Nome da Classe | Precision | Recall | F1-Score | AP50 | AP50-95 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | bee | 0.951172 | 0.980583 | 0.965654 | 0.984850 | 0.607170 |
| 1 | pollen | 0.852740 | 0.931818 | 0.890527 | 0.912935 | 0.349872 |


## Matriz de Confusão (Frequências Absolutas)

| Real \ Predito | bee | pollen | background |
| --- | --- | --- | --- |
| **bee** | 613 | 0 | 54 |
| **pollen** | 0 | 41 | 17 |
| **background** | 5 | 3 | 0 |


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
