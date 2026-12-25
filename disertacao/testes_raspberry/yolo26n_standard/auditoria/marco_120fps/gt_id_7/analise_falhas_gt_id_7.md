# 🔍 Análise Forense de Falhas — Ground Truth ID #7

- **ID Real Monitorado:** `GT #7`
- **Total de Frames de Vida Real:** 69
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 51 | 73.9% |
| ❌ **Não Detectado (Miss / FN)** | 14 | 20.3% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 4 | 5.8% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 5.6% das falhas |
| 🔬 **Total de Frames com Falha** | 18 | 26.1% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **18** falhas deste ID (5.6%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_7.mp4](video_tracking_gt_id_7.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_7.html](ciclo_vida_gt_id_7.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `251` | `2.09s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00251_miss_fn.png](frames_falha/frame_00251_miss_fn.png) |
| `254` | `2.12s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00254_miss_fn.png](frames_falha/frame_00254_miss_fn.png) |
| `256` | `2.13s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00256_miss_fn.png](frames_falha/frame_00256_miss_fn.png) |
| `257` | `2.14s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00257_miss_fn.png](frames_falha/frame_00257_miss_fn.png) |
| `258` | `2.15s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00258_miss_fn.png](frames_falha/frame_00258_miss_fn.png) |
| `259` | `2.16s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00259_miss_fn.png](frames_falha/frame_00259_miss_fn.png) |
| `260` | `2.17s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00260_miss_fn.png](frames_falha/frame_00260_miss_fn.png) |
| `261` | `2.17s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00261_miss_fn.png](frames_falha/frame_00261_miss_fn.png) |
| `262` | `2.18s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00262_miss_fn.png](frames_falha/frame_00262_miss_fn.png) |
| `263` | `2.19s` | ⚠️ Baixa Conf | `0.0392` | `0.3752` | Centro / Fora Entrada | ❌ Sem Track | [frame_00263_baixa_confianca.png](frames_falha/frame_00263_baixa_confianca.png) |
| `264` | `2.20s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00264_miss_fn.png](frames_falha/frame_00264_miss_fn.png) |
| `265` | `2.21s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00265_miss_fn.png](frames_falha/frame_00265_miss_fn.png) |
| `266` | `2.22s` | ⚠️ Baixa Conf | `0.0392` | `0.6927` | Centro / Fora Entrada | ❌ Sem Track | [frame_00266_baixa_confianca.png](frames_falha/frame_00266_baixa_confianca.png) |
| `268` | `2.23s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00268_miss_fn.png](frames_falha/frame_00268_miss_fn.png) |
| `304` | `2.53s` | ⚠️ Baixa Conf | `0.1098` | `0.6457` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00304_baixa_confianca.png](frames_falha/frame_00304_baixa_confianca.png) |
| `317` | `2.64s` | ⚠️ Baixa Conf | `0.0392` | `0.6790` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00317_baixa_confianca.png](frames_falha/frame_00317_baixa_confianca.png) |
| `318` | `2.65s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00318_miss_fn.png](frames_falha/frame_00318_miss_fn.png) |
| `319` | `2.66s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00319_miss_fn.png](frames_falha/frame_00319_miss_fn.png) |
