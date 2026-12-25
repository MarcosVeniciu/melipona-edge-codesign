# 🔍 Análise Forense de Falhas — Ground Truth ID #5

- **ID Real Monitorado:** `GT #5`
- **Total de Frames de Vida Real:** 44
- **Limiar Mínimo de Confiança:** `0.15`
- **Tracker:** `bytetrack`

## 📊 Resumo de Qualidade de Detecção

| Métrica | Quantidade | Percentual (%) |
| :--- | :---: | :---: |
| ✅ **Detecções Válidas (conf ≥ 0.15)** | 42 | 95.5% |
| ❌ **Não Detectado (Miss / FN)** | 1 | 2.3% |
| ⚠️ **Baixa Confiança (conf < 0.15)** | 1 | 2.3% |
| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | 2 | 100.0% das falhas |
| 🔬 **Total de Frames com Falha** | 2 | 4.5% |

> [!NOTE]
> **Diagnóstico de Borda da Imagem (Imagem Parcial):**
> **2** das **2** falhas deste ID (100.0%) ocorreram na faixa de entrada da lateral direita (x ≥ 667px), que corresponde à largura média das abelhas (52.8px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.

## 📁 Arquivos Deste ID

- 📈 **Gráfico Interativo Plotly:** [ciclo_vida_gt_id_5.html](ciclo_vida_gt_id_5.html)
- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)

## 📋 Registro Granular dos Frames com Falha

| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| `27` | `0.23s` | ❌ Miss / FN | — | — | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00027_miss_fn.png](frames_falha/frame_00027_miss_fn.png) |
| `28` | `0.23s` | ⚠️ Baixa Conf | `0.0289` | `0.5414` | 🟦 Borda Direita (Parcial) | ❌ Sem Track | [frame_00028_baixa_confianca.png](frames_falha/frame_00028_baixa_confianca.png) |
