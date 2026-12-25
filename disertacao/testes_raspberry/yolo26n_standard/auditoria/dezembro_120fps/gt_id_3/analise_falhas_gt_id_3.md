# 🔍 Análise Forense de Falhas — Ground Truth ID #3

- **ID Real Monitorado:** `GT #3`
- **Total de Frames de Vida Real:** 46
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 44 | 95.7% |
| ❌ **Não Detectado (Miss / FN)** | 2 | 4.3% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 0 | 0.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 100.0% das falhas |
| 🔬 **Total de Frames com Falha** | 2 | 4.3% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **2** falhas deste ID (100.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 663px), que corresponde à largura média das abelhas (57.3px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_3.mp4](video_tracking_gt_id_3.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_3.html](ciclo_vida_gt_id_3.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `2249` | `18.74s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_02249_miss_fn.png](frames_falha/frame_02249_miss_fn.png) |
| `2250` | `18.75s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_02250_miss_fn.png](frames_falha/frame_02250_miss_fn.png) |
