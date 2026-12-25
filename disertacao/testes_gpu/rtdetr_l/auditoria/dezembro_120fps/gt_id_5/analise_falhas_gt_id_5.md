# 🔍 Análise Forense de Falhas — Ground Truth ID #5

- **ID Real Monitorado:** `GT #5`
- **Total de Frames de Vida Real:** 44
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 41 | 93.2% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 2.3% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 2 | 4.5% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 66.7% das falhas |
| 🔬 **Total de Frames com Falha** | 3 | 6.8% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **3** falhas deste ID (66.7%) ocorreram na faixa de entrada da lateral direita (x ≥ 663px), que corresponde à largura média das abelhas (57.3px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_5.mp4](video_tracking_gt_id_5.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_5.html](ciclo_vida_gt_id_5.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `5307` | `44.23s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_05307_miss_fn.png](frames_falha/frame_05307_miss_fn.png) |
| `5308` | `44.23s` | ⚠️ Baixa Conf | `0.0284` | `0.5442` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_05308_baixa_confianca.png](frames_falha/frame_05308_baixa_confianca.png) |
| `5315` | `44.29s` | ⚠️ Baixa Conf | `0.0145` | `0.5140` | Centro / Fora Entrada | ❌ Sem Track | [frame_05315_baixa_confianca.png](frames_falha/frame_05315_baixa_confianca.png) |
