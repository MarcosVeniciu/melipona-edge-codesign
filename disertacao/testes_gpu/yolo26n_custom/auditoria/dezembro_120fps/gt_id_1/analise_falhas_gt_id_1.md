# 🔍 Análise Forense de Falhas — Ground Truth ID #1

- **ID Real Monitorado:** `GT #1`
- **Total de Frames de Vida Real:** 5272
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 5268 | 99.9% |
| ❌ **Não Detectado (Miss / FN)** | 0 | 0.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 4 | 0.1% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 4 | 0.1% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_1.mp4](video_tracking_gt_id_1.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_1.html](ciclo_vida_gt_id_1.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `4572` | `38.10s` | ⚠️ Baixa Conf | `0.1344` | `0.6834` | 🟡 Área da Entrada | ❌ Sem Track | [frame_04572_baixa_confianca.png](frames_falha/frame_04572_baixa_confianca.png) |
| `5302` | `44.18s` | ⚠️ Baixa Conf | `0.1038` | `0.5714` | 🟡 Área da Entrada | ❌ Sem Track | [frame_05302_baixa_confianca.png](frames_falha/frame_05302_baixa_confianca.png) |
| `5683` | `47.36s` | ⚠️ Baixa Conf | `0.1280` | `0.6290` | 🟡 Área da Entrada | ❌ Sem Track | [frame_05683_baixa_confianca.png](frames_falha/frame_05683_baixa_confianca.png) |
| `5686` | `47.38s` | ⚠️ Baixa Conf | `0.1065` | `0.6525` | 🟡 Área da Entrada | ❌ Sem Track | [frame_05686_baixa_confianca.png](frames_falha/frame_05686_baixa_confianca.png) |
