# 🔍 Análise Forense de Falhas — Ground Truth ID #5

- **ID Real Monitorado:** `GT #5`
- **Total de Frames de Vida Real:** 44
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 43 | 97.7% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 2.3% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 0 | 0.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 100.0% das falhas |
| 🔬 **Total de Frames com Falha** | 1 | 2.3% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **1** falhas deste ID (100.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 663px), que corresponde à largura média das abelhas (57.3px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_5.mp4](video_tracking_gt_id_5.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_5.html](ciclo_vida_gt_id_5.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `5307` | `44.23s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_05307_miss_fn.png](frames_falha/frame_05307_miss_fn.png) |
