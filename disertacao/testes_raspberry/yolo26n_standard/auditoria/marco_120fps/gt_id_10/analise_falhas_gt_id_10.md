# 🔍 Análise Forense de Falhas — Ground Truth ID #10

- **ID Real Monitorado:** `GT #10`
- **Total de Frames de Vida Real:** 97
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 91 | 93.8% |
| ❌ **Não Detectado (Miss / FN)** | 2 | 2.1% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 4 | 4.1% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 6 | 6.2% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_10.mp4](video_tracking_gt_id_10.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_10.html](ciclo_vida_gt_id_10.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `769` | `6.41s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00769_miss_fn.png](frames_falha/frame_00769_miss_fn.png) |
| `771` | `6.42s` | ⚠️ Baixa Conf | `0.1098` | `0.5927` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00771_baixa_confianca.png](frames_falha/frame_00771_baixa_confianca.png) |
| `855` | `7.12s` | ⚠️ Baixa Conf | `0.0392` | `0.8026` | 🟡 Área da Entrada | ID #76 | [frame_00855_baixa_confianca.png](frames_falha/frame_00855_baixa_confianca.png) |
| `857` | `7.14s` | ⚠️ Baixa Conf | `0.0392` | `0.8095` | 🟡 Área da Entrada | ID #76 | [frame_00857_baixa_confianca.png](frames_falha/frame_00857_baixa_confianca.png) |
| `864` | `7.20s` | ⚠️ Baixa Conf | `0.1098` | `0.3797` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00864_baixa_confianca.png](frames_falha/frame_00864_baixa_confianca.png) |
| `865` | `7.21s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00865_miss_fn.png](frames_falha/frame_00865_miss_fn.png) |
