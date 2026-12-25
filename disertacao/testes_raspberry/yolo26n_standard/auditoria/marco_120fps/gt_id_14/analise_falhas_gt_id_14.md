# 🔍 Análise Forense de Falhas — Ground Truth ID #14

- **ID Real Monitorado:** `GT #14`
- **Total de Frames de Vida Real:** 36
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 29 | 80.6% |
| ❌ **Não Detectado (Miss / FN)** | 2 | 5.6% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 5 | 13.9% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 7 | 19.4% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_14.mp4](video_tracking_gt_id_14.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_14.html](ciclo_vida_gt_id_14.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `1165` | `9.71s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_01165_miss_fn.png](frames_falha/frame_01165_miss_fn.png) |
| `1166` | `9.72s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_01166_miss_fn.png](frames_falha/frame_01166_miss_fn.png) |
| `1167` | `9.72s` | ⚠️ Baixa Conf | `0.0392` | `0.6704` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01167_baixa_confianca.png](frames_falha/frame_01167_baixa_confianca.png) |
| `1168` | `9.73s` | ⚠️ Baixa Conf | `0.0235` | `0.7065` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01168_baixa_confianca.png](frames_falha/frame_01168_baixa_confianca.png) |
| `1169` | `9.74s` | ⚠️ Baixa Conf | `0.0392` | `0.8911` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01169_baixa_confianca.png](frames_falha/frame_01169_baixa_confianca.png) |
| `1170` | `9.75s` | ⚠️ Baixa Conf | `0.0392` | `0.7226` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01170_baixa_confianca.png](frames_falha/frame_01170_baixa_confianca.png) |
| `1171` | `9.76s` | ⚠️ Baixa Conf | `0.1098` | `0.6134` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01171_baixa_confianca.png](frames_falha/frame_01171_baixa_confianca.png) |
