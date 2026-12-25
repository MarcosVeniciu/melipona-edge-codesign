# 🔍 Análise Forense de Falhas — Ground Truth ID #9

- **ID Real Monitorado:** `GT #9`
- **Total de Frames de Vida Real:** 50
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 43 | 86.0% |
| ❌ **Não Detectado (Miss / FN)** | 0 | 0.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 7 | 14.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 14.3% das falhas |
| 🔬 **Total de Frames com Falha** | 7 | 14.0% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **7** falhas deste ID (14.3%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_9.mp4](video_tracking_gt_id_9.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_9.html](ciclo_vida_gt_id_9.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `646` | `5.38s` | ⚠️ Baixa Conf | `0.0201` | `0.6162` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00646_baixa_confianca.png](frames_falha/frame_00646_baixa_confianca.png) |
| `654` | `5.45s` | ⚠️ Baixa Conf | `0.0117` | `0.6540` | Centro / Fora Entrada | ❌ Sem Track | [frame_00654_baixa_confianca.png](frames_falha/frame_00654_baixa_confianca.png) |
| `657` | `5.47s` | ⚠️ Baixa Conf | `0.0180` | `0.3818` | Centro / Fora Entrada | ❌ Sem Track | [frame_00657_baixa_confianca.png](frames_falha/frame_00657_baixa_confianca.png) |
| `660` | `5.50s` | ⚠️ Baixa Conf | `0.0191` | `0.7238` | Centro / Fora Entrada | ❌ Sem Track | [frame_00660_baixa_confianca.png](frames_falha/frame_00660_baixa_confianca.png) |
| `690` | `5.75s` | ⚠️ Baixa Conf | `0.1076` | `0.6468` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00690_baixa_confianca.png](frames_falha/frame_00690_baixa_confianca.png) |
| `692` | `5.77s` | ⚠️ Baixa Conf | `0.0126` | `0.7926` | 🟡 Área da Entrada | ID #56 | [frame_00692_baixa_confianca.png](frames_falha/frame_00692_baixa_confianca.png) |
| `694` | `5.78s` | ⚠️ Baixa Conf | `0.0112` | `0.5487` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00694_baixa_confianca.png](frames_falha/frame_00694_baixa_confianca.png) |
