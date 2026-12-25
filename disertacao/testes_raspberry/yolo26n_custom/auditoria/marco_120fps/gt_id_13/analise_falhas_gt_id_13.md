# 🔍 Análise Forense de Falhas — Ground Truth ID #13

- **ID Real Monitorado:** `GT #13`
- **Total de Frames de Vida Real:** 57
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 45 | 78.9% |
| ❌ **Não Detectado (Miss / FN)** | 3 | 5.3% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 9 | 15.8% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 16.7% das falhas |
| 🔬 **Total de Frames com Falha** | 12 | 21.1% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **12** falhas deste ID (16.7%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_13.mp4](video_tracking_gt_id_13.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_13.html](ciclo_vida_gt_id_13.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `1103` | `9.19s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_01103_miss_fn.png](frames_falha/frame_01103_miss_fn.png) |
| `1104` | `9.20s` | ⚠️ Baixa Conf | `0.0212` | `0.5217` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_01104_baixa_confianca.png](frames_falha/frame_01104_baixa_confianca.png) |
| `1105` | `9.21s` | ⚠️ Baixa Conf | `0.0639` | `0.8473` | Centro / Fora Entrada | ❌ Sem Track | [frame_01105_baixa_confianca.png](frames_falha/frame_01105_baixa_confianca.png) |
| `1111` | `9.26s` | ⚠️ Baixa Conf | `0.0145` | `0.5989` | Centro / Fora Entrada | ❌ Sem Track | [frame_01111_baixa_confianca.png](frames_falha/frame_01111_baixa_confianca.png) |
| `1112` | `9.27s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01112_miss_fn.png](frames_falha/frame_01112_miss_fn.png) |
| `1113` | `9.28s` | ⚠️ Baixa Conf | `0.0145` | `0.5920` | Centro / Fora Entrada | ❌ Sem Track | [frame_01113_baixa_confianca.png](frames_falha/frame_01113_baixa_confianca.png) |
| `1114` | `9.28s` | ⚠️ Baixa Conf | `0.1282` | `0.6982` | Centro / Fora Entrada | ❌ Sem Track | [frame_01114_baixa_confianca.png](frames_falha/frame_01114_baixa_confianca.png) |
| `1119` | `9.32s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01119_miss_fn.png](frames_falha/frame_01119_miss_fn.png) |
| `1121` | `9.34s` | ⚠️ Baixa Conf | `0.0639` | `0.8476` | Centro / Fora Entrada | ❌ Sem Track | [frame_01121_baixa_confianca.png](frames_falha/frame_01121_baixa_confianca.png) |
| `1153` | `9.61s` | ⚠️ Baixa Conf | `0.0911` | `0.8581` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01153_baixa_confianca.png](frames_falha/frame_01153_baixa_confianca.png) |
| `1158` | `9.65s` | ⚠️ Baixa Conf | `0.0445` | `0.7879` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01158_baixa_confianca.png](frames_falha/frame_01158_baixa_confianca.png) |
| `1159` | `9.66s` | ⚠️ Baixa Conf | `0.0911` | `0.6664` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01159_baixa_confianca.png](frames_falha/frame_01159_baixa_confianca.png) |
