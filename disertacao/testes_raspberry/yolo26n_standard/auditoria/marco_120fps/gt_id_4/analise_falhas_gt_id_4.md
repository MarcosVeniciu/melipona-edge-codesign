# 🔍 Análise Forense de Falhas — Ground Truth ID #4

- **ID Real Monitorado:** `GT #4`
- **Total de Frames de Vida Real:** 64
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 50 | 78.1% |
| ❌ **Não Detectado (Miss / FN)** | 6 | 9.4% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 8 | 12.5% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 14.3% das falhas |
| 🔬 **Total de Frames com Falha** | 14 | 21.9% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **14** falhas deste ID (14.3%) ocorreram na faixa de entrada da lateral direita (x ≥ 684px), que corresponde à largura média das abelhas (35.7px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📹 **Vídeo Câmera Lenta:** [video_tracking_gt_id_4.mp4](video_tracking_gt_id_4.mp4)
- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_4.html](ciclo_vida_gt_id_4.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `157` | `1.31s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00157_miss_fn.png](frames_falha/frame_00157_miss_fn.png) |
| `158` | `1.32s` | ⚠️ Baixa Conf | `0.0392` | `0.7787` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00158_baixa_confianca.png](frames_falha/frame_00158_baixa_confianca.png) |
| `163` | `1.36s` | ⚠️ Baixa Conf | `0.0235` | `0.4975` | Centro / Fora Entrada | ❌ Sem Track | [frame_00163_baixa_confianca.png](frames_falha/frame_00163_baixa_confianca.png) |
| `164` | `1.37s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00164_miss_fn.png](frames_falha/frame_00164_miss_fn.png) |
| `166` | `1.38s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00166_miss_fn.png](frames_falha/frame_00166_miss_fn.png) |
| `167` | `1.39s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00167_miss_fn.png](frames_falha/frame_00167_miss_fn.png) |
| `168` | `1.40s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00168_miss_fn.png](frames_falha/frame_00168_miss_fn.png) |
| `170` | `1.42s` | ❌ Miss / FN | — | — | Centro / Fora Entrada | ❌ Sem Track | [frame_00170_miss_fn.png](frames_falha/frame_00170_miss_fn.png) |
| `212` | `1.77s` | ⚠️ Baixa Conf | `0.1098` | `0.6229` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00212_baixa_confianca.png](frames_falha/frame_00212_baixa_confianca.png) |
| `216` | `1.80s` | ⚠️ Baixa Conf | `0.0392` | `0.7679` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00216_baixa_confianca.png](frames_falha/frame_00216_baixa_confianca.png) |
| `217` | `1.81s` | ⚠️ Baixa Conf | `0.1098` | `0.6637` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00217_baixa_confianca.png](frames_falha/frame_00217_baixa_confianca.png) |
| `218` | `1.82s` | ⚠️ Baixa Conf | `0.1098` | `0.6028` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00218_baixa_confianca.png](frames_falha/frame_00218_baixa_confianca.png) |
| `219` | `1.82s` | ⚠️ Baixa Conf | `0.1098` | `0.6028` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00219_baixa_confianca.png](frames_falha/frame_00219_baixa_confianca.png) |
| `220` | `1.83s` | ⚠️ Baixa Conf | `0.0235` | `0.5752` | 🟡 Área da Entrada | ❌ Sem Track | [frame_00220_baixa_confianca.png](frames_falha/frame_00220_baixa_confianca.png) |
