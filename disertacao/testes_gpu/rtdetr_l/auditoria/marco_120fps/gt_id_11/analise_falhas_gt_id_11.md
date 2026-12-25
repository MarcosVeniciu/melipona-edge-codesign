# 🔍 Análise Forense de Falhas — Ground Truth ID #11

- **ID Real Monitorado:** `GT #11`
- **Total de Frames de Vida Real:** 32
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 28 | 87.5% |
| ❌ **Não Detectado (Miss / FN)** | 0 | 0.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 4 | 12.5% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 25.0% das falhas |
| 🔬 **Total de Frames com Falha** | 4 | 12.5% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **4** falhas deste ID (25.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_11.mp4](video_tracking_gt_id_11.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_11.html](ciclo_vida_gt_id_11.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `849` | `7.08s` | ⚠️ Baixa Conf | `0.0123` | `0.3064` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00849_baixa_confianca.png](frames_falha/frame_00849_baixa_confianca.png) |
| `857` | `7.14s` | ⚠️ Baixa Conf | `0.0220` | `0.4353` | Centro / Fora Entrada | ❌ Sem Track | [frame_00857_baixa_confianca.png](frames_falha/frame_00857_baixa_confianca.png) |
| `858` | `7.15s` | ⚠️ Baixa Conf | `0.0191` | `0.6411` | Centro / Fora Entrada | ❌ Sem Track | [frame_00858_baixa_confianca.png](frames_falha/frame_00858_baixa_confianca.png) |
| `859` | `7.16s` | ⚠️ Baixa Conf | `0.0119` | `0.5009` | Centro / Fora Entrada | ❌ Sem Track | [frame_00859_baixa_confianca.png](frames_falha/frame_00859_baixa_confianca.png) |
