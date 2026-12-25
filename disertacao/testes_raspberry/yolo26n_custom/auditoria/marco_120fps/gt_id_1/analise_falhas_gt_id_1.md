# 🔍 Análise Forense de Falhas — Ground Truth ID #1

- **ID Real Monitorado:** `GT #1`
- **Total de Frames de Vida Real:** 67
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 58 | 86.6% |
| ❌ **Não Detectado (Miss / FN)** | 6 | 9.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 3 | 4.5% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 9 | 13.4% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_1.mp4](video_tracking_gt_id_1.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_1.html](ciclo_vida_gt_id_1.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `59` | `0.49s` | ⚠️ Baixa Conf | `0.0639` | `0.7338` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00059_baixa_confianca.png](frames_falha/frame_00059_baixa_confianca.png) |
| `60` | `0.50s` | ⚠️ Baixa Conf | `0.0445` | `0.6730` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00060_baixa_confianca.png](frames_falha/frame_00060_baixa_confianca.png) |
| `61` | `0.51s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00061_miss_fn.png](frames_falha/frame_00061_miss_fn.png) |
| `62` | `0.52s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00062_miss_fn.png](frames_falha/frame_00062_miss_fn.png) |
| `63` | `0.53s` | ⚠️ Baixa Conf | `0.0307` | `0.7265` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00063_baixa_confianca.png](frames_falha/frame_00063_baixa_confianca.png) |
| `64` | `0.53s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00064_miss_fn.png](frames_falha/frame_00064_miss_fn.png) |
| `65` | `0.54s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00065_miss_fn.png](frames_falha/frame_00065_miss_fn.png) |
| `66` | `0.55s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00066_miss_fn.png](frames_falha/frame_00066_miss_fn.png) |
| `67` | `0.56s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00067_miss_fn.png](frames_falha/frame_00067_miss_fn.png) |
