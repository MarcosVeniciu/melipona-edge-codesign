# Métricas Consolidadas - Subseção 5.3

## Tabela 5.4: Comparativo de Rastreadores e Ablação de Técnicas de Filtragem Estática

> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.3):**
> *Título:* Tabela 5.4: Comparativo de Rastreadores e Ablação de Filtragem  
> *Fontes Primárias Auditadas:*  
> - `disertacao/relatorio_comparativo_trackers_fluxo.md`  
> - `comparacao_trackers/bytetrack_otimizado/metricas_por_gt_id.csv`  
> - `comparacao_trackers/ocsort_otimizado/metricas_por_gt_id.csv`  
> - `comparacao_trackers/botsort_baseline/metricas_por_gt_id.csv`  
> - `comparacao_trackers/bytetrack_otimizado/bytetrack_otimizado.md`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/metadados_auditoria.json`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/analise_falhas_gt_id_9.md`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/ciclo_vida_gt_id_9.html`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07028_baixa_confianca.png`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07069_baixa_confianca.png`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

*Recorte de validação em colmeia sem rampa: `2025_12_12_h14_M59_S50_120FPS.mp4` (Dezembro/2025, 14h59, 120 FPS, subsegmento interno 44–55 s / quadros 5.281–6.600 [1.320 quadros, 18,4% do vídeo integral de 7.157 quadros], detector RT-DETR-l).*

| Rastreador | Tempo GPU | HOTA | IDF1 | Recall | Técnica de Filtragem | Critério de Corte | In | Out | Inc | Acurácia Fluxo |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| ByteTrack (Otimizado) | 7.51 s | 45.56% | 61.16% | 92.9% | 1. Euclidiano Líquido | $\Delta_{\text{net}} \ge 30{,}0\text{ px}$ | 3 | 0 | 1 | **100.0%** (4/4) |
| ByteTrack (Otimizado) | 7.51 s | 45.56% | 61.16% | 92.9% | 2. Odometria / Retidão | $S_{\text{ret}} \ge 0{,}25 \land \Delta_{\text{net}} \ge 10\text{ px}$ | 3 | 0 | 1 | 80.0% (4/5) |
| ByteTrack (Otimizado) | 7.51 s | 45.56% | 61.16% | 92.9% | 3. Dispersão RMS | $r_{\text{RMS}} \ge 15{,}0\text{ px}$ | 3 | 0 | 0 | **100.0%** (3/3) |
| OC-SORT (Otimizado) | 7.84 s | 51.30% | 73.73% | 95.4% | 1. Euclidiano Líquido | $\Delta_{\text{net}} \ge 30{,}0\text{ px}$ | 3 | 0 | 0 | 75.0% (3/4) |
| OC-SORT (Otimizado) | 7.84 s | 51.30% | 73.73% | 95.4% | 2. Odometria / Retidão | $S_{\text{ret}} \ge 0{,}25 \land \Delta_{\text{net}} \ge 10\text{ px}$ | 3 | 0 | 1 | 80.0% (4/5) |
| OC-SORT (Otimizado) | 7.84 s | 51.30% | 73.73% | 95.4% | 3. Dispersão RMS | $r_{\text{RMS}} \ge 15{,}0\text{ px}$ | 3 | 0 | 0 | **100.0%** (3/3) |
| BoT-SORT (Baseline) | 7.91 s | 46.33% | 61.96% | 96.8% | 1. Euclidiano Líquido | $\Delta_{\text{net}} \ge 30{,}0\text{ px}$ | 3 | 0 | 0 | 75.0% (3/4) |
| BoT-SORT (Baseline) | 7.91 s | 46.33% | 61.96% | 96.8% | 2. Odometria / Retidão | $S_{\text{ret}} \ge 0{,}25 \land \Delta_{\text{net}} \ge 10\text{ px}$ | 3 | 0 | 1 | 80.0% (4/5) |
| BoT-SORT (Baseline) | 7.91 s | 46.33% | 61.96% | 96.8% | 3. Dispersão RMS | $r_{\text{RMS}} \ge 15{,}0\text{ px}$ | 3 | 0 | 0 | **100.0%** (3/3) |


## Tabela 5.5: Perfil Cinemático das Trajetórias Reais do Ground Truth e Identity Bleeding

> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.3):**
> *Título:* Tabela 5.5: Perfil Cinemático das Trajetórias Reais do Ground Truth  
> *Fontes Primárias Auditadas:*  
> - `disertacao/relatorio_comparativo_trackers_fluxo.md`  
> - `comparacao_trackers/bytetrack_otimizado/metricas_por_gt_id.csv`  
> - `comparacao_trackers/ocsort_otimizado/metricas_por_gt_id.csv`  
> - `comparacao_trackers/botsort_baseline/metricas_por_gt_id.csv`  
> - `comparacao_trackers/bytetrack_otimizado/bytetrack_otimizado.md`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/metadados_auditoria.json`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/analise_falhas_gt_id_9.md`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/ciclo_vida_gt_id_9.html`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07028_baixa_confianca.png`  
> - `disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07069_baixa_confianca.png`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

*Vídeo de teste: `2025_12_12_h14_M59_S50_120FPS.mp4` (Dezembro/2025, 14h59, 120 FPS).*
*Análise individual das 5 trajetórias reais mostrando a separação do raio de dispersão $r_{\text{RMS}}$ e a fusão de identidades.*

| # GT | Papel Biológico | Duração (qds / s) | $\Delta_{\text{net}}$ (px) | Retidão ($S_{\text{ret}}$) | $r_{\text{RMS}}$ (px) | Classificação RMS | BoT-SORT IDs | OC-SORT IDs | ByteTrack IDs | Diagnóstico Forense |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **#1** | Sentinela Estática (Início) | 36 (0.30s) | 16.2 | 0.82 | **3.70** | **Descartado** | `0, 1` | `0, 1` | `**0, 2**` | Guardiã estática isolada no orifício (RMS suprime ruído) |
| **#5** | Campeira Entrando | 44 (0.37s) | 486.0 | 0.86 | **138.21** | **Aprovado** | `1` | `1` | `**1, 2**` | Fusão com guardiã em BoT/OC-SORT; Desacoplado no ByteTrack |
| **#6** | Sentinela Contínua (Interior) | 741 (6.18s) | 33.6 | 0.26 | **8.37** | **Descartado** | `2, 4` | `2, 3, 7` | `**3, 5**` | Guardiã estática isolada no orifício (RMS suprime ruído) |
| **#7** | Campeira Entrando | 58 (0.48s) | 494.6 | 0.91 | **155.62** | **Aprovado** | `4` | `3` | `**5**` | Entrada balística em alta velocidade com travessia limpa |
| **#8** | Campeira Entrando | 44 (0.37s) | 504.2 | 0.96 | **144.06** | **Aprovado** | `4, 6` | `7` | `**5, 10**` | Deflexão brusca na borda; recuperado no Track #10 do ByteTrack |

> **Nota:** Avaliação sobre o recorte de aproximação da campanha de Dezembro/2025 às 14h59 (120 FPS). Múltiplos IDs denotam fragmentação; IDs repetidos entre sentinelas e campeiras evidenciam a transferência indevida de identidade (identity bleeding).


## Figura 5.3: Mapeamento Espacial e Separação Cinemática de Trajetórias

![Figura 5.3](figura5_3_trajetorias_espaciais/figura5_3_trajetorias_espaciais.png)

## Figura 5.3b: Ciclo de Vida e Oscilação de Confiança do Ground Truth ID #9

![Figura 5.3b - Ciclo de Vida GT #9](figura5_3b_ciclo_vida_gt_id_9/figura5_3b_ciclo_vida_gt_id_9.png)

## Figura 5.3c: Evidências Visuais Quadro a Quadro das Falhas de Confiança no GT #9

![Figura 5.3c - Montagem dos Frames](figura5_3c_frames_baixa_confianca_id9/figura5_3c_frames_baixa_confianca_id9.png)
