# 🔍 Análise Forense de Falhas — Ground Truth ID #2

- **ID Real Monitorado:** `GT #2`
- **Total de Frames de Vida Real:** 40
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 35 | 87.5% |
| ❌ **Não Detectado (Miss / FN)** | 0 | 0.0% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 5 | 12.5% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 20.0% das falhas |
| 🔬 **Total de Frames com Falha** | 5 | 12.5% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **5** falhas deste ID (20.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_2.mp4](video_tracking_gt_id_2.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_2.html](ciclo_vida_gt_id_2.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `52` | `0.43s` | ⚠️ Baixa Conf | `0.0156` | `0.6380` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00052_baixa_confianca.png](frames_falha/frame_00052_baixa_confianca.png) |
| `80` | `0.67s` | ⚠️ Baixa Conf | `0.0958` | `0.5172` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00080_baixa_confianca.png](frames_falha/frame_00080_baixa_confianca.png) |
| `81` | `0.68s` | ⚠️ Baixa Conf | `0.0676` | `0.5585` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00081_baixa_confianca.png](frames_falha/frame_00081_baixa_confianca.png) |
| `86` | `0.72s` | ⚠️ Baixa Conf | `0.1396` | `0.6586` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00086_baixa_confianca.png](frames_falha/frame_00086_baixa_confianca.png) |
| `91` | `0.76s` | ⚠️ Baixa Conf | `0.1325` | `0.4096` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00091_baixa_confianca.png](frames_falha/frame_00091_baixa_confianca.png) |
