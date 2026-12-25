# 🔍 Análise Forense de Falhas — Ground Truth ID #2

- **ID Real Monitorado:** `GT #2`
- **Total de Frames de Vida Real:** 40
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 21 | 52.5% |
| ❌ **Não Detectado (Miss / FN)** | 11 | 27.5% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 8 | 20.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 5.3% das falhas |
| 🔬 **Total de Frames com Falha** | 19 | 47.5% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **19** falhas deste ID (5.3%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_2.mp4](video_tracking_gt_id_2.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_2.html](ciclo_vida_gt_id_2.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `52` | `0.43s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00052_miss_fn.png](frames_falha/frame_00052_miss_fn.png) |
| `58` | `0.48s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00058_miss_fn.png](frames_falha/frame_00058_miss_fn.png) |
| `59` | `0.49s` | ⚠️ Baixa Conf | `0.0624` | `0.4183` | Centro / Fora Entrada | ❌ Sem Track | [frame_00059_baixa_confianca.png](frames_falha/frame_00059_baixa_confianca.png) |
| `61` | `0.51s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00061_miss_fn.png](frames_falha/frame_00061_miss_fn.png) |
| `62` | `0.52s` | ⚠️ Baixa Conf | `0.0239` | `0.4758` | Centro / Fora Entrada | ❌ Sem Track | [frame_00062_baixa_confianca.png](frames_falha/frame_00062_baixa_confianca.png) |
| `63` | `0.53s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00063_miss_fn.png](frames_falha/frame_00063_miss_fn.png) |
| `64` | `0.53s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00064_miss_fn.png](frames_falha/frame_00064_miss_fn.png) |
| `65` | `0.54s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00065_miss_fn.png](frames_falha/frame_00065_miss_fn.png) |
| `67` | `0.56s` | ⚠️ Baixa Conf | `0.0171` | `0.6723` | Centro / Fora Entrada | ❌ Sem Track | [frame_00067_baixa_confianca.png](frames_falha/frame_00067_baixa_confianca.png) |
| `68` | `0.57s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00068_miss_fn.png](frames_falha/frame_00068_miss_fn.png) |
| `69` | `0.57s` | ⚠️ Baixa Conf | `0.1471` | `0.7790` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00069_baixa_confianca.png](frames_falha/frame_00069_baixa_confianca.png) |
| `70` | `0.58s` | ⚠️ Baixa Conf | `0.1492` | `0.7136` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00070_baixa_confianca.png](frames_falha/frame_00070_baixa_confianca.png) |
| `85` | `0.71s` | ⚠️ Baixa Conf | `0.0630` | `0.5754` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00085_baixa_confianca.png](frames_falha/frame_00085_baixa_confianca.png) |
| `86` | `0.72s` | ⚠️ Baixa Conf | `0.0543` | `0.6248` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00086_baixa_confianca.png](frames_falha/frame_00086_baixa_confianca.png) |
| `87` | `0.72s` | ⚠️ Baixa Conf | `0.1403` | `0.5572` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00087_baixa_confianca.png](frames_falha/frame_00087_baixa_confianca.png) |
| `88` | `0.73s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00088_miss_fn.png](frames_falha/frame_00088_miss_fn.png) |
| `89` | `0.74s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00089_miss_fn.png](frames_falha/frame_00089_miss_fn.png) |
| `90` | `0.75s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00090_miss_fn.png](frames_falha/frame_00090_miss_fn.png) |
| `91` | `0.76s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00091_miss_fn.png](frames_falha/frame_00091_miss_fn.png) |
