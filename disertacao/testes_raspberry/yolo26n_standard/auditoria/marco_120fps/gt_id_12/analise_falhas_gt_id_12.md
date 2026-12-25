# 🔍 Análise Forense de Falhas — Ground Truth ID #12

- **ID Real Monitorado:** `GT #12`
- **Total de Frames de Vida Real:** 136
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 127 | 93.4% |
| ❌ **Não Detectado (Miss / FN)** | 6 | 4.4% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 3 | 2.2% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 9 | 6.6% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_12.mp4](video_tracking_gt_id_12.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_12.html](ciclo_vida_gt_id_12.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `981` | `8.18s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00981_miss_fn.png](frames_falha/frame_00981_miss_fn.png) |
| `982` | `8.18s` | ⚠️ Baixa Conf | `0.0392` | `0.6727` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00982_baixa_confianca.png](frames_falha/frame_00982_baixa_confianca.png) |
| `1109` | `9.24s` | ⚠️ Baixa Conf | `0.1098` | `0.7106` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01109_baixa_confianca.png](frames_falha/frame_01109_baixa_confianca.png) |
| `1111` | `9.26s` | ⚠️ Baixa Conf | `0.1098` | `0.6348` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01111_baixa_confianca.png](frames_falha/frame_01111_baixa_confianca.png) |
| `1112` | `9.27s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_01112_miss_fn.png](frames_falha/frame_01112_miss_fn.png) |
| `1113` | `9.28s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_01113_miss_fn.png](frames_falha/frame_01113_miss_fn.png) |
| `1114` | `9.28s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_01114_miss_fn.png](frames_falha/frame_01114_miss_fn.png) |
| `1115` | `9.29s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_01115_miss_fn.png](frames_falha/frame_01115_miss_fn.png) |
| `1116` | `9.30s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_01116_miss_fn.png](frames_falha/frame_01116_miss_fn.png) |
