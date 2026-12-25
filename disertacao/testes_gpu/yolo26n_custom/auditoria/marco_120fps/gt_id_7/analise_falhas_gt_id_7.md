# 🔍 Análise Forense de Falhas — Ground Truth ID #7

- **ID Real Monitorado:** `GT #7`
- **Total de Frames de Vida Real:** 69
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 46 | 66.7% |
| ❌ **Não Detectado (Miss / FN)** | 13 | 18.8% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 10 | 14.5% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 4.3% das falhas |
| 🔬 **Total de Frames com Falha** | 23 | 33.3% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **23** falhas deste ID (4.3%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_7.mp4](video_tracking_gt_id_7.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_7.html](ciclo_vida_gt_id_7.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `251` | `2.09s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00251_miss_fn.png](frames_falha/frame_00251_miss_fn.png) |
| `254` | `2.12s` | ⚠️ Baixa Conf | `0.0362` | `0.7207` | Centro / Fora Entrada | ❌ Sem Track | [frame_00254_baixa_confianca.png](frames_falha/frame_00254_baixa_confianca.png) |
| `256` | `2.13s` | ⚠️ Baixa Conf | `0.0388` | `0.4725` | Centro / Fora Entrada | ❌ Sem Track | [frame_00256_baixa_confianca.png](frames_falha/frame_00256_baixa_confianca.png) |
| `257` | `2.14s` | ⚠️ Baixa Conf | `0.0900` | `0.6343` | Centro / Fora Entrada | ❌ Sem Track | [frame_00257_baixa_confianca.png](frames_falha/frame_00257_baixa_confianca.png) |
| `258` | `2.15s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00258_miss_fn.png](frames_falha/frame_00258_miss_fn.png) |
| `259` | `2.16s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00259_miss_fn.png](frames_falha/frame_00259_miss_fn.png) |
| `260` | `2.17s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00260_miss_fn.png](frames_falha/frame_00260_miss_fn.png) |
| `261` | `2.17s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00261_miss_fn.png](frames_falha/frame_00261_miss_fn.png) |
| `262` | `2.18s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00262_miss_fn.png](frames_falha/frame_00262_miss_fn.png) |
| `263` | `2.19s` | ⚠️ Baixa Conf | `0.0295` | `0.4863` | Centro / Fora Entrada | ❌ Sem Track | [frame_00263_baixa_confianca.png](frames_falha/frame_00263_baixa_confianca.png) |
| `264` | `2.20s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00264_miss_fn.png](frames_falha/frame_00264_miss_fn.png) |
| `265` | `2.21s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00265_miss_fn.png](frames_falha/frame_00265_miss_fn.png) |
| `266` | `2.22s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00266_miss_fn.png](frames_falha/frame_00266_miss_fn.png) |
| `267` | `2.23s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00267_miss_fn.png](frames_falha/frame_00267_miss_fn.png) |
| `268` | `2.23s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00268_miss_fn.png](frames_falha/frame_00268_miss_fn.png) |
| `269` | `2.24s` | ⚠️ Baixa Conf | `0.0193` | `0.6732` | Centro / Fora Entrada | ❌ Sem Track | [frame_00269_baixa_confianca.png](frames_falha/frame_00269_baixa_confianca.png) |
| `292` | `2.43s` | ⚠️ Baixa Conf | `0.0369` | `0.7174` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00292_baixa_confianca.png](frames_falha/frame_00292_baixa_confianca.png) |
| `296` | `2.47s` | ⚠️ Baixa Conf | `0.0170` | `0.5955` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00296_baixa_confianca.png](frames_falha/frame_00296_baixa_confianca.png) |
| `304` | `2.53s` | ⚠️ Baixa Conf | `0.1178` | `0.6030` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00304_baixa_confianca.png](frames_falha/frame_00304_baixa_confianca.png) |
| `308` | `2.57s` | ⚠️ Baixa Conf | `0.0930` | `0.8555` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00308_baixa_confianca.png](frames_falha/frame_00308_baixa_confianca.png) |
| `317` | `2.64s` | ⚠️ Baixa Conf | `0.0965` | `0.8187` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00317_baixa_confianca.png](frames_falha/frame_00317_baixa_confianca.png) |
| `318` | `2.65s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00318_miss_fn.png](frames_falha/frame_00318_miss_fn.png) |
| `319` | `2.66s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00319_miss_fn.png](frames_falha/frame_00319_miss_fn.png) |
