# 🔍 Análise Forense de Falhas — Ground Truth ID #1

- **ID Real Monitorado:** `GT #1`
- **Total de Frames de Vida Real:** 67
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 64 | 95.5% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 1.5% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 2 | 3.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 3 | 4.5% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_1.mp4](video_tracking_gt_id_1.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_1.html](ciclo_vida_gt_id_1.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `65` | `0.54s` | ⚠️ Baixa Conf | `0.1098` | `0.5597` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00065_baixa_confianca.png](frames_falha/frame_00065_baixa_confianca.png) |
| `66` | `0.55s` | ⚠️ Baixa Conf | `0.0392` | `0.5597` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00066_baixa_confianca.png](frames_falha/frame_00066_baixa_confianca.png) |
| `67` | `0.56s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00067_miss_fn.png](frames_falha/frame_00067_miss_fn.png) |
