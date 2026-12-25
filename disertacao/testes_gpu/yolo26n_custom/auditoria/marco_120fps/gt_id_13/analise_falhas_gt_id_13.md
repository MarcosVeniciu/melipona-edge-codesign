# 🔍 Análise Forense de Falhas — Ground Truth ID #13

- **ID Real Monitorado:** `GT #13`
- **Total de Frames de Vida Real:** 57
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 48 | 84.2% |
| ❌ **Não Detectado (Miss / FN)** | 4 | 7.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 5 | 8.8% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 22.2% das falhas |
| 🔬 **Total de Frames com Falha** | 9 | 15.8% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **9** falhas deste ID (22.2%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_13.mp4](video_tracking_gt_id_13.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_13.html](ciclo_vida_gt_id_13.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `1103` | `9.19s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_01103_miss_fn.png](frames_falha/frame_01103_miss_fn.png) |
| `1104` | `9.20s` | ⚠️ Baixa Conf | `0.0202` | `0.5137` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_01104_baixa_confianca.png](frames_falha/frame_01104_baixa_confianca.png) |
| `1105` | `9.21s` | ⚠️ Baixa Conf | `0.1217` | `0.8670` | Centro / Fora Entrada | ❌ Sem Track | [frame_01105_baixa_confianca.png](frames_falha/frame_01105_baixa_confianca.png) |
| `1111` | `9.26s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01111_miss_fn.png](frames_falha/frame_01111_miss_fn.png) |
| `1112` | `9.27s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01112_miss_fn.png](frames_falha/frame_01112_miss_fn.png) |
| `1113` | `9.28s` | ⚠️ Baixa Conf | `0.0316` | `0.6910` | Centro / Fora Entrada | ❌ Sem Track | [frame_01113_baixa_confianca.png](frames_falha/frame_01113_baixa_confianca.png) |
| `1119` | `9.32s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01119_miss_fn.png](frames_falha/frame_01119_miss_fn.png) |
| `1158` | `9.65s` | ⚠️ Baixa Conf | `0.0339` | `0.7384` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01158_baixa_confianca.png](frames_falha/frame_01158_baixa_confianca.png) |
| `1159` | `9.66s` | ⚠️ Baixa Conf | `0.1129` | `0.6522` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01159_baixa_confianca.png](frames_falha/frame_01159_baixa_confianca.png) |
