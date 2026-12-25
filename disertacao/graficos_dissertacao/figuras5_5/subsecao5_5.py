#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Extração de Métricas e Geração da Subseção 5.5 da Dissertação:
"Sensibilidade à Taxa de Amostragem Temporal e Decomposição da Métrica HOTA"

Consome o módulo compartilhado 'comum.py' para carregar dados dos CSVs consolidados:
1. Tabela 5.7 (tab:decomposicao_hota_fps): Matriz completa de sensibilidade temporal
   (30, 40, 50, 60, 100 e 120 FPS) em Dezembro comparando YOLO26-Custom e YOLO26n Standard
   na NPU (INT8) e na GPU (FP32).
2. Figura 5.5 (fig:curvas_sensibilidade_fps): Painel gráfico de linhas em TikZ
   (a) Evolução contrastante de MOTA (crescente) vs. HOTA e IDF1 (decrescentes);
   (b) Decomposição ortogonal DetA (invariante) vs. AssA (decrescente) e IDSW no eixo secundário.
"""

import os
import sys
import csv
from pathlib import Path

# Importação do módulo compartilhado
SCRIPT_DIR = Path(__file__).resolve().parent
GRAFICOS_DIR = SCRIPT_DIR.parent
sys.path.append(str(GRAFICOS_DIR))

import comum


FONTES_SUBSECAO_5_5 = [
    "testes_gpu/resultado_consolidado_bateria.csv",
    "testes_raspberry/resultado_consolidado_bateria_hef.csv",
]


def extrair_dados_subsecao5_5():
    """Carrega os dados de sensibilidade temporal nos 6 níveis de FPS para GPU e NPU."""
    csv_gpu = comum.TESTES_GPU_DIR / "resultado_consolidado_bateria.csv"
    csv_npu = comum.TESTES_RASPBERRY_DIR / "resultado_consolidado_bateria_hef.csv"

    fps_ordem = ["30FPS", "40FPS", "50FPS", "60FPS", "100FPS", "120FPS"]
    fps_valores = [30, 40, 50, 60, 100, 120]

    def carregar_linhas(csv_path, modelo_chave):
        resultados = {}
        with open(csv_path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if (
                    row.get("mes", "").strip().lower() == "dezembro"
                    and row.get("classe", "").strip().lower() == "todas"
                ):
                    teste = row["teste_nome"].strip()
                    m_key = teste.split("/")[0]
                    fps_str = row.get("fps", "").strip()
                    if m_key == modelo_chave and fps_str in fps_ordem:
                        fps_num = int(fps_str.replace("FPS", ""))

                        def parse_num(val, default=0.0):
                            try:
                                return float(val) if val and val.strip() != "" else default
                            except ValueError:
                                return default

                        # Derivação dinâmica da contagem de quadros a partir das colunas de métricas temporais do CSV
                        t_fwd = parse_num(row.get("tempo_forward_gpu_sec"))
                        fps_id = parse_num(row.get("fps_gpu_ideal"))
                        t_trk = parse_num(row.get("tempo_tracking_sec"))
                        fps_trk = parse_num(row.get("fps_tracking"))
                        t_on = parse_num(row.get("tempo_online_npu_tracker_sec") or row.get("tempo_online_gpu_tracker_sec"))
                        fps_on = parse_num(row.get("fps_online_tracking"))

                        if fps_trk > 0 and t_trk > 0:
                            quadros = int(round(fps_trk * t_trk))
                        elif fps_id > 0 and t_fwd > 0:
                            quadros = int(round(fps_id * t_fwd))
                        elif fps_on > 0 and t_on > 0:
                            quadros = int(round(fps_on * t_on))
                        else:
                            quadros = 0

                        resultados[fps_num] = {
                            "fps": fps_num,
                            "fps_str": fps_str,
                            "quadros": quadros,
                            "hota": parse_num(row.get("hota")),
                            "deta": parse_num(row.get("deta")),
                            "assa": parse_num(row.get("assa")),
                            "loca": parse_num(row.get("loca")),
                            "mota": parse_num(row.get("mota")),
                            "idf1": parse_num(row.get("idf1")),
                            "motp": parse_num(row.get("motp")),
                            "fp": int(parse_num(row.get("fp"))),
                            "fn": int(parse_num(row.get("fn"))),
                            "idsw": int(parse_num(row.get("idsw"))),
                            "total_pred_ids": int(parse_num(row.get("total_pred_ids"))),
                            "mt": int(parse_num(row.get("mt"))),
                            "ml": int(parse_num(row.get("ml"))),
                            "fps_online": parse_num(row.get("fps_online_tracking")),
                            "fps_pipe": parse_num(row.get("fps_pipelined_estimado")),
                        }
        return resultados

    custom_npu = carregar_linhas(csv_npu, "yolo26n_custom")
    custom_gpu = carregar_linhas(csv_gpu, "yolo26n_custom")
    standard_npu = carregar_linhas(csv_npu, "yolo26n_standard")
    standard_gpu = carregar_linhas(csv_gpu, "yolo26n_standard")

    grupos_modelos = [
        ("YOLO26-Custom ($P_3$-Only)", "NPU INT8 (Hailo-8L)", custom_npu),
        ("YOLO26-Custom ($P_3$-Only)", "GPU FP32 (RTX 5090)", custom_gpu),
        ("YOLO26n Standard ($P_3$--$P_5$)", "NPU INT8 (Hailo-8L)", standard_npu),
        ("YOLO26n Standard ($P_3$--$P_5$)", "GPU FP32 (RTX 5090)", standard_gpu),
    ]

    return {
        "fps_valores": fps_valores,
        "custom_npu": custom_npu,
        "custom_gpu": custom_gpu,
        "standard_npu": standard_npu,
        "standard_gpu": standard_gpu,
        "grupos_modelos": grupos_modelos,
    }


def gerar_tabela_5_7_markdown(dados, lang: str = "pt"):
    """Gera a Tabela 5.7 consolidada em formato Markdown."""
    is_en = comum.resolver_idioma(lang) == "en"
    md = []
    if is_en:
        md.append("## Table 5.7: Orthogonal Decomposition of the HOTA Metric and Temporal Sensitivity (30 to 120 FPS)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.5", "Table 5.7: Orthogonal Decomposition of HOTA Metric and Temporal Sensitivity (30 to 120 FPS)", FONTES_SUBSECAO_5_5, tipo="markdown", lang=lang))
        md.append("")
        md.append("*Continuous validation sequence in December: `2025_12_12_h14_M59_S50_<FPS>.mp4` (ALL classes, 9 GT IDs).*")
        md.append("*Primary Sources: Dynamically extracted from `resultado_consolidado_bateria.csv` (GPU) and `resultado_consolidado_bateria_hef.csv` (NPU).*")
        md.append("")
        md.append("| Model | Platform | FPS | Frames | DetA | AssA | HOTA | IDF1 | MOTA | Pred. IDs | IDSW | MT | FP | FN | Online FPS |")
    else:
        md.append("## Tabela 5.7: Decomposição Ortogonal da Métrica HOTA e Sensibilidade Temporal (30 a 120 FPS)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.5", "Tabela 5.7: Decomposição Ortogonal da Métrica HOTA e Sensibilidade Temporal (30 a 120 FPS)", FONTES_SUBSECAO_5_5, tipo="markdown", lang=lang))
        md.append("")
        md.append("*Sequência de validação contínua em Dezembro: `2025_12_12_h14_M59_S50_<FPS>.mp4` (classe TODAS, 9 GT IDs).*")
        md.append("*Fontes Primárias: Extraído dinamicamente de `resultado_consolidado_bateria.csv` (GPU) e `resultado_consolidado_bateria_hef.csv` (NPU).*")
        md.append("")
        md.append("| Modelo | Plataforma | FPS | Quadros | DetA | AssA | HOTA | IDF1 | MOTA | IDs Pred. | IDSW | MT | FP | FN | FPS Online |")
    md.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

    for nome_mod, plat, serie in dados["grupos_modelos"]:
        for fps_val in dados["fps_valores"]:
            if fps_val in serie:
                d = serie[fps_val]
                mota_str = f"**{d['mota']:.2f}%**" if d["mota"] >= 93.0 else f"{d['mota']:.2f}%"
                hota_str = f"**{d['hota']:.2f}%**" if d["hota"] >= 50.0 else f"{d['hota']:.2f}%"
                idsw_str = f"**{d['idsw']}**" if d["idsw"] <= 2 else f"{d['idsw']}"
                fps_on_str = f"**{d['fps_online']:.1f}**" if d["fps_online"] >= 120.0 else f"{d['fps_online']:.1f}"

                md.append(
                    f"| **{nome_mod}** | {plat} | {d['fps']} | {d['quadros']} | {d['deta']:.2f}% | "
                    f"{d['assa']:.2f}% | {hota_str} | {d['idf1']:.2f}% | {mota_str} | {d['total_pred_ids']} | "
                    f"{idsw_str} | {d['mt']} | {d['fp']} | {d['fn']} | {fps_on_str} |"
                )
    md.append("")
    return "\n".join(md)


def gerar_tabela_5_7_latex(dados, lang: str = "pt"):
    """Gera a Tabela 5.7 em código LaTeX com booktabs."""
    is_en = comum.resolver_idioma(lang) == "en"
    tex = []
    audit_title = (
        "Table 5.7: Orthogonal HOTA Decomposition and Temporal Sensitivity (30 to 120 FPS)"
        if is_en
        else "Tabela 5.7: Decomposição Ortogonal HOTA e Sensibilidade Temporal (30 a 120 FPS)"
    )
    tex.append(comum.gerar_bloco_auditoria("5.5", audit_title, FONTES_SUBSECAO_5_5, tipo="latex", lang=lang))
    tex.append("\\begin{table*}[tbp]")
    tex.append("    \\centering")
    tex.append("    \\small")
    tex.append("    \\setlength{\\tabcolsep}{3.2pt}")
    if is_en:
        tex.append("    \\caption[HOTA decomposition and sensitivity to temporal sampling]{Decomposition of the HOTA metric ($\\text{DetA}$ vs. $\\text{AssA}$) and sensitivity to temporal sampling rate ($30\\text{ to }120\\text{ FPS}$) in December 2025 ($9\\text{ ground-truth trajectories}$). Quality values in (\\%).}")
    else:
        tex.append("    \\caption[Decomposição de HOTA e sensibilidade à amostragem temporal]{Decomposição da métrica HOTA ($\\text{DetA}$ vs. $\\text{AssA}$) e sensibilidade à taxa de amostragem temporal ($30\\text{ a }120\\text{ FPS}$) em Dezembro/2025 ($9\\text{ trajetórias de referência}$). Valores de qualidade em (\\%).}")
    tex.append("    \\label{tab:decomposicao_hota_fps}")
    tex.append("    \\resizebox{\\textwidth}{!}{%")
    tex.append("    \\begin{tabular}{l c r c c c c c c c c r r}")
    tex.append("        \\toprule")
    if is_en:
        tex.append("        \\textbf{Model / Plat.} & \\textbf{FPS} & \\textbf{Frm.} & \\textbf{DetA} & \\textbf{AssA} & \\textbf{HOTA} & \\textbf{IDF1} & \\textbf{MOTA} & \\textbf{Pred.} & \\textbf{IDSW} & \\textbf{MT} & \\textbf{FP} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{online}}$} \\\\")
    else:
        tex.append("        \\textbf{Modelo / Plat.} & \\textbf{FPS} & \\textbf{Qds.} & \\textbf{DetA} & \\textbf{AssA} & \\textbf{HOTA} & \\textbf{IDF1} & \\textbf{MOTA} & \\textbf{Pred.} & \\textbf{IDSW} & \\textbf{MT} & \\textbf{FP} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{online}}$} \\\\")
    tex.append("        \\midrule")

    for idx, (nome_mod, plat, serie) in enumerate(dados["grupos_modelos"]):
        tex.append(f"        \\multicolumn{{13}}{{l}}{{\\textit{{{nome_mod} --- {plat}}}}} \\\\")
        tex.append("        \\midrule")
        for fps_val in dados["fps_valores"]:
            if fps_val in serie:
                d = serie[fps_val]
                mota_val = comum.fmt_num(d["mota"], 2, lang=lang)
                mota_str = f"\\textbf{{{mota_val}}}" if d["mota"] >= 93.0 else mota_val
                hota_val = comum.fmt_num(d["hota"], 2, lang=lang)
                hota_str = f"\\textbf{{{hota_val}}}" if d["hota"] >= 50.0 else hota_val
                idsw_str = f"\\textbf{{{d['idsw']}}}" if d["idsw"] <= 2 else f"{d['idsw']}"
                fps_on_val = comum.fmt_num(d["fps_online"], 1, lang=lang)
                fps_on_str = f"\\textbf{{{fps_on_val}}}" if d["fps_online"] >= 120.0 else fps_on_val
                deta_str = comum.fmt_num(d["deta"], 2, lang=lang)
                assa_str = comum.fmt_num(d["assa"], 2, lang=lang)
                idf1_str = comum.fmt_num(d["idf1"], 2, lang=lang)

                tex.append(
                    f"        & {d['fps']} & {d['quadros']} & {deta_str} & {assa_str} & "
                    f"{hota_str} & {idf1_str} & {mota_str} & {d['total_pred_ids']} & {idsw_str} & "
                    f"{d['mt']} & {d['fp']} & {fps_on_str} \\\\"
                )
        if idx < len(dados["grupos_modelos"]) - 1:
            tex.append("        \\midrule")

    tex.append("        \\bottomrule")
    tex.append("    \\end{tabular}%")
    tex.append("    }")
    tex.append("    \\vspace{1.5mm}")
    if is_en:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Note:} Evaluation performed on the December 2025 test sequence ($9\text{ ground-truth trajectories}$) and its respective temporal subsamplings ($30, 40, 50, 60, 100\text{, and }120\text{ FPS}$). NPU vs.\ GPU divergence remains $\le 0.77\text{ pp}$ in MOTA and $\le 0.39\text{ pp}$ in HOTA across all rates, except at $60\text{ FPS}$ where NPU exceeds GPU by $+2.86\text{ pp}$ in HOTA ($+5.22\text{ pp}$ in IDF1) due to $5$ vs.\ $6$ IDSW. Acronyms: \textbf{Frm.} = Evaluated frames; \textbf{Pred.} = Trajectories predicted by the tracker; \textbf{MT} = \textit{Mostly Tracked} (trajectories tracked for $\ge 80\%$ of ground-truth lifespan).}")
    else:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Nota:} Avaliação realizada sobre a sequência de teste de Dezembro/2025 ($9\text{ trajetórias de referência}$) e suas respectivas subamostragens temporais ($30, 40, 50, 60, 100\text{ e }120\text{ FPS}$). A divergência NPU vs.\ GPU mantém-se $\le 0{,}77\text{ pp}$ em MOTA e $\le 0{,}39\text{ pp}$ em HOTA nas taxas avaliadas, exceto a $60\text{ FPS}$, onde a NPU supera a GPU em $+2{,}86\text{ pp}$ de HOTA ($+5{,}22\text{ pp}$ em IDF1) por $5$ vs.\ $6$ IDSW. Siglas: \textbf{Qds.} = Quadros avaliados; \textbf{Pred.} = Trajetórias preditas pelo rastreador; \textbf{MT} = \textit{Mostly Tracked} (trajetórias acompanhadas em $\ge 80\%$ da extensão de referência).}")
    tex.append("\\end{table*}")
    return "\n".join(tex)


def gerar_figura_5_5_tikz(dados, lang: str = "pt", layout: str = "2x1"):
    """
    Gera a Figura 5.5 em TikZ com \\usetikzlibrary{arrows.meta}.
    Painel de dois gráficos:
    (a) Sensibilidade de MOTA, HOTA e IDF1 vs. Taxa de Captura;
    (b) Decomposição Ortogonal: DetA vs. AssA e IDSW no eixo secundário.
    layout: '2x1' (empilhados, 2 linhas x 1 coluna) ou '1x2' (lado a lado, 1 linha x 2 colunas).
    """
    if layout not in ("2x1", "1x2"):
        raise ValueError(f"Layout inválido: '{layout}'. Use '2x1' ou '1x2'.")
    is_en = comum.resolver_idioma(lang) == "en"
    shift_b = "(0, -8.85)" if layout == "2x1" else "(9.2, 0)"
    label_fig = "fig:curvas_sensibilidade_fps" if layout == "2x1" else "fig:curvas_sensibilidade_fps_1x2"
    c_npu = dados["custom_npu"]
    c_gpu = dados["custom_gpu"]
    s_npu = dados["standard_npu"]
    fps_list = dados["fps_valores"]

    def x_map(fps):
        return 0.20 + (fps - 30.0) / 90.0 * 5.55

    def ya_map(val):
        return (val - 30.0) / 70.0 * 4.5

    def yb_map(val):
        return (val - 15.0) / 55.0 * 4.5

    def y_idsw(val):
        return val / 25.0 * 4.5

    # Pontos Painel (a)
    pts_mota_npu = " -- ".join([f"({x_map(fps):.2f}, {ya_map(c_npu[fps]['mota']):.2f})" for fps in fps_list])
    fill_mota_npu = ", ".join([f"{x_map(fps):.2f}/{ya_map(c_npu[fps]['mota']):.2f}" for fps in fps_list])

    pts_mota_gpu = " -- ".join([f"({x_map(fps):.2f}, {ya_map(c_gpu[fps]['mota']):.2f})" for fps in fps_list])

    pts_hota_npu = " -- ".join([f"({x_map(fps):.2f}, {ya_map(c_npu[fps]['hota']):.2f})" for fps in fps_list])
    fill_hota_npu = ", ".join([f"{x_map(fps):.2f}/{ya_map(c_npu[fps]['hota']):.2f}" for fps in fps_list])

    pts_hota_gpu = " -- ".join([f"({x_map(fps):.2f}, {ya_map(c_gpu[fps]['hota']):.2f})" for fps in fps_list])

    pts_idf1_npu = " -- ".join([f"({x_map(fps):.2f}, {ya_map(c_npu[fps]['idf1']):.2f})" for fps in fps_list])
    fill_idf1_npu = ", ".join([f"{x_map(fps):.2f}/{ya_map(c_npu[fps]['idf1']):.2f}" for fps in fps_list])

    pts_mota_std = " -- ".join([f"({x_map(fps):.2f}, {ya_map(s_npu[fps]['mota']):.2f})" for fps in fps_list])
    fill_mota_std = ", ".join([f"{x_map(fps):.2f}/{ya_map(s_npu[fps]['mota']):.2f}" for fps in fps_list])

    # Pontos Painel (b)
    pts_deta_npu = " -- ".join([f"({x_map(fps):.2f}, {yb_map(c_npu[fps]['deta']):.2f})" for fps in fps_list])
    fill_deta_npu = ", ".join([f"{x_map(fps):.2f}/{yb_map(c_npu[fps]['deta']):.2f}" for fps in fps_list])

    pts_deta_std = " -- ".join([f"({x_map(fps):.2f}, {yb_map(s_npu[fps]['deta']):.2f})" for fps in fps_list])

    pts_assa_npu = " -- ".join([f"({x_map(fps):.2f}, {yb_map(c_npu[fps]['assa']):.2f})" for fps in fps_list])
    fill_assa_npu = ", ".join([f"{x_map(fps):.2f}/{yb_map(c_npu[fps]['assa']):.2f}" for fps in fps_list])

    pts_assa_std = " -- ".join([f"({x_map(fps):.2f}, {yb_map(s_npu[fps]['assa']):.2f})" for fps in fps_list])

    pts_idsw_npu = " -- ".join([f"({x_map(fps):.2f}, {y_idsw(c_npu[fps]['idsw']):.2f})" for fps in fps_list])
    fill_idsw_npu = ", ".join([f"{x_map(fps):.2f}/{y_idsw(c_npu[fps]['idsw']):.2f}" for fps in fps_list])

    pts_idsw_std = " -- ".join([f"({x_map(fps):.2f}, {y_idsw(s_npu[fps]['idsw']):.2f})" for fps in fps_list])
    fill_idsw_std = ", ".join([f"{x_map(fps):.2f}/{y_idsw(s_npu[fps]['idsw']):.2f}" for fps in fps_list])

    tex = []
    audit_title = (
        "Figure 5.5: Sensitivity to Temporal Sampling Rate and HOTA Decomposition"
        if is_en
        else "Figura 5.5: Sensibilidade à Taxa de Amostragem Temporal e Decomposição HOTA"
    )
    tex.append(comum.gerar_bloco_auditoria("5.5", audit_title, FONTES_SUBSECAO_5_5, tipo="latex", lang=lang))
    tex.append("% Requer: \\usetikzlibrary{arrows.meta}")
    tex.append("\\begin{figure*}[htbp]")
    tex.append("    \\centering")
    tex.append("    \\resizebox{\\textwidth}{!}{%")
    tex.append("    \\begin{tikzpicture}[")
    tex.append("        x=0.86cm, y=0.90cm,")
    tex.append("        >=Stealth,")
    tex.append("        every node/.style={font=\\small}")
    tex.append("    ]")
    tex.append("")
    tex.append("        % ==================================================================")
    tex.append("        % PAINEL (a): Evolução de MOTA, HOTA e IDF1 vs. Taxa de Captura")
    tex.append("        % ==================================================================")
    tex.append("        \\begin{scope}[shift={(0,0)}]")
    tex.append("            % Título Conciso do Painel (a)")
    if is_en:
        tex.append("            \\node[font=\\normalsize\\bfseries, text=black!90] at (3.1, 6.85) {(a) MOTA, HOTA, and IDF1 Sensitivity};")
    else:
        tex.append("            \\node[font=\\normalsize\\bfseries, text=black!90] at (3.1, 6.85) {(a) Sensibilidade de MOTA, HOTA e IDF1};")
    tex.append("")
    tex.append("            % Legenda Painel (a) - Caixa Superior Externa (3 linhas x 2 colunas)")
    tex.append("            \\draw[fill=white, draw=gray!35, rounded corners=3pt] (-0.45, 4.85) rectangle (7.05, 6.45);")
    tex.append("            ")
    tex.append("            % Linha 1: MOTA (y = 6.12)")
    tex.append("            \\draw[very thick, color=teal!85!black] (-0.25, 6.12) -- (0.25, 6.12);")
    tex.append("            \\fill[teal!85!black] (0.00, 6.12) circle (1.6pt);")
    tex.append("            \\node[right, font=\\scriptsize] at (0.30, 6.12) {MOTA (Cust. INT8)};")
    tex.append("")
    tex.append("            \\draw[thick, dashed, color=teal!85!black] (3.65, 6.12) -- (4.15, 6.12);")
    tex.append("            \\node[right, font=\\scriptsize] at (4.20, 6.12) {MOTA (Cust. FP32)};")
    tex.append("")
    tex.append("            % Linha 2: HOTA (y = 5.65)")
    tex.append("            \\draw[very thick, color=blue!80!black] (-0.25, 5.65) -- (0.25, 5.65);")
    tex.append("            \\fill[blue!80!black] (0.00, 5.65) circle (1.6pt);")
    tex.append("            \\node[right, font=\\scriptsize] at (0.30, 5.65) {HOTA (Cust. INT8)};")
    tex.append("")
    tex.append("            \\draw[thick, dashed, color=blue!80!black] (3.65, 5.65) -- (4.15, 5.65);")
    tex.append("            \\node[right, font=\\scriptsize] at (4.20, 5.65) {HOTA (Cust. FP32)};")
    tex.append("")
    tex.append("            % Linha 3: IDF1 e Comparativo Standard (y = 5.18)")
    tex.append("            \\draw[very thick, color=purple!80!black] (-0.25, 5.18) -- (0.25, 5.18);")
    tex.append("            \\fill[purple!80!black] (0.00, 5.18) circle (1.6pt);")
    tex.append("            \\node[right, font=\\scriptsize] at (0.30, 5.18) {IDF1 (Cust. INT8)};")
    tex.append("")
    tex.append("            \\draw[thick, dotted, color=orange!90!black] (3.65, 5.18) -- (4.15, 5.18);")
    tex.append("            \\fill[orange!90!black] (3.90, 5.18) circle (1.4pt);")
    tex.append("            \\node[right, font=\\scriptsize] at (4.20, 5.18) {MOTA (Std. INT8)};")
    tex.append("")
    tex.append("            % Grade do Gráfico (sem grade fixa 1cm para evitar linhas duplas)")
    tex.append("            \\draw[gray!25, very thin] (0, 4.5) -- (6.0, 4.5);")
    tex.append("            \\draw[gray!25, very thin] (6.0, 0) -- (6.0, 4.5);")
    tex.append("            \\foreach \\y/\\rot in {0.00/30\\%, 0.64/40\\%, 1.29/50\\%, 1.93/60\\%, 2.57/70\\%, 3.21/80\\%, 3.86/90\\%, 4.50/100\\%} {")
    tex.append("                \\draw[gray!25, very thin] (0, \\y) -- (6.0, \\y);")
    tex.append("                \\node[left, font=\\footnotesize, text=gray!85] at (-0.08, \\y) {\\rot};")
    tex.append("            }")
    tex.append("            \\foreach \\x/\\rot in {0.20/30, 0.82/40, 1.43/50, 2.05/60, 4.52/100, 5.75/120} {")
    tex.append("                \\draw[gray!25, very thin] (\\x, 0) -- (\\x, 4.5);")
    tex.append("                \\node[below, font=\\footnotesize, text=gray!85] at (\\x, -0.08) {\\rot};")
    tex.append("            }")
    tex.append("")
    tex.append("            % Eixos Coordenados")
    tex.append("            \\draw[->, thick, color=black!85] (0, 0) -- (6.3, 0);")
    tex.append("            \\draw[->, thick, color=black!85] (0, 0) -- (0, 4.7);")
    tex.append("            ")
    tex.append("            % Rótulos dos Eixos (Centralizados e Laterais)")
    tex.append("            \\node[below, font=\\small\\bfseries, text=black!90] at (3.0, -0.60) {" + ("Sampling Rate (FPS)" if is_en else "Taxa de Amostragem (FPS)") + "};")
    tex.append("            \\node[above, rotate=90, font=\\small\\bfseries, text=black!90] at (-1.00, 2.25) {" + ("Score [\\%]" if is_en else "Métrica [\\%]") + "};")
    tex.append("")
    tex.append("            % Curvas de MOTA, HOTA e IDF1")
    tex.append("            % MOTA YOLO26-Custom NPU INT8")
    tex.append(f"            \\draw[very thick, color=teal!85!black] {pts_mota_npu};")
    tex.append(f"            \\foreach \\x/\\y in {{{fill_mota_npu}}} \\fill[teal!85!black] (\\x, \\y) circle (1.8pt);")
    tex.append("")
    tex.append("            % MOTA YOLO26-Custom GPU FP32")
    tex.append(f"            \\draw[thick, dashed, color=teal!85!black] {pts_mota_gpu};")
    tex.append("")
    tex.append("            % HOTA YOLO26-Custom NPU INT8")
    tex.append(f"            \\draw[very thick, color=blue!80!black] {pts_hota_npu};")
    tex.append(f"            \\foreach \\x/\\y in {{{fill_hota_npu}}} \\fill[blue!80!black] (\\x, \\y) circle (1.8pt);")
    tex.append("")
    tex.append("            % HOTA YOLO26-Custom GPU FP32")
    tex.append(f"            \\draw[thick, dashed, color=blue!80!black] {pts_hota_gpu};")
    tex.append("")
    tex.append("            % IDF1 YOLO26-Custom NPU INT8")
    tex.append(f"            \\draw[very thick, color=purple!80!black] {pts_idf1_npu};")
    tex.append(f"            \\foreach \\x/\\y in {{{fill_idf1_npu}}} \\fill[purple!80!black] (\\x, \\y) circle (1.8pt);")
    tex.append("")
    tex.append("            % MOTA YOLO26n Standard NPU INT8")
    tex.append(f"            \\draw[thick, dotted, color=orange!90!black] {pts_mota_std};")
    tex.append(f"            \\foreach \\x/\\y in {{{fill_mota_std}}} \\fill[orange!90!black] (\\x, \\y) circle (1.5pt);")
    tex.append("        \\end{scope}")
    tex.append("")
    tex.append("        % ==================================================================")
    tex.append("        % PAINEL (b): Decomposição Ortogonal DetA vs. AssA e Fragmentação (IDSW)")
    tex.append("        % ==================================================================")
    tex.append(f"        \\begin{{scope}}[shift={{{shift_b}}}]")
    tex.append("            % Título Conciso do Painel (b)")
    if is_en:
        tex.append("            \\node[font=\\normalsize\\bfseries, text=black!90] at (3.1, 6.85) {(b) DetA vs. AssA Decomposition and IDSW};")
    else:
        tex.append("            \\node[font=\\normalsize\\bfseries, text=black!90] at (3.1, 6.85) {(b) Decomposição DetA vs. AssA e IDSW};")
    tex.append("")
    tex.append("            % Legenda Painel (b) - Caixa Superior Externa (3 linhas x 2 colunas)")
    tex.append("            \\draw[fill=white, draw=gray!35, rounded corners=3pt] (-0.45, 4.85) rectangle (6.95, 6.45);")
    tex.append("            ")
    tex.append("            % Linha 1: DetA (y = 6.12)")
    tex.append("            \\draw[ultra thick, color=green!60!black] (-0.25, 6.12) -- (0.25, 6.12);")
    tex.append("            \\fill[green!60!black] (0.00, 6.12) circle (1.7pt);")
    tex.append("            \\node[right, font=\\scriptsize] at (0.30, 6.12) {DetA (Cust. INT8)};")
    tex.append("")
    tex.append("            \\draw[thick, dashed, color=green!60!black] (3.60, 6.12) -- (4.10, 6.12);")
    tex.append("            \\node[right, font=\\scriptsize] at (4.15, 6.12) {DetA (Std. INT8)};")
    tex.append("")
    tex.append("            % Linha 2: AssA (y = 5.65)")
    tex.append("            \\draw[ultra thick, color=orange!85!black] (-0.25, 5.65) -- (0.25, 5.65);")
    tex.append("            \\fill[orange!85!black] (0.00, 5.65) circle (1.7pt);")
    tex.append("            \\node[right, font=\\scriptsize] at (0.30, 5.65) {AssA (Cust. INT8)};")
    tex.append("")
    tex.append("            \\draw[thick, dashed, color=orange!85!black] (3.60, 5.65) -- (4.10, 5.65);")
    tex.append("            \\node[right, font=\\scriptsize] at (4.15, 5.65) {AssA (Std. INT8)};")
    tex.append("")
    tex.append("            % Linha 3: IDSW (y = 5.18)")
    tex.append("            \\draw[thick, color=red!80!black] (-0.25, 5.18) -- (0.25, 5.18);")
    tex.append("            \\fill[red!80!black] (0.00 - 0.05, 5.18 - 0.05) rectangle (0.00 + 0.05, 5.18 + 0.05);")
    tex.append("            \\node[right, font=\\scriptsize, text=red!80!black] at (0.30, 5.18) {IDSW (Cust. INT8)};")
    tex.append("")
    tex.append("            \\draw[thick, dashed, color=red!80!black] (3.60, 5.18) -- (4.10, 5.18);")
    tex.append("            \\fill[red!80!black] (3.85, 5.18 + 0.07) -- (3.85 - 0.07, 5.18 - 0.05) -- (3.85 + 0.07, 5.18 - 0.05) -- cycle;")
    tex.append("            \\node[right, font=\\scriptsize, text=red!80!black] at (4.15, 5.18) {IDSW (Std. INT8)};")
    tex.append("")
    tex.append("            % Grade do Gráfico (eixo secundário IDSW 0-25 e folga lateral)")
    tex.append("            \\draw[gray!25, very thin] (0, 4.5) -- (6.0, 4.5);")
    tex.append("            \\foreach \\y/\\rot in {0.00/15\\%, 0.82/25\\%, 1.64/35\\%, 2.45/45\\%, 3.27/55\\%, 4.09/65\\%} {")
    tex.append("                \\draw[gray!25, very thin] (0, \\y) -- (6.0, \\y);")
    tex.append("                \\node[left, font=\\footnotesize, text=gray!85] at (-0.08, \\y) {\\rot};")
    tex.append("            }")
    tex.append("            \\foreach \\y/\\rot in {0.00/0, 0.90/5, 1.80/10, 2.70/15, 3.60/20, 4.50/25} {")
    tex.append("                \\draw[red!40, thin] (5.9, \\y) -- (6.0, \\y);")
    tex.append("                \\node[right, font=\\footnotesize, text=red!80!black] at (6.08, \\y) {\\rot};")
    tex.append("            }")
    tex.append("            \\foreach \\x/\\rot in {0.20/30, 0.82/40, 1.43/50, 2.05/60, 4.52/100, 5.75/120} {")
    tex.append("                \\draw[gray!25, very thin] (\\x, 0) -- (\\x, 4.5);")
    tex.append("                \\node[below, font=\\footnotesize, text=gray!85] at (\\x, -0.08) {\\rot};")
    tex.append("            }")
    tex.append("")
    tex.append("            % Eixos Coordenados")
    tex.append("            \\draw[->, thick, color=black!85] (0, 0) -- (6.3, 0);")
    tex.append("            \\draw[->, thick, color=black!85] (0, 0) -- (0, 4.7);")
    tex.append("            \\draw[->, thick, color=red!80!black] (6.0, 0) -- (6.0, 4.7);")
    tex.append("")
    tex.append("            % Rótulos dos Eixos (Centralizados e Laterais)")
    tex.append("            \\node[below, font=\\small\\bfseries, text=black!90] at (3.0, -0.60) {" + ("Sampling Rate (FPS)" if is_en else "Taxa de Amostragem (FPS)") + "};")
    tex.append("            \\node[above, rotate=90, font=\\small\\bfseries, text=black!90] at (-0.95, 2.25) {DetA / AssA [\\%]};")
    tex.append("            \\node[above, rotate=-90, font=\\small\\bfseries, text=red!80!black] at (6.95, 2.25) {" + ("ID Switches (IDSW)" if is_en else "Trocas de ID (IDSW)") + "};")
    tex.append("")
    tex.append("            % Curvas de DetA, AssA e IDSW")
    tex.append("            % DetA YOLO26-Custom NPU INT8 (Invariante)")
    tex.append(f"            \\draw[ultra thick, color=green!60!black] {pts_deta_npu};")
    tex.append(f"            \\foreach \\x/\\y in {{{fill_deta_npu}}} \\fill[green!60!black] (\\x, \\y) circle (2.0pt);")
    tex.append("")
    tex.append("            % DetA YOLO26n Standard NPU INT8")
    tex.append(f"            \\draw[thick, dashed, color=green!60!black] {pts_deta_std};")
    tex.append("")
    tex.append("            % AssA YOLO26-Custom NPU INT8 (Declínio)")
    tex.append(f"            \\draw[ultra thick, color=orange!85!black] {pts_assa_npu};")
    tex.append(f"            \\foreach \\x/\\y in {{{fill_assa_npu}}} \\fill[orange!85!black] (\\x, \\y) circle (2.0pt);")
    tex.append("")
    tex.append("            % AssA YOLO26n Standard NPU INT8")
    tex.append(f"            \\draw[thick, dashed, color=orange!85!black] {pts_assa_std};")
    tex.append("")
    tex.append("            % IDSW Custom NPU (Eixo Secundário)")
    tex.append(f"            \\draw[thick, color=red!80!black] {pts_idsw_npu};")
    tex.append(f"            \\foreach \\x/\\y in {{{fill_idsw_npu}}} {{")
    tex.append("                \\fill[red!80!black] (\\x - 0.06, \\y - 0.06) rectangle (\\x + 0.06, \\y + 0.06);")
    tex.append("            }")
    tex.append("")
    tex.append("            % IDSW Standard NPU (Eixo Secundário)")
    tex.append(f"            \\draw[thick, dashed, color=red!80!black] {pts_idsw_std};")
    tex.append(f"            \\foreach \\x/\\y in {{{fill_idsw_std}}} {{")
    tex.append("                \\fill[red!80!black] (\\x, \\y + 0.08) -- (\\x - 0.08, \\y - 0.06) -- (\\x + 0.08, \\y - 0.06) -- cycle;")
    tex.append("            }")
    tex.append("        \\end{scope}")
    tex.append("")
    tex.append("    \\end{tikzpicture}%")
    tex.append("    }")
    if is_en:
        tex.append("    \\caption[Sensitivity to temporal sampling rate (30 to 120 FPS)]{Sensitivity to temporal sampling rate ($30\\text{ to }120\\text{ FPS}$) in December 2025: (a) MOTA evolution in contrast to HOTA and IDF1; (b) detection stability ($\\text{DetA}$) versus temporal association variation ($\\text{AssA}$) and identity switches ($\\text{IDSW}$).}")
    else:
        tex.append("    \\caption[Sensibilidade à taxa de amostragem temporal (30 a 120 FPS)]{Sensibilidade à taxa de amostragem ($30\\text{ a }120\\text{ FPS}$) em Dezembro/2025: (a) evolução de MOTA em oposição a HOTA e IDF1; (b) estabilidade da detecção ($\\text{DetA}$) frente à variação da associação temporal ($\\text{AssA}$) e trocas de identidade ($\\text{IDSW}$).}")
    tex.append(f"    \\label{{{label_fig}}}")
    tex.append("\\end{figure*}")
    return "\n".join(tex)


def main():
    lang = comum.parse_lang_arg(description="Geração da Subseção 5.5")
    is_en = lang == "en"
    out_dir = comum.obter_pasta_saida_idioma(lang, SCRIPT_DIR.name)

    print("=" * 80)
    print(f"🔍 EXTRAÇÃO MODULAR DE DADOS: SUBSEÇÃO 5.5 (SENSIBILIDADE TEMPORAL E HOTA) ({lang.upper()} -> {out_dir.parent.name}/{out_dir.name})")
    print("=" * 80)

    # 1. Carregar dados
    dados = extrair_dados_subsecao5_5()
    print("✅ Dados de sensibilidade FPS carregados com sucesso.\n")

    # 2. Gerar tabela Markdown
    tab57_md = gerar_tabela_5_7_markdown(dados, lang=lang)
    print(tab57_md)
    print("\n" + "=" * 80 + "\n")

    # 3. Gerar artefatos LaTeX e TikZ
    tab57_tex = gerar_tabela_5_7_latex(dados, lang=lang)
    fig55_tikz_2x1 = gerar_figura_5_5_tikz(dados, lang=lang, layout="2x1")
    fig55_tikz_1x2 = gerar_figura_5_5_tikz(dados, lang=lang, layout="1x2")

    # 4. Salvar arquivos na pasta do idioma
    output_md_path = out_dir / "tabela5_7_decomposicao_hota_fps.md"
    output_tex_tab57 = out_dir / "tabela5_7_decomposicao_hota_fps.tex"
    pasta_fig55 = out_dir / "figura5_5_curvas_sensibilidade_fps"
    pasta_fig55_1x2 = out_dir / "figura5_5_curvas_sensibilidade_fps_1x2"

    # Compilação híbrida da Figura 5.5 nas subpastas dedicadas (2x1 padrão e 1x2 lado a lado)
    res_fig = comum.compilar_figura_hibrida_tikz(
        codigo_tikz_completo=fig55_tikz_2x1,
        pasta_figura=pasta_fig55,
        nome_base="figura5_5_curvas_sensibilidade_fps",
        largura_latex=r"0.60\textwidth",
        lang=lang,
    )
    res_fig_1x2 = comum.compilar_figura_hibrida_tikz(
        codigo_tikz_completo=fig55_tikz_1x2,
        pasta_figura=pasta_fig55_1x2,
        nome_base="figura5_5_curvas_sensibilidade_fps_1x2",
        largura_latex=r"\textwidth",
        lang=lang,
    )

    with open(output_md_path, "w", encoding="utf-8") as f:
        if is_en:
            f.write("# Consolidated Metrics - Subsection 5.5\n\n")
            f.write(tab57_md + "\n\n")
            f.write("## Figure 5.5: Sensitivity to Temporal Sampling Rate and HOTA Decomposition\n\n")
            f.write("![Figure 5.5](figura5_5_curvas_sensibilidade_fps/figura5_5_curvas_sensibilidade_fps.png)\n")
        else:
            f.write("# Métricas Consolidadas - Subseção 5.5\n\n")
            f.write(tab57_md + "\n\n")
            f.write("## Figura 5.5: Sensibilidade à Taxa de Amostragem Temporal e Decomposição HOTA\n\n")
            f.write("![Figura 5.5](figura5_5_curvas_sensibilidade_fps/figura5_5_curvas_sensibilidade_fps.png)\n")

    with open(output_tex_tab57, "w", encoding="utf-8") as f:
        f.write(tab57_tex + "\n")

    print(f"💾 Relatório Markdown salvo em: {output_md_path}")
    print(f"💾 Tabela 5.7 LaTeX salva em: {output_tex_tab57}")
    print(f"💾 Figura 5.5 (Subpasta 2x1):")
    print(f"   • PDF: {res_fig['pdf']}")
    print(f"   • PNG: {res_fig['png']}")
    print(f"   • LaTeX Wrapper (Overleaf): {res_fig['tex_wrapper']}")
    print(f"   • TikZ Fonte Original: {res_fig['tex_fonte']}")
    print(f"💾 Figura 5.5 (Subpasta 1x2):")
    print(f"   • PDF: {res_fig_1x2['pdf']}")
    print(f"   • PNG: {res_fig_1x2['png']}")
    print(f"   • LaTeX Wrapper (Overleaf): {res_fig_1x2['tex_wrapper']}")
    print(f"   • TikZ Fonte Original: {res_fig_1x2['tex_fonte']}")
    print("\n🎉 Processamento da Subseção 5.5 concluído com sucesso!")


if __name__ == "__main__":
    main()
