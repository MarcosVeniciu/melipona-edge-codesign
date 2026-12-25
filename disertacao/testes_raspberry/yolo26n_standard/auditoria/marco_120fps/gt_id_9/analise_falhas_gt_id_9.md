# 🔍 Análise Forense de Falhas — Ground Truth ID #9

- **ID Real Monitorado:** `GT #9`
- **Total de Frames de Vida Real:** 50
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 26 | 52.0% |
| ❌ **Não Detectado (Miss / FN)** | 17 | 34.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 7 | 14.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 8.3% das falhas |
| 🔬 **Total de Frames com Falha** | 24 | 48.0% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **24** falhas deste ID (8.3%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_9.mp4](video_tracking_gt_id_9.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_9.html](ciclo_vida_gt_id_9.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `645` | `5.38s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00645_miss_fn.png](frames_falha/frame_00645_miss_fn.png) |
| `646` | `5.38s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00646_miss_fn.png](frames_falha/frame_00646_miss_fn.png) |
| `647` | `5.39s` | ⚠️ Baixa Conf | `0.0235` | `0.7034` | Centro / Fora Entrada | ❌ Sem Track | [frame_00647_baixa_confianca.png](frames_falha/frame_00647_baixa_confianca.png) |
| `649` | `5.41s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00649_miss_fn.png](frames_falha/frame_00649_miss_fn.png) |
| `651` | `5.42s` | ⚠️ Baixa Conf | `0.0235` | `0.4266` | Centro / Fora Entrada | ❌ Sem Track | [frame_00651_baixa_confianca.png](frames_falha/frame_00651_baixa_confianca.png) |
| `652` | `5.43s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00652_miss_fn.png](frames_falha/frame_00652_miss_fn.png) |
| `653` | `5.44s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00653_miss_fn.png](frames_falha/frame_00653_miss_fn.png) |
| `654` | `5.45s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00654_miss_fn.png](frames_falha/frame_00654_miss_fn.png) |
| `655` | `5.46s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00655_miss_fn.png](frames_falha/frame_00655_miss_fn.png) |
| `656` | `5.47s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00656_miss_fn.png](frames_falha/frame_00656_miss_fn.png) |
| `657` | `5.47s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00657_miss_fn.png](frames_falha/frame_00657_miss_fn.png) |
| `658` | `5.48s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00658_miss_fn.png](frames_falha/frame_00658_miss_fn.png) |
| `660` | `5.50s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00660_miss_fn.png](frames_falha/frame_00660_miss_fn.png) |
| `684` | `5.70s` | ⚠️ Baixa Conf | `0.1098` | `0.6737` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00684_baixa_confianca.png](frames_falha/frame_00684_baixa_confianca.png) |
| `685` | `5.71s` | ⚠️ Baixa Conf | `0.1098` | `0.6634` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00685_baixa_confianca.png](frames_falha/frame_00685_baixa_confianca.png) |
| `686` | `5.72s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00686_miss_fn.png](frames_falha/frame_00686_miss_fn.png) |
| `687` | `5.72s` | ⚠️ Baixa Conf | `0.0392` | `0.6798` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00687_baixa_confianca.png](frames_falha/frame_00687_baixa_confianca.png) |
| `688` | `5.73s` | ⚠️ Baixa Conf | `0.0392` | `0.6768` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00688_baixa_confianca.png](frames_falha/frame_00688_baixa_confianca.png) |
| `689` | `5.74s` | ⚠️ Baixa Conf | `0.1098` | `0.6535` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00689_baixa_confianca.png](frames_falha/frame_00689_baixa_confianca.png) |
| `690` | `5.75s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00690_miss_fn.png](frames_falha/frame_00690_miss_fn.png) |
| `691` | `5.76s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00691_miss_fn.png](frames_falha/frame_00691_miss_fn.png) |
| `692` | `5.77s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00692_miss_fn.png](frames_falha/frame_00692_miss_fn.png) |
| `693` | `5.78s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00693_miss_fn.png](frames_falha/frame_00693_miss_fn.png) |
| `694` | `5.78s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00694_miss_fn.png](frames_falha/frame_00694_miss_fn.png) |
