# 🔍 Análise Forense de Falhas — Ground Truth ID #5

- **ID Real Monitorado:** `GT #5`
- **Total de Frames de Vida Real:** 11
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 1 | 9.1% |
| ❌ **Não Detectado (Miss / FN)** | 9 | 81.8% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 1 | 9.1% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 20.0% das falhas |
| 🔬 **Total de Frames com Falha** | 10 | 90.9% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **10** falhas deste ID (20.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_5.mp4](video_tracking_gt_id_5.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_5.html](ciclo_vida_gt_id_5.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `167` | `1.39s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00167_miss_fn.png](frames_falha/frame_00167_miss_fn.png) |
| `168` | `1.40s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00168_miss_fn.png](frames_falha/frame_00168_miss_fn.png) |
| `169` | `1.41s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00169_miss_fn.png](frames_falha/frame_00169_miss_fn.png) |
| `170` | `1.42s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00170_miss_fn.png](frames_falha/frame_00170_miss_fn.png) |
| `171` | `1.43s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00171_miss_fn.png](frames_falha/frame_00171_miss_fn.png) |
| `172` | `1.43s` | ⚠️ Baixa Conf | `0.1282` | `0.6922` | Centro / Fora Entrada | ❌ Sem Track | [frame_00172_baixa_confianca.png](frames_falha/frame_00172_baixa_confianca.png) |
| `174` | `1.45s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00174_miss_fn.png](frames_falha/frame_00174_miss_fn.png) |
| `175` | `1.46s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00175_miss_fn.png](frames_falha/frame_00175_miss_fn.png) |
| `176` | `1.47s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00176_miss_fn.png](frames_falha/frame_00176_miss_fn.png) |
| `177` | `1.48s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00177_miss_fn.png](frames_falha/frame_00177_miss_fn.png) |
