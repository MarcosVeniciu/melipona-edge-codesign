# 🔍 Análise Forense de Falhas — Ground Truth ID #13

- **ID Real Monitorado:** `GT #13`
- **Total de Frames de Vida Real:** 57
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 50 | 87.7% |
| ❌ **Não Detectado (Miss / FN)** | 2 | 3.5% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 5 | 8.8% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 14.3% das falhas |
| 🔬 **Total de Frames com Falha** | 7 | 12.3% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **7** falhas deste ID (14.3%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_13.mp4](video_tracking_gt_id_13.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_13.html](ciclo_vida_gt_id_13.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `1103` | `9.19s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_01103_miss_fn.png](frames_falha/frame_01103_miss_fn.png) |
| `1110` | `9.25s` | ⚠️ Baixa Conf | `0.0147` | `0.5647` | Centro / Fora Entrada | ❌ Sem Track | [frame_01110_baixa_confianca.png](frames_falha/frame_01110_baixa_confianca.png) |
| `1111` | `9.26s` | ⚠️ Baixa Conf | `0.0110` | `0.4870` | Centro / Fora Entrada | ❌ Sem Track | [frame_01111_baixa_confianca.png](frames_falha/frame_01111_baixa_confianca.png) |
| `1113` | `9.28s` | ⚠️ Baixa Conf | `0.1007` | `0.7979` | Centro / Fora Entrada | ID #59 | [frame_01113_baixa_confianca.png](frames_falha/frame_01113_baixa_confianca.png) |
| `1114` | `9.28s` | ⚠️ Baixa Conf | `0.0157` | `0.6684` | Centro / Fora Entrada | ❌ Sem Track | [frame_01114_baixa_confianca.png](frames_falha/frame_01114_baixa_confianca.png) |
| `1116` | `9.30s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_01116_miss_fn.png](frames_falha/frame_01116_miss_fn.png) |
| `1159` | `9.66s` | ⚠️ Baixa Conf | `0.0414` | `0.6495` | 🟡 Área da Entrada | ❌ Sem Track | [frame_01159_baixa_confianca.png](frames_falha/frame_01159_baixa_confianca.png) |
