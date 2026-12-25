# 🔍 Análise Forense de Falhas — Ground Truth ID #6

- **ID Real Monitorado:** `GT #6`
- **Total de Frames de Vida Real:** 1210
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 1205 | 99.6% |
| ❌ **Não Detectado (Miss / FN)** | 0 | 0.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 5 | 0.4% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 5 | 0.4% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_6.mp4](video_tracking_gt_id_6.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_6.html](ciclo_vida_gt_id_6.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `5701` | `47.51s` | ⚠️ Baixa Conf | `0.1314` | `0.6600` | 🟡 Área da Entrada | ❌ Sem Track | [frame_05701_baixa_confianca.png](frames_falha/frame_05701_baixa_confianca.png) |
| `5702` | `47.52s` | ⚠️ Baixa Conf | `0.0911` | `0.6880` | 🟡 Área da Entrada | ❌ Sem Track | [frame_05702_baixa_confianca.png](frames_falha/frame_05702_baixa_confianca.png) |
| `6204` | `51.70s` | ⚠️ Baixa Conf | `0.0895` | `0.5850` | 🟡 Área da Entrada | ❌ Sem Track | [frame_06204_baixa_confianca.png](frames_falha/frame_06204_baixa_confianca.png) |
| `6495` | `54.12s` | ⚠️ Baixa Conf | `0.0749` | `0.6298` | 🟡 Área da Entrada | ❌ Sem Track | [frame_06495_baixa_confianca.png](frames_falha/frame_06495_baixa_confianca.png) |
| `6497` | `54.14s` | ⚠️ Baixa Conf | `0.1500` | `0.5834` | 🟡 Área da Entrada | ❌ Sem Track | [frame_06497_baixa_confianca.png](frames_falha/frame_06497_baixa_confianca.png) |
