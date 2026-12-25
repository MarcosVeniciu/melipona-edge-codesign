# 🔍 Análise Forense de Falhas — Ground Truth ID #5

- **ID Real Monitorado:** `GT #5`
- **Total de Frames de Vida Real:** 11
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 3 | 27.3% |
| ❌ **Não Detectado (Miss / FN)** | 5 | 45.5% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 3 | 27.3% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 25.0% das falhas |
| 🔬 **Total de Frames com Falha** | 8 | 72.7% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **8** falhas deste ID (25.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_5.mp4](video_tracking_gt_id_5.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_5.html](ciclo_vida_gt_id_5.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `167` | `1.39s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00167_miss_fn.png](frames_falha/frame_00167_miss_fn.png) |
| `169` | `1.41s` | ⚠️ Baixa Conf | `0.0113` | `0.8396` | Centro / Fora Entrada | ❌ Sem Track | [frame_00169_baixa_confianca.png](frames_falha/frame_00169_baixa_confianca.png) |
| `170` | `1.42s` | ⚠️ Baixa Conf | `0.0251` | `0.6911` | Centro / Fora Entrada | ❌ Sem Track | [frame_00170_baixa_confianca.png](frames_falha/frame_00170_baixa_confianca.png) |
| `171` | `1.43s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00171_miss_fn.png](frames_falha/frame_00171_miss_fn.png) |
| `172` | `1.43s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00172_miss_fn.png](frames_falha/frame_00172_miss_fn.png) |
| `173` | `1.44s` | ⚠️ Baixa Conf | `0.1487` | `0.6909` | Centro / Fora Entrada | ❌ Sem Track | [frame_00173_baixa_confianca.png](frames_falha/frame_00173_baixa_confianca.png) |
| `176` | `1.47s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00176_miss_fn.png](frames_falha/frame_00176_miss_fn.png) |
| `177` | `1.48s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00177_miss_fn.png](frames_falha/frame_00177_miss_fn.png) |
