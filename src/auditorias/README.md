# 🔬 Auditoria de Detecção e Rastreamento

Módulo de auditoria forense para diagnóstico da qualidade de detecção e rastreamento de abelhas (*Melipona*) em vídeos de alta velocidade, comparando as saídas brutas do modelo de detecção e do tracker contra o Ground Truth (GT) anotado manualmente.

---

## 📋 Propósito

Antes de ajustar hiperparâmetros do tracker (ByteTrack), é essencial entender **onde** as perdas de detecção ocorrem:

1. **O detector está enxergando a abelha?** → Se a abelha é detectada com confiança razoável pelo modelo, o problema é do tracker.
2. **O detector está gerando alucinações?** → Se muitas detecções falsas (FP) existem, o tracker pode estar sendo poluído por ruído.
3. **A confiança mínima do tracker está descartando predições válidas?** → Se abelhas reais são detectadas com conf < `min_conf_pre_tracking`, elas nunca chegam ao tracker.

---

## 🚀 Como Executar

```bash
# Ativar o virtualenv com dependências do mota_eval
source .venv_mota/bin/activate

# Executar bateria de auditorias em lote via YAML
python src/auditorias/auditoria_deteccao.py \
    --bateria-yaml "src/auditorias/bateria_auditoria.yaml"

# Executar a auditoria com modelo GPU PyTorch (.pt)
python src/auditorias/auditoria_deteccao.py \
    --model-path "Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/weights/best.pt" \
    --video-dir "mota_videos/dezembro/validation/120FPS" \
    --tracker-config "tracker_configs/dezembro/120FPS/2026-07-28-H08-M37/bytetrack_120FPS_dezembro.yaml" \
    --output-dir "resultados_mota_artigo/validation" \
    --roi "200,0" \
    --device "cuda:0" \
    --batch-size 32

# Executar a auditoria com modelo Hailo NPU (.hef) salvando em diretório exato
python src/auditorias/auditoria_deteccao.py \
    --model-path "disertacao/modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef" \
    --video-dir "mota_videos/dezembro/validation/120FPS" \
    --tracker-config "tracker_configs/dezembro/120FPS/2026-07-28-H08-M37/bytetrack_120FPS_dezembro.yaml" \
    --output-dir "resultados_auditoria_hef/yolo26n_custom" \
    --diretorio-exato \
    --gops 2.87 \
    --roi "200,0" \
    --batch-size 1
```

### Parâmetros Principais e Opcionais

| Parâmetro | Default | Descrição |
| :--- | :---: | :--- |
| `--bateria-yaml` | `None` | Caminho do arquivo YAML contendo a bateria de múltiplos testes a executar sequencialmente |
| `--model-path` | (obrigatório se sem YAML) | Caminho para o modelo (`.pt` PyTorch ou `.hef` compilado Hailo NPU) |
| `--video-dir` | (obrigatório se sem YAML) | Diretório do vídeo de validação contendo pasta `gt/` |
| `--tracker-config` | (obrigatório se sem YAML) | YAML de configuração do tracker |
| `--output-dir` | `resultados_mota_artigo/validation` | Diretório base de saída dos relatórios e gráficos |
| `--diretorio-exato` | `False` | Salva os resultados **diretamente** no `--output-dir` sem criar subpasta adicional de timestamp |
| `--gops` | (auto) | Quantidade de GOPs (Giga-Operações) teóricos do modelo na resolução analisada (extrai automático de `.pt` ou aceita override manual) |
| `--conf-audit` | `0.01` | Confiança mínima na inferência. Usar valor baixo para capturar **todas** as predições |
| `--iou-nms` | `0.50` | IoU para NMS de deduplicação entre predições redundantes |
| `--iou-match` | `0.30` | IoU mínimo para aceitar um match Húngaro entre predição e GT |
| `--slice-height` | `720` | Altura da fatia SAHI |
| `--slice-width` | `720` | Largura da fatia SAHI |
| `--overlap-h` | `0.0` | Overlap vertical SAHI |
| `--overlap-w` | `0.0` | Overlap horizontal SAHI |
| `--salvar-video` | `False` | Salva vídeos MP4 anotados com bounding boxes, IDs, confianças e rastro de trajetória |
| `--salvar-videos-id` | `True` | Salva vídeos específicos individuais para cada GT ID real (apenas caixas reais e estimadas daquele ID) |
| `--margem-video-id` | `30` | Margem de frames antes/depois da vida do GT ID nos vídeos individuais (30f = 0.25s a 120 FPS; `-1` para sem corte) |
| `--slow-motion` | `12.0` | Fator de câmera lenta (ex: `12.0` grava vídeo a 10 FPS a partir de 120 FPS, redução 1/12x) |
| `--mostrar-gt` | `True` | Desenha caixas de Ground Truth (verde limão) simultaneamente para inspeção visual |
| `--area-entrada` | `"413,413,551,551"` | Coordenadas `x1,y1,x2,y2` da entrada da colmeia no vídeo original (1280x720) |
| `--min-deslocamento` | `30.0` | Deslocamento euclidiano mínimo (px) para classificar fluxo (filtra ruídos estáticos) |
| `--gerar-graficos-html` | `True` | Gera gráficos interativos Plotly HTML de ciclo de vida e confiança por GT ID |
| `--nome` | (auto) | Nome identificador do teste no diretório de saída |


---

## 📊 Métricas e Propósito

### 1. Confiança nas Detecções (TP vs FP)

| Métrica | Propósito |
| :--- | :--- |
| **Conf Média TP** | Indica a confiança típica do modelo em abelhas reais. Valores altos (>0.5) indicam boa sensibilidade |
| **Conf Média FP** | Indica a confiança típica das alucinações. Se muito próxima da conf TP, o modelo tem dificuldade de separar real de falso |
| **Gap (TP − FP)** | Quanto maior o gap, mais fácil é definir um threshold que separa TP de FP |

### 2. Distribuição de Confiança (Histograma TP vs FP)

Histograma sobreposto das confianças de detecções corretas (TP) e alucinações (FP). **Revela o limiar ideal de corte** — o ponto onde as distribuições se separam minimizando FP sem sacrificar TP.

### 3. Recall por Limiar de Confiança

Curva mostrando como o **Recall** (% de abelhas reais detectadas) e a **Precision** (% de detecções que são reais) mudam à medida que o limiar de confiança aumenta. Permite identificar o sweet-spot entre sensibilidade e ruído.

### 4. Detecção por GT ID

Tabela mostrando, para cada abelha anotada no GT:
- **Frames GT:** Em quantos frames ela aparece na anotação real
- **Frames Detectados:** Em quantos desses frames o modelo a encontrou
- **Recall:** % de detecção = Frames Detectados / Frames GT
- **Confiança média/min/max:** Perfil de confiança para aquela abelha

### 5. Frames com GT sem Detecção

Total de frames onde havia pelo menos uma abelha anotada mas o modelo **não produziu nenhuma detecção** válida (mesmo com conf ≥ 0.01). Indica cegueira total do detector — geralmente causada por motion blur extremo ou oclusão completa.

### 6. Qualidade de Localização (IoU nos TPs)

Distribuição do IoU entre a predição casada e a caixa real (GT). Valores altos (>0.6) indicam boa localização espacial.

### 7. Mapa Espacial de Falsos Positivos

Scatter plot dos centróides dos FPs no espaço do frame. Revela **zonas quentes** de alucinação — tipicamente nós da madeira, frestas ou sombras que confundem o modelo.

### 8. Cobertura do Tracker (ByteTrack)

Compara quantos frames cada abelha do GT é mantida pelo tracker (após filtragem por `min_conf_pre_tracking` + associação). Mostra a perda adicional introduzida pelo tracker sobre o detector.

### 9. Fragmentação do Tracker

Para cada abelha real (GT ID), quantos IDs diferentes o tracker atribuiu:
- **1 ID = perfeito** — rastreamento contínuo
- **N IDs = fragmentação** — o tracker perdeu e reencontrou a abelha N vezes

### 10. Ciclo de Vida & Dinâmica de Confiança por ID (Plotly Interativo)

Gráficos interativos em HTML (`ciclo_vida_gt_id_{ID}.html` e `ciclo_vida_todos_ids.html`) com:
- **Eixo X:** Número do frame (ciclo de vida completo da abelha)
- **Eixo Y:** Nível de confiança da detecção do modelo (após NMS)
- **Linha Real (Ground Truth):** Referência contínua com quebras (`connectgaps: false`) evidenciando exatamente os frames em que a abelha esteve visível vs períodos fora da câmera
- **Faixas Amarelas de Entrada:** Rótulo unificado do intervalo `"Área da entrada (F{in}-{out})"`, eliminando a ambiguidade de falsas saídas
- **Faixas Roxas/Cinzas "Fora da Câmera":** Marcação explícita de sumiço `"Fora da Câmera (F{start}-{end})"` quando a abelha entra no orifício da colmeia (dentro da madeira/ninho) ou sai da área do frame (720x720)
- **Linhas Horizontais de Corte:** `byte_track_thresh` e `min_conf_pre_tracking`
- **Anotações de Trocas de ID:** Aponta exatamente em quais frames ocorreram trocas de identidade no Tracker e se ocorreram dentro da área de entrada ou durante quedas de confiança

### 11. Contagem e Análise de Fluxo Direcional (Entrada / Saída / Incerto)

Classificação automática de trajetória das abelhas com base na delimitação da área da entrada da colmeia:
- **Placar Dinâmico no Vídeo:** HUD superior com contagem cumulativa frame a frame (`ENTRANDO: X | SAINDO: Y | INCERTO: Z`).
- **Resumo Executivo (Predição vs GT Real):** Tabela comparativa com taxa de acurácia da contagem (%) e filtros de persistência mínima (frames) e deslocamento euclidiano (px).
- **Registro Granular de Trajetórias:** Registro detalhado com ID, status direcional, deslocamento em pixels, intervalo de tempo e pontos de origem/destino.

### 12. Vídeos Forenses Individuais por GT ID

Geração automática de clipes de vídeo em câmera lenta focados exclusivamente em cada abelha real anotada:
- **Apenas a abelha monitorada:** Exibe a bounding box real (`GT #{id}`) em verde e as estimativas do modelo (`ID {track_id}`) com sua respectiva cor e IoU. Sem a poluição visual de outras abelhas.
- **Detecção de Trocas de ID e Falhas:** Se o tracker perder a abelha, o HUD sinaliza imediatamente `PERDIDO NO TRACKER (FN)`. Se houver troca de ID, o novo número é exibido no instante exato.
- **Renderização em Passada Única:** O vídeo completo e todos os vídeos individuais são gerados simultaneamente em uma única leitura do vídeo original.

---

## 🏗️ Metodologia

### Pipeline de Execução

```
Vídeo MP4
    │
    ▼
┌─────────────────────────┐
│ 1. SlicedFrameDataset   │  SAHI (720x720, sem overlap)
│    + ROI crop (200,0)   │
└─────────────┬───────────┘
              │
              ▼
┌─────────────────────────┐
│ 2. Inferência GPU       │  conf_thresh = 0.01 (captura tudo)
│    (RT-DETR / YOLO)     │
└─────────────┬───────────┘
              │
              ▼
┌─────────────────────────┐
│ 3. NMS (IoU=0.50)       │  Remove caixas duplicadas
└─────────────┬───────────┘
              │
        ┌─────┴─────┐
        │           │
        ▼           ▼
┌──────────────┐ ┌───────────────────┐
│ ANÁLISE A    │ │ ANÁLISE B         │
│ Detector     │ │ Tracker           │
│ vs GT        │ │ vs GT             │
│              │ │                   │
│ (todas dets) │ │ (conf ≥ min_conf) │
│              │ │ + ByteTrack       │
└──────┬───────┘ └────────┬──────────┘
       │                  │
       ▼                  ▼
   Matching            Matching
   Húngaro             Húngaro
   (IoU ≥ 0.30)        (IoU ≥ 0.30)
```

### Decisões de Design

#### Por que NMS e não WBF?

**NMS (Non-Maximum Suppression)** seleciona a caixa de maior pontuação e descarta vizinhas redundantes.
**WBF (Weighted Boxes Fusion)** faz média ponderada das coordenadas, criando caixas "novas" que não existiam nas predições originais.

Para uma **auditoria forense**, precisamos preservar as predições reais do modelo para análise fiel. O WBF distorceria as coordenadas e confianças originais, comprometendo a análise. O NMS é determinístico e preserva as predições originais.

#### Por que Matching Húngaro e não Greedy?

O **Algoritmo Húngaro** (bipartite matching via `scipy.optimize.linear_sum_assignment`) encontra o **assignment ótimo global** que maximiza o IoU total entre predições e GT.

Um matching **greedy** (pegar o melhor par disponível iterativamente) pode ser subótimo: ao casar uma predição com o GT errado no início, pode impedir um casamento melhor depois. O Húngaro garante o assignment globalmente ótimo com complexidade O(n³).

#### Por que IoU ≥ 0.30 para matching?

O protocolo MOT Challenge padrão usa IoU ≥ 0.50 para MOTA. No entanto, para a **auditoria de detecção** (não de métrica de benchmark), usamos IoU ≥ 0.30 como default:

- Abelhas em voo rápido sofrem motion blur que pode deslocar a predição do modelo
- Um IoU de 0.30-0.50 ainda indica que o modelo "viu" a abelha, mesmo que a localização não seja perfeita
- Para a análise de confiança, queremos capturar o máximo de matches reais possíveis

O threshold pode ser ajustado via `--iou-match`.

#### Por que conf_audit = 0.01?

Usar uma confiança extremamente baixa na inferência permite **capturar tudo** que o modelo produz, revelando a distribuição completa de confiança. Isso é essencial para:

1. Entender quantas abelhas reais o modelo detecta com baixa confiança (que seriam descartadas pelo tracker)
2. Mapear a distribuição de alucinações
3. Calcular a curva de Recall@Confidence para encontrar o threshold ótimo

---

## 📁 Estrutura de Saída

```
resultados_mota_artigo/validation/
└── 2026-09-30-H02-M25_teste_de_reducao_byte_match_thresh/
    ├── 2026-09-30-H02-M25_teste_de_reducao_byte_match_thresh.md  # Relatório completo (com modelo no cabeçalho)
    ├── relatorio_auditoria_*.md                                  # Cópia compatível do relatório
    ├── video_tracking_slowmotion_12x.mp4                         # Vídeo global com HUD/placar e GT (slow motion 12x)
    ├── videos_por_id/                                            # Vídeos individuais recortados por GT ID real
    │   ├── video_tracking_gt_id_1.mp4
    │   └── ...
    ├── ciclo_vida_todos_ids.html                                 # Dashboard interativo Plotly (Ciclo de Vida & Confiança)
    ├── ciclo_vida_gt_id_*.html                                   # Gráficos individuais Plotly
    ├── metricas_por_gt_id.csv                                    # Detecção + tracker por GT ID
    ├── recall_por_confianca.csv                                  # Recall@conf curve (101 pontos)
    ├── deteccoes_classificadas.csv                               # Cada detecção individual (TP/FP)
    ├── fragmentacao_tracker.csv                                  # GT ID → Tracker IDs
    ├── distribuicao_confianca_tp_fp.png                          # Histograma TP vs FP
    ├── recall_precision_por_confianca.png                        # Curva Recall/Precision
    ├── deteccao_por_gt_id.png                                    # Barras por GT ID
    ├── distribuicao_iou_tp.png                                   # IoU distribution
    └── mapa_espacial_fp.png                                      # Heatmap de FPs
```

---

## 📚 Referências

- **ByteTrack:** Zhang et al. "ByteTrack: Multi-Object Tracking by Associating Every Detection Box" (ECCV 2022)
- **Hungarian Algorithm:** Kuhn, H. W. "The Hungarian method for the assignment problem" (Naval Research Logistics, 1955)
- **HOTA:** Luiten et al. "HOTA: A Higher Order Metric for Evaluating Multi-Object Tracking" (IJCV 2021)
- **NMS vs WBF:** Solovyev et al. "Weighted boxes fusion" (Image and Vision Computing, 2021)
