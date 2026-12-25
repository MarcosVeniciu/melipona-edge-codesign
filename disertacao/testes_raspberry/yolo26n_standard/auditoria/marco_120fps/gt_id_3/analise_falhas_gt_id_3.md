# 🔍 Análise Forense de Falhas — Ground Truth ID #3

- **ID Real Monitorado:** `GT #3`
- **Total de Frames de Vida Real:** 34
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 32 | 94.1% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 2.9% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 1 | 2.9% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 2 | 5.9% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_3.mp4](video_tracking_gt_id_3.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_3.html](ciclo_vida_gt_id_3.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `139` | `1.16s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00139_miss_fn.png](frames_falha/frame_00139_miss_fn.png) |
| `172` | `1.43s` | ⚠️ Baixa Conf | `0.0235` | `0.6755` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00172_baixa_confianca.png](frames_falha/frame_00172_baixa_confianca.png) |
