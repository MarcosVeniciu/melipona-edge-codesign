# 🔍 Análise Forense de Falhas — Ground Truth ID #1

- **ID Real Monitorado:** `GT #1`
- **Total de Frames de Vida Real:** 350
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 349 | 99.7% |
| ❌ **Não Detectado (Miss / FN)** | 0 | 0.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 1 | 0.3% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 1 | 0.3% |

## 📁 Arquivos Deste ID

- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_1.html](ciclo_vida_gt_id_1.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `434` | `3.62s` | ⚠️ Baixa Conf | `0.0146` | `0.3866` | 🟡 Área da Entrada | ID #2 | [frame_00434_baixa_confianca.png](frames_falha/frame_00434_baixa_confianca.png) |
