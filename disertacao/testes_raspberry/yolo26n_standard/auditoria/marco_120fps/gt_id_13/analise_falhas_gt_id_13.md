# 🔍 Análise Forense de Falhas — Ground Truth ID #13

- **ID Real Monitorado:** `GT #13`
- **Total de Frames de Vida Real:** 57
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 41 | 71.9% |
| ❌ **Não Detectado (Miss / FN)** | 10 | 17.5% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 6 | 10.5% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 12.5% das falhas |
| 🔬 **Total de Frames com Falha** | 16 | 28.1% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **16** falhas deste ID (12.5%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_13.mp4](video_tracking_gt_id_13.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_13.html](ciclo_vida_gt_id_13.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `1103` | `9.19s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_01103_miss_fn.png](frames_falha/frame_01103_miss_fn.png) |
| `1104` | `9.20s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_01104_miss_fn.png](frames_falha/frame_01104_miss_fn.png) |
| `1105` | `9.21s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01105_miss_fn.png](frames_falha/frame_01105_miss_fn.png) |
| `1109` | `9.24s` | ⚠️ Baixa Conf | `0.0235` | `0.7223` | Centro / Fora Entrada | ❌ Sem Track | [frame_01109_baixa_confianca.png](frames_falha/frame_01109_baixa_confianca.png) |
| `1110` | `9.25s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01110_miss_fn.png](frames_falha/frame_01110_miss_fn.png) |
| `1111` | `9.26s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01111_miss_fn.png](frames_falha/frame_01111_miss_fn.png) |
| `1112` | `9.27s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01112_miss_fn.png](frames_falha/frame_01112_miss_fn.png) |
| `1113` | `9.28s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01113_miss_fn.png](frames_falha/frame_01113_miss_fn.png) |
| `1114` | `9.28s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01114_miss_fn.png](frames_falha/frame_01114_miss_fn.png) |
| `1115` | `9.29s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01115_miss_fn.png](frames_falha/frame_01115_miss_fn.png) |
| `1116` | `9.30s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01116_miss_fn.png](frames_falha/frame_01116_miss_fn.png) |
| `1150` | `9.58s` | ⚠️ Baixa Conf | `0.1098` | `0.6313` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01150_baixa_confianca.png](frames_falha/frame_01150_baixa_confianca.png) |
| `1151` | `9.59s` | ⚠️ Baixa Conf | `0.1098` | `0.6879` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01151_baixa_confianca.png](frames_falha/frame_01151_baixa_confianca.png) |
| `1152` | `9.60s` | ⚠️ Baixa Conf | `0.1098` | `0.6649` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01152_baixa_confianca.png](frames_falha/frame_01152_baixa_confianca.png) |
| `1158` | `9.65s` | ⚠️ Baixa Conf | `0.1098` | `0.7306` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01158_baixa_confianca.png](frames_falha/frame_01158_baixa_confianca.png) |
| `1159` | `9.66s` | ⚠️ Baixa Conf | `0.1098` | `0.6873` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01159_baixa_confianca.png](frames_falha/frame_01159_baixa_confianca.png) |
