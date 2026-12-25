# 🔍 Análise Forense de Falhas — Ground Truth ID #6

- **ID Real Monitorado:** `GT #6`
- **Total de Frames de Vida Real:** 33
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 15 | 45.5% |
| ❌ **Não Detectado (Miss / FN)** | 10 | 30.3% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 8 | 24.2% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 5.6% das falhas |
| 🔬 **Total de Frames com Falha** | 18 | 54.5% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **18** falhas deste ID (5.6%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_6.mp4](video_tracking_gt_id_6.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_6.html](ciclo_vida_gt_id_6.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `239` | `1.99s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00239_miss_fn.png](frames_falha/frame_00239_miss_fn.png) |
| `244` | `2.03s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00244_miss_fn.png](frames_falha/frame_00244_miss_fn.png) |
| `245` | `2.04s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00245_miss_fn.png](frames_falha/frame_00245_miss_fn.png) |
| `246` | `2.05s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00246_miss_fn.png](frames_falha/frame_00246_miss_fn.png) |
| `247` | `2.06s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00247_miss_fn.png](frames_falha/frame_00247_miss_fn.png) |
| `248` | `2.07s` | ⚠️ Baixa Conf | `0.1098` | `0.4419` | Centro / Fora Entrada | ❌ Sem Track | [frame_00248_baixa_confianca.png](frames_falha/frame_00248_baixa_confianca.png) |
| `249` | `2.08s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00249_miss_fn.png](frames_falha/frame_00249_miss_fn.png) |
| `250` | `2.08s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00250_miss_fn.png](frames_falha/frame_00250_miss_fn.png) |
| `251` | `2.09s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00251_miss_fn.png](frames_falha/frame_00251_miss_fn.png) |
| `252` | `2.10s` | ⚠️ Baixa Conf | `0.1098` | `0.5305` | Centro / Fora Entrada | ❌ Sem Track | [frame_00252_baixa_confianca.png](frames_falha/frame_00252_baixa_confianca.png) |
| `259` | `2.16s` | ⚠️ Baixa Conf | `0.1098` | `0.6781` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00259_baixa_confianca.png](frames_falha/frame_00259_baixa_confianca.png) |
| `260` | `2.17s` | ⚠️ Baixa Conf | `0.1098` | `0.7766` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00260_baixa_confianca.png](frames_falha/frame_00260_baixa_confianca.png) |
| `261` | `2.17s` | ⚠️ Baixa Conf | `0.1098` | `0.7747` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00261_baixa_confianca.png](frames_falha/frame_00261_baixa_confianca.png) |
| `263` | `2.19s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00263_miss_fn.png](frames_falha/frame_00263_miss_fn.png) |
| `264` | `2.20s` | ⚠️ Baixa Conf | `0.1098` | `0.6387` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00264_baixa_confianca.png](frames_falha/frame_00264_baixa_confianca.png) |
| `265` | `2.21s` | ⚠️ Baixa Conf | `0.1098` | `0.5314` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00265_baixa_confianca.png](frames_falha/frame_00265_baixa_confianca.png) |
| `270` | `2.25s` | ⚠️ Baixa Conf | `0.1098` | `0.5624` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00270_baixa_confianca.png](frames_falha/frame_00270_baixa_confianca.png) |
| `271` | `2.26s` | ❌ Miss / FN | — | — | 🟡 Área da Entrada | ❌ Sem Track | [frame_00271_miss_fn.png](frames_falha/frame_00271_miss_fn.png) |
