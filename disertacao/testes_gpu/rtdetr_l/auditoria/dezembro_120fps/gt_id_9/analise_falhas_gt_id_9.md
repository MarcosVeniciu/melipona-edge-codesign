# 🔍 Análise Forense de Falhas — Ground Truth ID #9

- **ID Real Monitorado:** `GT #9`
- **Total de Frames de Vida Real:** 51
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 47 | 92.2% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 2.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 3 | 5.9% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 50.0% das falhas |
| 🔬 **Total de Frames com Falha** | 4 | 7.8% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **4** falhas deste ID (50.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 663px), que corresponde à largura média das abelhas (57.3px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_9.mp4](video_tracking_gt_id_9.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_9.html](ciclo_vida_gt_id_9.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `7027` | `58.56s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_07027_miss_fn.png](frames_falha/frame_07027_miss_fn.png) |
| `7028` | `58.57s` | ⚠️ Baixa Conf | `0.0323` | `0.3846` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_07028_baixa_confianca.png](frames_falha/frame_07028_baixa_confianca.png) |
| `7055` | `58.79s` | ⚠️ Baixa Conf | `0.0172` | `0.5777` | 🟡 Área da Entrada | ID #32 | [frame_07055_baixa_confianca.png](frames_falha/frame_07055_baixa_confianca.png) |
| `7069` | `58.91s` | ⚠️ Baixa Conf | `0.0173` | `0.6091` | 🟡 Área da Entrada | ID #32 | [frame_07069_baixa_confianca.png](frames_falha/frame_07069_baixa_confianca.png) |
