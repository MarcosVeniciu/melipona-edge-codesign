# Relatório Técnico: Análise Forense dos 4 Commits da Raspberry Pi e Diagnóstico do YOLO26n

**Data:** 11 de Outubro de 2026  
**Repositório:** `melipona-tracking`  
**Branch Base Estável:** `main` (`2e52d51d`)  
**Branch de Desenvolvimento Raspberry:** `develop` (`8ba8d63e`)  
**Autor:** Antigravity Pair-Programming Partner  

---

## 1. Resumo Executivo da Comparação (`main` vs `develop`)

A análise comparativa direta entre a `main` e os 4 commits da branch `develop` revelou:
* **Commits analisados:** 4 commits (`76a9be6`, `a90e791`, `73051cb`, `8ba8d63`).
* **Arquivos modificados/adicionados:** 24 arquivos (57 adições no consolidated CSV, 129 linhas nos runners Hailo, 290 linhas em scripts de inspeção/requisitos).
* **Descoberta Central:** O `yolo26n_custom` funcionou com **sucesso pleno** na Raspberry Pi (alcançou **16.3 ms a 19.9 ms**, equivalentes a **50 a 61 FPS**, com **87.12% de AP50** na classe abelha). 
* **Causa do Colapso do YOLO26n Standard (0.0 em todas as métricas):** Erro na interpretação matemática do tensor de saída único `(1, 1, 6, 11109)` no script [`avaliar_modelo_validacao_hef.py`](file:///home/marcos.veniciu/melipona-tracking/src/inferencia/avaliar_modelo_validacao_hef.py). As coordenadas foram tratadas como `x1, y1, x2, y2`, quando o tensor na verdade emite `cx, cy, w, h`. Isso gerou larguras e alturas negativas no OpenCV NMS, descartando 100% das detecções.

---

## 2. Por que antes funcionava com 2 classes e agora deu esse problema?

### A. O que acontecia "Antes":
1. **Ambiente PyTorch / Ultralytics (PC / GPU):**
   * Ao rodar inferência ou validação com `.pt` ou `.onnx` via biblioteca `ultralytics` (`model.val()`, `model.predict()`), o pós-processamento (DFL, decodificação de âncoras, conversão `cx, cy, w, h -> x1, y1, x2, y2`, Sigmoid e NMS) é executado internamente pelas funções em C++/Python do Ultralytics. Você nunca precisou decodificar tensores brutos manualmente.
2. **Modelos Hailo Anteriores (YOLOv8 / YOLO11):**
   * Modelos compilados anteriormente possuíam arquiteturas com saídas separadas clássicas (ex: nós `/model.23/Sigmoid` e `/model.23/Concat` ou cabeças convolucionais separadas de classes e caixas com 4 canais), que correspondiam exatamente ao código original do `HailoRunner`.

### B. O que mudou especificamente agora com o `.hef` do YOLO26n:
1. **Arquitetura End-to-End (NMS-free):**
   * O YOLO26 possui uma cabeça one-to-one com camadas de ordenação (`TopK` e `ReduceMax`).
   * Para compilar o `.hef` sem erro de nós não suportados no compilador Hailo DFC v2025-10, o compilador precisou cortar o grafo no nó `/model.23/Transpose`.

2. **O Impacto Físico da Resolução na Memória SRAM da NPU (Escalonamento para 736p e Full HD):**
   * **Por que 736p:** Os blocos convolucionais com stride acumulado de 32 exigem dimensões divisíveis por 32. Como $720 / 32 = 22.5$, o modelo estendeu automaticamente para $23 \times 32 = \mathbf{736\text{ pixels}}$.
   * **Gargalo de Âncoras no Silício:**
     * A $640\times 640$: O stride 8 (P3) gera $80 \times 80 = \mathbf{6.400\text{ âncoras}}$.
     * A $736\times 736$: O stride 8 (P3) salta para $92 \times 92 = \mathbf{8.464\text{ âncoras}}$ (+32% de tensores).
     * Em **Full HD ($1920\times 1080 \to 1920\times 1088$)**: O stride 8 geraria impressionantes $\frac{1920}{8} \times \frac{1088}{8} = 240 \times 136 = \mathbf{32.640\text{ âncoras}}$!
   * **Consequência Arquitetural Crítica:**
     Um nó `Transpose` em Full HD precisaria transpor e alocar na SRAM estática um tensor de $32.640 \times 6 = \mathbf{195.840\text{ elementos}}$ por frame!
     A memória SRAM interna da Hailo-8L é restrita em clusters fixos. Tentar sintetizar esse tensor em Full HD causaria estouro imediato de partição (`BackendAllocatorException`) ou forçaria dezenas de trocas pesadas com a memória DDR externa (causando gargalo térmico e queda drástica de FPS).
     Portanto, **o fatiamento em cabeças convolucionais puras 2D (`cv2` e `cv3`) que aplicamos no YOLO Custom é mandatório para permitir que resoluções maiores rodem em contexto único de silício**.

3. **O Nó Transpose Unifica Todas as Saídas no YOLO26n Standard:**
   * O nó `/model.23/Transpose` junta as 4 coordenadas de caixa e os 2 scores de classes em um único vetor de 6 elementos por âncora ($8.464 + 2.116 + 529 = 11.109$ âncoras a $736\times 736$), gerando o tensor `yolo26n/format_conversion13` de formato `(1, 1, 6, 11109)`.
3. **A Falha no Patch da Raspberry Pi (Commit `73051cb`):**
   * Quando o script original tentou rodar, ele quebrou procurando tensores com shape 4 (`IndexError`).
   * Para corrigir, foi implementado o bloco `else:` em `avaliar_modelo_validacao_hef.py`:
     ```python
     if single_t.shape[0] == 6:
         boxes = single_t[:4].T   # (11109, 4)
         scores = single_t[4:].T  # (11109, 2)
     ...
     x1, y1, x2, y2 = boxes[:, 0], boxes[:, 1], boxes[:, 2], boxes[:, 3]
     ```
   * **O Erro Matemático Fatal:**
     Os valores em `boxes` emitidos por esse nó são `center_x, center_y, width, height` (`cx, cy, w, h`).
     Ao atribuir diretamente `x1 = cx`, `y1 = cy`, `x2 = w`, `y2 = h`, o código posteriormente calcula a largura e altura para o NMS com:
     $$\text{largura} = x_2 - x_1 = w - cx$$
     $$\text{altura} = y_2 - y_1 = h - cy$$
     Como o centro da caixa (ex: $cx = 350\text{px}$) é muito maior que sua largura (ex: $w = 35\text{px}$), o resultado é uma largura negativa ($-315\text{px}$).
     O OpenCV (`cv2.dnn.NMSBoxes`) rejeita imediatamente todas as caixas com dimensões negativas, resultando em **zero caixas detectadas** em 100% dos frames e métricas **0.0** no CSV.

4. **Por que o `yolo26n_custom` NÃO teve esse problema e funcionou com 87% de AP50?**
   * O `yolo26n_custom` foi compilado pelo [`compilar_custom_conv.py`](file:///home/marcos.veniciu/melipona-tracking/disertacao/modelos_raspberry/compilar_custom_conv.py) usando as saídas de convolução puras (`cv2` e `cv3`), gerando tensores separados.
   * O script entrou no primeiro bloco `if`, aplicou a fórmula de âncoras em P3 ($92\times 92 = 8.464$) e calculou corretamente:
     $$x_1 = (\text{anchor}_x - \text{offset}_l) \times \text{stride}$$
     $$x_2 = (\text{anchor}_x + \text{offset}_r) \times \text{stride}$$
   * Por isso o modelo customizado funcionou perfeitamente.

---

## 3. Análise Detalhada dos 4 Commits: O que é Necessário vs Descartável

### 🟢 Commit 1: `76a9be6` — Padronização do Tracker ByteTrack
* **O que fez:** Atualizou `bateria_hef_mota.yaml` e documentação para apontar para `src/auditorias/bytetrack_120fps_otimizado.yaml`.
* **Avaliação:** **100% Necessário e Correto.** Garante a consistência do benchmark com o tracker otimizado.

### 🟡 Commit 2: `a90e791` — Scripts de Inspeção e Atualização de Requisitos
* **O que fez:** 
  1. Criou 10 scripts de depuração rápida em `disertacao/baterias_hef/` (`inspect_onnx.py`, `test_reshape.py`, `test_channels.py`, etc.).
  2. Ajustou `requirements_raspberry.txt` fixando `numpy==1.26.4`, PyTorch CPU ARM64 e configuração do arquivo `.pth` para o HailoRT nativo.
* **Avaliação:**
  * **Scripts de teste (10 arquivos):** **Descartáveis / Temporários.** Foram scripts auxiliares usados durante a investigação local na Raspberry Pi para imprimir os shapes do Hailo. Não devem poluir a árvore principal.
  * **Ajustes no `requirements_raspberry.txt`:** **Altamente Necessários.** Evitam que o usuário ou ambientes futuros instalem NumPy 2.x ou tentem puxar PyTorch CUDA no Raspberry Pi 5.

### 🔴 Commit 3: `73051cb` — Patch nos Runners de Inferência Hailo
* **O que fez:** Alterou `avaliar_modelo_validacao_hef.py`, `avaliar_mota_hef.py` e `src_mota/inference_hef.py` para tentar tratar o tensor único.
* **Avaliação:** **Necessário na intenção, mas incorreto na implementação do Standard.**
  * O ajuste de strides dinâmicos para P3-only no modelo customizado está correto.
  * O bloco `else:` para o tensor único precisa ser corrigido matematicamente (conversão `cx, cy, w, h -> x1, y1, x2, y2`).

### 🟢 Commit 4: `8ba8d63` — Resultados dos Testes na Raspberry Pi
* **O que fez:** Registrou os CSVs de validação em `disertacao/testes_raspberry/`.
* **Avaliação:** **Muito valioso.** Comprovou o desempenho de hardware do `yolo26n_custom` (16.3 ms a 19.9 ms / 50 a 61 FPS na NPU) e registrou formalmente o problema do Standard para a dissertação.

---

## 4. Plano de Ação Recomendado a Partir de Agora

Para deixar o projeto limpo, padronizado e com ambos os modelos executando com 100% de precisão na Raspberry Pi:

1. **Manter a separação de branches:**
   * A branch `main` continua estável e limpa.
   * A branch `develop` hospeda as rotinas específicas de validação da Raspberry Pi.
2. **Limpeza de Scripts Temporários na `develop`:**
   * Mover ou remover os 10 scripts pontuais de `test_*.py` e `inspect_*.py` da pasta `disertacao/baterias_hef/`.
3. **Correção Cirúrgica da Decodificação do YOLO26n Standard:**
   * Ajustar a fórmula no `HailoRunner` para converter `cx, cy, w, h` para `x1, y1, x2, y2`:
     ```python
     cx, cy, w, h = boxes[:, 0], boxes[:, 1], boxes[:, 2], boxes[:, 3]
     x1 = cx - w / 2.0
     y1 = cy - h / 2.0
     x2 = cx + w / 2.0
     y2 = cy + h / 2.0
     ```
   * Ou alternativamente, compilar o YOLO26n Standard fatiando em convoluções puras (`cv2` e `cv3`), exatamente no mesmo padrão de excelência que fez o `yolo26n_custom` funcionar com 87% de AP50.
