> **🔬 Auditoria de Dados e Rastreabilidade Forense (Subseção 5.7):**
> *Título:* Tabela 5.10: Síntese Transversal de Engenharia — Workstation de Bancada vs. Nó de Borda  
> *Fontes Primárias Auditadas:*  
> - `testes_gpu/stress_gpu/throughput/resultado_throughput_gpu.csv`  
> - `testes_raspberry/stress_npu/throughput/metricas_stress_yolo26n_custom_batch1_nivel_3.csv`  
> - `testes_raspberry/stress_npu/throughput/metricas_stress_yolo26n_batch1_nivel_3.csv`  
> - `testes_raspberry/stress_npu/termico_energia_custom/metricas_stress_yolo26n_custom_batch1_nivel_3.csv`  
> - `testes_raspberry/stress_npu/termico_energia_standard/metricas_stress_yolo26n_batch1_nivel_3.csv`  
> - `modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef`  
> - `modelos_raspberry/yolo26n_batch1_nivel_3.hef`  
> *Geração 100% dinâmica via scripts Python e módulo `comum.py`.*

# Tabela 5.10: Síntese Transversal de Engenharia — Workstation de Bancada vs. Nó de Borda

Comparativo arquitetural, energético, financeiro e operacional entre os dois extremos do espectro de implantação.

| Eixo / Dimensão Avaliada | Workstation de Bancada (GPU Referência) | Nó Embarcado de Borda (NPU Proposta) | Vantagem / Impacto Prático |
| :--- | :--- | :--- | :--- |
| **Dispositivo de Aceleração** | NVIDIA GeForce RTX 5090 (32 GB GDDR7) | Hailo-8L M.2 HAT (13 TOPS, Silício INT8) | Borda: Compacto e dedicado |
| **Processador Hospedeiro (Host)** | AMD Ryzen 9 7900X (12C / 24T @ 4.7 GHz) | Broadcom BCM2712 ARM Cortex-A76 (4C @ 2.4 GHz) | Borda: Baixo aquecimento e passivo |
| **Precisão Numérica** | Ponto Flutuante FP32 nativo | Inteiro INT8 (Quantização Pós-Treino DFC) | GPU: Sem perda de precisão |
| **Complexidade da Rede** | YOLO26-Custom (1.9G) ou RT-DETR-l (110G) | YOLO26-Custom ($P_3$-Only, 1.9G, Contexto Único) | Borda: Otimizado para SRAM |
| **Vazão Streaming ($B=1$, FPS)** | 579.89 FPS (1.72 ms/quadro) | 206.61 FPS (4.84 ms/quadro) | Ambos superam 120 FPS em tempo real |
| **Vazão Máxima em Lote (FPS)** | 1,216.93 FPS ($B=8$, GPU saturada) | 479.58 FPS ($B=90$, NPU saturada) | GPU: 2.5× mais rápida em processamento offline |
| **Vazão Real Online (120 FPS)**| 242.94 FPS online (276.64 FPS pipelined) | 173.01 FPS online (223.23 FPS pipelined) | Paridade funcional no alvado (>120 FPS) |
| **Potência Elétrica / Nominal (W)** | $\approx 350{,}0 - 450{,}0\text{ W}$ (Est. TDP Nominal Bancada) | $\mathbf{2.83 - 3.80\text{ W}}$ (Rajadas PMIC DA9091; $2{,}11 - 3{,}50\text{ W}$ em 600 s) | **Borda reduz consumo em $\approx 124\times$** |
| **Eficiência Energética (FPS/W)** | $\approx 2{,}71\text{ FPS/Watt}$ ($B=8$, Est. TDP Nominal) | $\mathbf{169.62\text{ FPS/Watt}}$ ($B=90$) / 72.86 FPS/W ($B=1$) | **Borda supera GPU em até 62.6$\times$** |
| **Eficiência em Frames / Joule**  | $\approx 2{,}7\text{ frames/Joule}$ (Est. TDP Nominal) | $\mathbf{79.07 - 308.04\text{ frames/Joule}}$ | Menor pegada ecológica e autonomia em bateria |
| **Regime Térmico e Exaustão** | Cooler a líquido (AIO 360mm), $65 - 75\,^\circ\text{C}$ | Dissipador passivo + ventoinha silenciosa (39.9 - 42.1\,^\circ\text{C}) | Borda: Totalmente seguro em gabinete ABS selado |
| **Autonomia em Bateria Estacionária** | Inviável em campo (requer gerador AC contínuo) | **$\ge 48\text{ horas}$** contínuas (Bat. 12V 45Ah, $12{,}22 \to 11{,}88\text{ V}$ aferição manual nos terminais, subsis. aquisição) | Borda: Viabilidade off-grid no meliponário |
| **Custo de Aquisição Estimado** | $\approx \text{R\$ } 25.000 - 32.000$ (Workstation completa) | $\approx \text{R\$ } 1.200 - 1.600$ (Kit RPi 5 + Hailo-8L) | **Borda é $\approx 20\times$ mais acessível** |
| **Cenário Preferencial** | Treinamento, Pesquisa Forense e Auditoria Pesada | Monitoramento Biológico Contínuo 24/7 no Alvado | Complementaridade de infraestrutura |


## Figura 5.7: Escalabilidade de Lote, Saturação e Eficiência Energética

![Figura 5.7](figura5_7_escalabilidade_lote_energia/figura5_7_escalabilidade_lote_energia.png)
