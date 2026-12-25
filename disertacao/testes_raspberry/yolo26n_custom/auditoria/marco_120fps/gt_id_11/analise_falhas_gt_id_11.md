# 🔍 Análise Forense de Falhas — Ground Truth ID #11

- **ID Real Monitorado:** `GT #11`
- **Total de Frames de Vida Real:** 32
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 15 | 46.9% |
| ❌ **Não Detectado (Miss / FN)** | 9 | 28.1% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 8 | 25.0% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 11.8% das falhas |
| 🔬 **Total de Frames com Falha** | 17 | 53.1% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **17** falhas deste ID (11.8%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_11.mp4](video_tracking_gt_id_11.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_11.html](ciclo_vida_gt_id_11.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `849` | `7.08s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00849_miss_fn.png](frames_falha/frame_00849_miss_fn.png) |
| `850` | `7.08s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00850_miss_fn.png](frames_falha/frame_00850_miss_fn.png) |
| `854` | `7.12s` | ⚠️ Baixa Conf | `0.1282` | `0.3946` | Centro / Fora Entrada | ❌ Sem Track | [frame_00854_baixa_confianca.png](frames_falha/frame_00854_baixa_confianca.png) |
| `855` | `7.12s` | ⚠️ Baixa Conf | `0.0911` | `0.4674` | Centro / Fora Entrada | ❌ Sem Track | [frame_00855_baixa_confianca.png](frames_falha/frame_00855_baixa_confianca.png) |
| `856` | `7.13s` | ⚠️ Baixa Conf | `0.0445` | `0.4353` | Centro / Fora Entrada | ❌ Sem Track | [frame_00856_baixa_confianca.png](frames_falha/frame_00856_baixa_confianca.png) |
| `857` | `7.14s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00857_miss_fn.png](frames_falha/frame_00857_miss_fn.png) |
| `858` | `7.15s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00858_miss_fn.png](frames_falha/frame_00858_miss_fn.png) |
| `859` | `7.16s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00859_miss_fn.png](frames_falha/frame_00859_miss_fn.png) |
| `860` | `7.17s` | ⚠️ Baixa Conf | `0.0212` | `0.3979` | Centro / Fora Entrada | ❌ Sem Track | [frame_00860_baixa_confianca.png](frames_falha/frame_00860_baixa_confianca.png) |
| `861` | `7.17s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00861_miss_fn.png](frames_falha/frame_00861_miss_fn.png) |
| `862` | `7.18s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00862_miss_fn.png](frames_falha/frame_00862_miss_fn.png) |
| `864` | `7.20s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00864_miss_fn.png](frames_falha/frame_00864_miss_fn.png) |
| `865` | `7.21s` | ⚠️ Baixa Conf | `0.0911` | `0.7377` | Centro / Fora Entrada | ❌ Sem Track | [frame_00865_baixa_confianca.png](frames_falha/frame_00865_baixa_confianca.png) |
| `866` | `7.22s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00866_miss_fn.png](frames_falha/frame_00866_miss_fn.png) |
| `867` | `7.22s` | ⚠️ Baixa Conf | `0.0145` | `0.5493` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00867_baixa_confianca.png](frames_falha/frame_00867_baixa_confianca.png) |
| `868` | `7.23s` | ⚠️ Baixa Conf | `0.0445` | `0.6550` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00868_baixa_confianca.png](frames_falha/frame_00868_baixa_confianca.png) |
| `880` | `7.33s` | ⚠️ Baixa Conf | `0.0145` | `0.6221` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00880_baixa_confianca.png](frames_falha/frame_00880_baixa_confianca.png) |
