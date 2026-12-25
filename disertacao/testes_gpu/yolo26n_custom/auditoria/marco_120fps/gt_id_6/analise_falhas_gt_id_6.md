# 🔍 Análise Forense de Falhas — Ground Truth ID #6

- **ID Real Monitorado:** `GT #6`
- **Total de Frames de Vida Real:** 33
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 14 | 42.4% |
| ❌ **Não Detectado (Miss / FN)** | 8 | 24.2% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 11 | 33.3% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 10.5% das falhas |
| 🔬 **Total de Frames com Falha** | 19 | 57.6% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **19** falhas deste ID (10.5%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_6.mp4](video_tracking_gt_id_6.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_6.html](ciclo_vida_gt_id_6.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `239` | `1.99s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00239_miss_fn.png](frames_falha/frame_00239_miss_fn.png) |
| `240` | `2.00s` | ⚠️ Baixa Conf | `0.0334` | `0.6956` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00240_baixa_confianca.png](frames_falha/frame_00240_baixa_confianca.png) |
| `243` | `2.02s` | ⚠️ Baixa Conf | `0.0865` | `0.5970` | Centro / Fora Entrada | ❌ Sem Track | [frame_00243_baixa_confianca.png](frames_falha/frame_00243_baixa_confianca.png) |
| `244` | `2.03s` | ⚠️ Baixa Conf | `0.0188` | `0.7098` | Centro / Fora Entrada | ❌ Sem Track | [frame_00244_baixa_confianca.png](frames_falha/frame_00244_baixa_confianca.png) |
| `245` | `2.04s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00245_miss_fn.png](frames_falha/frame_00245_miss_fn.png) |
| `246` | `2.05s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00246_miss_fn.png](frames_falha/frame_00246_miss_fn.png) |
| `247` | `2.06s` | ⚠️ Baixa Conf | `0.0528` | `0.4353` | Centro / Fora Entrada | ❌ Sem Track | [frame_00247_baixa_confianca.png](frames_falha/frame_00247_baixa_confianca.png) |
| `248` | `2.07s` | ⚠️ Baixa Conf | `0.0262` | `0.5429` | Centro / Fora Entrada | ❌ Sem Track | [frame_00248_baixa_confianca.png](frames_falha/frame_00248_baixa_confianca.png) |
| `249` | `2.08s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00249_miss_fn.png](frames_falha/frame_00249_miss_fn.png) |
| `250` | `2.08s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00250_miss_fn.png](frames_falha/frame_00250_miss_fn.png) |
| `251` | `2.09s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00251_miss_fn.png](frames_falha/frame_00251_miss_fn.png) |
| `252` | `2.10s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00252_miss_fn.png](frames_falha/frame_00252_miss_fn.png) |
| `253` | `2.11s` | ⚠️ Baixa Conf | `0.0107` | `0.6822` | Centro / Fora Entrada | ❌ Sem Track | [frame_00253_baixa_confianca.png](frames_falha/frame_00253_baixa_confianca.png) |
| `254` | `2.12s` | ⚠️ Baixa Conf | `0.0549` | `0.8071` | Centro / Fora Entrada | ❌ Sem Track | [frame_00254_baixa_confianca.png](frames_falha/frame_00254_baixa_confianca.png) |
| `255` | `2.12s` | ⚠️ Baixa Conf | `0.0275` | `0.7291` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00255_baixa_confianca.png](frames_falha/frame_00255_baixa_confianca.png) |
| `258` | `2.15s` | ⚠️ Baixa Conf | `0.1134` | `0.6595` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00258_baixa_confianca.png](frames_falha/frame_00258_baixa_confianca.png) |
| `259` | `2.16s` | ⚠️ Baixa Conf | `0.0522` | `0.6478` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00259_baixa_confianca.png](frames_falha/frame_00259_baixa_confianca.png) |
| `260` | `2.17s` | ⚠️ Baixa Conf | `0.1270` | `0.6704` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00260_baixa_confianca.png](frames_falha/frame_00260_baixa_confianca.png) |
| `271` | `2.26s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00271_miss_fn.png](frames_falha/frame_00271_miss_fn.png) |
