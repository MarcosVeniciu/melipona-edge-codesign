# 🔍 Análise Forense de Falhas — Ground Truth ID #7

- **ID Real Monitorado:** `GT #7`
- **Total de Frames de Vida Real:** 58
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 54 | 93.1% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 1.7% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 3 | 5.2% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 4 | 100.0% das falhas |
| 🔬 **Total de Frames com Falha** | 4 | 6.9% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **4** das **4** falhas deste ID (100.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 667px), que corresponde à largura média das abelhas (52.8px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_7.html](ciclo_vida_gt_id_7.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `812` | `6.77s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00812_miss_fn.png](frames_falha/frame_00812_miss_fn.png) |
| `813` | `6.78s` | ⚠️ Baixa Conf | `0.0106` | `0.3091` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00813_baixa_confianca.png](frames_falha/frame_00813_baixa_confianca.png) |
| `814` | `6.78s` | ⚠️ Baixa Conf | `0.0161` | `0.3484` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00814_baixa_confianca.png](frames_falha/frame_00814_baixa_confianca.png) |
| `815` | `6.79s` | ⚠️ Baixa Conf | `0.0127` | `0.3155` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00815_baixa_confianca.png](frames_falha/frame_00815_baixa_confianca.png) |
