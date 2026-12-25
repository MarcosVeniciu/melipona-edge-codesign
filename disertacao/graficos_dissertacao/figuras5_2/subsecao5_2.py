#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Extração de Métricas e Geração da Subseção 5.2 da Dissertação:
"Síntese em Silício, Impactos da Quantização INT8 e Auditoria Forense na NPU Hailo-8L"

Utiliza o módulo compartilhado 'comum.py' para carregar dados dos CSVs e logs:
1. Tabela 5.2 (tab:pareamento_fp32_int8): Pareamento direto GPU FP32 vs NPU INT8
   (YOLO26n Standard vs YOLO26-Custom) com deltas, contextos, HEF e latência.
2. Tabela 5.3 (tab:auditoria_forense_deteccao): Síntese da auditoria forense a
   limiar conf_audit = 0.01 vs operacional (TPs, FPs, IoU, confiança média e ByteTrack).
3. Figura 5.2 (fig:curvas_confianca_fp32_int8): Gráficos TikZ com curvas de Precisão/Recall
   vs Threshold e razão sinal-ruído (TP vs FP).
"""

import os
import sys
from pathlib import Path

# Importação do módulo compartilhado
SCRIPT_DIR = Path(__file__).resolve().parent
GRAFICOS_DIR = SCRIPT_DIR.parent
sys.path.append(str(GRAFICOS_DIR))

import comum


def extrair_dados_subsecao5_2():
    """Carrega todos os dados necessários para a Subseção 5.2 a partir dos diretórios de testes."""
    
    # -------------------------------------------------------------------------
    # 1. Carregar validação GPU (FP32)
    # -------------------------------------------------------------------------
    path_gpu_custom = comum.TESTES_GPU_DIR / "yolo26n_custom" / "inferencia" / "batch_1" / "metricas_modelos_validacao.csv"
    path_gpu_standard = comum.TESTES_GPU_DIR / "yolo26n_standard" / "inferencia" / "batch_1" / "metricas_modelos_validacao.csv"
    
    met_gpu_custom = comum.carregar_metricas_csv(path_gpu_custom)
    met_gpu_standard = comum.carregar_metricas_csv(path_gpu_standard)
    
    # Metadados de log da GPU
    metadados_log_gpu = comum.extrair_metadados_suite_gpu()
    if "yolo26n_custom/inferencia/batch_1" not in metadados_log_gpu:
        raise KeyError("Tag 'yolo26n_custom/inferencia/batch_1' não encontrada em execucao_suite_gpu.log")
    if "yolo26n_standard/inferencia/batch_1" not in metadados_log_gpu:
        raise KeyError("Tag 'yolo26n_standard/inferencia/batch_1' não encontrada em execucao_suite_gpu.log")
    info_gpu_custom = metadados_log_gpu["yolo26n_custom/inferencia/batch_1"]
    info_gpu_standard = metadados_log_gpu["yolo26n_standard/inferencia/batch_1"]
    
    # -------------------------------------------------------------------------
    # 2. Carregar validação NPU Hailo-8L (INT8)
    # -------------------------------------------------------------------------
    path_npu_custom = comum.TESTES_RASPBERRY_DIR / "yolo26n_custom" / "inferencia" / "batch_1" / "metricas_modelos_validacao_hef.csv"
    path_npu_standard = comum.TESTES_RASPBERRY_DIR / "yolo26n_standard" / "inferencia" / "batch_1" / "metricas_modelos_validacao_hef.csv"
    
    met_npu_custom = comum.carregar_metricas_hef_csv(path_npu_custom)
    met_npu_standard = comum.carregar_metricas_hef_csv(path_npu_standard)
    
    # -------------------------------------------------------------------------
    # 3. Carregar Auditorias Forenses (Dezembro 120 FPS)
    # -------------------------------------------------------------------------
    aud_rtdetr_gpu = comum.carregar_auditoria_resumo(comum.TESTES_GPU_DIR / "rtdetr_l" / "auditoria" / "dezembro_120fps")
    aud_std_gpu = comum.carregar_auditoria_resumo(comum.TESTES_GPU_DIR / "yolo26n_standard" / "auditoria" / "dezembro_120fps")
    aud_std_npu = comum.carregar_auditoria_resumo(comum.TESTES_RASPBERRY_DIR / "yolo26n_standard" / "auditoria" / "dezembro_120fps")
    aud_cust_gpu = comum.carregar_auditoria_resumo(comum.TESTES_GPU_DIR / "yolo26n_custom" / "auditoria" / "dezembro_120fps")
    aud_cust_npu = comum.carregar_auditoria_resumo(comum.TESTES_RASPBERRY_DIR / "yolo26n_custom" / "auditoria" / "dezembro_120fps")
    
    return {
        "gpu_custom": {"metricas": met_gpu_custom, "info": info_gpu_custom},
        "gpu_standard": {"metricas": met_gpu_standard, "info": info_gpu_standard},
        "npu_custom": {"metricas": met_npu_custom, "compilacao": comum.METADADOS_COMPILACAO_HEF["yolo26n_custom"]},
        "npu_standard": {"metricas": met_npu_standard, "compilacao": comum.METADADOS_COMPILACAO_HEF["yolo26n_standard"]},
        "auditorias": {
            "rtdetr_gpu": aud_rtdetr_gpu,
            "std_gpu": aud_std_gpu,
            "std_npu": aud_std_npu,
            "cust_gpu": aud_cust_gpu,
            "cust_npu": aud_cust_npu,
        }
    }


FONTES_SUBSECAO_5_2 = [
    "testes_gpu/yolo26n_custom/inferencia/batch_1/metricas_modelos_validacao.csv",
    "testes_gpu/yolo26n_standard/inferencia/batch_1/metricas_modelos_validacao.csv",
    "testes_gpu/execucao_suite_gpu.log",
    "testes_raspberry/yolo26n_custom/inferencia/batch_1/metricas_modelos_validacao_hef.csv",
    "testes_raspberry/yolo26n_standard/inferencia/batch_1/metricas_modelos_validacao_hef.csv",
    "modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef",
    "modelos_raspberry/yolo26n_batch1_nivel_3.hef",
    "modelos_raspberry/relatorio_cientifico_compilacao_hailo_dissertacao.md",
    "testes_gpu/rtdetr_l/auditoria/dezembro_120fps/relatorio_auditoria_*.md",
    "testes_gpu/rtdetr_l/auditoria/dezembro_120fps/recall_por_confianca.csv",
    "testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/relatorio_auditoria_*.md",
    "testes_gpu/yolo26n_standard/auditoria/dezembro_120fps/recall_por_confianca.csv",
    "testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/relatorio_auditoria_*.md",
    "testes_raspberry/yolo26n_standard/auditoria/dezembro_120fps/recall_por_confianca.csv",
    "testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/relatorio_auditoria_*.md",
    "testes_gpu/yolo26n_custom/auditoria/dezembro_120fps/recall_por_confianca.csv",
    "testes_raspberry/yolo26n_custom/auditoria/dezembro_120fps/relatorio_auditoria_*.md",
    "testes_raspberry/yolo26n_custom/auditoria/dezembro_120fps/recall_por_confianca.csv",
]


def gerar_tabela_5_2_markdown(dados, lang: str = "pt"):
    """Gera a Tabela 5.2 em Markdown com o pareamento direto FP32 vs INT8."""
    is_en = comum.resolver_idioma(lang) == "en"
    md = []
    if is_en:
        md.append("## Table 5.2: Direct Pairing GPU (FP32) vs. Hailo-8L NPU (INT8) on Dataset V20 ($736 \\times 736$)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.2", "Direct Pairing GPU FP32 vs. NPU INT8 (Dataset V20)", FONTES_SUBSECAO_5_2, tipo="markdown", lang=lang))
        md.append("")
        md.append("| Model | Device | Format | Context / HEF | Class | Precision ($P$) | Recall ($R$) | $\\text{mAP}_{50}$ | $\\text{mAP}_{50\\text{--}95}$ | $\\Delta\\,\\text{mAP}_{50}$ | $\\Delta\\,\\text{mAP}_{50\\text{--}95}$ | Latency | FPS |")
    else:
        md.append("## Tabela 5.2: Pareamento Direto GPU (FP32) vs. NPU Hailo-8L (INT8) no Dataset V20 ($736 \\times 736$)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.2", "Pareamento Direto GPU FP32 vs. NPU INT8 (Dataset V20)", FONTES_SUBSECAO_5_2, tipo="markdown", lang=lang))
        md.append("")
        md.append("| Modelo | Dispositivo | Formato | Contexto / HEF | Classe | Precisão ($P$) | Revocação ($R$) | $\\text{mAP}_{50}$ | $\\text{mAP}_{50\\text{--}95}$ | $\\Delta\\,\\text{mAP}_{50}$ | $\\Delta\\,\\text{mAP}_{50\\text{--}95}$ | Latência | FPS |")
    md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

    modelos = [
        ("YOLO26-Custom ($P_3$-Only)", "gpu_custom", "npu_custom"),
        ("YOLO26n Standard ($P_3$--$P_5$)", "gpu_standard", "npu_standard"),
    ]

    classes_map = (
        [
            ("bee", "Bee (bee)"),
            ("pollen", "Pollen (pollen)"),
            ("TODAS", "Overall (All)"),
        ]
        if is_en
        else [
            ("bee", "Abelha (bee)"),
            ("pollen", "Pólen (pollen)"),
            ("TODAS", "Global (Todas)"),
        ]
    )

    for nome_modelo, k_gpu, k_npu in modelos:
        mg = dados[k_gpu]["metricas"]
        mn = dados[k_npu]["metricas"]
        info_g = dados[k_gpu]["info"]
        comp_n = dados[k_npu]["compilacao"]
        lat_n = mn["TODAS"]["tempo_medio_inf_ms"]
        fps_n = mn["TODAS"]["fps"]

        for c_key, c_nome in classes_map:
            # GPU
            p_g = mg[c_key]["precision"] * 100
            r_g = mg[c_key]["recall"] * 100
            map50_g = mg[c_key]["ap50"] * 100
            map95_g = mg[c_key]["ap50_95"] * 100

            # NPU
            p_n = mn[c_key]["precision"] * 100
            r_n = mn[c_key]["recall"] * 100
            map50_n = mn[c_key]["ap50"] * 100
            map95_n = mn[c_key]["ap50_95"] * 100

            d_map50 = map50_n - map50_g
            d_map95 = map95_n - map95_g

            sinal_50 = "+" if d_map50 > 0 else ""
            sinal_95 = "+" if d_map95 > 0 else ""

            # Linha GPU
            md.append(
                f"| **{nome_modelo}** | GPU RTX 5090 | FP32 | — | {c_nome} | "
                f"{p_g:.2f}% | {r_g:.2f}% | {map50_g:.2f}% | {map95_g:.2f}% | — | — | "
                f"{info_g['latencia_ms']:.2f} ms | {info_g['fps_gpu']:.1f} |"
            )
            # Linha NPU
            n_ctx = comp_n["contextos"]
            ctx_lbl = "Single" if n_ctx == 1 else f"Multi ({n_ctx} Ctx)"
            ctx_str = f"{comp_n['tamanho_mb']:.2f} MB / {comp_n['tamanho_mib']:.2f} MiB ({ctx_lbl})"
            md.append(
                f"| **{nome_modelo}** | {'Hailo-8L NPU' if is_en else 'NPU Hailo-8L'} | INT8 | {ctx_str} | {c_nome} | "
                f"{p_n:.2f}% | {r_n:.2f}% | {map50_n:.2f}% | {map95_n:.2f}% | "
                f"**{sinal_50}{d_map50:.2f} pp** | **{sinal_95}{d_map95:.2f} pp** | "
                f"{lat_n:.2f} ms | {fps_n:.1f} |"
            )
    md.append("")
    return "\n".join(md)


def gerar_tabela_5_2_latex(dados, lang: str = "pt"):
    """Gera a Tabela 5.2 em código LaTeX com booktabs compacta e ajustada a textwidth."""
    is_en = comum.resolver_idioma(lang) == "en"
    tex = []
    audit_title = (
        "Table 5.2: Direct Pairing GPU FP32 vs. NPU INT8 on Dataset V20"
        if is_en
        else "Tabela 5.2: Pareamento Direto GPU FP32 vs. NPU INT8 no Dataset V20"
    )
    tex.append(comum.gerar_bloco_auditoria("5.2", audit_title, FONTES_SUBSECAO_5_2, tipo="latex", lang=lang))
    tex.append("\\begin{table*}[htbp]")
    tex.append("    \\centering")
    tex.append("    \\small")
    tex.append("    \\setlength{\\tabcolsep}{6pt}")
    if is_en:
        tex.append("    \\caption[Paired comparison between RTX 5090 GPU and Hailo-8L NPU]{Paired comparison between NVIDIA RTX 5090 GPU (FP32) and Hailo-8L NPU (INT8) on Dataset V20 ($736 \\times 736\\text{ pixels}$, $B=1$). $\\text{mAP}$ values and variations ($\\Delta$) are in percentages (\\%).}")
    else:
        tex.append("    \\caption[Confronto pareado entre GPU RTX 5090 e NPU Hailo-8L]{Confronto pareado entre GPU RTX 5090 (FP32) e NPU Hailo-8L (INT8) no Dataset V20 ($736 \\times 736\\text{ pixels}$, $B=1$). Valores de $\\text{mAP}$ e variações ($\\Delta$) em porcentagem (\\%).}")
    tex.append("    \\label{tab:pareamento_fp32_int8}")
    tex.append("    \\resizebox{\\textwidth}{!}{%")
    tex.append("    \\begin{tabular}{l c c c c c c c c c}")
    tex.append("        \\toprule")
    if is_en:
        tex.append("        \\textbf{Model} & ")
        tex.append("        \\shortstack{\\textbf{Device}\\\\\\textbf{/ Mode}} & ")
        tex.append("        \\shortstack{\\textbf{Binary}\\\\\\textbf{(MB)}} & ")
        tex.append("        \\shortstack{\\textbf{Lat.}\\\\\\textbf{(ms)}} & ")
        tex.append("        \\textbf{FPS} & ")
        tex.append("        \\textbf{Class} & ")
    else:
        tex.append("        \\textbf{Modelo} & ")
        tex.append("        \\shortstack{\\textbf{Dispositivo}\\\\\\textbf{/ Modo}} & ")
        tex.append("        \\shortstack{\\textbf{Binário}\\\\\\textbf{(MB)}} & ")
        tex.append("        \\shortstack{\\textbf{Lat.}\\\\\\textbf{(ms)}} & ")
        tex.append("        \\textbf{FPS} & ")
        tex.append("        \\textbf{Classe} & ")
    tex.append("        \\shortstack{$\\text{mAP}$\\\\$_{50}$} & ")
    tex.append("        \\shortstack{$\\text{mAP}$\\\\$_{50\\text{--}95}$} & ")
    tex.append("        \\shortstack{$\\Delta\\text{mAP}$\\\\$_{50}$} & ")
    tex.append("        \\shortstack{$\\Delta\\text{mAP}$\\\\$_{50\\text{--}95}$} \\\\")
    tex.append("        \\midrule")

    blocos = [
        ("YOLO26-Custom ($P_3$-Only)", "gpu_custom", "npu_custom"),
        ("YOLO26n Standard ($P_3$--$P_5$)", "gpu_standard", "npu_standard"),
    ]

    classes_itens = (
        [
            ("bee", "Bee (\\textit{bee})"),
            ("pollen", "Pollen (\\textit{pollen})"),
            ("TODAS", "Overall (All)"),
        ]
        if is_en
        else [
            ("bee", "Abelha (\\textit{bee})"),
            ("pollen", "Pólen (\\textit{pollen})"),
            ("TODAS", "Global (Todas)"),
        ]
    )

    for nome_modelo, k_gpu, k_npu in blocos:
        mg = dados[k_gpu]["metricas"]
        mn = dados[k_npu]["metricas"]
        info_g = dados[k_gpu]["info"]
        comp_n = dados[k_npu]["compilacao"]
        lat_n = mn["TODAS"]["tempo_medio_inf_ms"]
        fps_n = mn["TODAS"]["fps"]

        # Exibir bloco do modelo
        for i, (c_key, c_nome) in enumerate(classes_itens):
            m50_g = mg[c_key]["ap50"] * 100
            m95_g = mg[c_key]["ap50_95"] * 100
            m50_n = mn[c_key]["ap50"] * 100
            m95_n = mn[c_key]["ap50_95"] * 100

            d50 = m50_n - m50_g
            d95 = m95_n - m95_g

            s50 = "+" if d50 > 0 else ""
            s95 = "+" if d95 > 0 else ""

            d50_val_str = f"{s50}{comum.fmt_num(d50, 2, lang=lang)}"
            d95_val_str = f"{s95}{comum.fmt_num(d95, 2, lang=lang)}"
            d50_fmt = f"\\textbf{{{d50_val_str}}}" if abs(d50) < 2.0 else d50_val_str
            d95_fmt = f"\\textbf{{{d95_val_str}}}" if abs(d95) < 2.0 else d95_val_str

            m50_g_str = comum.fmt_num(m50_g, 2, lang=lang)
            m95_g_str = comum.fmt_num(m95_g, 2, lang=lang)
            m50_n_str = comum.fmt_num(m50_n, 2, lang=lang)
            m95_n_str = comum.fmt_num(m95_n, 2, lang=lang)
            lat_g_str = comum.fmt_num(info_g["latencia_ms"], 2, lang=lang)
            fps_g_str = comum.fmt_num(info_g["fps_gpu"], 1, lang=lang)
            lat_n_str = comum.fmt_num(lat_n, 2, lang=lang)
            fps_n_str = comum.fmt_num(fps_n, 1, lang=lang)
            hef_str = comum.fmt_num(comp_n["tamanho_mb"], 2, lang=lang)

            if i == 0:
                tex.append(f"        \\multirow{{6}}{{*}}{{{nome_modelo}}} & GPU FP32 & --- & {lat_g_str} & {fps_g_str} & {c_nome} & {m50_g_str} & {m95_g_str} & --- & --- \\\\")
                tex.append(f"        & NPU INT8 & {hef_str} & {lat_n_str} & {fps_n_str} & {c_nome} & {m50_n_str} & {m95_n_str} & {d50_fmt} & {d95_fmt} \\\\")
            else:
                tex.append(f"        & GPU FP32 & --- & {lat_g_str} & {fps_g_str} & {c_nome} & {m50_g_str} & {m95_g_str} & --- & --- \\\\")
                tex.append(f"        & NPU INT8 & {hef_str} & {lat_n_str} & {fps_n_str} & {c_nome} & {m50_n_str} & {m95_n_str} & {d50_fmt} & {d95_fmt} \\\\")
        tex.append("        \\midrule")

    tex[-1] = "        \\bottomrule"  # Substitui o último midrule por bottomrule
    tex.append("    \\end{tabular}%")
    tex.append("    }")
    tex.append("    \\vspace{1.5mm}")
    if is_en:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Note:} Static validation evaluation paired on Dataset V20 ($736 \times 736\text{ pixels}$, $B=1$; PyTorch FP32 with \texttt{quantize=None} vs.\ Hailo-8L INT8). Compiled binary sizes in decimal Megabytes ($10^6\text{ B}$) and binary Mebibytes ($2^{20}\text{ B}$): YOLO26-Custom occupies $3.01\text{ MB}$ ($2.87\text{ MiB}$, $1\text{ context}$ at pre-activation \texttt{Conv2D} end-nodes; $27.9\%$ SRAM, $0.0\text{ Mbps}$ DDR); YOLO26n Standard occupies $13.45\text{ MB}$ ($12.83\text{ MiB}$, $4\text{ contexts}$ at decoupled \texttt{Mul\_2 + Sigmoid} end-nodes in $B=1$, with $47.6\%$ mean / $72.7\%$ peak SRAM, $9.30\text{ Mbps}$ DDR, and $50.58\text{ Mbps}$ inter-context traffic; $7\text{ contexts}$, $48.8\%$ mean / $72.7\%$ peak SRAM in the $B=8$ DFC profile of $12.95\text{ MB}$). Post-processing runs vectorized Python/NumPy decoding + OpenCV C++ NMS on host.}")
    else:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Nota:} Avaliação estática de validação pareada no Dataset V20 ($736 \times 736\text{ pixels}$, $B=1$; PyTorch FP32 com \texttt{quantize=None} vs.\ Hailo-8L INT8). Tamanhos dos binários compilados em Megabytes decimais ($10^6\text{ B}$) e Mebibytes binários ($2^{20}\text{ B}$): YOLO26-Custom ocupa $3{,}01\text{ MB}$ ($2{,}87\text{ MiB}$, $1\text{ contexto}$ em nós \texttt{Conv2D} pré-ativação; $27{,}9\%$ SRAM, $0{,}0\text{ Mbps}$ DDR); YOLO26n Standard ocupa $13{,}45\text{ MB}$ ($12{,}83\text{ MiB}$, $4\text{ contextos}$ com nós desacoplados \texttt{Mul\_2 + Sigmoid} em $B=1$, média $47{,}6\%$ / pico $72{,}7\%$ SRAM, $9{,}30\text{ Mbps}$ DDR e $50{,}58\text{ Mbps}$ inter-contexto; $7\text{ contextos}$ e $48{,}8\%$ / $72{,}7\%$ SRAM no perfilador DFC da síntese $B=8$ de $12{,}95\text{ MB}$). Pós-processamento via decodificação vetorizada Python/NumPy + NMS em OpenCV C++ no host.}")
    tex.append("\\end{table*}")
    return "\n".join(tex)


def gerar_tabela_5_3_markdown(dados, lang: str = "pt"):
    """Gera a Tabela 5.3 em Markdown com os laudos do diagnóstico a conf = 0.01."""
    is_en = comum.resolver_idioma(lang) == "en"
    md = []
    if is_en:
        md.append("## Table 5.3: Frame-by-Frame Diagnostic Inspection (December 120 FPS, 6,815 GTs)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.2", "Table 5.3: Frame-by-Frame Diagnostic Inspection", FONTES_SUBSECAO_5_2, tipo="markdown", lang=lang))
        md.append("")
        md.append("| Model / Platform | Format | Recall (0.01) | Precision (0.01) | Mean TP IoU | Mean TP Conf. | Mean FP Conf. | Conf. Gap ($\\Delta$) | TP (Tracker) | FP (Tracker) | FP Filtering |")
    else:
        md.append("## Tabela 5.3: Diagnóstico e Inspeção Quadro a Quadro (Dezembro 120 FPS, 6.815 GTs)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.2", "Tabela 5.3: Diagnóstico e Inspeção Quadro a Quadro", FONTES_SUBSECAO_5_2, tipo="markdown", lang=lang))
        md.append("")
        md.append("| Modelo / Plataforma | Formato | Recall (0.01) | Precisão (0.01) | IoU Médio TP | Conf. Média TP | Conf. Média FP | Gap Confiança ($\\Delta$) | TP (Tracker) | FP (Tracker) | Filtragem FP |")
    md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

    auds = [
        ("RT-DETR-l (Baseline)", "GPU (PyTorch)", dados["auditorias"]["rtdetr_gpu"]),
        ("YOLO26n Standard", "GPU (PyTorch)", dados["auditorias"]["std_gpu"]),
        ("YOLO26n Standard", "NPU (Hailo INT8)", dados["auditorias"]["std_npu"]),
        ("YOLO26-Custom", "GPU (PyTorch)", dados["auditorias"]["cust_gpu"]),
        ("YOLO26-Custom", "NPU (Hailo INT8)", dados["auditorias"]["cust_npu"]),
    ]

    for nome, plat, a in auds:
        gap = a["conf_media_tp"] - a["conf_media_fp"]
        fp_filtrados = a["fp_detector"] - a["fp_tracker"]
        taxa_filtro = (fp_filtrados / a["fp_detector"] * 100) if a["fp_detector"] > 0 else 0.0

        recall_str = f"{comum.fmt_num(a['recall_detector_001'], 2, lang=lang)}%"
        prec_str = f"{comum.fmt_num(a['prec_detector_001'], 2, lang=lang)}%"
        iou_str = comum.fmt_num(a["iou_medio_tp"], 4, lang=lang)
        conf_tp_str = comum.fmt_num(a["conf_media_tp"], 4, lang=lang)
        conf_fp_str = comum.fmt_num(a["conf_media_fp"], 4, lang=lang)
        gap_sign = "+" if gap >= 0 else ""
        gap_str = f"{gap_sign}{comum.fmt_num(gap, 4, lang=lang)}"
        tp_str = comum.fmt_int(a["tp_tracker"], lang=lang)
        fp_filt_str = comum.fmt_int(fp_filtrados, lang=lang)
        taxa_str = f"{comum.fmt_num(taxa_filtro, 1, lang=lang)}%"

        md.append(
            f"| **{nome}** | {plat} | {recall_str} | {prec_str} | "
            f"{iou_str} | {conf_tp_str} | {conf_fp_str} | "
            f"**{gap_str}** | {tp_str} | {a['fp_tracker']} | "
            f"{fp_filt_str} ({taxa_str}) |"
        )
    md.append("")
    return "\n".join(md)


def gerar_tabela_5_3_latex(dados, lang: str = "pt"):
    """Gera a Tabela 5.3 em código LaTeX com booktabs."""
    is_en = comum.resolver_idioma(lang) == "en"
    tex = []
    audit_title = (
        "Table 5.3: Frame-by-Frame Diagnostics in December (120 FPS)"
        if is_en
        else "Tabela 5.3: Diagnóstico Quadro a Quadro em Dezembro (120 FPS)"
    )
    tex.append(comum.gerar_bloco_auditoria("5.2", audit_title, FONTES_SUBSECAO_5_2, tipo="latex", lang=lang))
    tex.append("\\begin{table*}[tbp]")
    tex.append("    \\centering")
    tex.append("    \\small")
    tex.append("    \\setlength{\\tabcolsep}{4.0pt}")
    if is_en:
        tex.append("    \\caption[Frame-by-frame inspection and signal-to-noise ratio under open threshold]{Frame-by-frame inspection in December 2025 ($120\\text{ FPS}$, $7,157$ frames, $6,815$ ground-truth annotations): signal-to-noise ratio under open threshold ($\\tau = 0.01$) and post-ByteTrack retention. Rate, recall, and precision values are expressed as percentages (\\%).}")
    else:
        tex.append("    \\caption[Inspeção quadro a quadro e relação sinal-ruído sob limiar aberto]{Inspeção quadro a quadro em Dezembro/2025 ($120\\text{ FPS}$, $7.157$ quadros, $6.815$ anotações de referência): relação sinal-ruído sob limiar aberto ($\\tau = 0{,}01$) e retenção pós-ByteTrack. Valores de taxa, revocação e precisão expressos em porcentagem (\\%).}")
    tex.append("    \\label{tab:auditoria_forense_deteccao}")
    tex.append("    \\resizebox{\\textwidth}{!}{%")
    tex.append("    \\begin{tabular}{l l c c c c c c c c}")
    tex.append("        \\toprule")
    if is_en:
        tex.append("        & & \\multicolumn{5}{c}{\\textbf{Raw Detector Output ($\\tau = 0.01$)}} & \\multicolumn{3}{c}{\\textbf{Post-Tracker (ByteTrack)}} \\\\")
        tex.append("        \\cmidrule(lr){3-7} \\cmidrule(lr){8-10}")
        tex.append("        \\textbf{Model} & \\textbf{Plat.} & \\shortstack{\\textbf{Recall}\\\\\\textbf{(\\%)}} & \\shortstack{\\textbf{Prec.}\\\\\\textbf{(\\%)}} & \\shortstack{\\textbf{TP}\\\\\\textbf{IoU}} & $\\overline{\\text{Conf}}_{\\text{TP}}$ & $\\overline{\\text{Conf}}_{\\text{FP}}$ & \\textbf{TP} & \\textbf{FP} & \\shortstack{\\textbf{FP Filter}\\\\\\textbf{(\\%)}} \\\\")
    else:
        tex.append("        & & \\multicolumn{5}{c}{\\textbf{Saída Bruta do Detector ($\\tau = 0{,}01$)}} & \\multicolumn{3}{c}{\\textbf{Pós-Rastreador (ByteTrack)}} \\\\")
        tex.append("        \\cmidrule(lr){3-7} \\cmidrule(lr){8-10}")
        tex.append("        \\textbf{Modelo} & \\textbf{Plat.} & \\shortstack{\\textbf{Recall}\\\\\\textbf{(\\%)}} & \\shortstack{\\textbf{Prec.}\\\\\\textbf{(\\%)}} & \\shortstack{\\textbf{IoU}\\\\\\textbf{TP}} & $\\overline{\\text{Conf}}_{\\text{TP}}$ & $\\overline{\\text{Conf}}_{\\text{FP}}$ & \\textbf{TP} & \\textbf{FP} & \\shortstack{\\textbf{Filtro}\\\\\\textbf{FP (\\%)}} \\\\")
    tex.append("        \\midrule")

    auds = [
        ("RT-DETR-l (Baseline)", "GPU", dados["auditorias"]["rtdetr_gpu"]),
        ("YOLO26n Standard", "GPU", dados["auditorias"]["std_gpu"]),
        ("YOLO26n Standard", "NPU INT8", dados["auditorias"]["std_npu"]),
        ("YOLO26-Custom", "GPU", dados["auditorias"]["cust_gpu"]),
        ("YOLO26-Custom", "NPU INT8", dados["auditorias"]["cust_npu"]),
    ]

    for nome, plat, a in auds:
        fp_filtrados = a["fp_detector"] - a["fp_tracker"]
        taxa = (fp_filtrados / a["fp_detector"] * 100) if a["fp_detector"] > 0 else 0.0

        # Destaque de precisão anômala do RT-DETR devido a queries
        prec_val_str = comum.fmt_num(a["prec_detector_001"], 2, lang=lang)
        prec_str = f"\\textbf{{{prec_val_str}}}*" if "RT-DETR" in nome else prec_val_str

        rec_str = comum.fmt_num(a["recall_detector_001"], 2, lang=lang)
        iou_str = comum.fmt_num(a["iou_medio_tp"], 4, lang=lang)
        conf_tp_str = comum.fmt_num(a["conf_media_tp"], 4, lang=lang)
        conf_fp_str = comum.fmt_num(a["conf_media_fp"], 4, lang=lang)
        tp_milhar = comum.fmt_int(a["tp_tracker"], lang=lang)
        taxa_str = comum.fmt_num(taxa, 1, lang=lang)

        tex.append(
            f"        {nome} & {plat} & {rec_str} & {prec_str} & "
            f"{iou_str} & {conf_tp_str} & {conf_fp_str} & "
            f"{tp_milhar} & {a['fp_tracker']} & {taxa_str} \\\\"
        )

    tex.append("        \\bottomrule")
    tex.append("    \\end{tabular}%")
    tex.append("    }")
    tex.append("    \\vskip 3pt")
    tex.append("    {\\footnotesize\\raggedright")
    curva_rtdetr = dados["auditorias"]["rtdetr_gpu"]["curva_confianca"]
    prec_015 = next((r["precision"] for r in curva_rtdetr if abs(r["threshold"] - 0.15) < 1e-3), 93.81)
    prec_015_str = comum.fmt_num(prec_015, 2, lang=lang, math_tex=True)
    if is_en:
        nota_tex = (
            r"    \noindent *Fixed emission of 300 queries per frame with $\overline{\text{Conf}}_{\text{FP}} \approx 0.019$; "
            r"under $\tau \ge 0.15$, precision reaches $" + prec_015_str + r"\%$. "
            r"Evaluation performed on the continuous December 2025 MOT test segment (14:59:50).\par}"
        )
    else:
        nota_tex = (
            r"    \noindent *Emissão fixa de 300 consultas (\textit{queries}) por quadro com $\overline{\text{Conf}}_{\text{FP}} \approx 0{,}019$; "
            r"sob $\tau \ge 0{,}15$, a precisão atinge $" + prec_015_str + r"\%$. "
            r"Avaliação realizada sobre o segmento contínuo de Teste MOT de Dezembro/2025 (14h59min50s).\par}"
        )
    tex.append(nota_tex)
    tex.append("\\end{table*}")
    return "\n".join(tex)


def gerar_figura_5_2_tikz(dados, lang: str = "pt", layout: str = "2x1"):
    """
    Gera a Figura 5.2 em TikZ com \\usetikzlibrary{arrows.meta,patterns}.
    Composto por dois painéis desobstruídos:
    (a) Curvas de Precisão e Recall em função do limiar tau in [0.0, 1.0] (Custom vs Standard em INT8).
    (b) Dispersão / barras comparativas de Confiança Média TP vs FP e IoU (Qualidade de Sinal).
    layout: '2x1' (empilhados, 2 linhas x 1 coluna) ou '1x2' (lado a lado, 1 linha x 2 colunas).
    """
    if layout not in ("2x1", "1x2"):
        raise ValueError(f"Layout inválido: '{layout}'. Use '2x1' ou '1x2'.")
    is_en = comum.resolver_idioma(lang) == "en"
    shift_b = "(0, -7.5)" if layout == "2x1" else "(8.4, 0)"
    label_fig = "fig:curvas_confianca_fp32_int8" if layout == "2x1" else "fig:curvas_confianca_fp32_int8_1x2"
    tex = []
    audit_title = (
        "Figure 5.2: Confidence Curves and Signal-to-Noise Ratio on Hailo-8L NPU"
        if is_en
        else "Figura 5.2: Curvas de Confiança e Razão Sinal-Ruído na NPU Hailo-8L"
    )
    tex.append(comum.gerar_bloco_auditoria("5.2", audit_title, FONTES_SUBSECAO_5_2, tipo="latex", lang=lang))
    tex.append("% Requer: \\usetikzlibrary{arrows.meta,patterns}")
    tex.append("\\begin{figure*}[htbp]")
    tex.append("    \\centering")
    tex.append("    \\resizebox{\\textwidth}{!}{%")
    tex.append("    \\begin{tikzpicture}[")
    tex.append("        x=0.92cm, y=0.92cm,")
    tex.append("        >=Stealth,")
    tex.append("        every node/.style={font=\\small}")
    tex.append("    ]")
    tex.append("")
    tex.append("        % ==================================================================")
    tex.append("        % PAINEL (a): Curvas de Recall e Precisão vs. Limiar de Confiança")
    tex.append("        % Origem: recall_por_confianca.csv (NPU Hailo-8L INT8)")
    tex.append("        \\begin{scope}[shift={(0,0)}]")
    tex.append("            % Título mais conciso e elevado")
    if is_en:
        tex.append(r"            \node[font=\normalsize\bfseries, text=black!90] at (3.0, 5.50) {(a) Threshold Resilience ($\tau$)};")
    else:
        tex.append(r"            \node[font=\normalsize\bfseries, text=black!90] at (3.0, 5.50) {(a) Resiliência ao Limiar $\tau$};")
    tex.append("")
    tex.append("            % Grade (Escala de 0.0 a 1.0)")
    tex.append("            \\draw[step=1cm, gray!20, very thin] (0, 0) grid (6.0, 4.5);")
    tex.append("            \\foreach \\y/\\lbl in {0/0\\%, 1.125/25\\%, 2.25/50\\%, 3.375/75\\%, 4.5/100\\%} {")
    tex.append("                \\draw[gray!35, thin] (0, \\y) -- (6.0, \\y);")
    tex.append("                \\node[left, font=\\footnotesize, text=gray!85] at (-0.08, \\y) {\\lbl};")
    tex.append("            }")
    if is_en:
        tex.append("            \\foreach \\x/\\val in {0/0.0, 1.2/0.2, 2.4/0.4, 3.6/0.6, 4.8/0.8, 6.0/1.0} {")
    else:
        tex.append("            \\foreach \\x/\\val in {0/{0,0}, 1.2/{0,2}, 2.4/{0,4}, 3.6/{0,6}, 4.8/{0,8}, 6.0/{1,0}} {")
    tex.append("                \\draw[gray!35, thin] (\\x, 0) -- (\\x, 4.5);")
    tex.append("                \\node[below, font=\\footnotesize, text=gray!85] at (\\x, -0.08) {\\val};")
    tex.append("            }")
    tex.append("")
    tex.append("            % Eixos")
    tex.append("            \\draw[->, thick, color=black!80] (0, 0) -- (6.3, 0);")
    if is_en:
        tex.append(r"            \node[below=16pt, font=\small\bfseries, text=black!90] at (3.0, 0) {Confidence Threshold ($\tau$)};")
        tex.append("            \\draw[->, thick, color=black!80] (0, 0) -- (0, 4.8) node[above, font=\\small\\bfseries] {Rate [\\%]};")
    else:
        tex.append(r"            \node[below=16pt, font=\small\bfseries, text=black!90] at (3.0, 0) {Limiar de Confiança ($\tau$)};")
        tex.append("            \\draw[->, thick, color=black!80] (0, 0) -- (0, 4.8) node[above, font=\\small\\bfseries] {Taxa [\\%]};")
    tex.append("")
    tex.append("            % Faixa Operacional do Tracker (0.15 a 0.35)")
    tex.append("            \\draw[fill=blue!8, draw=blue!30, dashed] (0.90, 0) rectangle (2.10, 4.5);")
    tex.append("")

    # Curvas da Custom NPU (Mapeadas de 0.0 a 1.0 para 0 a 6.0cm)
    c_curva_cust = dados["auditorias"]["cust_npu"]["curva_confianca"]
    pontos_rec_cust = []
    pontos_prec_cust = []
    for row in c_curva_cust:
        if row["threshold"] > 1.001:
            continue
        x_pt = row["threshold"] * 6.0
        y_rec = (row["recall"] / 100.0) * 4.5
        y_prec = (row["precision"] / 100.0) * 4.5
        pontos_rec_cust.append(f"({x_pt:.2f}, {y_rec:.2f})")
        pontos_prec_cust.append(f"({x_pt:.2f}, {y_prec:.2f})")

    # Curvas da Standard NPU
    c_curva_std = dados["auditorias"]["std_npu"]["curva_confianca"]
    pontos_rec_std = []
    pontos_prec_std = []
    for row in c_curva_std:
        if row["threshold"] > 1.001:
            continue
        x_pt = row["threshold"] * 6.0
        y_rec = (row["recall"] / 100.0) * 4.5
        y_prec = (row["precision"] / 100.0) * 4.5
        pontos_rec_std.append(f"({x_pt:.2f}, {y_rec:.2f})")
        pontos_prec_std.append(f"({x_pt:.2f}, {y_prec:.2f})")

    if pontos_rec_cust:
        tex.append("            % Curvas YOLO26-Custom NPU INT8")
        tex.append(f"            \\draw[thick, color=teal!85!black] {' -- '.join(pontos_rec_cust)};")
        tex.append(f"            \\draw[thick, dashed, color=teal!85!black] {' -- '.join(pontos_prec_cust)};")

    if pontos_rec_std:
        tex.append("            % Curvas YOLO26n Standard NPU INT8")
        tex.append(f"            \\draw[thick, color=purple!80!black] {' -- '.join(pontos_rec_std)};")
        tex.append(f"            \\draw[thick, dashed, color=purple!80!black] {' -- '.join(pontos_prec_std)};")

    prec_lbl = "Precision" if is_en else "Precisão"
    rec_lbl = "Recall" if is_en else "Revocação"
    tex.append("")
    tex.append("            % Legenda Painel (a) compacta (sem repetição de INT8)")
    tex.append("            \\draw[fill=white, draw=gray!40, rounded corners=2pt] (0.12, 0.12) rectangle (4.05, 1.80);")
    tex.append("            \\draw[thick, color=teal!85!black] (0.30, 1.48) -- (0.80, 1.48);")
    tex.append(f"            \\node[right, font=\\scriptsize] at (0.85, 1.48) {{{rec_lbl} (Custom)}};")
    tex.append("            \\draw[thick, dashed, color=teal!85!black] (0.30, 1.13) -- (0.80, 1.13);")
    tex.append(f"            \\node[right, font=\\scriptsize] at (0.85, 1.13) {{{prec_lbl} (Custom)}};")
    tex.append("            \\draw[thick, color=purple!80!black] (0.30, 0.78) -- (0.80, 0.78);")
    tex.append(f"            \\node[right, font=\\scriptsize] at (0.85, 0.78) {{{rec_lbl} (Standard)}};")
    tex.append("            \\draw[thick, dashed, color=purple!80!black] (0.30, 0.43) -- (0.80, 0.43);")
    tex.append(f"            \\node[right, font=\\scriptsize] at (0.85, 0.43) {{{prec_lbl} (Standard)}};")
    tex.append("            % Rótulo centralizado em 2 linhas acima da legenda e abaixo das curvas, sem cortes")
    if is_en:
        tex.append(r"            \node[text=blue!70!black, font=\scriptsize\bfseries, fill=blue!8, inner sep=1.5pt, align=center, rotate=90] at (1.50, 3.08) {ByteTrack\\[-1pt]Window};")
    else:
        tex.append(r"            \node[text=blue!70!black, font=\scriptsize\bfseries, fill=blue!8, inner sep=1.5pt, align=center, rotate=90] at (1.50, 3.08) {Janela\\[-1pt]ByteTrack};")
    tex.append("        \\end{scope}")
    tex.append("")
    tex.append("        % ==================================================================")
    tex.append("        % PAINEL (b): Razão Sinal-Ruído (Confiança TP vs FP e IoU Médio)")
    tex.append("        % ==================================================================")
    tex.append(f"        \\begin{{scope}}[shift={{{shift_b}}}]")
    tex.append("            % Título mais conciso e elevado")
    if is_en:
        tex.append(r"            \node[font=\normalsize\bfseries, text=black!90] at (3.0, 5.50) {(b) Signal-to-Noise and Fidelity (IoU)};")
    else:
        tex.append(r"            \node[font=\normalsize\bfseries, text=black!90] at (3.0, 5.50) {(b) Sinal-Ruído e Fidelidade (IoU)};")
    tex.append("")
    tex.append("            % Grade")
    tex.append("            \\draw[step=1cm, gray!20, very thin] (0, 0) grid (6.0, 4.5);")
    if is_en:
        tex.append("            \\foreach \\y/\\lbl in {0/0.00, 1.125/0.25, 2.25/0.50, 3.375/0.75, 4.5/1.00} {")
    else:
        tex.append("            \\foreach \\y/\\lbl in {0/{0,00}, 1.125/{0,25}, 2.25/{0,50}, 3.375/{0,75}, 4.5/{1,00}} {")
    tex.append("                \\draw[gray!35, thin] (0, \\y) -- (6.0, \\y);")
    tex.append("                \\node[left, font=\\footnotesize, text=gray!85] at (-0.08, \\y) {\\lbl};")
    tex.append("            }")
    tex.append("")
    tex.append("            % Eixos")
    tex.append("            \\draw[->, thick, color=black!80] (0, 0) -- (6.3, 0);")
    tex.append("            % Deslocado para below=34pt para evitar colisão com labels inclinados")
    if is_en:
        tex.append(r"            \node[below=34pt, font=\small\bfseries, text=black!90] at (3.0, 0) {Model and Platform};")
        tex.append("            \\draw[->, thick, color=black!80] (0, 0) -- (0, 4.8) node[above, font=\\small\\bfseries] {Score};")
    else:
        tex.append(r"            \node[below=34pt, font=\small\bfseries, text=black!90] at (3.0, 0) {Modelo e Plataforma};")
        tex.append("            \\draw[->, thick, color=black!80] (0, 0) -- (0, 4.8) node[above, font=\\small\\bfseries] {Escore};")
    tex.append("")
    tex.append("            % Barras e Pontos")

    itens_b = [
        ("RT-DETR-l", dados["auditorias"]["rtdetr_gpu"], 0.6),
        ("Std. GPU", dados["auditorias"]["std_gpu"], 1.8),
        ("Std. NPU", dados["auditorias"]["std_npu"], 3.0),
        ("Cust. GPU", dados["auditorias"]["cust_gpu"], 4.2),
        ("Cust. NPU", dados["auditorias"]["cust_npu"], 5.4),
    ]

    for nome_m, a_item, x_pos in itens_b:
        y_tp = a_item["conf_media_tp"] * 4.5
        y_fp = a_item["conf_media_fp"] * 4.5
        y_iou = a_item["iou_medio_tp"] * 4.5

        # Barras de Confiança
        tex.append(f"            % {nome_m}")
        tex.append(f"            \\draw[fill=blue!60!cyan, draw=blue!80!black] ({x_pos-0.22:.2f}, 0) rectangle ({x_pos-0.04:.2f}, {y_tp:.2f});")
        tex.append(f"            \\draw[fill=red!50!orange, draw=red!70!black, pattern=north east lines, pattern color=white] ({x_pos+0.04:.2f}, 0) rectangle ({x_pos+0.22:.2f}, {y_fp:.2f});")
        tex.append(f"            \\draw[fill=teal!20, draw=teal!80!black, thick] ({x_pos:.2f}, {y_iou:.2f}) circle (2.5pt);")
        tex.append(f"            \\node[below, font=\\scriptsize\\bfseries, rotate=30, anchor=north east] at ({x_pos+0.10:.2f}, -0.05) {{{nome_m}}};")
        tex.append("")

    tex.append("            % Legenda Painel (b) deslocada para a direita (0.80 a 6.05) para desobstruir o rótulo do eixo Y")
    tex.append("            \\draw[fill=white, draw=gray!40, rounded corners=2pt] (0.80, 4.66) rectangle (6.05, 5.14);")
    tex.append("            \\draw[fill=blue!60!cyan, draw=blue!80!black] (0.95, 4.78) rectangle (1.23, 5.00);")
    tex.append(r"            \node[right, font=\scriptsize] at (1.26, 4.89) {$\overline{\text{Conf}}_{\text{TP}}$};")
    tex.append("            \\draw[fill=red!50!orange, draw=red!70!black, pattern=north east lines, pattern color=white] (2.68, 4.78) rectangle (2.96, 5.00);")
    tex.append(r"            \node[right, font=\scriptsize] at (2.99, 4.89) {$\overline{\text{Conf}}_{\text{FP}}$};")
    tex.append("            \\draw[fill=teal!20, draw=teal!80!black, thick] (4.48, 4.89) circle (2.5pt);")
    tex.append(r"            \node[right, font=\scriptsize] at (4.65, 4.89) {$\overline{\text{IoU}}_{\text{TP}}$};")
    tex.append("        \\end{scope}")
    tex.append("")
    tex.append("    \\end{tikzpicture}%")
    tex.append("    }")
    if is_en:
        tex.append("    \\caption[Quantization diagnostics on the Hailo-8L NPU]{Quantization diagnostics on the Hailo-8L NPU: (a) Precision and Recall curves under varying confidence threshold $\\tau$; (b) score separation ($\\overline{\\text{Conf}}_{\\text{TP}}$ vs. $\\overline{\\text{Conf}}_{\\text{FP}}$) and spatial overlap ($\\overline{\\text{IoU}}_{\\text{TP}}$).}")
    else:
        tex.append("    \\caption[Diagnóstico de quantização na NPU Hailo-8L]{Diagnóstico de quantização na NPU Hailo-8L: (a) curvas de Precisão e Revocação (\\textit{Recall}) sob variação do limiar de confiança $\\tau$; (b) separação de escores ($\\overline{\\text{Conf}}_{\\text{TP}}$ vs. $\\overline{\\text{Conf}}_{\\text{FP}}$) e sobreposição espacial ($\\overline{\\text{IoU}}_{\\text{TP}}$).}")
    tex.append(f"    \\label{{{label_fig}}}")
    tex.append("\\end{figure*}")
    return "\n".join(tex)


def main():
    lang = comum.parse_lang_arg(description="Geração da Subseção 5.2")
    is_en = lang == "en"
    out_dir = comum.obter_pasta_saida_idioma(lang, SCRIPT_DIR.name)

    print("=" * 80)
    print(f"🔍 EXTRAÇÃO MODULAR DE DADOS: SUBSEÇÃO 5.2 (NPU HAILO-8L & AUDITORIA) ({lang.upper()} -> {out_dir.parent.name}/{out_dir.name})")
    print("=" * 80)

    # 1. Extração dos dados via módulo comum
    dados = extrair_dados_subsecao5_2()
    print("✅ Dados de validação FP32/INT8 e auditorias carregados com sucesso.\n")

    # 2. Gerar tabelas Markdown
    tab52_md = gerar_tabela_5_2_markdown(dados, lang=lang)
    tab53_md = gerar_tabela_5_3_markdown(dados, lang=lang)

    print(tab52_md)
    print("\n" + "-" * 80 + "\n")
    print(tab53_md)
    print("\n" + "=" * 80 + "\n")

    # 3. Gerar artefatos LaTeX e TikZ
    tab52_tex = gerar_tabela_5_2_latex(dados, lang=lang)
    tab53_tex = gerar_tabela_5_3_latex(dados, lang=lang)
    fig52_tikz_2x1 = gerar_figura_5_2_tikz(dados, lang=lang, layout="2x1")
    fig52_tikz_1x2 = gerar_figura_5_2_tikz(dados, lang=lang, layout="1x2")

    # 4. Salvar arquivos na pasta do idioma
    output_md_path = out_dir / "tabela5_2_e_5_3_npu_auditoria.md"
    output_tex_tab52 = out_dir / "tabela5_2_pareamento_fp32_int8.tex"
    output_tex_tab53 = out_dir / "tabela5_3_auditoria_forense_deteccao.tex"
    pasta_fig52 = out_dir / "figura5_2_curvas_confianca_fp32_int8"
    pasta_fig52_1x2 = out_dir / "figura5_2_curvas_confianca_fp32_int8_1x2"

    # Compilação híbrida da Figura 5.2 nas subpastas dedicadas (2x1 padrão e 1x2 lado a lado)
    res_fig = comum.compilar_figura_hibrida_tikz(
        codigo_tikz_completo=fig52_tikz_2x1,
        pasta_figura=pasta_fig52,
        nome_base="figura5_2_curvas_confianca_fp32_int8",
        largura_latex=r"0.60\textwidth",
        lang=lang,
    )
    res_fig_1x2 = comum.compilar_figura_hibrida_tikz(
        codigo_tikz_completo=fig52_tikz_1x2,
        pasta_figura=pasta_fig52_1x2,
        nome_base="figura5_2_curvas_confianca_fp32_int8_1x2",
        largura_latex=r"\textwidth",
        lang=lang,
    )

    with open(output_md_path, "w", encoding="utf-8") as f:
        if is_en:
            f.write("# Consolidated Metrics - Subsection 5.2\n\n")
            f.write(tab52_md + "\n\n")
            f.write(tab53_md + "\n\n")
            f.write("## Figure 5.2: Confidence Curves and Signal-to-Noise Ratio on the Hailo-8L NPU\n\n")
            f.write("![Figure 5.2](figura5_2_curvas_confianca_fp32_int8/figura5_2_curvas_confianca_fp32_int8.png)\n")
        else:
            f.write("# Métricas Consolidadas - Subseção 5.2\n\n")
            f.write(tab52_md + "\n\n")
            f.write(tab53_md + "\n\n")
            f.write("## Figura 5.2: Curvas de Confiança e Razão Sinal-Ruído na NPU Hailo-8L\n\n")
            f.write("![Figura 5.2](figura5_2_curvas_confianca_fp32_int8/figura5_2_curvas_confianca_fp32_int8.png)\n")

    with open(output_tex_tab52, "w", encoding="utf-8") as f:
        f.write(tab52_tex + "\n")

    with open(output_tex_tab53, "w", encoding="utf-8") as f:
        f.write(tab53_tex + "\n")

    print(f"💾 Relatório Markdown salvo em: {output_md_path}")
    print(f"💾 Tabela 5.2 LaTeX salva em: {output_tex_tab52}")
    print(f"💾 Tabela 5.3 LaTeX salva em: {output_tex_tab53}")
    print(f"💾 Figura 5.2 (Subpasta 2x1):")
    print(f"   • PDF: {res_fig['pdf']}")
    print(f"   • PNG: {res_fig['png']}")
    print(f"   • LaTeX Wrapper (Overleaf): {res_fig['tex_wrapper']}")
    print(f"   • TikZ Fonte Original: {res_fig['tex_fonte']}")
    print(f"💾 Figura 5.2 (Subpasta 1x2):")
    print(f"   • PDF: {res_fig_1x2['pdf']}")
    print(f"   • PNG: {res_fig_1x2['png']}")
    print(f"   • LaTeX Wrapper (Overleaf): {res_fig_1x2['tex_wrapper']}")
    print(f"   • TikZ Fonte Original: {res_fig_1x2['tex_fonte']}")
    print("\n🎉 Processamento da Subseção 5.2 concluído com sucesso!")


if __name__ == "__main__":
    main()
