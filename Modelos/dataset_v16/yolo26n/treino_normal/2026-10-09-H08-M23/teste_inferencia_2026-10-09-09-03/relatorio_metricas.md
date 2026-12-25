# Relatório de Métricas e Validação do Modelo

Gerado em: teste_inferencia_2026-10-09-09-03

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
| Precision | 0.927998 |
| Recall | 0.912740 |
| mAP50 | 0.953313 |
| mAP50-95 | 0.501104 |


## Métricas por Classe

| ID Classe | Nome da Classe | Precision | Recall | F1-Score | AP50 | AP50-95 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | bee | 0.951270 | 0.935223 | 0.943178 | 0.980742 | 0.612020 |
| 1 | pollen | 0.904726 | 0.890257 | 0.897433 | 0.925884 | 0.390188 |


## Matriz de Confusão (Frequências Absolutas)

| Real \ Predito | bee | pollen | background |
| --- | --- | --- | --- |
| **bee** | 714 | 0 | 55 |
| **pollen** | 0 | 58 | 15 |
| **background** | 27 | 6 | 0 |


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
