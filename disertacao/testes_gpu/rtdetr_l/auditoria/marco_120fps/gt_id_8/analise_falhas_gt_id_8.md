# 🔍 Análise Forense de Falhas — Ground Truth ID #8

- **ID Real Monitorado:** `GT #8`
- **Total de Frames de Vida Real:** 307
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 302 | 98.4% |
| ❌ **Não Detectado (Miss / FN)** | 0 | 0.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 5 | 1.6% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 0 | 0.0% das falhas |
| 🔬 **Total de Frames com Falha** | 5 | 1.6% |

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_8.mp4](video_tracking_gt_id_8.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_8.html](ciclo_vida_gt_id_8.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `379` | `3.16s` | ⚠️ Baixa Conf | `0.0275` | `0.6894` | 🟡 Área da Entrada | ID #35 | [frame_00379_baixa_confianca.png](frames_falha/frame_00379_baixa_confianca.png) |
| `387` | `3.23s` | ⚠️ Baixa Conf | `0.0265` | `0.7068` | 🟡 Área da Entrada | ID #35 | [frame_00387_baixa_confianca.png](frames_falha/frame_00387_baixa_confianca.png) |
| `388` | `3.23s` | ⚠️ Baixa Conf | `0.0254` | `0.7182` | 🟡 Área da Entrada | ID #35 | [frame_00388_baixa_confianca.png](frames_falha/frame_00388_baixa_confianca.png) |
| `389` | `3.24s` | ⚠️ Baixa Conf | `0.0254` | `0.7037` | 🟡 Área da Entrada | ID #35 | [frame_00389_baixa_confianca.png](frames_falha/frame_00389_baixa_confianca.png) |
| `660` | `5.50s` | ⚠️ Baixa Conf | `0.0247` | `0.5456` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00660_baixa_confianca.png](frames_falha/frame_00660_baixa_confianca.png) |
