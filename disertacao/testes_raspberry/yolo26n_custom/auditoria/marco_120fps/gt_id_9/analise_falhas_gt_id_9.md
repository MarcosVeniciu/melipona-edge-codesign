# 🔍 Análise Forense de Falhas — Ground Truth ID #9

- **ID Real Monitorado:** `GT #9`
- **Total de Frames de Vida Real:** 50
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 26 | 52.0% |
| ❌ **Não Detectado (Miss / FN)** | 13 | 26.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 11 | 22.0% |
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
| `653` | `5.44s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00653_miss_fn.png](frames_falha/frame_00653_miss_fn.png) |
| `654` | `5.45s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00654_miss_fn.png](frames_falha/frame_00654_miss_fn.png) |
| `655` | `5.46s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00655_miss_fn.png](frames_falha/frame_00655_miss_fn.png) |
| `656` | `5.47s` | ⚠️ Baixa Conf | `0.1282` | `0.6160` | Centro / Fora Entrada | ❌ Sem Track | [frame_00656_baixa_confianca.png](frames_falha/frame_00656_baixa_confianca.png) |
| `657` | `5.47s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00657_miss_fn.png](frames_falha/frame_00657_miss_fn.png) |
| `659` | `5.49s` | ⚠️ Baixa Conf | `0.0639` | `0.5634` | Centro / Fora Entrada | ❌ Sem Track | [frame_00659_baixa_confianca.png](frames_falha/frame_00659_baixa_confianca.png) |
| `660` | `5.50s` | ⚠️ Baixa Conf | `0.0911` | `0.7994` | Centro / Fora Entrada | ❌ Sem Track | [frame_00660_baixa_confianca.png](frames_falha/frame_00660_baixa_confianca.png) |
| `661` | `5.51s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00661_miss_fn.png](frames_falha/frame_00661_miss_fn.png) |
| `662` | `5.52s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00662_miss_fn.png](frames_falha/frame_00662_miss_fn.png) |
| `664` | `5.53s` | ⚠️ Baixa Conf | `0.1282` | `0.7370` | Centro / Fora Entrada | ❌ Sem Track | [frame_00664_baixa_confianca.png](frames_falha/frame_00664_baixa_confianca.png) |
| `665` | `5.54s` | ⚠️ Baixa Conf | `0.0145` | `0.7276` | Centro / Fora Entrada | ❌ Sem Track | [frame_00665_baixa_confianca.png](frames_falha/frame_00665_baixa_confianca.png) |
| `682` | `5.68s` | ⚠️ Baixa Conf | `0.0911` | `0.6611` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00682_baixa_confianca.png](frames_falha/frame_00682_baixa_confianca.png) |
| `683` | `5.69s` | ⚠️ Baixa Conf | `0.0639` | `0.7192` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00683_baixa_confianca.png](frames_falha/frame_00683_baixa_confianca.png) |
| `684` | `5.70s` | ⚠️ Baixa Conf | `0.0307` | `0.6359` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00684_baixa_confianca.png](frames_falha/frame_00684_baixa_confianca.png) |
| `685` | `5.71s` | ⚠️ Baixa Conf | `0.0911` | `0.6297` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00685_baixa_confianca.png](frames_falha/frame_00685_baixa_confianca.png) |
| `688` | `5.73s` | ⚠️ Baixa Conf | `0.0307` | `0.6677` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00688_baixa_confianca.png](frames_falha/frame_00688_baixa_confianca.png) |
| `689` | `5.74s` | ⚠️ Baixa Conf | `0.0307` | `0.6890` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00689_baixa_confianca.png](frames_falha/frame_00689_baixa_confianca.png) |
| `690` | `5.75s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00690_miss_fn.png](frames_falha/frame_00690_miss_fn.png) |
| `691` | `5.76s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00691_miss_fn.png](frames_falha/frame_00691_miss_fn.png) |
| `692` | `5.77s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00692_miss_fn.png](frames_falha/frame_00692_miss_fn.png) |
| `693` | `5.78s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00693_miss_fn.png](frames_falha/frame_00693_miss_fn.png) |
| `694` | `5.78s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00694_miss_fn.png](frames_falha/frame_00694_miss_fn.png) |
