# 🔍 Análise Forense de Falhas — Ground Truth ID #6

- **ID Real Monitorado:** `GT #6`
- **Total de Frames de Vida Real:** 33
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 29 | 87.9% |
| ❌ **Não Detectado (Miss / FN)** | 4 | 12.1% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 0 | 0.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 25.0% das falhas |
| 🔬 **Total de Frames com Falha** | 4 | 12.1% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **4** falhas deste ID (25.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_6.mp4](video_tracking_gt_id_6.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_6.html](ciclo_vida_gt_id_6.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `239` | `1.99s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00239_miss_fn.png](frames_falha/frame_00239_miss_fn.png) |
| `249` | `2.08s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00249_miss_fn.png](frames_falha/frame_00249_miss_fn.png) |
| `250` | `2.08s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00250_miss_fn.png](frames_falha/frame_00250_miss_fn.png) |
| `251` | `2.09s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00251_miss_fn.png](frames_falha/frame_00251_miss_fn.png) |
