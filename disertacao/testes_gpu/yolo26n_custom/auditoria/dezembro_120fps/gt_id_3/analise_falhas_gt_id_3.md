# 🔍 Análise Forense de Falhas — Ground Truth ID #3

- **ID Real Monitorado:** `GT #3`
- **Total de Frames de Vida Real:** 46
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 40 | 87.0% |
| ❌ **Não Detectado (Miss / FN)** | 2 | 4.3% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 4 | 8.7% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 3 | 50.0% das falhas |
| 🔬 **Total de Frames com Falha** | 6 | 13.0% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **3** das **6** falhas deste ID (50.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 663px), que corresponde à largura média das abelhas (57.3px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_3.mp4](video_tracking_gt_id_3.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_3.html](ciclo_vida_gt_id_3.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `2249` | `18.74s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_02249_miss_fn.png](frames_falha/frame_02249_miss_fn.png) |
| `2250` | `18.75s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_02250_miss_fn.png](frames_falha/frame_02250_miss_fn.png) |
| `2251` | `18.76s` | ⚠️ Baixa Conf | `0.1049` | `0.4258` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_02251_baixa_confianca.png](frames_falha/frame_02251_baixa_confianca.png) |
| `2253` | `18.77s` | ⚠️ Baixa Conf | `0.1334` | `0.5617` | Centro / Fora Entrada | ❌ Sem Track | [frame_02253_baixa_confianca.png](frames_falha/frame_02253_baixa_confianca.png) |
| `2259` | `18.82s` | ⚠️ Baixa Conf | `0.1423` | `0.4462` | 🟡 Área da Entrada | ❌ Sem Track | [frame_02259_baixa_confianca.png](frames_falha/frame_02259_baixa_confianca.png) |
| `2263` | `18.86s` | ⚠️ Baixa Conf | `0.0421` | `0.3944` | 🟡 Área da Entrada | ❌ Sem Track | [frame_02263_baixa_confianca.png](frames_falha/frame_02263_baixa_confianca.png) |
