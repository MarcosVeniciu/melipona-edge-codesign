#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Extração de Métricas e Geração da Subseção 5.4 da Dissertação:
"Desempenho de Rastreamento Multiobjeto e Eliminação do Gargalo de CPU (ROI vs. SAHI)"

Consome o módulo compartilhado 'comum.py' para carregar dados dos CSVs consolidados:
1. Tabela 5.6 (tab:mot_dezembro_120fps_geral): Desempenho completo de rastreamento MOT
   e vazão computacional em Dezembro (120 FPS) confrontando os 7 modelos em GPU (FP32)
   e os 2 modelos em NPU Hailo-8L (INT8).
2. Figura 5.4 (fig:decomposicao_tempos_pipeline): Gráfico de barras horizontais empilhadas
   decompondo o tempo por quadro (ms/frame) em inferência (t_inf), associação/pós-processamento
   (t_post/track) e I/O (t_I/O) para SAHI na Borda, YOLO26n Standard NPU, YOLO26-Custom NPU
   e YOLO26-Custom GPU, com linhas de corte em 8,33 ms (120 FPS) e 33,33 ms (30 FPS).
"""

import os
import sys
import json
from pathlib import Path

# Importação do módulo compartilhado
SCRIPT_DIR = Path(__file__).resolve().parent
GRAFICOS_DIR = SCRIPT_DIR.parent
sys.path.append(str(GRAFICOS_DIR))

import comum


FONTES_SUBSECAO_5_4 = [
    "testes_gpu/resultado_consolidado_bateria.csv",
    "testes_raspberry/resultado_consolidado_bateria_hef.csv",
    "testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/metadados_auditoria.json",
    "referencia_externa/barbalho2026borda Desempenho no Rastreamento de Abelhas na Borda Impactos da Quantização e Amostragem Temporal.txt",
]


def extrair_dados_subsecao5_4(lang: str = "pt"):
    """Carrega os dados consolidados de MOT para GPU e NPU em Dezembro 120 FPS."""
    is_en = comum.resolver_idioma(lang) == "en"

    csv_gpu = comum.TESTES_GPU_DIR / "resultado_consolidado_bateria.csv"
    csv_npu = comum.TESTES_RASPBERRY_DIR / "resultado_consolidado_bateria_hef.csv"

    dados_gpu = comum.carregar_mota_consolidado(csv_gpu, mes="dezembro", fps="120FPS", classe="TODAS")
    dados_npu = comum.carregar_mota_consolidado(csv_npu, mes="dezembro", fps="120FPS", classe="TODAS")

    # Mapeamento e estruturação dos 7 modelos em GPU
    modelos_gpu_info = [
        ("rtdetr_l", "RT-DETR-l (Baseline)", "GPU FP32", "$720 \\times 720$"),
        ("yolo11n", "YOLO11n", "GPU FP32", "$720 \\times 720$"),
        ("yolo26n_standard", "YOLO26n Standard ($P_3$--$P_5$)", "GPU FP32", "$720 \\times 720$"),
        ("yolo26n_custom", "YOLO26-Custom ($P_3$-Only)", "GPU FP32", "$720 \\times 720$"),
        ("yolo26x", "YOLO26x Native" if is_en else "YOLO26x Nativo", "GPU FP32", "$1280 \\times 720$"),
        ("yolo26n_nativo", "YOLO26n Native" if is_en else "YOLO26n Nativo", "GPU FP32", "$1280 \\times 720$"),
        ("yolo26n_sahi", "YOLO26n SAHI (6 tiles)" if is_en else "YOLO26n SAHI (6 fatias)", "GPU FP32", "$640 \\times 640$ ($\\times 6$)"),
    ]

    tabela_modelos = []

    for chave, nome, plat, res in modelos_gpu_info:
        if chave in dados_gpu:
            m = dados_gpu[chave]
            tabela_modelos.append({
                "chave": chave,
                "nome": nome,
                "plataforma": plat,
                "resolucao": res,
                "hota": m["hota"],
                "deta": m["deta"],
                "assa": m["assa"],
                "mota": m["mota"],
                "idf1": m["idf1"],
                "motp": m["motp"],
                "fp": m["fp"],
                "fn": m["fn"],
                "idsw": m["idsw"],
                "fps_ideal": m["fps_gpu_ideal"],
                "fps_online": m["fps_online_tracking"],
                "fps_pipe": m["fps_pipelined_estimado"],
                "fps_e2e": m["fps_end_to_end"],
                "t_forward": m["tempo_forward_gpu_sec"],
                "t_track": m["tempo_tracking_sec"],
                "t_online": m["tempo_online_gpu_tracker_sec"],
                "t_total": m["tempo_total_segundos"],
            })

    # Mapeamento e estruturação dos 2 modelos em NPU
    modelos_npu_info = [
        ("yolo26n_standard", "YOLO26n Standard ($P_3$--$P_5$)", "NPU INT8", "$736 \\times 736$"),
        ("yolo26n_custom", "YOLO26-Custom ($P_3$-Only)", "NPU INT8", "$736 \\times 736$"),
    ]

    for chave, nome, plat, res in modelos_npu_info:
        if chave in dados_npu:
            m = dados_npu[chave]
            tabela_modelos.append({
                "chave": f"{chave}_npu",
                "nome": nome,
                "plataforma": plat,
                "resolucao": res,
                "hota": m["hota"],
                "deta": m["deta"],
                "assa": m["assa"],
                "mota": m["mota"],
                "idf1": m["idf1"],
                "motp": m["motp"],
                "fp": m["fp"],
                "fn": m["fn"],
                "idsw": m["idsw"],
                "fps_ideal": m["fps_gpu_ideal"],
                "fps_online": m["fps_online_tracking"],
                "fps_pipe": m["fps_pipelined_estimado"],
                "fps_e2e": m["fps_end_to_end"],
                "t_forward": m["tempo_forward_gpu_sec"],
                "t_track": m["tempo_tracking_sec"],
                "t_online": m["tempo_online_npu_tracker_sec"],
                "t_total": m["tempo_total_segundos"],
            })

    # =========================================================================
    # Dados forenses de decomposição de tempos por quadro (ms/frame) para a Figura 5.4
    # =========================================================================
    meta_audit_json = comum.TESTES_GPU_DIR / "yolo26n_custom" / "auditoria" / "dezembro_120fps" / "metadados_auditoria.json"
    if not meta_audit_json.exists():
        raise FileNotFoundError(f"Arquivo de metadados da auditoria não encontrado: {meta_audit_json}")
    with open(meta_audit_json, mode="r", encoding="utf-8") as f_meta:
        meta_data = json.load(f_meta)
        n_frames = int(meta_data["total_frames"])
        video_nome = Path(meta_data["video_path"]).name

    # 1. Pipeline SAHI na Borda (Baseline de Literatura Externa):
    sahi_borda = comum.carregar_baseline_sahi_literatura()

    # 2. YOLO26n Standard ROI NPU INT8
    m_std_npu = dados_npu["yolo26n_standard"]
    std_npu = {
        "label": "YOLO26n Standard ROI (NPU Hailo-8L)",
        "t_inf": (m_std_npu["tempo_forward_gpu_sec"] / n_frames) * 1000.0,
        "t_post": (m_std_npu["tempo_tracking_sec"] / n_frames) * 1000.0,
        "t_io": ((m_std_npu["tempo_total_segundos"] - m_std_npu["tempo_online_npu_tracker_sec"]) / n_frames) * 1000.0,
        "t_total": (m_std_npu["tempo_total_segundos"] / n_frames) * 1000.0,
        "fps_e2e": m_std_npu["fps_end_to_end"],
    }

    # 3. YOLO26-Custom ROI NPU INT8
    m_cust_npu = dados_npu["yolo26n_custom"]
    cust_npu = {
        "label": "YOLO26-Custom ROI (NPU Hailo-8L)",
        "t_inf": (m_cust_npu["tempo_forward_gpu_sec"] / n_frames) * 1000.0,
        "t_post": (m_cust_npu["tempo_tracking_sec"] / n_frames) * 1000.0,
        "t_io": ((m_cust_npu["tempo_total_segundos"] - m_cust_npu["tempo_online_npu_tracker_sec"]) / n_frames) * 1000.0,
        "t_total": (m_cust_npu["tempo_total_segundos"] / n_frames) * 1000.0,
        "fps_e2e": m_cust_npu["fps_end_to_end"],
    }

    # 4. YOLO26-Custom ROI GPU FP32
    m_cust_gpu = dados_gpu["yolo26n_custom"]
    cust_gpu = {
        "label": "YOLO26-Custom ROI (GPU RTX 5090)",
        "t_inf": (m_cust_gpu["tempo_forward_gpu_sec"] / n_frames) * 1000.0,
        "t_post": (m_cust_gpu["tempo_tracking_sec"] / n_frames) * 1000.0,
        "t_io": ((m_cust_gpu["tempo_total_segundos"] - m_cust_gpu["tempo_online_gpu_tracker_sec"]) / n_frames) * 1000.0,
        "t_total": (m_cust_gpu["tempo_total_segundos"] / n_frames) * 1000.0,
        "fps_e2e": m_cust_gpu["fps_end_to_end"],
    }

    decomposicao_pipelines = [sahi_borda, std_npu, cust_npu, cust_gpu]

    return {
        "tabela_modelos": tabela_modelos,
        "decomposicao_pipelines": decomposicao_pipelines,
        "video_nome": video_nome,
        "n_frames": n_frames,
    }


def gerar_tabela_5_6_markdown(dados, lang: str = "pt"):
    """Gera a Tabela 5.6 consolidada em formato Markdown."""
    is_en = comum.resolver_idioma(lang) == "en"
    video_nome = dados.get("video_nome", "2025_12_12_h14_M59_S50_120FPS.mp4")
    n_frames = dados.get("n_frames", 7157)
    n_frames_str = comum.fmt_int(n_frames, lang=lang)
    md = []
    if is_en:
        md.append("## Table 5.6: Complete MOT Performance and Computational Throughput in December (120 FPS)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.4", "Table 5.6: Complete MOT Performance in December (120 FPS)", FONTES_SUBSECAO_5_4, tipo="markdown", lang=lang))
        md.append("")
        md.append(f"*Test video: `{video_nome}` ({n_frames_str} frames, 6,815 GT instances, ALL classes).*")
        md.append("*Primary Sources: Local benchmarks consolidated in `resultado_consolidado_bateria.csv` (GPU) and `resultado_consolidado_bateria_hef.csv` (NPU).*")
        md.append("")
        md.append("| Model / Configuration | Device / Mode | Resolution | HOTA | DetA | AssA | MOTA | IDF1 | FP | FN | IDSW | Ideal FPS | Online Real FPS | Pipelined FPS |")
    else:
        md.append("## Tabela 5.6: Desempenho Completo de Rastreamento MOT e Vazão Computacional em Dezembro (120 FPS)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.4", "Tabela 5.6: Desempenho Completo de Rastreamento MOT em Dezembro (120 FPS)", FONTES_SUBSECAO_5_4, tipo="markdown", lang=lang))
        md.append("")
        md.append(f"*Vídeo de teste: `{video_nome}` ({n_frames_str} quadros, 6.815 instâncias GT, classe TODAS).*")
        md.append("*Fontes Primárias: Ensaios locais consolidados em `resultado_consolidado_bateria.csv` (GPU) e `resultado_consolidado_bateria_hef.csv` (NPU).*")
        md.append("")
        md.append("| Modelo / Configuração | Dispositivo / Modo | Resolução | HOTA | DetA | AssA | MOTA | IDF1 | FP | FN | IDSW | FPS Ideal | FPS Online Real | FPS Pipelined |")
    md.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

    for m in dados["tabela_modelos"]:
        nome = m["nome"]
        plat = m["plataforma"]
        res = m["resolucao"]
        hota = f"{m['hota']:.2f}%"
        deta = f"{m['deta']:.2f}%"
        assa = f"{m['assa']:.2f}%"
        mota = f"**{m['mota']:.2f}%**" if m["mota"] > 95.0 else f"{m['mota']:.2f}%"
        idf1 = f"{m['idf1']:.2f}%"
        fp = m["fp"]
        fn = m["fn"]
        idsw = f"**{m['idsw']}**" if m["idsw"] <= 7 else f"{m['idsw']}"
        fps_ideal = f"{m['fps_ideal']:.1f}"
        fps_online = f"**{m['fps_online']:.1f}**" if m["fps_online"] >= 120.0 else f"{m['fps_online']:.1f}"
        fps_pipe = f"{m['fps_pipe']:.1f}"

        md.append(
            f"| **{nome}** | {plat} | {res} | {hota} | {deta} | {assa} | {mota} | {idf1} | "
            f"{fp} | {fn} | {idsw} | {fps_ideal} | {fps_online} | {fps_pipe} |"
        )
    md.append("")
    return "\n".join(md)


def gerar_tabela_5_6_latex(dados, lang: str = "pt"):
    """Gera a Tabela 5.6 em código LaTeX com booktabs."""
    is_en = comum.resolver_idioma(lang) == "en"
    tex = []
    audit_title = (
        "Table 5.6: Complete MOT Performance in December (120 FPS)"
        if is_en
        else "Tabela 5.6: Desempenho Completo de Rastreamento MOT em Dezembro (120 FPS)"
    )
    tex.append(comum.gerar_bloco_auditoria("5.4", audit_title, FONTES_SUBSECAO_5_4, tipo="latex", lang=lang))
    tex.append("\\begin{table*}[tbp]")
    tex.append("    \\centering")
    tex.append("    \\small")
    tex.append("    \\setlength{\\tabcolsep}{2.8pt}")
    if is_en:
        tex.append("    \\caption[Multi-object tracking (MOT) performance and throughput at 120 FPS]{Multi-object tracking (MOT) performance and throughput in December 2025 at $120\\text{ FPS}$ ($7,157$ frames, $6,815$ ground-truth annotations). Quality metrics are expressed as percentages (\\%).}")
    else:
        tex.append("    \\caption[Desempenho de rastreamento multiobjeto (MOT) e vazão a 120 FPS]{Desempenho de rastreamento multiobjeto (MOT) e vazão em Dezembro/2025 a $120\\text{ FPS}$ ($7.157$ quadros, $6.815$ anotações de referência). Métricas de qualidade expressas em porcentagem (\\%).}")
    tex.append("    \\label{tab:mot_dezembro_120fps_geral}")
    tex.append("    \\resizebox{\\textwidth}{!}{%")
    tex.append("    \\begin{tabular}{l l c c c c c c r r c r r r}")
    tex.append("        \\toprule")
    if is_en:
        tex.append("        \\textbf{Model} & \\textbf{Device} & \\textbf{Resolution} & \\textbf{HOTA} & \\textbf{DetA} & \\textbf{AssA} & \\textbf{MOTA} & \\textbf{IDF1} & \\textbf{FP} & \\textbf{FN} & \\textbf{IDSW} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{ideal}}$} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{online}}$} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{pipe}}$} \\\\")
        tex.append("        \\midrule")
        tex.append("        \\multicolumn{14}{l}{\\textit{NVIDIA RTX 5090 GPU Platform (FP32 Mode)}} \\\\")
    else:
        tex.append("        \\textbf{Modelo} & \\textbf{Dispositivo} & \\textbf{Resolução} & \\textbf{HOTA} & \\textbf{DetA} & \\textbf{AssA} & \\textbf{MOTA} & \\textbf{IDF1} & \\textbf{FP} & \\textbf{FN} & \\textbf{IDSW} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{ideal}}$} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{online}}$} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{pipe}}$} \\\\")
        tex.append("        \\midrule")
        tex.append("        \\multicolumn{14}{l}{\\textit{Plataforma GPU NVIDIA RTX 5090 (Modo FP32)}} \\\\")
    tex.append("        \\midrule")

    for m in dados["tabela_modelos"]:
        if "GPU" in m["plataforma"]:
            nome = m["nome"]
            plat = m["plataforma"]
            res = m["resolucao"]
            hota = comum.fmt_num(m["hota"], 2, lang=lang)
            deta = comum.fmt_num(m["deta"], 2, lang=lang)
            assa = comum.fmt_num(m["assa"], 2, lang=lang)
            mota_val = comum.fmt_num(m["mota"], 2, lang=lang)
            mota = f"\\textbf{{{mota_val}}}" if m["mota"] >= 95.5 else mota_val
            idf1 = comum.fmt_num(m["idf1"], 2, lang=lang)
            fp = f"{m['fp']}"
            fn = f"{m['fn']}"
            idsw = f"\\textbf{{{m['idsw']}}}" if m["idsw"] <= 7 else f"{m['idsw']}"
            fps_ideal = comum.fmt_num(m["fps_ideal"], 1, lang=lang)
            fps_on_val = comum.fmt_num(m["fps_online"], 1, lang=lang)
            fps_online = f"\\textbf{{{fps_on_val}}}" if m["fps_online"] >= 120.0 else fps_on_val
            fps_pipe = comum.fmt_num(m["fps_pipe"], 1, lang=lang)

            tex.append(
                f"        {nome} & {plat} & {res} & {hota} & {deta} & {assa} & {mota} & {idf1} & "
                f"{fp} & {fn} & {idsw} & {fps_ideal} & {fps_online} & {fps_pipe} \\\\"
            )

    tex.append("        \\midrule")
    if is_en:
        tex.append("        \\multicolumn{14}{l}{\\textit{Embedded Raspberry Pi 5 + Hailo-8L Platform (INT8 NPU Mode)}} \\\\")
    else:
        tex.append("        \\multicolumn{14}{l}{\\textit{Plataforma Embarcada Raspberry Pi 5 + Hailo-8L (Modo NPU INT8)}} \\\\")
    tex.append("        \\midrule")

    for m in dados["tabela_modelos"]:
        if "NPU" in m["plataforma"]:
            nome = m["nome"]
            plat = m["plataforma"]
            res = m["resolucao"]
            hota = comum.fmt_num(m["hota"], 2, lang=lang)
            deta = comum.fmt_num(m["deta"], 2, lang=lang)
            assa = comum.fmt_num(m["assa"], 2, lang=lang)
            mota_val = comum.fmt_num(m["mota"], 2, lang=lang)
            mota = f"\\textbf{{{mota_val}}}" if m["mota"] >= 93.0 else mota_val
            idf1 = comum.fmt_num(m["idf1"], 2, lang=lang)
            fp = f"{m['fp']}"
            fn = f"{m['fn']}"
            idsw = f"\\textbf{{{m['idsw']}}}" if m["idsw"] <= 7 else f"{m['idsw']}"
            fps_ideal = comum.fmt_num(m["fps_ideal"], 1, lang=lang)
            fps_on_val = comum.fmt_num(m["fps_online"], 1, lang=lang)
            fps_online = f"\\textbf{{{fps_on_val}}}" if m["fps_online"] >= 120.0 else fps_on_val
            fps_pipe = comum.fmt_num(m["fps_pipe"], 1, lang=lang)

            tex.append(
                f"        {nome} & {plat} & {res} & {hota} & {deta} & {assa} & {mota} & {idf1} & "
                f"{fp} & {fn} & {idsw} & {fps_ideal} & {fps_online} & {fps_pipe} \\\\"
            )

    tex.append("        \\bottomrule")
    tex.append("    \\end{tabular}%")
    tex.append("    }")
    tex.append("    \\vspace{1mm}")
    if is_en:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Note:} Continuous evaluation on the December 2025 test segment ($7,157$ frames at $120\text{ FPS}$, $6,815$ ground-truth annotations resulting from the ROI border filter \texttt{max\_truncation = 0.80}, preserving $\ge 20\%$ visibility). In MOT (GPU FP32 and NPU INT8 via \texttt{SlicedFrameDataset}), the $720 \times 720$ ROI receives $16\text{ px}$ black zero-padding on the right and bottom to $736 \times 736$ ($s = 1$, without bilinear distortion).}")
    else:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Nota:} Avaliação contínua sobre o segmento de teste de Dezembro/2025 ($7.157$ quadros a $120\text{ FPS}$, $6.815$ anotações de referência resultantes do filtro de borda da ROI \texttt{max\_truncation = 0{,}80}, preservando visibilidade $\ge 20\%$). No MOT (GPU FP32 e NPU INT8 via \texttt{SlicedFrameDataset}), a ROI $720 \times 720$ recebe preenchimento preto (\textit{zero-padding}) de $16\text{ px}$ à direita e abaixo para $736 \times 736$ ($s = 1$, sem distorção bilinear).}")
    tex.append("\\end{table*}")
    return "\n".join(tex)


def gerar_figura_5_4_tikz(dados, lang: str = "pt"):
    """
    Gera a Figura 5.4 em TikZ com \\usetikzlibrary{arrows.meta,patterns}.
    Gráfico de barras horizontais empilhadas decompondo o tempo por quadro (ms/frame)
    entre Inferência (t_inf), Pós-processamento/ByteTrack (t_post) e I/O de Vídeo (t_io).
    """
    is_en = comum.resolver_idioma(lang) == "en"
    pipelines = dados.get("decomposicao_pipelines", [])

    p_gpu = next((p for p in pipelines if "GPU" in p["label"]), None)
    p_cust_npu = next((p for p in pipelines if "Custom ROI (NPU" in p["label"]), None)
    p_std_npu = next((p for p in pipelines if "Standard ROI (NPU" in p["label"]), None)
    p_sahi = next((p for p in pipelines if "SAHI" in p["label"]), None)

    ordem = (
        [
            (1, p_gpu, "YOLO26-Custom ROI (RTX 5090 GPU)"),
            (2, p_cust_npu, "YOLO26-Custom ROI (Hailo-8L NPU)"),
            (3, p_std_npu, "YOLO26n Standard ROI (Hailo-8L NPU)"),
            (4, p_sahi, "Edge SAHI Pipeline (Barbalho et al., 2026)"),
        ]
        if is_en
        else [
            (1, p_gpu, "YOLO26-Custom ROI (GPU RTX 5090)"),
            (2, p_cust_npu, "YOLO26-Custom ROI (NPU Hailo-8L)"),
            (3, p_std_npu, "YOLO26n Standard ROI (NPU Hailo-8L)"),
            (4, p_sahi, "Pipeline SAHI na Borda (Barbalho et al., 2026)"),
        ]
    )

    barras_tikz = []
    for y, p, nome in ordem:
        if not p:
            continue
        t_inf = p["t_inf"]
        t_post = p["t_post"]
        t_io = p["t_io"]
        t_tot = p["t_total"]
        fps = p["fps_e2e"]

        x0 = 0.00
        x1 = x0 + t_inf
        x2 = x1 + t_post
        x3 = x2 + t_io

        y_bot = y - 0.28
        y_top = y + 0.28

        barras_tikz.append(f"        % {y}. Pipeline: {nome}")
        barras_tikz.append(f"        \\node[left, font=\\footnotesize\\bfseries, align=right] at (-1.5, {y}) {{{nome}}};")
        barras_tikz.append(f"        \\draw[bar_inf] ({x0:.2f}, {y_bot:.2f}) rectangle ({x1:.2f}, {y_top:.2f});")

        if t_inf >= 15.0:
            barras_tikz.append(f"        \\node[font=\\tiny\\bfseries, text=white] at ({(x0 + x1)/2.0:.2f}, {y}) {{{t_inf:.1f}}};")
        else:
            barras_tikz.append(f"        \\node[font=\\tiny\\bfseries, text=black] at ({(x0 + x1)/2.0:.2f}, {y + 0.42:.2f}) {{{t_inf:.1f}}};")

        barras_tikz.append(f"        \\draw[bar_post] ({x1:.2f}, {y_bot:.2f}) rectangle ({x2:.2f}, {y_top:.2f});")
        if t_post >= 15.0:
            barras_tikz.append(f"        \\node[font=\\tiny\\bfseries, text=white] at ({(x1 + x2)/2.0:.2f}, {y}) {{{t_post:.1f}}};")
        elif t_post >= 1.0:
            pos_y_post = y + 0.42 if y == 2 else (y - 0.42 if y == 3 else y)
            barras_tikz.append(f"        \\node[font=\\tiny\\bfseries, text=orange!90!black] at ({(x1 + x2)/2.0:.2f}, {pos_y_post:.2f}) {{{t_post:.1f}}};")

        barras_tikz.append(f"        \\draw[bar_io] ({x2:.2f}, {y_bot:.2f}) rectangle ({x3:.2f}, {y_top:.2f});")
        if t_io >= 6.0:
            barras_tikz.append(f"        \\node[font=\\tiny\\bfseries, text=white] at ({(x2 + x3)/2.0:.2f}, {y}) {{{t_io:.1f}}};")
        else:
            barras_tikz.append(f"        \\node[font=\\tiny\\bfseries, text=teal!90!black] at ({(x2 + x3)/2.0:.2f}, {y + 0.42:.2f}) {{{t_io:.1f}}};")

        barras_tikz.append(f"        \\node[right, font=\\scriptsize\\bfseries, text=black!90] at ({x3 + 1.20:.2f}, {y}) {{{t_tot:.1f}\\text{{ ms}}~({fps:.1f}\\text{{ FPS}})}};\n")

    bloco_barras = "\n".join(barras_tikz)
    audit_title = (
        "Figure 5.4: Pipeline Cycle Time Decomposition (ms/frame)"
        if is_en
        else "Figura 5.4: Decomposição de Tempos de Ciclo do Pipeline (ms/frame)"
    )
    bloco_audit = comum.gerar_bloco_auditoria("5.4", audit_title, FONTES_SUBSECAO_5_4, tipo="latex", lang=lang)

    x_lbl = "Time per Frame [ms]" if is_en else "Tempo por Quadro [ms]"
    lim_120 = (
        r"Threshold $120\text{ FPS}$\\($8.33\text{ ms}$)"
        if is_en
        else r"Limiar $120\text{ FPS}$\\($8{,}33\text{ ms}$)"
    )
    lim_30 = (
        r"Threshold $30\text{ FPS}$\\($33.33\text{ ms}$)"
        if is_en
        else r"Limiar $30\text{ FPS}$\\($33{,}33\text{ ms}$)"
    )
    leg_inf = r"Inference ($t_{\text{inf}}$)" if is_en else r"Inferência ($t_{\text{inf}}$)"
    leg_post = r"Post-processing / ByteTrack ($t_{\text{post}}$)" if is_en else r"Pós-processamento / ByteTrack ($t_{\text{post}}$)"
    leg_io = r"I/O and Decoding ($t_{\text{I/O}}$)" if is_en else r"I/O e Decodificação ($t_{\text{I/O}}$)"
    cap_short = (
        "Per-frame cycle time decomposition (ROI vs. SAHI)"
        if is_en
        else "Decomposição do tempo de ciclo por quadro (ROI vs. SAHI)"
    )
    cap_full = (
        r"Per-frame cycle time decomposition ($t_{\text{inf}} + t_{\text{post}} + t_{\text{I/O}}$): comparison between the edge SAHI pipeline~\cite{barbalho2026borda} and single-pass ROI framing."
        if is_en
        else r"Decomposição do tempo de ciclo por quadro ($t_{\text{inf}} + t_{\text{post}} + t_{\text{I/O}}$): comparação entre o pipeline SAHI na borda~\cite{barbalho2026borda} e o enquadramento ROI em passagem única."
    )

    tex = f"""{bloco_audit}
% Requer: \\usetikzlibrary{{arrows.meta,patterns}}
\\begin{{figure*}}[htbp]
    \\centering
    \\resizebox{{\\textwidth}}{{!}}{{%
    \\begin{{tikzpicture}}[
        x=0.12cm, y=1.25cm,
        >=Stealth,
        every node/.style={{font=\\footnotesize}},
        bar_inf/.style={{fill=blue!65!cyan, draw=blue!80!black, thick}},
        bar_post/.style={{fill=orange!75!yellow, draw=orange!90!black, thick}},
        bar_io/.style={{fill=teal!45!gray, draw=teal!80!black, thick}}
    ]

        % ------------------------------------------------------------------
        % Linhas de Grade Verticais e Eixo X iniciando em (0, 0)
        % ------------------------------------------------------------------
        \\foreach \\x in {{0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110}} {{
            \\draw[gray!30, thin] (\\x, 0) -- (\\x, 4.6);
            \\node[below, font=\\scriptsize, text=gray!80] at (\\x, -0.05) {{\\x}};
        }}

        % Eixo X horizontal com seta partindo de (0, 0)
        \\draw[->, thick, color=black!85] (0, 0) -- (116, 0);

        % Rótulo do Eixo X posicionado centralizado abaixo dos números
        \\node[below=15pt, font=\\footnotesize\\bfseries, text=black!90] at (57.5, 0) {{{x_lbl}}};

        % ------------------------------------------------------------------
        % Linhas Críticas de Tempo Real (120 FPS = 8.33 ms / 30 FPS = 33.33 ms)
        % ------------------------------------------------------------------
        \\draw[red!80!black, ultra thick, dashed] (8.33, 0) -- (8.33, 4.6);
        \\node[above, font=\\scriptsize\\bfseries, text=red!80!black, align=center] at (8.33, 4.65) {{{lim_120}}};

        \\draw[purple!85!black, thick, dashdotted] (33.33, 0) -- (33.33, 4.6);
        \\node[above, font=\\scriptsize\\bfseries, text=purple!85!black, align=center] at (33.33, 4.65) {{{lim_30}}};

        % ------------------------------------------------------------------
        % Legenda dos Componentes de Latência (Centralizada em x=57.5 e acima dos limiares)
        % ------------------------------------------------------------------
        \\begin{{scope}}[shift={{(5.0, 5.70)}}]
            \\draw[fill=white, draw=gray!35, rounded corners=3pt] (-7.5, -0.28) rectangle (108.0, 0.35);
            
            % Item 1: Inferência
            \\draw[bar_inf] (-4.0, -0.12) rectangle (-0.5, 0.20);
            \\node[right, font=\\scriptsize] at (0.1, 0.04) {{{leg_inf}}};
            
            % Item 2: Pós-processamento / ByteTrack
            \\draw[bar_post] (23.5, -0.12) rectangle (27.0, 0.20);
            \\node[right, font=\\scriptsize] at (27.3, 0.04) {{{leg_post}}};
            
            % Item 3: I/O e Decodificação
            \\draw[bar_io] (73.5, -0.12) rectangle (77.0, 0.20);
            \\node[right, font=\\scriptsize] at (77.3, 0.04) {{{leg_io}}};
        \\end{{scope}}

        % ------------------------------------------------------------------
        % BARRAS EMPILHADAS (Calculadas dinamicamente)
        % ------------------------------------------------------------------
{bloco_barras}
    \\end{{tikzpicture}}%
    }}
    \\caption[{cap_short}]{{{cap_full}}}
    \\label{{fig:decomposicao_tempos_pipeline}}
\\end{{figure*}}"""
    return tex


def main():
    lang = comum.parse_lang_arg(description="Geração da Subseção 5.4")
    is_en = lang == "en"
    out_dir = comum.obter_pasta_saida_idioma(lang, SCRIPT_DIR.name)

    print("=" * 80)
    print(f"🔍 EXTRAÇÃO MODULAR DE DADOS: SUBSEÇÃO 5.4 (MOT E ELIMINAÇÃO DO GARGALO SAHI) ({lang.upper()} -> {out_dir.parent.name}/{out_dir.name})")
    print("=" * 80)

    # 1. Carregar dados
    dados = extrair_dados_subsecao5_4(lang=lang)
    print("✅ Dados de MOT GPU e NPU carregados com sucesso.\n")

    # 2. Gerar tabela Markdown
    tab56_md = gerar_tabela_5_6_markdown(dados, lang=lang)
    print(tab56_md)
    print("\n" + "=" * 80 + "\n")

    # 3. Gerar artefatos LaTeX e TikZ
    tab56_tex = gerar_tabela_5_6_latex(dados, lang=lang)
    fig54_tikz = gerar_figura_5_4_tikz(dados, lang=lang)

    # 4. Salvar arquivos na pasta do idioma
    output_md_path = out_dir / "tabela5_6_mot_dezembro_120fps.md"
    output_tex_tab56 = out_dir / "tabela5_6_mot_dezembro_120fps.tex"
    pasta_fig54 = out_dir / "figura5_4_decomposicao_tempos_pipeline"

    # Compilação híbrida da Figura 5.4 na subpasta dedicada
    res_fig = comum.compilar_figura_hibrida_tikz(
        codigo_tikz_completo=fig54_tikz,
        pasta_figura=pasta_fig54,
        nome_base="figura5_4_decomposicao_tempos_pipeline",
        largura_latex=r"\textwidth",
        lang=lang,
    )

    with open(output_md_path, "w", encoding="utf-8") as f:
        if is_en:
            f.write("# Consolidated Metrics - Subsection 5.4\n\n")
            f.write(tab56_md + "\n\n")
            f.write("## Figure 5.4: Pipeline Cycle Time Decomposition (ms/frame)\n\n")
            f.write("![Figure 5.4](figura5_4_decomposicao_tempos_pipeline/figura5_4_decomposicao_tempos_pipeline.png)\n")
        else:
            f.write("# Métricas Consolidadas - Subseção 5.4\n\n")
            f.write(tab56_md + "\n\n")
            f.write("## Figura 5.4: Decomposição de Tempos de Ciclo do Pipeline (ms/frame)\n\n")
            f.write("![Figura 5.4](figura5_4_decomposicao_tempos_pipeline/figura5_4_decomposicao_tempos_pipeline.png)\n")

    with open(output_tex_tab56, "w", encoding="utf-8") as f:
        f.write(tab56_tex + "\n")

    print(f"💾 Relatório Markdown salvo em: {output_md_path}")
    print(f"💾 Tabela 5.6 LaTeX salva em: {output_tex_tab56}")
    print(f"💾 Figura 5.4 (Subpasta):")
    print(f"   • PDF: {res_fig['pdf']}")
    print(f"   • PNG: {res_fig['png']}")
    print(f"   • LaTeX Wrapper (Overleaf): {res_fig['tex_wrapper']}")
    print(f"   • TikZ Fonte Original: {res_fig['tex_fonte']}")
    print("\n🎉 Processamento da Subseção 5.4 concluído com sucesso!")


if __name__ == "__main__":
    main()
