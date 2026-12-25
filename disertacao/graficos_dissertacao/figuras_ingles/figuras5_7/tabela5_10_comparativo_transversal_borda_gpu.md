> **🔬 Data Audit and Forensic Traceability (Subsection 5.7):**
> *Title:* Table 5.10: Cross-Cutting Engineering Synthesis — Benchtop Workstation vs. Edge Node  
> *Primary Audited Sources:*  
> - `testes_gpu/stress_gpu/throughput/resultado_throughput_gpu.csv`  
> - `testes_raspberry/stress_npu/throughput/metricas_stress_yolo26n_custom_batch1_nivel_3.csv`  
> - `testes_raspberry/stress_npu/throughput/metricas_stress_yolo26n_batch1_nivel_3.csv`  
> - `testes_raspberry/stress_npu/termico_energia_custom/metricas_stress_yolo26n_custom_batch1_nivel_3.csv`  
> - `testes_raspberry/stress_npu/termico_energia_standard/metricas_stress_yolo26n_batch1_nivel_3.csv`  
> - `modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef`  
> - `modelos_raspberry/yolo26n_batch1_nivel_3.hef`  
> *100% dynamically generated via Python scripts and `comum.py`.*

# Table 5.10: Cross-Cutting Engineering Synthesis — Benchtop Workstation vs. Edge Node

Architectural, energy, cost, and operational comparison between the two extremes of the deployment spectrum.

| Evaluated Axis / Dimension | Benchtop Workstation (Reference GPU) | Embedded Edge Node (Proposed NPU) | Advantage / Practical Impact |
| :--- | :--- | :--- | :--- |
| **Acceleration Device** | NVIDIA GeForce RTX 5090 (32 GB GDDR7) | Hailo-8L M.2 HAT (13 TOPS, INT8 Silicon) | Edge: Compact and dedicated |
| **Host Processor** | AMD Ryzen 9 7900X (12C / 24T @ 4.7 GHz) | Broadcom BCM2712 ARM Cortex-A76 (4C @ 2.4 GHz) | Edge: Low thermal dissipation and passive |
| **Numerical Precision** | Native FP32 Floating Point | INT8 Integer (DFC Post-Training Quantization) | GPU: Zero quantization loss |
| **Network Complexity** | YOLO26-Custom (1.9G) or RT-DETR-l (110G) | YOLO26-Custom ($P_3$-Only, 1.9G, Single-Context) | Edge: Optimized for SRAM |
| **Streaming Throughput ($B=1$, FPS)** | 579.89 FPS (1.72 ms/frame) | 206.61 FPS (4.84 ms/frame) | Both exceed 120 FPS in real time |
| **Peak Batch Throughput (FPS)** | 1,216.93 FPS ($B=8$, GPU saturated) | 479.58 FPS ($B=90$, NPU saturated) | GPU: 2.5× faster in offline processing |
| **Real Online Throughput (120 FPS)**| 242.94 FPS online (276.64 FPS pipelined) | 173.01 FPS online (223.23 FPS pipelined) | Functional parity at the hive entrance (>120 FPS) |
| **Measured / Nominal Power (W)** | $\approx 350.0 - 450.0\text{ W}$ (Nominal Workstation TDP Est.) | $\mathbf{2.83 - 3.80\text{ W}}$ (PMIC DA9091 bursts; $2.11 - 3.50\text{ W}$ in 600 s) | **Edge reduces power draw by $\approx 124\times$** |
| **Energy Efficiency (FPS/W)** | $\approx 2.71\text{ FPS/Watt}$ ($B=8$, Nominal TDP Est.) | $\mathbf{169.62\text{ FPS/Watt}}$ ($B=90$) / 72.86 FPS/W ($B=1$) | **Edge outperforms GPU by up to 62.6$\times$** |
| **Efficiency in Frames / Joule**  | $\approx 2.7\text{ frames/Joule}$ (Nominal TDP Est.) | $\mathbf{79.07 - 308.04\text{ frames/Joule}}$ | Lower carbon footprint and battery autonomy |
| **Thermal Regime & Cooling** | Liquid cooler (360mm AIO), $65 - 75\,^\circ\text{C}$ | Passive heatsink + quiet fan (39.9 - 42.1\,^\circ\text{C}) | Edge: Fully safe inside sealed ABS enclosure |
| **Stationary Battery Autonomy** | Unfeasible in field (requires continuous AC power) | **$\ge 48\text{ hours}$** continuous (12V 45Ah, $12.22 \to 11.88\text{ V}$ manual terminal check, acq. subsystem) | Edge: Off-grid feasibility at the meliponary |
| **Estimated Acquisition Cost** | $\approx \text{BRL } 25,000 - 32,000$ (Full Workstation) | $\approx \text{BRL } 1,200 - 1,600$ (RPi 5 + Hailo-8L Kit) | **Edge is $\approx 20\times$ more affordable** |
| **Preferred Scenario** | Training, Forensic Research, and Heavy Auditing | 24/7 Continuous Biological Monitoring at Hive Entrance | Infrastructure complementarity |


## Figure 5.7: Batch Scalability, Saturation, and Energy Efficiency

![Figure 5.7](figura5_7_escalabilidade_lote_energia/figura5_7_escalabilidade_lote_energia.png)
