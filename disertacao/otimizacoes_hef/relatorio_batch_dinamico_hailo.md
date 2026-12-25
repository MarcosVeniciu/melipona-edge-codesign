# Nota Técnica: Processamento Dinâmico de Lotes com Binários HEF em Batch 1 na NPU Hailo-8L

**Projeto:** Monitoramento e Rastreamento Biológico da Abelha Capixaba (*Melipona capixaba*)  
**Autor:** Marcos Venícius (com suporte Antigravity AI)  
**Data:** 11 de Outubro de 2026  
**Ambiente:** Raspberry Pi 5 + Hailo-8L (13 TOPS / PCIe AI HAT+)  
**Diretório Oficial:** `disertacao/otimizacoes_hef/`  

---

## 1. Resumo Executivo e Premissa

Uma dúvida comum em engenharia de IA de borda é se a compilação de redes neurais para aceleradores dedicados (como a NPU Hailo-8L) exige binários `.hef` dedicados para cada tamanho de lote experimental ($1, 2, 4, 8, \dots$).

**Conclusão Central:**  
A compilação em **`batch_size = 1` não restringe a inferência a uma única imagem**. Pelo contrário: no ecossistema HailoRT (`VStreams`), um modelo compilado com `batch_size = 1` comporta-se como um bloco atômico que **permite processar lotes arbitrários e dinâmicos ($N \ge 1$) de forma nativa**, com a vantagem decisiva de eliminar o *zero-padding* e zerar a latência de acúmulo de quadros em tempo real.

---

## 2. Comparativo: Binário Batch 1 vs. Binário com Lote Estático ($B > 1$)

| Propriedade Arquitetural | Binário Compilado em Batch 1 | Binário Compilado em Lote Rígido (ex: Batch 8) |
| :--- | :--- | :--- |
| **Tamanho de Entrada Aceito** | Qualquer inteiro $N \ge 1$ $(1, 2, 3, 5, 8, 16, 60 \dots)$ | Estritamente múltiplos exatos de $B$ $(8, 16, 24 \dots)$ |
| **Necessidade de Padding** | **Nenhuma.** Processa exatamente as imagens enviadas. | **Obrigatório** quando $N < B$ (injeção de frames nulos `np.zeros`). |
| **Desperdício Térmico e de TOPS** | **Zero.** Silício opera apenas nos dados válidos. | **Significativo** ao calcular convoluções sobre frames pretos. |
| **Latência em Vídeo ao Vivo (30 FPS)** | **Zero atraso.** Frame inferido imediatamente ($< 17\text{ ms}$). | **Atraso de $266.4\text{ ms}$** aguardando bufferizar 8 quadros. |
| **Alocação de Contextos na NPU** | **Contexto Único (Single-Context)** no silício. | **Multi-Contexto (até 7 contextos)** com chaveamento na SRAM. |
| **Tamanho do Binário HEF** | Mais compacto e alocação instantânea. | Maior pegada de memória e busca exaustiva no compilador. |

---

## 3. Os 3 Fundamentos Técnicos da Vantagem do Batch 1 Dinâmico

### 3.1 Aritmética de DMA e Compatibilidade Universal
O driver de baixo nível do HailoRT gerencia canais DMA no barramento PCIe Gen 3.0. Como o número $1$ é divisor natural de qualquer número inteiro, qualquer tensor contíguo de entrada no formato:
$$\text{Input Shape: } (N, 736, 736, 3) \quad (\text{onde } N \in \mathbb{N}^*)$$
é transmitido e consumido pelo pipeline de *streaming* da NPU sem violação de alinhamento de memória.

### 3.2 Eliminação do Desperdício por *Zero-Padding*
Quando um binário é compilado com `batch_size = 8` e o pipeline possui apenas 3 frames reais disponíveis (ex: cauda de um vídeo ou processamento sob demanda):
```python
# Código forçado para contornar binários de lote estático (hailo_inference_pipeline.py:579):
if num_real < target_batch:
    num_pads = target_batch - num_real
    dummy_pad = np.zeros((736, 736, 3), dtype=np.uint8)
    for _ in range(num_pads):
        processed_batch.append(dummy_pad)
```
No modelo estático, a NPU gasta $5 / 8 = \mathbf{62.5\%}$ da sua capacidade e energia processando dados vazios. No modelo com **Batch 1 Dinâmico**, o tensor enviado tem exatamente dimensão $(3, 736, 736, 3)$, consumindo $100\%$ de capacidade útil.

### 3.3 Preservação do Rastreamento Biológico em Tempo Real (*Anti-Lag*)
Em sistemas biológicos de borda monitorando abelhas *Melipona capixaba*:
* As abelhas se deslocam rapidamente em frente ao alvado em frações de segundo.
* Em uma câmera operando a $30\text{ FPS}$ ($\Delta t = 33.3\text{ ms}$ por quadro), esperar acumular 8 frames para preencher um lote estático introduz:
  $$\text{Latência de Acúmulo} = 8 \times 33.3\text{ ms} = \mathbf{266.4\text{ ms}}$$
* Esse atraso de mais de um quarto de segundo degrada a predição do Filtro de Kalman no algoritmo ByteTrack, ocasionando perda de trajetória ou quebra de identificador (ID switch).
* Com **Batch 1**, o frame é consumido assim que capturado pelo sensor, mantendo a latência ponta-a-ponta estritamente em tempo real ($< 20\text{ ms}$).

---

## 4. Por que Manter Lotes Maiores na Dissertação? (O Papel Científico)

Se o `batch_size = 1` resolve plenamente a inferência e aceita lotes dinâmicos, por que sintetizar e testar modelos com lotes maiores ($8, 16, 42, 60$)?

1. **Evidência Experimental de Saturação de Silício:**  
   Serve para comprovar o teto de vazão do acelerador Hailo-8L quando alimentado por filas pré-carregadas em memória RAM (onde o YOLO26-Custom atinge **$496.20\text{ FPS}$** e o YOLO26n Standard atinge **$63.93\text{ FPS}$**).
2. **Estudo de Comportamento Multi-Contexto:**  
   Documenta que modelos multi-escala densos (Standard) forçam particionamento em até 7 contextos de silício sob carga elevada, enquanto modelos customizados (P3-Only) preservam operação em contexto único.

---

## 5. Diretriz de Engenharia para o Repositório

* **Modelo Oficial de Produção e Rastreamento:**  
  Todos os pipelines operacionais da dissertação (`avaliar_modelo_validacao_hef.py`, `avaliar_mota_hef.py` e inferência de câmera) devem utilizar por padrão os binários compilados em **`batch_size = 1`**.
* **Módulo de Estresse e Telemetria:**  
  O módulo `src/teste_stress_NPU/` utiliza as variantes de múltiplos lotes exclusivamente para mapeamento térmico e determinação dos limites físicos de vazão da NPU.
