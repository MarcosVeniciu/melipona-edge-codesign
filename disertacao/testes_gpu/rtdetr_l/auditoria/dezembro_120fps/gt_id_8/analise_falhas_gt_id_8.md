# 🔍 Análise Forense de Falhas — Ground Truth ID #8

- **ID Real Monitorado:** `GT #8`
- **Total de Frames de Vida Real:** 44
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 42 | 95.5% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 2.3% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 1 | 2.3% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 100.0% das falhas |
| 🔬 **Total de Frames com Falha** | 2 | 4.5% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **2** falhas deste ID (100.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 663px), que corresponde à largura média das abelhas (57.3px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_8.mp4](video_tracking_gt_id_8.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_8.html](ciclo_vida_gt_id_8.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `6296` | `52.47s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_06296_miss_fn.png](frames_falha/frame_06296_miss_fn.png) |
| `6297` | `52.48s` | ⚠️ Baixa Conf | `0.0230` | `0.3537` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_06297_baixa_confianca.png](frames_falha/frame_06297_baixa_confianca.png) |
