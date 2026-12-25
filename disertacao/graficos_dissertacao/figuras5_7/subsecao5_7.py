#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Extração de Métricas e Geração da Subseção 5.7 da Dissertação:
"Caracterização de Hardware, Escalabilidade de Lote (Batching) e Eficiência Energética"

Consome o módulo compartilhado 'comum.py' e os CSVs de ensaio de estresse de hardware:
1. GPU RTX 5090: 'resultado_throughput_gpu.csv' (B em [1, 2048]);
2. NPU Hailo-8L Throughput: 'metricas_stress_*.csv' (B em [1, 120]);
3. NPU Hailo-8L Térmico Contínuo (10 min/lote): 'relatorio_stress_termico_energia_consolidado.md' e CSVs associados.

Gera:
- Tabela 5.9 (tab:stress_batch_gpu_npu): Matriz de escalabilidade de lote (FPS, latência, potência, eficiência e temperatura);
- Tabela 5.10 (tab:comparativo_transversal_borda_gpu): Síntese transversal de engenharia Workstation RTX 5090 vs. Borda Hailo-8L;
- Figura 5.7 (fig:escalabilidade_lote_energia): Painel gráfico em TikZ puro:
  (a) Curvas de Throughput e saturação de lote na GPU e NPU (Knee Point B=8 e Falha RuntimeError do RT-DETR-l);
  (b) Eficiência energética (FPS/Watt) e telemetria térmica na NPU Hailo-8L.
"""

import os
import sys
import csv
import math
from pathlib import Path

# Importação do módulo compartilhado
SCRIPT_DIR = Path(__file__).resolve().parent
GRAFICOS_DIR = SCRIPT_DIR.parent
sys.path.append(str(GRAFICOS_DIR))

import comum


def carregar_dados_stress_gpu():
    """Lê o arquivo de throughput e saturação de lote na GPU RTX 5090."""
    csv_path = comum.TESTES_GPU_DIR / "stress_gpu" / "throughput" / "resultado_throughput_gpu.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Arquivo CSV não encontrado: {csv_path}")

    dados = {"rtdetr_l": {}, "yolo26n_standard": {}, "yolo26n_custom": {}}
    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            modelo = row["modelo"].strip().lower()
            if modelo in dados:
                b = int(row["batch_size"])
                status = row["status"].strip()
                fps = float(row["fps"])
                lat_frame = float(row["latencia_frame_ms"])
                lat_batch = float(row["latencia_batch_ms"])
                dados[modelo][b] = {
                    "batch": b,
                    "status": status,
                    "fps": fps if fps > 0 else 0.0,
                    "latencia_frame_ms": lat_frame if lat_frame > 0 else 0.0,
                    "latencia_batch_ms": lat_batch if lat_batch > 0 else 0.0,
                }
    return dados


def carregar_dados_stress_npu_throughput():
    """Lê as baterias de throughput na NPU Hailo-8L para Custom e Standard."""
    dir_tp = comum.TESTES_RASPBERRY_DIR / "stress_npu" / "throughput"
    csv_custom = dir_tp / "metricas_stress_yolo26n_custom_batch1_nivel_3.csv"
    csv_standard = dir_tp / "metricas_stress_yolo26n_batch1_nivel_3.csv"

    def ler_csv(path):
        res = {}
        if not path.exists():
            return res
        with open(path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                b = int(row["batch_size"])
                res[b] = {
                    "batch": b,
                    "fps": float(row["fps"]),
                    "latencia_frame_ms": float(row["latencia_frame_ms"]),
                    "latencia_batch_ms": float(row["latencia_batch_ms"]),
                    "npu_temp_media": float(row["npu_temp_media_c"]),
                    "npu_temp_max": float(row["npu_temp_max_c"]),
                    "soc_temp_media": float(row["soc_temp_media_c"]),
                    "soc_temp_max": float(row["soc_temp_max_c"]),
                    "potencia_media_w": float(row["potencia_media_w"]),
                    "potencia_pico_w": float(row["potencia_pico_w"]),
                    "energia_total_j": float(row["energia_total_j"]),
                    "frames_por_joule": float(row["frames_por_joule"]),
                    "fps_por_watt": float(row["fps_por_watt"]),
                    "corte_seguranca": row.get("corte_seguranca", "False").strip().lower() == "true",
                }
        return res

    return {
        "custom": ler_csv(csv_custom),
        "standard": ler_csv(csv_standard),
    }


def carregar_dados_stress_npu_termico():
    """Lê as baterias de regime permanente térmico contínuo (10 min por lote) na NPU."""
    dir_stress = comum.TESTES_RASPBERRY_DIR / "stress_npu"
    csv_custom = dir_stress / "termico_energia_custom" / "metricas_stress_yolo26n_custom_batch1_nivel_3.csv"
    csv_standard = dir_stress / "termico_energia_standard" / "metricas_stress_yolo26n_batch1_nivel_3.csv"

    def ler_csv(path):
        res = {}
        if not path.exists():
            return res
        with open(path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                b = int(row["batch_size"])
                res[b] = {
                    "batch": b,
                    "frames_processados": int(row["frames_processados"]),
                    "tempo_total_s": float(row["tempo_total_s"]),
                    "fps": float(row["fps"]),
                    "latencia_frame_ms": float(row["latencia_frame_ms"]),
                    "npu_temp_media": float(row["npu_temp_media_c"]),
                    "npu_temp_max": float(row["npu_temp_max_c"]),
                    "soc_temp_media": float(row["soc_temp_media_c"]),
                    "soc_temp_max": float(row["soc_temp_max_c"]),
                    "potencia_media_w": float(row["potencia_media_w"]),
                    "energia_total_j": float(row["energia_total_j"]),
                    "frames_por_joule": float(row["frames_por_joule"]),
                    "fps_por_watt": float(row["fps_por_watt"]),
                }
        return res

    return {
        "custom": ler_csv(csv_custom),
        "standard": ler_csv(csv_standard),
    }


# ==============================================================================
# GERAÇÃO DA TABELA 5.9 (MARKDOWN E LATEX)
# ==============================================================================
FONTES_SUBSECAO_5_7 = [
    "testes_gpu/stress_gpu/throughput/resultado_throughput_gpu.csv",
    "testes_raspberry/stress_npu/throughput/metricas_stress_yolo26n_custom_batch1_nivel_3.csv",
    "testes_raspberry/stress_npu/throughput/metricas_stress_yolo26n_batch1_nivel_3.csv",
    "testes_raspberry/stress_npu/termico_energia_custom/metricas_stress_yolo26n_custom_batch1_nivel_3.csv",
    "testes_raspberry/stress_npu/termico_energia_standard/metricas_stress_yolo26n_batch1_nivel_3.csv",
    "modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef",
    "modelos_raspberry/yolo26n_batch1_nivel_3.hef",
]


def gerar_tabela_5_9_markdown(gpu_data, npu_tp_data, npu_term_data, lang: str = "pt") -> str:
    """Gera a Tabela 5.9 em Markdown."""
    is_en = comum.resolver_idioma(lang) == "en"
    if is_en:
        linhas = [
            "# Table 5.9: Batch Scalability, Performance, and Energy Efficiency",
            "",
            comum.gerar_bloco_auditoria("5.7", "Table 5.9: Batch Scalability and Energy Efficiency", FONTES_SUBSECAO_5_7, tipo="markdown", lang=lang),
            "",
            "Comparison of batch saturation behavior on the Hailo-8L NPU ($B \\in [1, 120]$) and the RTX 5090 GPU ($B \\in [1, 2048]$).",
            "",
            "## Part A: Hailo-8L NPU (Raspberry Pi 5) — Throughput and Thermal Stress Benchmarks",
            "",
            "| Model / Configuration | Batch ($B$) | Throughput (FPS) | Latency / Frame (ms) | Mean NPU Temp (°C) | Max NPU Temp (°C) | Mean Power (W) | Efficiency (Frames/J) | FPS / Watt | Status / Regime |",
            "| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |",
        ]
    else:
        linhas = [
            "# Tabela 5.9: Escalabilidade de Lote (Batching), Desempenho e Eficiência Energética",
            "",
            comum.gerar_bloco_auditoria("5.7", "Tabela 5.9: Escalabilidade de Lote (Batching) e Eficiência Energética", FONTES_SUBSECAO_5_7, tipo="markdown", lang=lang),
            "",
            "Comparativo do comportamento de saturação de lote na NPU Hailo-8L ($B \\in [1, 120]$) e na GPU RTX 5090 ($B \\in [1, 2048]$).",
            "",
            "## Parte A: NPU Hailo-8L (Raspberry Pi 5) — Baterias de Throughput e Estresse Térmico",
            "",
            "| Modelo / Configuração | Lote ($B$) | Throughput (FPS) | Latência / Frame (ms) | Temp NPU Média (°C) | Temp NPU Máx (°C) | Potência Média (W) | Eficiência (Frames/J) | FPS / Watt | Status / Regime |",
            "| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |",
        ]

    # NPU Custom Throughput
    linhas.append("| **YOLO26-Custom (Single-Context, 1.9G)** | | | | | | | | | |")
    for b in sorted(npu_tp_data["custom"].keys()):
        d = npu_tp_data["custom"][b]
        if is_en:
            st = "🏆 Peak Throughput" if b == 90 else ("Optimal Streaming" if b == 1 else "Operational")
        else:
            st = "🏆 Pico Vazão" if b == 90 else ("Ótimo Streaming" if b == 1 else "Operacional")
        linhas.append(
            f"| | {b} | {d['fps']:.2f} | {d['latencia_frame_ms']:.2f} ms | "
            f"{d['npu_temp_media']:.1f} °C | {d['npu_temp_max']:.1f} °C | "
            f"{d['potencia_media_w']:.2f} W | {d['frames_por_joule']:.2f} | {d['fps_por_watt']:.2f} | {st} |"
        )

    # NPU Standard Throughput
    linhas.append("| **YOLO26n Standard (Multi-Context, 5.2G)** | | | | | | | | | |")
    for b in sorted(npu_tp_data["standard"].keys()):
        d = npu_tp_data["standard"][b]
        if is_en:
            st = "Standard Peak" if b == 90 else "Multi-Ctx Bottleneck"
        else:
            st = "Pico Standard" if b == 90 else "Gargalo Multi-Ctx"
        linhas.append(
            f"| | {b} | {d['fps']:.2f} | {d['latencia_frame_ms']:.2f} ms | "
            f"{d['npu_temp_media']:.1f} °C | {d['npu_temp_max']:.1f} °C | "
            f"{d['potencia_media_w']:.2f} W | {d['frames_por_joule']:.2f} | {d['fps_por_watt']:.2f} | {st} |"
        )

    if is_en:
        linhas.extend([
            "",
            "## Part B: RTX 5090 GPU Workstation (FP32) — Batch Scalability and VRAM Limit",
            "",
            "| Model | Batch ($B$) | Throughput (FPS) | Latency / Frame (ms) | Latency / Batch (ms) | Status / Observation |",
            "| :--- | :---: | ---: | ---: | ---: | :--- |",
        ])
    else:
        linhas.extend([
            "",
            "## Parte B: Workstation GPU RTX 5090 (FP32) — Escalabilidade de Lote e Limite de VRAM",
            "",
            "| Modelo | Lote ($B$) | Throughput (FPS) | Latência / Frame (ms) | Latência / Batch (ms) | Status / Observação |",
            "| :--- | :---: | ---: | ---: | ---: | :--- |",
        ])

    for modelo_id, nome_mod in [
        ("yolo26n_custom", "YOLO26-Custom (P3-Only, 1.9G)"),
        ("yolo26n_standard", "YOLO26n Standard (Multi-Scale, 5.2G)"),
        ("rtdetr_l", "RT-DETR-l (Transformer, 110G)"),
    ]:
        linhas.append(f"| **{nome_mod}** | | | | | |")
        m_dados = gpu_data[modelo_id]
        for b in sorted(m_dados.keys()):
            d = m_dados[b]
            if d["status"] == "OK":
                status_txt = "✅ OK"
                if b == 8:
                    status_txt += " 🏆 Knee Point"
                linhas.append(f"| | {b} | {d['fps']:.2f} | {d['latencia_frame_ms']:.2f} ms | {d['latencia_batch_ms']:.2f} ms | {status_txt} |")
            else:
                fail_txt = f"❌ {d['status']}" if d.get("status") else ("❌ Failure (RuntimeError)" if is_en else "❌ Falha (RuntimeError)")
                linhas.append(f"| | {b} | — | — | — | {fail_txt} |")

    return "\n".join(linhas) + "\n"


def gerar_tabela_5_9_latex(gpu_data, npu_tp_data, npu_term_data=None, lang: str = "pt") -> str:
    """Gera a Tabela 5.9 e Tabela 5.10 em LaTeX booktabs divididas em NPU e GPU de forma dinâmica."""
    is_en = comum.resolver_idioma(lang) == "en"
    linhas_npu = []

    # YOLO26-Custom
    if is_en:
        linhas_npu.append(r"        \multicolumn{8}{l}{\textit{\textbf{YOLO26-Custom (INT8)} --- $P_3$-Only Topology, Single-Context Synthesis ($1.9\text{ GFLOPs}$, $3.01\text{ MB}$ / $2.87\text{ MiB}$)}} \\")
    else:
        linhas_npu.append(r"        \multicolumn{8}{l}{\textit{\textbf{YOLO26-Custom (INT8)} --- Topologia $P_3$-Only, Síntese em Contexto Único ($1{,}9\text{ GFLOPs}$, $3{,}01\text{ MB}$ / $2{,}87\text{ MiB}$)}} \\")
    linhas_npu.append(r"        \addlinespace[2pt]")
    for b in sorted(npu_tp_data["custom"].keys()):
        d = npu_tp_data["custom"][b]
        fps_txt = comum.fmt_num(d["fps"], 1, lang=lang, math_tex=True)
        lat_txt = comum.fmt_num(d["latencia_frame_ms"], 2, lang=lang, math_tex=True)
        temp_npu = comum.fmt_num(d["npu_temp_media"], 1, lang=lang, math_tex=True)
        temp_soc = comum.fmt_num(d["soc_temp_media"], 1, lang=lang, math_tex=True)
        pot = comum.fmt_num(d["potencia_media_w"], 2, lang=lang, math_tex=True)
        eff = comum.fmt_num(d["fps_por_watt"], 1, lang=lang, math_tex=True)

        if b == 1:
            regime = r"Real-Time Streaming ($> 120\text{ FPS}$)" if is_en else r"Streaming em Tempo Real ($> 120\text{ FPS}$)"
            fps_fmt = f"\\textbf{{{fps_txt}}}"
        elif b == 8:
            regime = r"Edge \textit{Knee Point}" if is_en else r"\textit{Knee Point} na Borda"
            fps_fmt = fps_txt
        elif b == 16:
            regime = "Stable Intermediate Batch" if is_en else r"Lote Intermediário Estável"
            fps_fmt = fps_txt
        elif b == 32:
            regime = "High Energy Efficiency" if is_en else r"Alta Eficiência Energética"
            fps_fmt = fps_txt
        elif b == 60:
            regime = "Stable Pipeline Saturation" if is_en else r"Saturação Estável de Pipeline"
            fps_fmt = fps_txt
        elif b == 90:
            regime = r"\textbf{Maximum NPU Throughput Peak}" if is_en else r"\textbf{Pico Máximo de Vazão da NPU}"
            fps_fmt = f"\\textbf{{{fps_txt}}}"
            lat_txt = f"\\textbf{{{lat_txt}}}"
            eff = f"\\textbf{{{eff}}}"
        elif b == 120:
            regime = "Max Evaluated Batch (No Throttling)" if is_en else r"Lote Máximo Avaliado (Sem Throttling)"
            fps_fmt = fps_txt
        else:
            regime = "Operational" if is_en else "Operacional"
            fps_fmt = fps_txt

        linhas_npu.append(f"        {b:<3} & {fps_fmt:<18} & {lat_txt:<6} & {temp_npu:<6} & {temp_soc:<6} & {pot:<6} & {eff:<7} & {regime} \\\\")

    linhas_npu.append(r"        \midrule")
    if is_en:
        linhas_npu.append(r"        \multicolumn{8}{l}{\textit{\textbf{YOLO26n Standard (INT8)} --- $P_3$--$P_5$ Topology, Binary $B=1$: 4 Contexts ($5.2\text{ GFLOPs}$, $13.45\text{ MB}$ / $12.83\text{ MiB}$)}} \\")
    else:
        linhas_npu.append(r"        \multicolumn{8}{l}{\textit{\textbf{YOLO26n Standard (INT8)} --- Topologia $P_3$--$P_5$, Binário $B=1$: 4 Contextos ($5{,}2\text{ GFLOPs}$, $13{,}45\text{ MB}$ / $12{,}83\text{ MiB}$)}} \\")
    linhas_npu.append(r"        \addlinespace[2pt]")
    for b in sorted(npu_tp_data["standard"].keys()):
        d = npu_tp_data["standard"][b]
        fps_txt = comum.fmt_num(d["fps"], 1, lang=lang, math_tex=True)
        lat_txt = comum.fmt_num(d["latencia_frame_ms"], 2, lang=lang, math_tex=True)
        temp_npu = comum.fmt_num(d["npu_temp_media"], 1, lang=lang, math_tex=True)
        temp_soc = comum.fmt_num(d["soc_temp_media"], 1, lang=lang, math_tex=True)
        pot = comum.fmt_num(d["potencia_media_w"], 2, lang=lang, math_tex=True)
        eff = comum.fmt_num(d["fps_por_watt"], 1, lang=lang, math_tex=True)

        if b == 1:
            regime = r"Insufficient for Native $120\text{ FPS}$" if is_en else r"Insuficiente para $120\text{ FPS}$ Nativos"
        elif b == 90:
            regime = r"\textit{Multi-Context} Peak ($1.40\times$ Gain)" if is_en else r"Pico \textit{Multi-Context} (Ganho de $1{,}40\times$)"
        elif b == 120:
            regime = "Limited by 4-context switching" if is_en else r"Limitado por chaveamento de 4 contextos"
        else:
            regime = "SRAM Context-Switch Bottleneck (4 Ctx)" if is_en else r"Gargalo de Troca de Contexto (4 Ctx)"

        linhas_npu.append(f"        {b:<3} & {fps_txt:<18} & {lat_txt:<6} & {temp_npu:<6} & {temp_soc:<6} & {pot:<6} & {eff:<7} & {regime} \\\\")

    tabela_npu_linhas = "\n".join(linhas_npu)

    # GPU
    linhas_gpu = []
    gpu_batches = [1, 4, 8, 32, 128, 256, 512, 1024]
    for b in gpu_batches:
        d_cust = gpu_data["yolo26n_custom"].get(b, {})
        d_std = gpu_data["yolo26n_standard"].get(b, {})
        d_rt = gpu_data["rtdetr_l"].get(b, {})

        def fmt_gpu_cell(d, is_knee=False):
            if d.get("status") == "OK":
                f_txt = comum.fmt_float_thousands(d["fps"], 1, lang=lang, math_tex=True)
                l_txt = comum.fmt_num(d["latencia_frame_ms"], 2, lang=lang, math_tex=True)
                if is_knee:
                    return f"\\textbf{{{f_txt}}}", f"\\textbf{{{l_txt}}}"
                return f_txt, l_txt
            fail_lbl = "Failure (RuntimeError)" if is_en else "Falha (RuntimeError)"
            return rf"\multicolumn{{2}}{{c}}{{\textcolor{{red!70!black}}{{\textit{{{fail_lbl}}}}}}}"

        is_knee = (b == 8)
        c_cell = fmt_gpu_cell(d_cust, is_knee)
        s_cell = fmt_gpu_cell(d_std, is_knee)
        r_cell = fmt_gpu_cell(d_rt, is_knee)

        if is_en:
            if b == 1:
                diag = "Online Streaming Mode (Single Pass)"
            elif b == 4:
                diag = "Linear Throughput Scaling"
            elif b == 8:
                diag = r"\textbf{Global \textit{Knee Point} (SM Saturation)}"
            elif b == 32:
                diag = "PCIe Memory Bus Saturation"
            elif b == 128:
                diag = "Max Stable Batch for RT-DETR-l"
            elif b == 256:
                diag = r"RT-DETR-l \texttt{RuntimeError} (CNNs stable)"
            elif b == 512:
                diag = "Max Stable Batch for CNNs"
            elif b == 1024:
                diag = r"CNNs \texttt{RuntimeError} ($B \ge 1024$)"
            else:
                diag = "Evaluated Load Regime"
        else:
            if b == 1:
                diag = "Modo Streaming Online (Passagem Única)"
            elif b == 4:
                diag = "Escalonamento Linear de Throughput"
            elif b == 8:
                diag = r"\textbf{\textit{Knee Point} Global (Saturação de SMs)}"
            elif b == 32:
                diag = "Saturação de Barramento de Memória PCIe"
            elif b == 128:
                diag = "Lote Máximo Estável do RT-DETR-l"
            elif b == 256:
                diag = r"\texttt{RuntimeError} no RT-DETR-l (CNNs estáveis)"
            elif b == 512:
                diag = "Lote Máximo Estável para CNNs"
            elif b == 1024:
                diag = r"\texttt{RuntimeError} nas CNNs ($B \ge 1024$)"
            else:
                diag = "Regime de Carga Avaliado"

        part_c = f"{c_cell[0]} & {c_cell[1]}" if isinstance(c_cell, tuple) else c_cell
        part_s = f"{s_cell[0]} & {s_cell[1]}" if isinstance(s_cell, tuple) else s_cell
        part_r = f"{r_cell[0]} & {r_cell[1]}" if isinstance(r_cell, tuple) else r_cell

        linhas_gpu.append(f"        {b:<4} & {part_c} & {part_s} & {part_r} & {diag} \\\\")

    tabela_gpu_linhas = "\n".join(linhas_gpu)

    audit_tab59 = comum.gerar_bloco_auditoria(
        "5.7",
        "Table 5.9: Batch Scalability and Telemetry on Hailo-8L NPU" if is_en else "Tabela 5.9: Escalabilidade de Lote e Telemetria na NPU Hailo-8L",
        FONTES_SUBSECAO_5_7,
        tipo="latex",
        lang=lang,
    )
    audit_tab510_gpu = comum.gerar_bloco_auditoria(
        "5.7",
        "Table 5.10 (GPU): Batch Scalability and Memory Limits on RTX 5090 GPU" if is_en else "Tabela 5.10 (GPU): Escalabilidade de Lote e Limites de Memória na GPU RTX 5090",
        FONTES_SUBSECAO_5_7,
        tipo="latex",
        lang=lang,
    )

    if is_en:
        texto = f"""{audit_tab59}
\\begin{{table*}}[tbp]
    \\centering
    \\small
    \\setlength{{\\tabcolsep}}{{5.5pt}}
    \\caption[Batch scalability, throughput, and efficiency on the Hailo-8L NPU]{{Batch scalability (\\textit{{Batching}}), throughput, thermal regime, and energy efficiency on the Hailo-8L NPU ($B \\in [1, 120]$).}}
    \\label{{tab:stress_batch_npu}}
    \\resizebox{{\\textwidth}}{{!}}{{%
    \\begin{{tabular}}{{c r r c c r r l}}
        \\toprule
        \\shortstack{{\\textbf{{Batch}}\\\\\\textbf{{Size ($B$)}}}} & 
        \\shortstack{{\\textbf{{Throughput}}\\\\\\textbf{{[FPS]}}}} & 
        \\shortstack{{\\textbf{{Latency}}\\\\\\textbf{{[ms/frm]}}}} & 
        \\shortstack{{\\textbf{{NPU Temp.}}\\\\\\textbf{{[$^\\circ$C]}}}} & 
        \\shortstack{{\\textbf{{SoC Temp.}}\\\\\\textbf{{[$^\\circ$C]}}}} & 
        \\shortstack{{\\textbf{{Power}}\\\\\\textbf{{[W]}}}} & 
        \\shortstack{{\\textbf{{Efficiency}}\\\\\\textbf{{[FPS/W]}}}} & 
        \\textbf{{Operating Regime / Diagnosis}} \\\\
        \\midrule
{tabela_npu_linhas}
        \\bottomrule
    \\end{{tabular}}%
    }}
    \\vspace{{1.5mm}}
    \\parbox{{\\textwidth}}{{\\footnotesize \\textit{{Note:}} Trials conducted on a Raspberry Pi 5 (16\\,GB LPDDR4X) coupled to the Raspberry Pi M.2 HAT+ (Hailo-8L M.2 2242) under controlled ambient temperature. NPU/SoC temperatures and PMIC DA9091 bus power were collected via continuous telemetry ($2.83\\text{{--}}3.80\\,\\text{{W}}$ in short Custom bursts; $2.11\\text{{--}}3.50\\,\\text{{W}}$ in $600\\,\\text{{s}}$ continuous Custom stress and $2.14\\text{{--}}2.71\\,\\text{{W}}$ in $600\\,\\text{{s}}$ Standard stress, distinct from $3.07\\,\\text{{W}}$ in short $B=8$ burst), confirming zero \\textit{{thermal throttling}}.}}
\\end{{table*}}




{audit_tab510_gpu}
\\begin{{table*}}[tbp]
    \\centering
    \\small
    \\setlength{{\\tabcolsep}}{{5.0pt}}
    \\caption[Batch scalability, throughput, and VRAM limits on the RTX 5090 GPU]{{Batch scalability (\\textit{{Batching}}), throughput, and VRAM memory limits on the NVIDIA RTX 5090 GPU ($B \\in [1, 1024]$, FP32).}}
    \\label{{tab:stress_batch_gpu}}
    \\resizebox{{\\textwidth}}{{!}}{{%
    \\begin{{tabular}}{{c r r r r r r l}}
        \\toprule
        \\multirow{{2}}{{*}}{{\\shortstack{{\\textbf{{Batch}}\\\\\\textbf{{($B$)}}}}}} & 
        \\multicolumn{{2}}{{c}}{{\\textbf{{YOLO26-Custom (FP32)}}}} & 
        \\multicolumn{{2}}{{c}}{{\\textbf{{YOLO26n Standard (FP32)}}}} & 
        \\multicolumn{{2}}{{c}}{{\\textbf{{RT-DETR-l (FP32)}}}} & 
        \\multirow{{2}}{{*}}{{\\textbf{{Memory Diagnosis / Load Regime}}}} \\\\
        \\cmidrule(lr){{2-3}} \\cmidrule(lr){{4-5}} \\cmidrule(lr){{6-7}}
        & \\textbf{{Throughp. [FPS]}} & \\textbf{{Lat. [ms]}} & \\textbf{{Throughp. [FPS]}} & \\textbf{{Lat. [ms]}} & \\textbf{{Throughp. [FPS]}} & \\textbf{{Lat. [ms]}} & \\\\
        \\midrule
{tabela_gpu_linhas}
        \\bottomrule
    \\end{{tabular}}%
    }}
    \\vspace{{1.5mm}}
    \\parbox{{\\textwidth}}{{\\footnotesize \\textit{{Note:}} Single-precision floating-point (FP32) trials executed under native PyTorch with CUDA using $256\\text{{--}}512$ synthetic frames according to batch multiple ($300, 296, 288, 256, 512$). Rows marked \\textit{{Failure (RuntimeError)}} reflect the exact status logged in the throughput CSV (without preserved exception trace; CNNs ran stably up to $B=512$). Power ($\\approx 350\\text{{--}}450\\,\\text{{W}}$) and peak efficiency ($\\approx 2.71\\,\\text{{FPS/W}}$ at $B=8$) are nominal workstation TDP estimates (NVML telemetry failed with \\texttt{{version mismatch}}).}}
\\end{{table*}}
"""
    else:
        texto = f"""{audit_tab59}
\\begin{{table*}}[tbp]
    \\centering
    \\small
    \\setlength{{\\tabcolsep}}{{5.5pt}}
    \\caption[Escalabilidade de lote, vazão e eficiência na NPU Hailo-8L]{{Escalabilidade de lote (\\textit{{Batching}}), vazão, regime térmico e eficiência energética na NPU Hailo-8L ($B \\in [1, 120]$).}}
    \\label{{tab:stress_batch_npu}}
    \\resizebox{{\\textwidth}}{{!}}{{%
    \\begin{{tabular}}{{c r r c c r r l}}
        \\toprule
        \\shortstack{{\\textbf{{Tamanho}}\\\\\\textbf{{do Lote ($B$)}}}} & 
        \\shortstack{{\\textbf{{Vazão}}\\\\\\textbf{{[FPS]}}}} & 
        \\shortstack{{\\textbf{{Latência}}\\\\\\textbf{{[ms/qd]}}}} & 
        \\shortstack{{\\textbf{{Temp. NPU}}\\\\\\textbf{{[$^\\circ$C]}}}} & 
        \\shortstack{{\\textbf{{Temp. SoC}}\\\\\\textbf{{[$^\\circ$C]}}}} & 
        \\shortstack{{\\textbf{{Potência}}\\\\\\textbf{{[W]}}}} & 
        \\shortstack{{\\textbf{{Eficiência}}\\\\\\textbf{{[FPS/W]}}}} & 
        \\textbf{{Regime Operacional / Diagnóstico}} \\\\
        \\midrule
{tabela_npu_linhas}
        \\bottomrule
    \\end{{tabular}}%
    }}
    \\vspace{{1.5mm}}
    \\parbox{{\\textwidth}}{{\\footnotesize \\textit{{Nota:}} Ensaios conduzidos no Raspberry Pi 5 (16\\,GB LPDDR4X) acoplado ao Raspberry Pi M.2 HAT+ (Hailo-8L M.2 2242) sob temperatura ambiente controlada. As temperaturas da NPU e do SoC Broadcom BCM2712 e a potência PMIC DA9091 foram coletadas por telemetria contínua ($2{{,}}83\\text{{--}}3{{,}}80\\,\\text{{W}}$ em rajadas curtas do Custom; $2{{,}}11\\text{{--}}3{{,}}50\\,\\text{{W}}$ em estresse contínuo de $600\\,\\text{{s}}$ no Custom e $2{{,}}14\\text{{--}}2{{,}}71\\,\\text{{W}}$ no Standard em $600\\,\\text{{s}}$, evitando confundir com $3{{,}}07\\,\\text{{W}}$ da rajada curta $B=8$), atestando ausência total de \\textit{{thermal throttling}}.}}
\\end{{table*}}




{audit_tab510_gpu}
\\begin{{table*}}[tbp]
    \\centering
    \\small
    \\setlength{{\\tabcolsep}}{{5.0pt}}
    \\caption[Escalabilidade de lote, vazão e limites de VRAM na GPU RTX 5090]{{Escalabilidade de lote (\\textit{{Batching}}), vazão e limites de memória VRAM na GPU NVIDIA RTX 5090 ($B \\in [1, 1024]$, FP32).}}
    \\label{{tab:stress_batch_gpu}}
    \\resizebox{{\\textwidth}}{{!}}{{%
    \\begin{{tabular}}{{c r r r r r r l}}
        \\toprule
        \\multirow{{2}}{{*}}{{\\shortstack{{\\textbf{{Lote}}\\\\\\textbf{{($B$)}}}}}} & 
        \\multicolumn{{2}}{{c}}{{\\textbf{{YOLO26-Custom (FP32)}}}} & 
        \\multicolumn{{2}}{{c}}{{\\textbf{{YOLO26n Standard (FP32)}}}} & 
        \\multicolumn{{2}}{{c}}{{\\textbf{{RT-DETR-l (FP32)}}}} & 
        \\multirow{{2}}{{*}}{{\\textbf{{Diagnóstico de Memória / Regime de Carga}}}} \\\\
        \\cmidrule(lr){{2-3}} \\cmidrule(lr){{4-5}} \\cmidrule(lr){{6-7}}
        & \\textbf{{Vazão [FPS]}} & \\textbf{{Lat. [ms]}} & \\textbf{{Vazão [FPS]}} & \\textbf{{Lat. [ms]}} & \\textbf{{Vazão [FPS]}} & \\textbf{{Lat. [ms]}} & \\\\
        \\midrule
{tabela_gpu_linhas}
        \\bottomrule
    \\end{{tabular}}%
    }}
    \\vspace{{1.5mm}}
    \\parbox{{\\textwidth}}{{\\footnotesize \\textit{{Nota:}} Ensaios em ponto flutuante de precisão simples (FP32) executados sob PyTorch nativo com CUDA sobre $256\\text{{--}}512$ quadros conforme o múltiplo do lote ($300, 296, 288, 256, 512$). As linhas marcadas como \\textit{{Falha (RuntimeError)}} refletem o status exato gravado no CSV de throughput (sem log preservado da exceção; as CNNs executaram estavelmente até $B=512$). A faixa de potência ($\\approx 350\\text{{--}}450\\,\\text{{W}}$) e eficiência máxima ($\\approx 2{{,}}71\\,\\text{{FPS/W}}$ em $B=8$) constituem estimativas nominais de TDP da workstation (coleta NVML falhou por \\texttt{{version mismatch}}).}}
\\end{{table*}}
"""
    return texto


# ==============================================================================
# GERAÇÃO DA TABELA 5.10 (SÍNTESE TRANSVERSAL DE ENGENHARIA)
# ==============================================================================
def gerar_tabela_5_10_markdown(gpu_data=None, npu_tp_data=None, lang: str = "pt") -> str:
    """Gera a Tabela 5.10 em Markdown interpolando medições reais de GPU e NPU com metadados técnicos."""
    is_en = comum.resolver_idioma(lang) == "en"
    vazao_b1_gpu = gpu_data["yolo26n_custom"][1]["fps"] if gpu_data else 579.89
    lat_b1_gpu = gpu_data["yolo26n_custom"][1]["latencia_frame_ms"] if gpu_data else 1.72
    vazao_knee_gpu = gpu_data["yolo26n_custom"][8]["fps"] if gpu_data else 1216.93

    vazao_b1_npu = npu_tp_data["custom"][1]["fps"] if npu_tp_data else 206.61
    lat_b1_npu = npu_tp_data["custom"][1]["latencia_frame_ms"] if npu_tp_data else 4.84
    vazao_max_npu = npu_tp_data["custom"][90]["fps"] if npu_tp_data else 479.58

    pot_min_npu = min(d["potencia_media_w"] for d in npu_tp_data["custom"].values()) if npu_tp_data else 2.83
    pot_max_npu = max(d["potencia_media_w"] for d in npu_tp_data["custom"].values()) if npu_tp_data else 3.50
    eff_b1_npu = npu_tp_data["custom"][1]["fps_por_watt"] if npu_tp_data else 72.86
    eff_max_npu = npu_tp_data["custom"][90]["fps_por_watt"] if npu_tp_data else 169.62
    fj_min_npu = min(d["frames_por_joule"] for d in npu_tp_data["custom"].values()) if npu_tp_data else 125.51
    fj_max_npu = max(d["frames_por_joule"] for d in npu_tp_data["custom"].values()) if npu_tp_data else 308.04
    temp_min_npu = min(d["npu_temp_media"] for d in npu_tp_data["custom"].values()) if npu_tp_data else 40.1
    temp_max_npu = max(d["npu_temp_max"] for d in npu_tp_data["custom"].values()) if npu_tp_data else 53.0

    razao_pot = 350.0 / pot_min_npu
    razao_eff = eff_max_npu / 2.71
    razao_lote = vazao_knee_gpu / vazao_max_npu

    csv_gpu_mot = comum.TESTES_GPU_DIR / "resultado_consolidado_bateria.csv"
    csv_npu_mot = comum.TESTES_RASPBERRY_DIR / "resultado_consolidado_bateria_hef.csv"
    fps_online_gpu, fps_pipe_gpu = 242.94, 269.17
    fps_online_npu, fps_pipe_npu = 173.01, 216.70

    if csv_gpu_mot.exists():
        mot_gpu = comum.carregar_mota_consolidado(csv_gpu_mot, mes="dezembro", fps="120FPS", classe="TODAS")
        if "yolo26n_custom" in mot_gpu:
            fps_online_gpu = mot_gpu["yolo26n_custom"]["fps_online_tracking"]
            fps_pipe_gpu = mot_gpu["yolo26n_custom"]["fps_pipelined_estimado"]

    if csv_npu_mot.exists():
        mot_npu = comum.carregar_mota_consolidado(csv_npu_mot, mes="dezembro", fps="120FPS", classe="TODAS")
        if "yolo26n_custom" in mot_npu:
            fps_online_npu = mot_npu["yolo26n_custom"]["fps_online_tracking"]
            fps_pipe_npu = mot_npu["yolo26n_custom"]["fps_pipelined_estimado"]

    audit_title = (
        "Table 5.10: Cross-Cutting Engineering Synthesis — Benchtop Workstation vs. Edge Node"
        if is_en
        else "Tabela 5.10: Síntese Transversal de Engenharia — Workstation de Bancada vs. Nó de Borda"
    )
    audit_tab510_md = comum.gerar_bloco_auditoria("5.7", audit_title, FONTES_SUBSECAO_5_7, tipo="markdown", lang=lang)

    if is_en:
        template_md = audit_tab510_md + "\n\n" + """# Table 5.10: Cross-Cutting Engineering Synthesis — Benchtop Workstation vs. Edge Node

Architectural, energy, cost, and operational comparison between the two extremes of the deployment spectrum.

| Evaluated Axis / Dimension | Benchtop Workstation (Reference GPU) | Embedded Edge Node (Proposed NPU) | Advantage / Practical Impact |
| :--- | :--- | :--- | :--- |
| **Acceleration Device** | NVIDIA GeForce RTX 5090 (32 GB GDDR7) | Hailo-8L M.2 HAT (13 TOPS, INT8 Silicon) | Edge: Compact and dedicated |
| **Host Processor** | AMD Ryzen 9 7900X (12C / 24T @ 4.7 GHz) | Broadcom BCM2712 ARM Cortex-A76 (4C @ 2.4 GHz) | Edge: Low thermal dissipation and passive |
| **Numerical Precision** | Native FP32 Floating Point | INT8 Integer (DFC Post-Training Quantization) | GPU: Zero quantization loss |
| **Network Complexity** | YOLO26-Custom (1.9G) or RT-DETR-l (110G) | YOLO26-Custom ($P_3$-Only, 1.9G, Single-Context) | Edge: Optimized for SRAM |
| **Streaming Throughput ($B=1$, FPS)** | @VAZAO_B1_GPU@ FPS (@LAT_B1_GPU@ ms/frame) | @VAZAO_B1_NPU@ FPS (@LAT_B1_NPU@ ms/frame) | Both exceed 120 FPS in real time |
| **Peak Batch Throughput (FPS)** | @VAZAO_KNEE_GPU@ FPS ($B=8$, GPU saturated) | @VAZAO_MAX_NPU@ FPS ($B=90$, NPU saturated) | GPU: @RAZAO_LOTE@× faster in offline processing |
| **Real Online Throughput (120 FPS)**| @VAZAO_ONLINE_GPU@ FPS online (@VAZAO_PIPE_GPU@ FPS pipelined) | @VAZAO_ONLINE_NPU@ FPS online (@VAZAO_PIPE_NPU@ FPS pipelined) | Functional parity at the hive entrance (>120 FPS) |
| **Measured / Nominal Power (W)** | $\\approx 350.0 - 450.0\\text{ W}$ (Nominal Workstation TDP Est.) | $\\mathbf{@POT_MIN_NPU@ - @POT_MAX_NPU@\\text{ W}}$ (PMIC DA9091 bursts; $2.11 - 3.50\\text{ W}$ in 600 s) | **Edge reduces power draw by $\\approx @RAZAO_POT@\\times$** |
| **Energy Efficiency (FPS/W)** | $\\approx 2.71\\text{ FPS/Watt}$ ($B=8$, Nominal TDP Est.) | $\\mathbf{@EFF_MAX_NPU@\\text{ FPS/Watt}}$ ($B=90$) / @EFF_B1_NPU@ FPS/W ($B=1$) | **Edge outperforms GPU by up to @RAZAO_EFF@$\\times$** |
| **Efficiency in Frames / Joule**  | $\\approx 2.7\\text{ frames/Joule}$ (Nominal TDP Est.) | $\\mathbf{@FJ_MIN_NPU@ - @FJ_MAX_NPU@\\text{ frames/Joule}}$ | Lower carbon footprint and battery autonomy |
| **Thermal Regime & Cooling** | Liquid cooler (360mm AIO), $65 - 75\\,^\\circ\\text{C}$ | Passive heatsink + quiet fan (@TEMP_MIN_NPU@ - @TEMP_MAX_NPU@\\,^\\circ\\text{C}) | Edge: Fully safe inside sealed ABS enclosure |
| **Stationary Battery Autonomy** | Unfeasible in field (requires continuous AC power) | **$\\ge 48\\text{ hours}$** continuous (12V 45Ah, $12.22 \\to 11.88\\text{ V}$ manual terminal check, acq. subsystem) | Edge: Off-grid feasibility at the meliponary |
| **Estimated Acquisition Cost** | $\\approx \\text{BRL } 25,000 - 32,000$ (Full Workstation) | $\\approx \\text{BRL } 1,200 - 1,600$ (RPi 5 + Hailo-8L Kit) | **Edge is $\\approx 20\\times$ more affordable** |
| **Preferred Scenario** | Training, Forensic Research, and Heavy Auditing | 24/7 Continuous Biological Monitoring at Hive Entrance | Infrastructure complementarity |
"""
    else:
        template_md = audit_tab510_md + "\n\n" + """# Tabela 5.10: Síntese Transversal de Engenharia — Workstation de Bancada vs. Nó de Borda

Comparativo arquitetural, energético, financeiro e operacional entre os dois extremos do espectro de implantação.

| Eixo / Dimensão Avaliada | Workstation de Bancada (GPU Referência) | Nó Embarcado de Borda (NPU Proposta) | Vantagem / Impacto Prático |
| :--- | :--- | :--- | :--- |
| **Dispositivo de Aceleração** | NVIDIA GeForce RTX 5090 (32 GB GDDR7) | Hailo-8L M.2 HAT (13 TOPS, Silício INT8) | Borda: Compacto e dedicado |
| **Processador Hospedeiro (Host)** | AMD Ryzen 9 7900X (12C / 24T @ 4.7 GHz) | Broadcom BCM2712 ARM Cortex-A76 (4C @ 2.4 GHz) | Borda: Baixo aquecimento e passivo |
| **Precisão Numérica** | Ponto Flutuante FP32 nativo | Inteiro INT8 (Quantização Pós-Treino DFC) | GPU: Sem perda de precisão |
| **Complexidade da Rede** | YOLO26-Custom (1.9G) ou RT-DETR-l (110G) | YOLO26-Custom ($P_3$-Only, 1.9G, Contexto Único) | Borda: Otimizado para SRAM |
| **Vazão Streaming ($B=1$, FPS)** | @VAZAO_B1_GPU@ FPS (@LAT_B1_GPU@ ms/quadro) | @VAZAO_B1_NPU@ FPS (@LAT_B1_NPU@ ms/quadro) | Ambos superam 120 FPS em tempo real |
| **Vazão Máxima em Lote (FPS)** | @VAZAO_KNEE_GPU@ FPS ($B=8$, GPU saturada) | @VAZAO_MAX_NPU@ FPS ($B=90$, NPU saturada) | GPU: @RAZAO_LOTE@× mais rápida em processamento offline |
| **Vazão Real Online (120 FPS)**| @VAZAO_ONLINE_GPU@ FPS online (@VAZAO_PIPE_GPU@ FPS pipelined) | @VAZAO_ONLINE_NPU@ FPS online (@VAZAO_PIPE_NPU@ FPS pipelined) | Paridade funcional no alvado (>120 FPS) |
| **Potência Elétrica / Nominal (W)** | $\\approx 350{,}0 - 450{,}0\\text{ W}$ (Est. TDP Nominal Bancada) | $\\mathbf{@POT_MIN_NPU@ - @POT_MAX_NPU@\\text{ W}}$ (Rajadas PMIC DA9091; $2{,}11 - 3{,}50\\text{ W}$ em 600 s) | **Borda reduz consumo em $\\approx @RAZAO_POT@\\times$** |
| **Eficiência Energética (FPS/W)** | $\\approx 2{,}71\\text{ FPS/Watt}$ ($B=8$, Est. TDP Nominal) | $\\mathbf{@EFF_MAX_NPU@\\text{ FPS/Watt}}$ ($B=90$) / @EFF_B1_NPU@ FPS/W ($B=1$) | **Borda supera GPU em até @RAZAO_EFF@$\\times$** |
| **Eficiência em Frames / Joule**  | $\\approx 2{,}7\\text{ frames/Joule}$ (Est. TDP Nominal) | $\\mathbf{@FJ_MIN_NPU@ - @FJ_MAX_NPU@\\text{ frames/Joule}}$ | Menor pegada ecológica e autonomia em bateria |
| **Regime Térmico e Exaustão** | Cooler a líquido (AIO 360mm), $65 - 75\\,^\\circ\\text{C}$ | Dissipador passivo + ventoinha silenciosa (@TEMP_MIN_NPU@ - @TEMP_MAX_NPU@\\,^\\circ\\text{C}) | Borda: Totalmente seguro em gabinete ABS selado |
| **Autonomia em Bateria Estacionária** | Inviável em campo (requer gerador AC contínuo) | **$\\ge 48\\text{ horas}$** contínuas (Bat. 12V 45Ah, $12{,}22 \\to 11{,}88\\text{ V}$ aferição manual nos terminais, subsis. aquisição) | Borda: Viabilidade off-grid no meliponário |
| **Custo de Aquisição Estimado** | $\\approx \\text{R\\$ } 25.000 - 32.000$ (Workstation completa) | $\\approx \\text{R\\$ } 1.200 - 1.600$ (Kit RPi 5 + Hailo-8L) | **Borda é $\\approx 20\\times$ mais acessível** |
| **Cenário Preferencial** | Treinamento, Pesquisa Forense e Auditoria Pesada | Monitoramento Biológico Contínuo 24/7 no Alvado | Complementaridade de infraestrutura |
"""

    replacements_md = {
        "@VAZAO_B1_GPU@": f"{vazao_b1_gpu:.2f}",
        "@LAT_B1_GPU@": f"{lat_b1_gpu:.2f}",
        "@VAZAO_KNEE_GPU@": f"{vazao_knee_gpu:,.2f}",
        "@VAZAO_B1_NPU@": f"{vazao_b1_npu:.2f}",
        "@LAT_B1_NPU@": f"{lat_b1_npu:.2f}",
        "@VAZAO_MAX_NPU@": f"{vazao_max_npu:.2f}",
        "@RAZAO_LOTE@": f"{razao_lote:.1f}",
        "@VAZAO_ONLINE_GPU@": f"{fps_online_gpu:.2f}",
        "@VAZAO_PIPE_GPU@": f"{fps_pipe_gpu:.2f}",
        "@VAZAO_ONLINE_NPU@": f"{fps_online_npu:.2f}",
        "@VAZAO_PIPE_NPU@": f"{fps_pipe_npu:.2f}",
        "@POT_MIN_NPU@": f"{pot_min_npu:.2f}",
        "@POT_MAX_NPU@": f"{pot_max_npu:.2f}",
        "@RAZAO_POT@": f"{razao_pot:.0f}",
        "@EFF_MAX_NPU@": f"{eff_max_npu:.2f}",
        "@EFF_B1_NPU@": f"{eff_b1_npu:.2f}",
        "@RAZAO_EFF@": f"{razao_eff:.1f}",
        "@FJ_MIN_NPU@": f"{fj_min_npu:.2f}",
        "@FJ_MAX_NPU@": f"{fj_max_npu:.2f}",
        "@TEMP_MIN_NPU@": f"{temp_min_npu:.1f}",
        "@TEMP_MAX_NPU@": f"{temp_max_npu:.1f}",
    }
    texto = template_md
    for k, v in replacements_md.items():
        texto = texto.replace(k, v)
    return texto


def gerar_tabela_5_10_latex(gpu_data=None, npu_tp_data=None, lang: str = "pt") -> str:
    """Gera a Tabela 5.10 em LaTeX booktabs interpolando medições reais de GPU e NPU com metadados técnicos."""
    is_en = comum.resolver_idioma(lang) == "en"
    vazao_b1_gpu = gpu_data["yolo26n_custom"][1]["fps"] if gpu_data else 579.89
    lat_b1_gpu = gpu_data["yolo26n_custom"][1]["latencia_frame_ms"] if gpu_data else 1.72
    vazao_knee_gpu = gpu_data["yolo26n_custom"][8]["fps"] if gpu_data else 1216.93

    vazao_b1_npu = npu_tp_data["custom"][1]["fps"] if npu_tp_data else 206.61
    lat_b1_npu = npu_tp_data["custom"][1]["latencia_frame_ms"] if npu_tp_data else 4.84
    vazao_max_npu = npu_tp_data["custom"][90]["fps"] if npu_tp_data else 479.58

    razao_lote = vazao_knee_gpu / vazao_max_npu
    csv_gpu_mot = comum.TESTES_GPU_DIR / "resultado_consolidado_bateria.csv"
    csv_npu_mot = comum.TESTES_RASPBERRY_DIR / "resultado_consolidado_bateria_hef.csv"
    fps_online_gpu, fps_pipe_gpu = 242.94, 269.17
    fps_online_npu, fps_pipe_npu = 173.01, 216.70

    if csv_gpu_mot.exists():
        mot_gpu = comum.carregar_mota_consolidado(csv_gpu_mot, mes="dezembro", fps="120FPS", classe="TODAS")
        if "yolo26n_custom" in mot_gpu:
            fps_online_gpu = mot_gpu["yolo26n_custom"]["fps_online_tracking"]
            fps_pipe_gpu = mot_gpu["yolo26n_custom"]["fps_pipelined_estimado"]

    if csv_npu_mot.exists():
        mot_npu = comum.carregar_mota_consolidado(csv_npu_mot, mes="dezembro", fps="120FPS", classe="TODAS")
        if "yolo26n_custom" in mot_npu:
            fps_online_npu = mot_npu["yolo26n_custom"]["fps_online_tracking"]
            fps_pipe_npu = mot_npu["yolo26n_custom"]["fps_pipelined_estimado"]

    audit_title = (
        "Table 5.10: Cross-Cutting Engineering Synthesis — Workstation vs. Edge"
        if is_en
        else "Tabela 5.10: Síntese Transversal de Engenharia — Workstation vs. Borda"
    )
    audit_tab510 = comum.gerar_bloco_auditoria("5.7", audit_title, FONTES_SUBSECAO_5_7, tipo="latex", lang=lang)

    if is_en:
        template_tex = audit_tab510 + "\n" + r"""% Requer no preâmbulo: \usepackage{array,booktabs}
\begin{table*}[tbp]
    \centering
    \small
    \caption[Cross-cutting synthesis between GPU Workstation and Edge NPU]{Cross-cutting engineering synthesis between the benchtop workstation (Workstation GPU) and the embedded edge node (NPU).}
    \label{tab:comparativo_transversal_borda_gpu}
    \resizebox{\textwidth}{!}{%
    \begin{tabular}{
        >{\raggedright\arraybackslash}p{3.8cm} 
        >{\raggedright\arraybackslash}p{4.7cm} 
        >{\raggedright\arraybackslash}p{4.9cm} 
        >{\raggedright\arraybackslash}p{4.2cm}
    }
        \toprule
        \textbf{Dimension / Axis} & \multicolumn{1}{c}{\textbf{Workstation (RTX 5090 GPU)}} & \multicolumn{1}{c}{\textbf{Edge Node (Hailo-8L NPU)}} & \multicolumn{1}{c}{\textbf{Practical Impact / Comparison}} \\
        \midrule
        \multicolumn{4}{l}{\textit{\textbf{1. Hardware and Model Architecture}}} \\
        \addlinespace[2pt]
        Accelerator / Host & RTX 5090 (32\,GB) + Ryzen 9 7900X & Hailo-8L (13\,TOPS) + RPi 5 (BCM2712) & Low-dissipation embedded silicon \\
        Precision / Topology & FP32 / YOLO26-Custom or RT-DETR-l & INT8 / YOLO26-Custom ($P_3$-Only, 1 Ctx) & Single-context compilation without DDR spill \\
        \midrule
        \multicolumn{4}{l}{\textit{\textbf{2. Inference Performance and Throughput}}} \\
        \addlinespace[2pt]
        Unit Throughput ($B=1$) & @VAZAO_B1_GPU@\text{ FPS} (@LAT_B1_GPU@\text{ ms}) & @VAZAO_B1_NPU@\text{ FPS} (@LAT_B1_NPU@\text{ ms}) & Both exceed native $120\text{ FPS}$ \\
        Peak Batch Throughput & @VAZAO_KNEE_GPU@\text{ FPS} ($B=8$) & @VAZAO_MAX_NPU@\text{ FPS} ($B=90$) & GPU @RAZAO_LOTE@$\times$ faster in batch mode \\
        End-to-End Throughput (MOT) & @VAZAO_ONLINE_GPU_TEX@\text{ FPS} (GPU Pipeline) & @VAZAO_ONLINE_NPU_TEX@\text{ FPS} (NPU+CPU Pipeline) & Real-time operation ($> 120\text{ FPS}$) \\
        \midrule
        \multicolumn{4}{l}{\textit{\textbf{3. Energy Efficiency and Thermal Regime}}} \\
        \addlinespace[2pt]
        Power / Efficiency & $\approx 350\text{--}450\,\text{W}$ / $2.71\,\text{FPS/W}$ (TDP Est.) & $2.83\text{--}3.80\,\text{W}$ / $169.6\,\text{FPS/W}$ ($2.11\text{--}3.50\,\text{W}$ 600\,s) & $\approx 124\times$ lower power ($62.6\times$ eff.) \\
        Density / Thermal & $\approx 2.7\,\text{frames/J}$ (TDP Est.) / $65\text{--}75\,^\circ\text{C}$ & $72.9\text{--}169.6\,\text{frames/J}$ / $39.9\text{--}41.9\,^\circ\text{C}$ ($53.0\,^\circ\text{C}$ 600\,s max) & Thermal margin $\ge 27.0\,^\circ\text{C}$ below limit \\
        \midrule
        \multicolumn{4}{l}{\textit{\textbf{4. Deployment Feasibility and Cost}}} \\
        \addlinespace[2pt]
        Autonomy / Cost & AC Grid / $\approx \text{BRL } 25,000\text{--}32,000$ & $\ge 48\text{ h}$ ($12.22\to 11.88\,\text{V}$ manual check) / $\approx \text{BRL } 1,200\text{--}1,600$ & Autonomous operation $\approx 20\times$ more affordable \\
        \bottomrule
    \end{tabular}%
    }
    \vspace{1mm}
    \parbox{\textwidth}{\footnotesize \textit{Note:} GPU power ($350\text{--}450\text{ W}$), efficiency ($2.71\text{ FPS/W}$), and efficiency ratio ($62.6\times$) are nominal workstation TDP estimates under full load (NVML collection failed with \texttt{version mismatch}). On the Hailo-8L NPU, power ($2.83\text{--}3.80\text{ W}$ bursts; $2.11\text{--}3.50\text{ W}$ continuous $600\text{ s}$) and efficiency were measured via PMIC DA9091 telemetry. Field autonomy ($\ge 48\text{ h}$) reflects manual voltage measurement at the $12\text{ V}$ battery terminals (acquisition subsystem).}
\end{table*}
"""
    else:
        template_tex = audit_tab510 + "\n" + r"""% Requer no preâmbulo: \usepackage{array,booktabs}
\begin{table*}[tbp]
    \centering
    \small
    \caption[Síntese transversal entre a Workstation GPU e a NPU de borda]{Síntese transversal de engenharia entre a estação de trabalho (Workstation GPU) e o nó embarcado de borda (NPU).}
    \label{tab:comparativo_transversal_borda_gpu}
    \resizebox{\textwidth}{!}{%
    \begin{tabular}{
        >{\raggedright\arraybackslash}p{3.8cm} 
        >{\raggedright\arraybackslash}p{4.7cm} 
        >{\raggedright\arraybackslash}p{4.9cm} 
        >{\raggedright\arraybackslash}p{4.2cm}
    }
        \toprule
        \textbf{Dimensão / Eixo} & \multicolumn{1}{c}{\textbf{Workstation (GPU RTX 5090)}} & \multicolumn{1}{c}{\textbf{Nó de Borda (NPU Hailo-8L)}} & \multicolumn{1}{c}{\textbf{Impacto Prático / Comparativo}} \\
        \midrule
        \multicolumn{4}{l}{\textit{\textbf{1. Arquitetura de Hardware e Modelo}}} \\
        \addlinespace[2pt]
        Acelerador / Host & RTX 5090 (32\,GB) + Ryzen 9 7900X & Hailo-8L (13\,TOPS) + RPi 5 (BCM2712) & Silício embarcado de baixa dissipação \\
        Precisão / Topologia & FP32 / YOLO26-Custom ou RT-DETR-l & INT8 / YOLO26-Custom ($P_3$-Only, 1 Ctx) & Compilação em contexto único sem DDR \\
        \midrule
        \multicolumn{4}{l}{\textit{\textbf{2. Desempenho e Vazão de Inferência}}} \\
        \addlinespace[2pt]
        Vazão Unitária ($B=1$) & @VAZAO_B1_GPU@\text{ FPS} (@LAT_B1_GPU@\text{ ms}) & @VAZAO_B1_NPU@\text{ FPS} (@LAT_B1_NPU@\text{ ms}) & Ambos superam $120\text{ FPS}$ nativos \\
        Vazão Máxima em Lote & @VAZAO_KNEE_GPU@\text{ FPS} ($B=8$) & @VAZAO_MAX_NPU@\text{ FPS} ($B=90$) & GPU @RAZAO_LOTE@$\times$ mais rápida em lote \\
        Vazão Ponta a Ponta (MOT) & @VAZAO_ONLINE_GPU_TEX@\text{ FPS} (Pipeline GPU) & @VAZAO_ONLINE_NPU_TEX@\text{ FPS} (Pipeline NPU+CPU) & Operação em tempo real ($> 120\text{ FPS}$) \\
        \midrule
        \multicolumn{4}{l}{\textit{\textbf{3. Eficiência Energética e Regime Térmico}}} \\
        \addlinespace[2pt]
        Potência / Eficiência & $\approx 350\text{--}450\,\text{W}$ / $2{,}71\,\text{FPS/W}$ (Est. TDP) & $2{,}83\text{--}3{,}80\,\text{W}$ / $169{,}6\,\text{FPS/W}$ ($2{,}11\text{--}3{,}50\,\text{W}$ 600\,s) & Redução de $\approx 124\times$ no consumo ($62{,}6\times$ efic.) \\
        Densidade / Térmica & $\approx 2{,}7\,\text{quadros/J}$ (Est. TDP) / $65\text{--}75\,^\circ\text{C}$ & $72{,}9\text{--}169{,}6\,\text{quadros/J}$ / $39{,}9\text{--}41{,}9\,^\circ\text{C}$ ($53{,}0\,^\circ\text{C}$ máx. 600\,s) & Margem térmica $\ge 27{,}0\,^\circ\text{C}$ abaixo do limite \\
        \midrule
        \multicolumn{4}{l}{\textit{\textbf{4. Viabilidade de Implantação e Custo}}} \\
        \addlinespace[2pt]
        Autonomia / Custo & Rede AC / $\approx \text{R\$ } 25.000\text{--}32.000$ & $\ge 48\text{ h}$ ($12{,}22\to 11{,}88\,\text{V}$ aferição manual) / $\approx \text{R\$ } 1.200\text{--}1.600$ & Operação autônoma $\approx 20\times$ mais acessível \\
        \bottomrule
    \end{tabular}%
    }
    \vspace{1mm}
    \parbox{\textwidth}{\footnotesize \textit{Nota:} A potência da estação GPU ($350\text{--}450\text{ W}$), a eficiência ($2{,}71\text{ FPS/W}$) e o fator de ganho ($62{,}6\times$) constituem estimativas nominais de TDP sob carga plena (a coleta NVML falhou com \texttt{version mismatch}). Na NPU Hailo-8L, potência ($2{,}83\text{--}3{,}80\text{ W}$ em rajadas; $2{,}11\text{--}3{,}50\text{ W}$ em estresse contínuo de $600\text{ s}$) e eficiência foram medidas via telemetria PMIC DA9091. A autonomia em campo ($\ge 48\text{ h}$) refere-se à aferição manual de tensão nos terminais da bateria $12\text{ V}$ (subsistema de aquisição).}
\end{table*}
"""

    vazao_b1_gpu_tex = comum.fmt_num(vazao_b1_gpu, 1, lang=lang, math_tex=True)
    lat_b1_gpu_tex = comum.fmt_num(lat_b1_gpu, 2, lang=lang, math_tex=True)
    vazao_knee_gpu_tex = comum.fmt_float_thousands(vazao_knee_gpu, 1, lang=lang, math_tex=True)

    vazao_b1_npu_tex = comum.fmt_num(vazao_b1_npu, 1, lang=lang, math_tex=True)
    lat_b1_npu_tex = comum.fmt_num(lat_b1_npu, 2, lang=lang, math_tex=True)
    vazao_max_npu_tex = comum.fmt_num(vazao_max_npu, 1, lang=lang, math_tex=True)

    razao_lote_tex = comum.fmt_num(razao_lote, 1, lang=lang, math_tex=True)

    replacements_tex = {
        "@VAZAO_B1_GPU@": f"${vazao_b1_gpu_tex}$",
        "@LAT_B1_GPU@": f"${lat_b1_gpu_tex}$",
        "@VAZAO_KNEE_GPU@": f"${vazao_knee_gpu_tex}$",
        "@VAZAO_B1_NPU@": f"${vazao_b1_npu_tex}$",
        "@LAT_B1_NPU@": f"${lat_b1_npu_tex}$",
        "@VAZAO_MAX_NPU@": f"${vazao_max_npu_tex}$",
        "@RAZAO_LOTE@": razao_lote_tex,
        "@VAZAO_ONLINE_GPU_TEX@": f"${comum.fmt_num(fps_online_gpu, 1, lang=lang, math_tex=True)}$",
        "@VAZAO_ONLINE_NPU_TEX@": f"${comum.fmt_num(fps_online_npu, 1, lang=lang, math_tex=True)}$",
    }
    texto = template_tex
    for k, v in replacements_tex.items():
        texto = texto.replace(k, v)
    return texto


def gerar_figura_5_7_tikz(gpu_data, npu_tp_data, npu_term_data, lang: str = "pt", layout: str = "2x1") -> str:
    """
    Gera a Figura 5.7 em TikZ puro com dois painéis:
    (a) Curvas de Escalabilidade de Throughput (GPU e NPU);
    (b) Eficiência Energética e Temperatura (estresse contínuo 10 min) na NPU Hailo-8L.
    layout: '2x1' (empilhados, 2 linhas x 1 coluna) ou '1x2' (lado a lado, 1 linha x 2 colunas).
    """
    if layout not in ("2x1", "1x2"):
        raise ValueError(f"Layout inválido: '{layout}'. Use '2x1' ou '1x2'.")
    is_en = comum.resolver_idioma(lang) == "en"
    shift_b = "(0,-8.85)" if layout == "2x1" else "(10.9,0)"
    label_fig = "fig:escalabilidade_lote_energia" if layout == "2x1" else "fig:escalabilidade_lote_energia_1x2"

    def x_a(b):
        return (math.log2(b) / 9.0) * 6.0

    def y_a(fps):
        return (fps / 1400.0) * 4.5

    # 1. Custom GPU
    cust_gpu_batches = [b for b in sorted(gpu_data["yolo26n_custom"].keys()) if b <= 512 and gpu_data["yolo26n_custom"][b]["status"] == "OK"]
    pts_cust_gpu = " -- ".join([f"({x_a(b):.2f}, {y_a(gpu_data['yolo26n_custom'][b]['fps']):.2f})" for b in cust_gpu_batches])
    fill_cust_gpu = ", ".join([f"{x_a(b):.2f}/{y_a(gpu_data['yolo26n_custom'][b]['fps']):.2f}" for b in cust_gpu_batches])

    # 2. Standard GPU
    std_gpu_batches = [b for b in sorted(gpu_data["yolo26n_standard"].keys()) if b <= 512 and gpu_data["yolo26n_standard"][b]["status"] == "OK"]
    pts_std_gpu = " -- ".join([f"({x_a(b):.2f}, {y_a(gpu_data['yolo26n_standard'][b]['fps']):.2f})" for b in std_gpu_batches])
    fill_std_gpu = ", ".join([f"{x_a(b):.2f}/{y_a(gpu_data['yolo26n_standard'][b]['fps']):.2f}" for b in std_gpu_batches])

    # 3. RT-DETR-l GPU
    rt_gpu_batches = [b for b in sorted(gpu_data["rtdetr_l"].keys()) if gpu_data["rtdetr_l"][b]["status"] == "OK"]
    pts_rt_gpu = " -- ".join([f"({x_a(b):.2f}, {y_a(gpu_data['rtdetr_l'][b]['fps']):.2f})" for b in rt_gpu_batches])
    fill_rt_gpu = ", ".join([f"{x_a(b):.2f}/{y_a(gpu_data['rtdetr_l'][b]['fps']):.2f}" for b in rt_gpu_batches])

    # 4. Custom NPU
    npu_batches = sorted(npu_tp_data["custom"].keys())
    pts_cust_npu = " -- ".join([f"({x_a(b):.2f}, {y_a(npu_tp_data['custom'][b]['fps']):.2f})" for b in npu_batches])
    fill_cust_npu = ", ".join([f"{x_a(b):.2f}/{y_a(npu_tp_data['custom'][b]['fps']):.2f}" for b in npu_batches])

    # 5. Standard NPU
    pts_std_npu = " -- ".join([f"({x_a(b):.2f}, {y_a(npu_tp_data['standard'][b]['fps']):.2f})" for b in npu_batches])
    fill_std_npu = ", ".join([f"{x_a(b):.2f}/{y_a(npu_tp_data['standard'][b]['fps']):.2f}" for b in npu_batches])

    # Mapeamento Painel (b)
    x_b_map = {b: (i / (len(npu_batches) - 1)) * 6.0 for i, b in enumerate(npu_batches)}

    def y_eff(val):
        return (val / 200.0) * 4.5

    def y_temp(val):
        return ((val - 30.0) / 55.0) * 4.5

    pts_eff_cust = " -- ".join([f"({x_b_map[b]:.2f}, {y_eff(npu_tp_data['custom'][b]['fps_por_watt']):.2f})" for b in npu_batches])
    fill_eff_cust = ", ".join([f"{x_b_map[b]:.2f}/{y_eff(npu_tp_data['custom'][b]['fps_por_watt']):.2f}" for b in npu_batches])

    pts_eff_std = " -- ".join([f"({x_b_map[b]:.2f}, {y_eff(npu_tp_data['standard'][b]['fps_por_watt']):.2f})" for b in npu_batches])
    fill_eff_std = ", ".join([f"{x_b_map[b]:.2f}/{y_eff(npu_tp_data['standard'][b]['fps_por_watt']):.2f}" for b in npu_batches])

    term_batches = sorted(b for b in npu_term_data["custom"].keys() if b in x_b_map)
    pts_temp_npu = " -- ".join([f"({x_b_map[b]:.2f}, {y_temp(npu_term_data['custom'][b]['npu_temp_max']):.2f})" for b in term_batches])
    fill_temp_npu = ", ".join([f"{x_b_map[b]:.2f}/{y_temp(npu_term_data['custom'][b]['npu_temp_max']):.2f}" for b in term_batches])

    fps_knee_gpu = gpu_data["yolo26n_custom"].get(8, {}).get("fps", 1216.9)
    fps_max_npu = max(npu_tp_data["custom"][b]["fps"] for b in npu_batches)
    eff_max_npu = max(npu_tp_data["custom"][b]["fps_por_watt"] for b in npu_batches)
    knee_gpu_str = comum.fmt_float_thousands(fps_knee_gpu, 0, lang=lang)
    max_npu_str = f"{fps_max_npu:.0f}"
    max_eff_str = comum.fmt_num(eff_max_npu, 1, lang=lang, math_tex=False)

    fps_max_cust_gpu = max(gpu_data["yolo26n_custom"][b]["fps"] for b in cust_gpu_batches)
    fps_max_std_gpu = max(gpu_data["yolo26n_standard"][b]["fps"] for b in std_gpu_batches)
    fps_max_rt_gpu = max(gpu_data["rtdetr_l"][b]["fps"] for b in rt_gpu_batches)
    fps_max_cust_npu = max(npu_tp_data["custom"][b]["fps"] for b in npu_batches)
    fps_max_std_npu = max(npu_tp_data["standard"][b]["fps"] for b in npu_batches)
    razao_custom_std = fps_max_cust_npu / fps_max_std_npu if fps_max_std_npu > 0 else 6.0

    eff_max_std_npu = max(npu_tp_data["standard"][b]["fps_por_watt"] for b in npu_batches)

    temp_min_npu = min(npu_term_data["custom"][b]["npu_temp_max"] for b in term_batches)
    temp_max_npu = max(npu_term_data["custom"][b]["npu_temp_max"] for b in term_batches)
    margem_termica = 80.0 - temp_max_npu

    fps_cust_gpu_str = comum.fmt_float_thousands(fps_max_cust_gpu, 0, lang=lang)
    fps_std_gpu_str = comum.fmt_float_thousands(fps_max_std_gpu, 0, lang=lang)
    fps_rt_gpu_str = comum.fmt_float_thousands(fps_max_rt_gpu, 0, lang=lang)
    fps_cust_npu_str = f"{fps_max_cust_npu:.0f}"
    fps_std_npu_str = f"{fps_max_std_npu:.0f}"
    razao_str = f"{razao_custom_std:.0f}"
    eff_std_npu_str = f"{eff_max_std_npu:.0f}"
    temp_faixa_str = f"{comum.fmt_num(temp_min_npu, 1, lang=lang, math_tex=False)}--{comum.fmt_num(temp_max_npu, 1, lang=lang, math_tex=False)}"
    margem_termica_str = comum.fmt_num(margem_termica, 1, lang=lang, math_tex=True)

    audit_title = (
        "Figure 5.7: Batch Scalability, Saturation, and Energy Efficiency"
        if is_en
        else "Figura 5.7: Escalabilidade de Lote, Saturação e Eficiência Energética"
    )
    audit_fig57 = comum.gerar_bloco_auditoria("5.7", audit_title, FONTES_SUBSECAO_5_7, tipo="latex", lang=lang)

    pa_title = "(a) Inference Throughput" if is_en else "(a) Vazão de Inferência"
    oom_leg = r"RT-DETR-l Fail ($B \ge 256$)" if is_en else r"Falha RT-DETR-l ($B \ge 256$)"
    y_ticks_a = (
        r"{0.00/0, 0.64/200, 1.29/400, 1.93/600, 2.57/800, 3.21/{1,000}, 3.86/{1,200}, 4.50/{1,400}}"
        if is_en
        else r"{0.00/0, 0.64/200, 1.29/400, 1.93/600, 2.57/800, 3.21/1.000, 3.86/1.200, 4.50/1.400}"
    )
    batch_lbl = "Batch Size ($B$)" if is_en else "Tamanho do Lote ($B$)"
    tp_ylabel = "Throughput [FPS]" if is_en else "Vazão [FPS]"
    oom_region_lbl = r"RT-DETR-l Fail\\($B \ge 256$)" if is_en else r"Falha RT-DETR-l\\($B \ge 256$)"
    pb_title = "(b) Efficiency and Temperature" if is_en else "(b) Eficiência e Temperatura"
    temp_leg = f"Max NPU Temp. 10 min ({temp_faixa_str}\\,$^\\circ$C)" if is_en else f"Temp. Máx. NPU 10 min ({temp_faixa_str}\\,$^\\circ$C)"
    throt_leg = r"Throttling Cap ($80\,^\circ\text{C}$)" if is_en else r"Teto Throttling ($80\,^\circ\text{C}$)"
    margin_leg = f"Margin $\\ge {margem_termica_str}\\,^\\circ\\text{{C}}$" if is_en else f"Margem $\\ge {margem_termica_str}\\,^\\circ\\text{{C}}$"
    eff_ylabel = "Efficiency [FPS/Watt]" if is_en else "Eficiência [FPS/Watt]"
    temp_ylabel = r"NPU Temperature [$^\circ$C]" if is_en else r"Temperatura NPU [$^\circ$C]"
    eff_peak_lbl = f"Efficiency Peak\\\\({max_eff_str} FPS/W)" if is_en else f"Pico Eficiência\\\\({max_eff_str} FPS/W)"
    cap_short = "Batch size scalability and physical telemetry" if is_en else "Escalabilidade por tamanho de lote e telemetria física"
    cap_full = (
        r"Scalability and physical telemetry: (a) throughput by batch size ($B$) on the RTX 5090 GPU and Hailo-8L NPU; (b) energy efficiency (FPS/W) and maximum NPU temperature under $10$-min continuous stress."
        if is_en
        else r"Escalabilidade e telemetria física: (a) vazão por tamanho de lote ($B$) na GPU RTX 5090 e na NPU Hailo-8L; (b) eficiência energética (FPS/W) e temperatura máxima da NPU sob estresse contínuo de $10\text{ min}$."
    )

    texto = f"""{audit_fig57}
% Requer no preâmbulo: \\usetikzlibrary{{arrows.meta,patterns}}
\\begin{{figure*}}[htbp]
    \\centering
    \\resizebox{{\\textwidth}}{{!}}{{%
    \\begin{{tikzpicture}}[
        x=0.78cm, y=0.90cm,
        >=Stealth,
        every node/.style={{font=\\small}}
    ]

        % ==================================================================
        % PAINEL (a): Curvas de Escalabilidade de Throughput (GPU e NPU)
        % ==================================================================
        \\begin{{scope}}[shift={{(0,0)}}]
            % Título Curto do Painel (a)
            \\node[font=\\normalsize\\bfseries, text=black!90] at (3.0, 6.85) {{{pa_title}}};

            % Legenda Painel (a) - Caixa Ampliada (3 linhas x 2 colunas)
            \\draw[fill=white, draw=gray!35, rounded corners=3pt] (-0.90, 4.85) rectangle (9.25, 6.45);
            
            % Linha 1: Modelos Convolucionais na GPU (y = 6.12)
            \\draw[very thick, color=teal!85!black] (-0.70, 6.12) -- (-0.25, 6.12);
            \\fill[teal!85!black] (-0.475, 6.12) circle (1.6pt);
            \\node[right, font=\\scriptsize] at (-0.20, 6.12) {{Cust. GPU ({fps_cust_gpu_str} FPS)}};

            \\draw[thick, dashed, color=orange!90!black] (4.05, 6.12) -- (4.50, 6.12);
            \\fill[orange!90!black] (4.275 - 0.05, 6.12 - 0.05) rectangle (4.275 + 0.05, 6.12 + 0.05);
            \\node[right, font=\\scriptsize] at (4.55, 6.12) {{Std. GPU ({fps_std_gpu_str} FPS)}};

            % Linha 2: Modelos na NPU Hailo-8L (y = 5.65)
            \\draw[ultra thick, color=blue!85!black] (-0.70, 5.65) -- (-0.25, 5.65);
            \\fill[blue!85!black] (-0.475, 5.65) circle (1.8pt);
            \\node[right, font=\\scriptsize] at (-0.20, 5.65) {{Cust. NPU ({fps_cust_npu_str} FPS)}};

            \\draw[thick, dotted, color=gray!80!black] (4.05, 5.65) -- (4.50, 5.65);
            \\fill[gray!80!black] (4.275, 5.65) circle (1.4pt);
            \\node[right, font=\\scriptsize] at (4.55, 5.65) {{Std. NPU ({fps_std_npu_str} FPS)}};

            % Linha 3: Transformer e Diagnóstico de Memória (y = 5.18)
            \\draw[thick, dash dot, color=purple!85!black] (-0.70, 5.18) -- (-0.25, 5.18);
            \\fill[purple!85!black] (-0.475, 5.18 + 0.07) -- (-0.475 - 0.06, 5.18 - 0.05) -- (-0.475 + 0.06, 5.18 - 0.05) -- cycle;
            \\node[right, font=\\scriptsize] at (-0.20, 5.18) {{RT-DETR-l GPU ({fps_rt_gpu_str} FPS)}};

            \\node[right, font=\\scriptsize\\bfseries, text=red!80!black] at (4.55, 5.18) {{{oom_leg}}};

            % Grade Horizontal de Throughput (0 a 1400 FPS)
            \\draw[gray!25, very thin] (0, 4.5) -- (6.0, 4.5);
            \\draw[gray!25, very thin] (6.0, 0) -- (6.0, 4.5);
            \\foreach \\y/\\rot in {y_ticks_a} {{
                \\draw[gray!25, very thin] (0, \\y) -- (6.0, \\y);
                \\node[left, font=\\footnotesize, text=gray!85] at (-0.08, \\y) {{\\rot}};
            }}
            \\foreach \\x/\\rot in {{0.00/1, 0.67/2, 1.33/4, 2.00/8, 2.67/16, 3.33/32, 4.00/64, 4.67/128, 5.33/256, 6.00/512}} {{
                \\draw[gray!25, very thin] (\\x, 0) -- (\\x, 4.5);
                \\node[below, font=\\footnotesize, text=black!85] at (\\x, -0.10) {{\\rot}};
            }}

            % Eixos
            \\draw[->, thick, color=black!85] (0, 0) -- (6.3, 0);
            \\draw[->, thick, color=black!85] (0, 0) -- (0, 4.7);

            % Rótulos dos Eixos
            \\node[below, font=\\small\\bfseries, text=black!90] at (3.0, -0.60) {{{batch_lbl}}};
            \\node[above, rotate=90, font=\\small\\bfseries, text=black!90] at (-1.02, 2.25) {{{tp_ylabel}}};

            % Região de Falha RuntimeError do RT-DETR-l (B >= 256)
            \\fill[red!15, opacity=0.6] (5.33, 0) rectangle (6.0, 4.5);
            \\node[rotate=90, align=center, font=\\scriptsize\\bfseries, text=red!80!black] at (5.66, 1.50) {{{oom_region_lbl}}};

            % 1. YOLO26-Custom GPU FP32
            \\draw[very thick, color=teal!85!black] {pts_cust_gpu};
            \\foreach \\x/\\y in {{{fill_cust_gpu}}} {{
                \\fill[teal!85!black] (\\x, \\y) circle (2.0pt);
            }}

            % 2. YOLO26n Standard GPU FP32
            \\draw[thick, dashed, color=orange!90!black] {pts_std_gpu};
            \\foreach \\x/\\y in {{{fill_std_gpu}}} {{
                \\fill[orange!90!black] (\\x - 0.05, \\y - 0.05) rectangle (\\x + 0.05, \\y + 0.05);
            }}

            % 3. RT-DETR-l GPU FP32
            \\draw[thick, dash dot, color=purple!85!black] {pts_rt_gpu};
            \\foreach \\x/\\y in {{{fill_rt_gpu}}} {{
                \\fill[purple!85!black] (\\x, \\y + 0.07) -- (\\x - 0.06, \\y - 0.05) -- (\\x + 0.06, \\y - 0.05) -- cycle;
            }}

            % 4. YOLO26-Custom NPU INT8
            \\draw[ultra thick, color=blue!85!black] {pts_cust_npu};
            \\foreach \\x/\\y in {{{fill_cust_npu}}} {{
                \\fill[blue!85!black] (\\x, \\y) circle (2.2pt);
            }}

            % 5. YOLO26n Standard NPU INT8
            \\draw[thick, dotted, color=gray!80!black] {pts_std_npu};
            \\foreach \\x/\\y in {{{fill_std_npu}}} {{
                \\fill[gray!80!black] (\\x, \\y) circle (1.5pt);
            }}

            % Anotações Fenomenológicas
            \\node[align=center, font=\\scriptsize\\bfseries, text=teal!90!black, fill=white, inner sep=1.5pt, rounded corners=2pt, draw=teal!30] at (2.0, 4.35) {{Knee Point\\\\({knee_gpu_str} FPS)}};
            \\draw[->, thin, color=teal!85!black] (2.0, 4.05) -- (2.0, 3.93);

            \\node[align=center, font=\\scriptsize\\bfseries, text=blue!90!black, fill=white, inner sep=1.5pt, rounded corners=2pt, draw=blue!30] at (3.75, 2.00) {{Custom NPU\\\\({max_npu_str} FPS, {razao_str}$\\times$)}};
            \\draw[->, thin, color=blue!85!black] (4.0, 1.75) -- (4.32, 1.56);
        \\end{{scope}}

        % ==================================================================
        % PAINEL (b): Eficiência Energética e Temperatura na NPU Hailo-8L
        % ==================================================================
        \\begin{{scope}}[shift={{{shift_b}}}]
            % Título Curto do Painel (b)
            \\node[font=\\normalsize\\bfseries, text=black!90] at (3.0, 6.85) {{{pb_title}}};

            % Legenda Painel (b) - Caixa Ampliada (3 linhas x 2 colunas)
            \\draw[fill=white, draw=gray!35, rounded corners=3pt] (-0.90, 4.85) rectangle (9.05, 6.45);
            
            % Linha 1: Eficiência Energética (y = 6.12)
            \\draw[very thick, color=teal!85!black] (-0.70, 6.12) -- (-0.25, 6.12);
            \\fill[teal!85!black] (-0.475, 6.12) circle (1.6pt);
            \\node[right, font=\\scriptsize] at (-0.20, 6.12) {{Cust. NPU ({max_eff_str} FPS/W)}};

            \\draw[thick, dashed, color=orange!90!black] (4.60, 6.12) -- (5.05, 6.12);
            \\fill[orange!90!black] (4.825 - 0.05, 6.12 - 0.05) rectangle (4.825 + 0.05, 6.12 + 0.05);
            \\node[right, font=\\scriptsize] at (5.10, 6.12) {{Std. NPU ({eff_std_npu_str} FPS/W)}};

            % Linha 2: Temperatura Máxima em Estresse Contínuo (y = 5.65)
            \\draw[thick, dash dot, color=red!80!black] (-0.70, 5.65) -- (-0.25, 5.65);
            \\fill[red!80!black] (-0.475, 5.65 + 0.07) -- (-0.475 - 0.06, 5.65 - 0.05) -- (-0.475 + 0.06, 5.65 - 0.05) -- cycle;
            \\node[right, font=\\scriptsize, text=red!80!black] at (-0.20, 5.65) {{{temp_leg}}};

            % Linha 3: Teto de Segurança e Margem (y = 5.18)
            \\draw[thick, dashed, color=red!50] (-0.70, 5.18) -- (-0.25, 5.18);
            \\node[right, font=\\scriptsize, text=red!70!black] at (-0.20, 5.18) {{{throt_leg}}};

            \\node[right, font=\\scriptsize\\bfseries, text=teal!85!black] at (5.10, 5.18) {{{margin_leg}}};

            % Grade Horizontal Primária: Eficiência (0 a 200 FPS/Watt) e Eixo Térmico (30 a 85 °C)
            \\draw[gray!25, very thin] (0, 4.5) -- (6.0, 4.5);
            \\foreach \\y/\\rot in {{0.00/0, 1.125/50, 2.25/100, 3.375/150, 4.50/200}} {{
                \\draw[gray!25, very thin] (0, \\y) -- (6.0, \\y);
                \\node[left, font=\\footnotesize, text=gray!85] at (-0.08, \\y) {{\\rot}};
            }}
            
            % Graduação do Eixo Secundário (30 a 85 °C) com 80 °C em y = 4.09
            \\foreach \\y/\\trot in {{0.00/30, 0.82/40, 1.64/50, 2.45/60, 3.27/70, 4.09/80}} {{
                \\draw[red!40, thin] (5.9, \\y) -- (6.0, \\y);
                \\node[right, font=\\footnotesize, text=red!80!black] at (6.08, \\y) {{$\\trot\\,^\\circ\\text{{C}}$}};
            }}

            \\foreach \\x/\\rot in {{0.00/1, 0.86/8, 1.71/16, 2.57/32, 3.43/42, 4.29/60, 5.14/90, 6.00/120}} {{
                \\draw[gray!25, very thin] (\\x, 0) -- (\\x, 4.5);
                \\node[below, font=\\footnotesize, text=black!85] at (\\x, -0.10) {{\\rot}};
            }}

            % Eixos
            \\draw[->, thick, color=black!85] (0, 0) -- (6.3, 0);
            \\draw[->, thick, color=black!85] (0, 0) -- (0, 4.7);
            \\draw[->, thick, color=red!80!black] (6.0, 0) -- (6.0, 4.7);

            % Rótulos dos Eixos
            \\node[below, font=\\small\\bfseries, text=black!90] at (3.0, -0.60) {{{batch_lbl}}};
            \\node[above, rotate=90, font=\\small\\bfseries, text=black!90] at (-0.95, 2.25) {{{eff_ylabel}}};
            \\node[above, rotate=-90, font=\\small\\bfseries, text=red!80!black] at (6.95, 2.25) {{{temp_ylabel}}};

            % Linha Teto Térmico de Throttling (geometricamente em 80 °C -> y = 4.09)
            \\draw[thick, dashed, color=red!45] (0, 4.09) -- (6.0, 4.09);

            % 1. Eficiência Energética YOLO26-Custom
            \\draw[very thick, color=teal!85!black] {pts_eff_cust};
            \\foreach \\x/\\y in {{{fill_eff_cust}}} {{
                \\fill[teal!85!black] (\\x, \\y) circle (2.0pt);
            }}

            % 2. Eficiência Energética YOLO26n Standard
            \\draw[thick, dashed, color=orange!90!black] {pts_eff_std};
            \\foreach \\x/\\y in {{{fill_eff_std}}} {{
                \\fill[orange!90!black] (\\x - 0.05, \\y - 0.05) rectangle (\\x + 0.05, \\y + 0.05);
            }}

            % 3. Temperatura Máxima NPU Hailo-8L
            \\draw[thick, dash dot, color=red!80!black] {pts_temp_npu};
            \\foreach \\x/\\y in {{{fill_temp_npu}}} {{
                \\fill[red!80!black] (\\x, \\y + 0.07) -- (\\x - 0.06, \\y - 0.05) -- (\\x + 0.06, \\y - 0.05) -- cycle;
            }}

            % Anotação de Pico de Eficiência
            \\node[align=center, font=\\scriptsize\\bfseries, text=teal!90!black, fill=white, inner sep=1.5pt, rounded corners=2pt, draw=teal!30] (effpeak) at (2.65, 3.56) {{{eff_peak_lbl}}};
            \\draw[->, thin, color=teal!85!black] (effpeak.east) -- (5.06, 3.81);
        \\end{{scope}}

    \\end{{tikzpicture}}%
    }}
    \\caption[{cap_short}]{{{cap_full}}}
    \\label{{{label_fig}}}
\\end{{figure*}}
"""
    return texto


# ==============================================================================
# EXECUÇÃO PRINCIPAL E PERSISTÊNCIA DOS ARTEFATOS
# ==============================================================================
def main():
    lang = comum.parse_lang_arg(description="Geração da Subseção 5.7")
    is_en = lang == "en"
    out_dir = comum.obter_pasta_saida_idioma(lang, SCRIPT_DIR.name)

    print("=" * 80)
    print(f"EXTRAÇÃO E GERAÇÃO DE ARTEFATOS — SUBSEÇÃO 5.7 DA DISSERTAÇÃO ({lang.upper()} -> {out_dir.parent.name}/{out_dir.name})")
    print("=" * 80)

    # 1. Carregamento dos dados
    gpu_data = carregar_dados_stress_gpu()
    npu_tp_data = carregar_dados_stress_npu_throughput()
    npu_term_data = carregar_dados_stress_npu_termico()

    print("✔ Dados carregados com sucesso:")
    print(f"  - GPU RTX 5090: {len(gpu_data['yolo26n_custom'])} configurações de lote avaliadas.")
    print(f"  - NPU Throughput: {len(npu_tp_data['custom'])} lotes no Custom, {len(npu_tp_data['standard'])} no Standard.")
    print(f"  - NPU Estresse Térmico Contínuo: {len(npu_term_data['custom'])} ensaios de 10 min por lote.")

    # 2. Tabela 5.9 (Markdown e LaTeX)
    tab5_9_md_path = out_dir / "tabela5_9_stress_batch_gpu_npu.md"
    tab5_9_md_content = gerar_tabela_5_9_markdown(gpu_data, npu_tp_data, npu_term_data, lang=lang)
    with open(tab5_9_md_path, mode="w", encoding="utf-8") as f:
        f.write(tab5_9_md_content)
    print(f"✔ Tabela 5.9 (Markdown) salva em: {tab5_9_md_path}")

    tab5_9_tex_path = out_dir / "tabela5_9_stress_batch_gpu_npu.tex"
    tab5_9_tex_content = gerar_tabela_5_9_latex(gpu_data, npu_tp_data, npu_term_data, lang=lang)
    with open(tab5_9_tex_path, mode="w", encoding="utf-8") as f:
        f.write(tab5_9_tex_content)
    print(f"✔ Tabela 5.9 (LaTeX) salva em: {tab5_9_tex_path}")

    # 3. Tabela 5.10 (Markdown e LaTeX)
    tab5_10_md_path = out_dir / "tabela5_10_comparativo_transversal_borda_gpu.md"
    tab5_10_md_content = gerar_tabela_5_10_markdown(gpu_data, npu_tp_data, lang=lang)

    tab5_10_tex_path = out_dir / "tabela5_10_comparativo_transversal_borda_gpu.tex"
    tab5_10_tex_content = gerar_tabela_5_10_latex(gpu_data, npu_tp_data, lang=lang)
    with open(tab5_10_tex_path, mode="w", encoding="utf-8") as f:
        f.write(tab5_10_tex_content)
    print(f"✔ Tabela 5.10 (LaTeX) salva em: {tab5_10_tex_path}")

    # 4. Figura 5.7 (Híbrida em Subpastas: 2x1 padrão e 1x2 lado a lado)
    pasta_fig57 = out_dir / "figura5_7_escalabilidade_lote_energia"
    pasta_fig57_1x2 = out_dir / "figura5_7_escalabilidade_lote_energia_1x2"
    fig5_7_tex_content = gerar_figura_5_7_tikz(gpu_data, npu_tp_data, npu_term_data, lang=lang, layout="2x1")
    fig5_7_1x2_tex_content = gerar_figura_5_7_tikz(gpu_data, npu_tp_data, npu_term_data, lang=lang, layout="1x2")
    res_fig = comum.compilar_figura_hibrida_tikz(
        codigo_tikz_completo=fig5_7_tex_content,
        pasta_figura=pasta_fig57,
        nome_base="figura5_7_escalabilidade_lote_energia",
        largura_latex=r"0.60\textwidth",
        lang=lang,
    )
    res_fig_1x2 = comum.compilar_figura_hibrida_tikz(
        codigo_tikz_completo=fig5_7_1x2_tex_content,
        pasta_figura=pasta_fig57_1x2,
        nome_base="figura5_7_escalabilidade_lote_energia_1x2",
        largura_latex=r"\textwidth",
        lang=lang,
    )
    print(f"✔ Figura 5.7 (Subpasta 2x1):")
    print(f"   • PDF: {res_fig['pdf']}")
    print(f"   • PNG: {res_fig['png']}")
    print(f"   • LaTeX Wrapper (Overleaf): {res_fig['tex_wrapper']}")
    print(f"   • TikZ Fonte Original: {res_fig['tex_fonte']}")
    print(f"✔ Figura 5.7 (Subpasta 1x2):")
    print(f"   • PDF: {res_fig_1x2['pdf']}")
    print(f"   • PNG: {res_fig_1x2['png']}")
    print(f"   • LaTeX Wrapper (Overleaf): {res_fig_1x2['tex_wrapper']}")
    print(f"   • TikZ Fonte Original: {res_fig_1x2['tex_fonte']}")

    # Adicionar referência da Figura 5.7 no Markdown da Tabela 5.10
    if is_en:
        tab5_10_md_content += "\n\n## Figure 5.7: Batch Scalability, Saturation, and Energy Efficiency\n\n"
        tab5_10_md_content += "![Figure 5.7](figura5_7_escalabilidade_lote_energia/figura5_7_escalabilidade_lote_energia.png)\n"
    else:
        tab5_10_md_content += "\n\n## Figura 5.7: Escalabilidade de Lote, Saturação e Eficiência Energética\n\n"
        tab5_10_md_content += "![Figura 5.7](figura5_7_escalabilidade_lote_energia/figura5_7_escalabilidade_lote_energia.png)\n"
    with open(tab5_10_md_path, mode="w", encoding="utf-8") as f:
        f.write(tab5_10_md_content)
    print(f"✔ Tabela 5.10 (Markdown) salva em: {tab5_10_md_path}")

    print("=" * 80)
    print("PROCESSO CONCLUÍDO COM SUCESSO!")
    print("=" * 80)


if __name__ == "__main__":
    main()
