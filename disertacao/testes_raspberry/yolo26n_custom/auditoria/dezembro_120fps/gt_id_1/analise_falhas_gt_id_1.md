# 🔍 Análise Forense de Falhas — Ground Truth ID #1

- **ID Real Monitorado:** `GT #1`
- **Total de Frames de Vida Real:** 5272
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 5270 | 100.0% |
| ❌ **Não Detectado (Miss / FN)** | 0 | 0.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 2 | 0.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 2 | 0.0% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_1.mp4](video_tracking_gt_id_1.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_1.html](ciclo_vida_gt_id_1.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `4832` | `40.27s` | ⚠️ Baixa Conf | `0.1282` | `0.5639` | 🟡 Área da Entrada | ❌ Sem Track | [frame_04832_baixa_confianca.png](frames_falha/frame_04832_baixa_confianca.png) |
| `5304` | `44.20s` | ⚠️ Baixa Conf | `0.1282` | `0.5437` | 🟡 Área da Entrada | ❌ Sem Track | [frame_05304_baixa_confianca.png](frames_falha/frame_05304_baixa_confianca.png) |
