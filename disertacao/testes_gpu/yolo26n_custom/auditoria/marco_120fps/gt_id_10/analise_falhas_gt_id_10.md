# 🔍 Análise Forense de Falhas — Ground Truth ID #10

- **ID Real Monitorado:** `GT #10`
- **Total de Frames de Vida Real:** 97
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 93 | 95.9% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 1.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 3 | 3.1% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 4 | 4.1% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_10.mp4](video_tracking_gt_id_10.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_10.html](ciclo_vida_gt_id_10.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `769` | `6.41s` | ⚠️ Baixa Conf | `0.0258` | `0.7380` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00769_baixa_confianca.png](frames_falha/frame_00769_baixa_confianca.png) |
| `773` | `6.44s` | ⚠️ Baixa Conf | `0.1198` | `0.6224` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00773_baixa_confianca.png](frames_falha/frame_00773_baixa_confianca.png) |
| `864` | `7.20s` | ⚠️ Baixa Conf | `0.1072` | `0.5768` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00864_baixa_confianca.png](frames_falha/frame_00864_baixa_confianca.png) |
| `865` | `7.21s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00865_miss_fn.png](frames_falha/frame_00865_miss_fn.png) |
