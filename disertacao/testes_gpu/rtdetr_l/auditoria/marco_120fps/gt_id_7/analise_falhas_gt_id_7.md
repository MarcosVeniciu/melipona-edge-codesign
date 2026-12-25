# 🔍 Análise Forense de Falhas — Ground Truth ID #7

- **ID Real Monitorado:** `GT #7`
- **Total de Frames de Vida Real:** 69
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 62 | 89.9% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 1.4% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 6 | 8.7% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 14.3% das falhas |
| 🔬 **Total de Frames com Falha** | 7 | 10.1% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **7** falhas deste ID (14.3%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_7.mp4](video_tracking_gt_id_7.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_7.html](ciclo_vida_gt_id_7.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `251` | `2.09s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00251_miss_fn.png](frames_falha/frame_00251_miss_fn.png) |
| `258` | `2.15s` | ⚠️ Baixa Conf | `0.0213` | `0.3037` | Centro / Fora Entrada | ❌ Sem Track | [frame_00258_baixa_confianca.png](frames_falha/frame_00258_baixa_confianca.png) |
| `260` | `2.17s` | ⚠️ Baixa Conf | `0.0161` | `0.5595` | Centro / Fora Entrada | ❌ Sem Track | [frame_00260_baixa_confianca.png](frames_falha/frame_00260_baixa_confianca.png) |
| `261` | `2.17s` | ⚠️ Baixa Conf | `0.0207` | `0.5509` | Centro / Fora Entrada | ❌ Sem Track | [frame_00261_baixa_confianca.png](frames_falha/frame_00261_baixa_confianca.png) |
| `264` | `2.20s` | ⚠️ Baixa Conf | `0.0106` | `0.6664` | Centro / Fora Entrada | ❌ Sem Track | [frame_00264_baixa_confianca.png](frames_falha/frame_00264_baixa_confianca.png) |
| `265` | `2.21s` | ⚠️ Baixa Conf | `0.0541` | `0.6490` | Centro / Fora Entrada | ❌ Sem Track | [frame_00265_baixa_confianca.png](frames_falha/frame_00265_baixa_confianca.png) |
| `319` | `2.66s` | ⚠️ Baixa Conf | `0.1341` | `0.5812` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00319_baixa_confianca.png](frames_falha/frame_00319_baixa_confianca.png) |
