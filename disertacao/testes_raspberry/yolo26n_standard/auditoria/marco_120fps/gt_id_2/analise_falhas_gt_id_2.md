# 🔍 Análise Forense de Falhas — Ground Truth ID #2

- **ID Real Monitorado:** `GT #2`
- **Total de Frames de Vida Real:** 40
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 23 | 57.5% |
| ❌ **Não Detectado (Miss / FN)** | 9 | 22.5% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 8 | 20.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 5.9% das falhas |
| 🔬 **Total de Frames com Falha** | 17 | 42.5% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **17** falhas deste ID (5.9%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_2.mp4](video_tracking_gt_id_2.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_2.html](ciclo_vida_gt_id_2.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `52` | `0.43s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00052_miss_fn.png](frames_falha/frame_00052_miss_fn.png) |
| `54` | `0.45s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00054_miss_fn.png](frames_falha/frame_00054_miss_fn.png) |
| `56` | `0.47s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00056_miss_fn.png](frames_falha/frame_00056_miss_fn.png) |
| `57` | `0.47s` | ⚠️ Baixa Conf | `0.0392` | `0.4391` | Centro / Fora Entrada | ❌ Sem Track | [frame_00057_baixa_confianca.png](frames_falha/frame_00057_baixa_confianca.png) |
| `58` | `0.48s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00058_miss_fn.png](frames_falha/frame_00058_miss_fn.png) |
| `59` | `0.49s` | ⚠️ Baixa Conf | `0.0235` | `0.5272` | Centro / Fora Entrada | ❌ Sem Track | [frame_00059_baixa_confianca.png](frames_falha/frame_00059_baixa_confianca.png) |
| `60` | `0.50s` | ⚠️ Baixa Conf | `0.1098` | `0.5451` | Centro / Fora Entrada | ❌ Sem Track | [frame_00060_baixa_confianca.png](frames_falha/frame_00060_baixa_confianca.png) |
| `61` | `0.51s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00061_miss_fn.png](frames_falha/frame_00061_miss_fn.png) |
| `62` | `0.52s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00062_miss_fn.png](frames_falha/frame_00062_miss_fn.png) |
| `63` | `0.53s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00063_miss_fn.png](frames_falha/frame_00063_miss_fn.png) |
| `64` | `0.53s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00064_miss_fn.png](frames_falha/frame_00064_miss_fn.png) |
| `65` | `0.54s` | ⚠️ Baixa Conf | `0.1098` | `0.5329` | Centro / Fora Entrada | ❌ Sem Track | [frame_00065_baixa_confianca.png](frames_falha/frame_00065_baixa_confianca.png) |
| `86` | `0.72s` | ⚠️ Baixa Conf | `0.0392` | `0.4929` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00086_baixa_confianca.png](frames_falha/frame_00086_baixa_confianca.png) |
| `87` | `0.72s` | ⚠️ Baixa Conf | `0.0392` | `0.5891` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00087_baixa_confianca.png](frames_falha/frame_00087_baixa_confianca.png) |
| `88` | `0.73s` | ⚠️ Baixa Conf | `0.1098` | `0.6541` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00088_baixa_confianca.png](frames_falha/frame_00088_baixa_confianca.png) |
| `90` | `0.75s` | ⚠️ Baixa Conf | `0.1098` | `0.4361` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00090_baixa_confianca.png](frames_falha/frame_00090_baixa_confianca.png) |
| `91` | `0.76s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00091_miss_fn.png](frames_falha/frame_00091_miss_fn.png) |
