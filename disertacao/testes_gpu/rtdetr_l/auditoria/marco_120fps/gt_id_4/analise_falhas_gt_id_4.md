# 🔍 Análise Forense de Falhas — Ground Truth ID #4

- **ID Real Monitorado:** `GT #4`
- **Total de Frames de Vida Real:** 64
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 59 | 92.2% |
| ❌ **Não Detectado (Miss / FN)** | 2 | 3.1% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 3 | 4.7% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 1 | 20.0% das falhas |
| 🔬 **Total de Frames com Falha** | 5 | 7.8% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **1** das **5** falhas deste ID (20.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_4.mp4](video_tracking_gt_id_4.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_4.html](ciclo_vida_gt_id_4.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `157` | `1.31s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00157_miss_fn.png](frames_falha/frame_00157_miss_fn.png) |
| `166` | `1.38s` | ⚠️ Baixa Conf | `0.0111` | `0.7856` | Centro / Fora Entrada | ID #9 | [frame_00166_baixa_confianca.png](frames_falha/frame_00166_baixa_confianca.png) |
| `167` | `1.39s` | ⚠️ Baixa Conf | `0.1432` | `0.8436` | Centro / Fora Entrada | ❌ Sem Track | [frame_00167_baixa_confianca.png](frames_falha/frame_00167_baixa_confianca.png) |
| `168` | `1.40s` | ⚠️ Baixa Conf | `0.0135` | `0.5341` | Centro / Fora Entrada | ❌ Sem Track | [frame_00168_baixa_confianca.png](frames_falha/frame_00168_baixa_confianca.png) |
| `170` | `1.42s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00170_miss_fn.png](frames_falha/frame_00170_miss_fn.png) |
