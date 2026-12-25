# 🔍 Análise Forense de Falhas — Ground Truth ID #7

- **ID Real Monitorado:** `GT #7`
- **Total de Frames de Vida Real:** 58
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 54 | 93.1% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 1.7% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 3 | 5.2% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 4 | 100.0% das falhas |
| 🔬 **Total de Frames com Falha** | 4 | 6.9% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **4** das **4** falhas deste ID (100.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 663px), que corresponde à largura média das abelhas (57.3px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_7.mp4](video_tracking_gt_id_7.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_7.html](ciclo_vida_gt_id_7.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `6092` | `50.77s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_06092_miss_fn.png](frames_falha/frame_06092_miss_fn.png) |
| `6093` | `50.77s` | ⚠️ Baixa Conf | `0.0106` | `0.3098` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_06093_baixa_confianca.png](frames_falha/frame_06093_baixa_confianca.png) |
| `6094` | `50.78s` | ⚠️ Baixa Conf | `0.0162` | `0.3472` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_06094_baixa_confianca.png](frames_falha/frame_06094_baixa_confianca.png) |
| `6095` | `50.79s` | ⚠️ Baixa Conf | `0.0127` | `0.3155` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_06095_baixa_confianca.png](frames_falha/frame_06095_baixa_confianca.png) |
