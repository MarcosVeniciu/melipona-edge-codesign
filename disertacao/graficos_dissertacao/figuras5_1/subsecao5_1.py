#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Extração de Métricas e Geração da Subseção 5.1 da Dissertação:
"Desempenho Estático dos Detectores em GPU: Ablação Espacial e Poda Estrutural"

Refatorado para consumir o módulo compartilhado 'comum.py':
1. Métricas de validação: lidas diretamente dos CSVs via comum.carregar_metricas_csv().
2. Métricas de eficiência: extraídas do log via comum.extrair_metadados_suite_gpu().
3. Fronteira de Pareto: calculada via comum.calcular_fronteira_pareto().
4. Destaques da tabela LaTeX e rótulos TikZ calculados de forma 100% dinâmica.
"""

import os
import sys
from pathlib import Path

# Importação do módulo comum
SCRIPT_DIR = Path(__file__).resolve().parent
GRAFICOS_DIR = SCRIPT_DIR.parent
sys.path.append(str(GRAFICOS_DIR))

import comum

# Metadados de identificação e enquadramento dos 7 modelos avaliados
MODEL_CATALOG = [
    {
        "id": "yolo26n_custom",
        "nome_display": "YOLO26-Custom",
        "nome_display_en": "YOLO26-Custom",
        "nome_latex": "YOLO26-Custom ($P_3$-Only)",
        "nome_latex_en": "YOLO26-Custom ($P_3$-Only)",
        "estrategia": "ROI $720 \\times 720$ (V20)",
        "estrategia_en": "ROI $720 \\times 720$ (V20)",
        "csv_path": comum.TESTES_GPU_DIR / "yolo26n_custom" / "inferencia" / "batch_1" / "metricas_modelos_validacao.csv",
        "test_tag": "yolo26n_custom/inferencia/batch_1",
        "label_bee_pos": "below",
        "label_pol_pos": "below",
    },
    {
        "id": "yolo11n",
        "nome_display": "YOLO11n",
        "nome_display_en": "YOLO11n",
        "nome_latex": "YOLO11n",
        "nome_latex_en": "YOLO11n",
        "estrategia": "ROI $720 \\times 720$ (V20)",
        "estrategia_en": "ROI $720 \\times 720$ (V20)",
        "csv_path": comum.TESTES_GPU_DIR / "yolo11n" / "inferencia" / "batch_1" / "metricas_modelos_validacao.csv",
        "test_tag": "yolo11n/inferencia/batch_1",
        "label_bee_pos": "above",
        "label_pol_pos": "above",
    },
    {
        "id": "yolo26n_standard",
        "nome_display": "YOLO26n Standard",
        "nome_display_en": "YOLO26n Standard",
        "nome_latex": "YOLO26n Standard ($P_3$--$P_5$)",
        "nome_latex_en": "YOLO26n Standard ($P_3$--$P_5$)",
        "estrategia": "ROI $720 \\times 720$ (V20)",
        "estrategia_en": "ROI $720 \\times 720$ (V20)",
        "csv_path": comum.TESTES_GPU_DIR / "yolo26n_standard" / "inferencia" / "batch_1" / "metricas_modelos_validacao.csv",
        "test_tag": "yolo26n_standard/inferencia/batch_1",
        "label_bee_pos": "left",
        "label_pol_pos": "above right",
    },
    {
        "id": "yolo26n_sahi",
        "nome_display": "YOLO26n SAHI",
        "nome_display_en": "YOLO26n SAHI",
        "nome_latex": "YOLO26n SAHI ($6\\times$ Fatias)",
        "nome_latex_en": "YOLO26n SAHI ($6\\times$ Tiles)",
        "estrategia": "Fatias $640 \\times 640$ (V15)",
        "estrategia_en": "Tiles $640 \\times 640$ (V15)",
        "csv_path": comum.TESTES_GPU_DIR / "yolo26n_sahi" / "inferencia" / "batch_1" / "metricas_modelos_validacao.csv",
        "test_tag": "yolo26n_sahi/inferencia/batch_1",
        "label_bee_pos": "above right",
        "label_pol_pos": "left",
    },
    {
        "id": "yolo26n_nativo",
        "nome_display": "YOLO26n Nativo",
        "nome_display_en": "YOLO26n Native",
        "nome_latex": "YOLO26n Nativo",
        "nome_latex_en": "YOLO26n Native",
        "estrategia": "Integral $1280 \\times 720$ (V16)",
        "estrategia_en": "Full-Frame $1280 \\times 720$ (V16)",
        "csv_path": comum.TESTES_GPU_DIR / "yolo26n_nativo" / "inferencia" / "batch_1" / "metricas_modelos_validacao.csv",
        "test_tag": "yolo26n_nativo/inferencia/batch_1",
        "label_bee_pos": "below right",
        "label_pol_pos": "below",
    },
    {
        "id": "rtdetr_l",
        "nome_display": "RT-DETR-l (Baseline)",
        "nome_display_en": "RT-DETR-l (Baseline)",
        "nome_latex": "RT-DETR-l (Baseline Transformer)",
        "nome_latex_en": "RT-DETR-l (Transformer Baseline)",
        "estrategia": "ROI $720 \\times 720$ (V19)",
        "estrategia_en": "ROI $720 \\times 720$ (V19)",
        "csv_path": comum.TESTES_GPU_DIR / "rtdetr_l" / "inferencia" / "batch_1" / "metricas_modelos_validacao.csv",
        "test_tag": "rtdetr_l/inferencia/batch_1",
        "label_bee_pos": "right",
        "label_pol_pos": "left",
    },
    {
        "id": "yolo26x",
        "nome_display": "YOLO26x",
        "nome_display_en": "YOLO26x",
        "nome_latex": "YOLO26x Extra Large",
        "nome_latex_en": "YOLO26x Extra Large",
        "estrategia": "Integral $1280 \\times 720$ (V16)",
        "estrategia_en": "Full-Frame $1280 \\times 720$ (V16)",
        "csv_path": comum.TESTES_GPU_DIR / "yolo26x" / "inferencia" / "batch_1" / "metricas_modelos_validacao.csv",
        "test_tag": "yolo26x/inferencia/batch_1",
        "label_bee_pos": "above",
        "label_pol_pos": "below",
    },
]


def extrair_todos_dados(lang: str = "pt"):
    """Consolida os dados de todos os 7 modelos via módulo comum."""
    metadados_log = comum.extrair_metadados_suite_gpu(comum.LOG_SUITE_GPU)

    dados_consolidados = []
    for cfg in MODEL_CATALOG:
        csv_metricas = comum.carregar_metricas_csv(cfg["csv_path"])
        info_log = metadados_log.get(cfg["test_tag"], {})

        item = {
            **cfg,
            "camadas": info_log.get("camadas"),
            "parametros": info_log.get("parametros"),
            "params_str": comum.fmt_params(info_log.get("parametros"), lang=lang),
            "gflops": info_log.get("gflops"),
            "latencia_ms": info_log.get("latencia_ms"),
            "fps_gpu": info_log.get("fps_gpu"),
            "metricas": csv_metricas,
        }
        dados_consolidados.append(item)
    return dados_consolidados


def gerar_tabela_markdown_classe(dados, classe_key, titulo_classe, lang: str = "pt"):
    """Gera uma tabela Markdown para uma classe específica."""
    is_en = comum.resolver_idioma(lang) == "en"
    md = []
    if is_en:
        md.append(f"### Performance on Class: `{titulo_classe}`")
        md.append("")
        md.append("| Model | Resolution / Mode | Parameters | GFLOPs | GPU Latency | GPU FPS | Precision ($P$) | Recall ($R$) | $F_1$-Score | $\\text{mAP}_{50}$ | $\\text{mAP}_{50\\text{--}95}$ |")
    else:
        md.append(f"### Desempenho na Classe: `{titulo_classe}`")
        md.append("")
        md.append("| Modelo | Resolução / Modo | Parâmetros | GFLOPs | Latência GPU | FPS GPU | Precisão ($P$) | Revocação ($R$) | $F_1$-Score | $\\text{mAP}_{50}$ | $\\text{mAP}_{50\\text{--}95}$ |")
    md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

    for item in dados:
        m = item["metricas"].get(classe_key, {})
        p = f"{m.get('precision', 0.0) * 100:.2f}%"
        r = f"{m.get('recall', 0.0) * 100:.2f}%"
        f1 = f"{m.get('f1_score', 0.0) * 100:.2f}%"
        ap50 = f"{m.get('ap50', 0.0) * 100:.2f}%"
        ap50_95 = f"{m.get('ap50_95', 0.0) * 100:.2f}%"
        nome_disp = item["nome_display_en"] if is_en else item["nome_display"]
        estrat = item["estrategia_en"] if is_en else item["estrategia"]

        md.append(
            f"| **{nome_disp}** | {estrat} | {item['params_str']} | "
            f"{item['gflops']:.1f} | {item['latencia_ms']:.2f} ms | {item['fps_gpu']:.1f} | "
            f"{p} | {r} | {f1} | {ap50} | {ap50_95} |"
        )
    md.append("")
    return "\n".join(md)


FONTES_SUBSECAO_5_1 = [
    "testes_gpu/yolo26n_custom/inferencia/batch_1/metricas_modelos_validacao.csv",
    "testes_gpu/yolo11n/inferencia/batch_1/metricas_modelos_validacao.csv",
    "testes_gpu/yolo26n_standard/inferencia/batch_1/metricas_modelos_validacao.csv",
    "testes_gpu/yolo26n_sahi/inferencia/batch_1/metricas_modelos_validacao.csv",
    "testes_gpu/yolo26n_nativo/inferencia/batch_1/metricas_modelos_validacao.csv",
    "testes_gpu/rtdetr_l/inferencia/batch_1/metricas_modelos_validacao.csv",
    "testes_gpu/yolo26x/inferencia/batch_1/metricas_modelos_validacao.csv",
    "testes_gpu/execucao_suite_gpu.log",
]


def gerar_tabela_consolidada_markdown(dados, lang: str = "pt"):
    """Gera a Tabela 5.1 consolidada em Markdown com Abelha, Pólen e Global."""
    is_en = comum.resolver_idioma(lang) == "en"
    md = []
    if is_en:
        md.append("## Table 5.1: Static Detector Performance on NVIDIA RTX 5090 GPU (FP32, Batch 1)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.1", "Static Detector Performance on RTX 5090 GPU", FONTES_SUBSECAO_5_1, tipo="markdown", lang=lang))
        md.append("")
        md.append("| Model | Framing / Res. | Params | GFLOPs | Latency | FPS | Bee $\\text{mAP}_{50}$ | Bee $\\text{mAP}_{50\\text{--}95}$ | Pollen $\\text{mAP}_{50}$ | Pollen $\\text{mAP}_{50\\text{--}95}$ | Overall $\\text{mAP}_{50}$ | Overall $\\text{mAP}_{50\\text{--}95}$ |")
    else:
        md.append("## Tabela 5.1: Desempenho Estático dos Detectores em GPU NVIDIA RTX 5090 (FP32, Batch 1)")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.1", "Desempenho Estático em GPU RTX 5090", FONTES_SUBSECAO_5_1, tipo="markdown", lang=lang))
        md.append("")
        md.append("| Modelo | Enquadramento / Res. | Params | GFLOPs | Latência | FPS | Abelha $\\text{mAP}_{50}$ | Abelha $\\text{mAP}_{50\\text{--}95}$ | Pólen $\\text{mAP}_{50}$ | Pólen $\\text{mAP}_{50\\text{--}95}$ | Global $\\text{mAP}_{50}$ | Global $\\text{mAP}_{50\\text{--}95}$ |")
    md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

    for item in dados:
        m_bee = item["metricas"].get("bee", {})
        m_pol = item["metricas"].get("pollen", {})
        m_all = item["metricas"].get("TODAS", {})

        b_50 = f"{m_bee.get('ap50', 0.0) * 100:.2f}%"
        b_95 = f"{m_bee.get('ap50_95', 0.0) * 100:.2f}%"
        p_50 = f"{m_pol.get('ap50', 0.0) * 100:.2f}%"
        p_95 = f"{m_pol.get('ap50_95', 0.0) * 100:.2f}%"
        a_50 = f"{m_all.get('ap50', 0.0) * 100:.2f}%"
        a_95 = f"{m_all.get('ap50_95', 0.0) * 100:.2f}%"
        nome_disp = item["nome_display_en"] if is_en else item["nome_display"]
        estrat = item["estrategia_en"] if is_en else item["estrategia"]

        md.append(
            f"| **{nome_disp}** | {estrat} | {item['params_str']} | {item['gflops']:.1f} | "
            f"{item['latencia_ms']:.2f} ms | {item['fps_gpu']:.1f} | "
            f"{b_50} | {b_95} | {p_50} | {p_95} | {a_50} | {a_95} |"
        )
    md.append("")
    return "\n".join(md)


def gerar_tabela_latex(dados, lang: str = "pt"):
    """Gera a Tabela 5.1 em código LaTeX com destaques algorítmicos (booktabs)."""
    is_en = comum.resolver_idioma(lang) == "en"
    min_lat = min(d["latencia_ms"] for d in dados if d["latencia_ms"] is not None)
    max_fps = max(d["fps_gpu"] for d in dados if d["fps_gpu"] is not None)

    max_b50 = max(d["metricas"]["bee"]["ap50"] for d in dados)
    max_b95 = max(d["metricas"]["bee"]["ap50_95"] for d in dados)
    max_p50 = max(d["metricas"]["pollen"]["ap50"] for d in dados)
    max_p95 = max(d["metricas"]["pollen"]["ap50_95"] for d in dados)
    max_a50 = max(d["metricas"]["TODAS"]["ap50"] for d in dados)
    max_a95 = max(d["metricas"]["TODAS"]["ap50_95"] for d in dados)

    tex = []
    audit_title = (
        "Static Detector Performance on NVIDIA RTX 5090 GPU"
        if is_en
        else "Desempenho Estático dos Detectores na GPU NVIDIA RTX 5090"
    )
    tex.append(comum.gerar_bloco_auditoria("5.1", audit_title, FONTES_SUBSECAO_5_1, tipo="latex", lang=lang))
    tex.append("\\begin{table*}[htbp]")
    tex.append("    \\centering")
    tex.append("    \\small")
    tex.append("    \\setlength{\\tabcolsep}{3.2pt}")
    if is_en:
        tex.append("    \\caption[Static detector performance on NVIDIA RTX 5090 GPU]{Static detector performance on NVIDIA RTX 5090 GPU (FP32, $B=1$): spatial ablation and structural pruning. All $\\text{mAP}$ values are expressed as percentages (\\%).}")
    else:
        tex.append("    \\caption[Desempenho estático dos detectores em GPU NVIDIA RTX 5090]{Desempenho estático dos detectores em GPU NVIDIA RTX 5090 (FP32, $B=1$): ablação espacial e poda estrutural. Todos os valores de $\\text{mAP}$ estão expressos em porcentagem (\\%).}")
    tex.append("    \\label{tab:deteccao_estatica_gpu}")
    tex.append("    \\resizebox{\\textwidth}{!}{%")
    tex.append("    \\begin{tabular}{l l r r r r c c c c c c}")
    tex.append("        \\toprule")
    if is_en:
        tex.append("        & & & & & & \\multicolumn{2}{c}{\\textbf{Bee (\\textit{bee})}} & \\multicolumn{2}{c}{\\textbf{Pollen (\\textit{pollen})}} & \\multicolumn{2}{c}{\\textbf{Overall (All)}} \\\\")
        tex.append("        \\cmidrule(lr){7-8} \\cmidrule(lr){9-10} \\cmidrule(lr){11-12}")
        tex.append("        \\textbf{Model} & \\textbf{Framing} & \\textbf{Params} & \\textbf{GFLOPs} & \\textbf{Lat. (ms)} & \\textbf{FPS} & \\shortstack{$\\text{mAP}$\\\\$_{50}$} & \\shortstack{$\\text{mAP}$\\\\$_{50\\text{--}95}$} & \\shortstack{$\\text{mAP}$\\\\$_{50}$} & \\shortstack{$\\text{mAP}$\\\\$_{50\\text{--}95}$} & \\shortstack{$\\text{mAP}$\\\\$_{50}$} & \\shortstack{$\\text{mAP}$\\\\$_{50\\text{--}95}$} \\\\")
    else:
        tex.append("        & & & & & & \\multicolumn{2}{c}{\\textbf{Abelha (\\textit{bee})}} & \\multicolumn{2}{c}{\\textbf{Pólen (\\textit{pollen})}} & \\multicolumn{2}{c}{\\textbf{Global (Todas)}} \\\\")
        tex.append("        \\cmidrule(lr){7-8} \\cmidrule(lr){9-10} \\cmidrule(lr){11-12}")
        tex.append("        \\textbf{Modelo} & \\textbf{Enquadramento} & \\textbf{Params} & \\textbf{GFLOPs} & \\textbf{Lat. (ms)} & \\textbf{FPS} & \\shortstack{$\\text{mAP}$\\\\$_{50}$} & \\shortstack{$\\text{mAP}$\\\\$_{50\\text{--}95}$} & \\shortstack{$\\text{mAP}$\\\\$_{50}$} & \\shortstack{$\\text{mAP}$\\\\$_{50\\text{--}95}$} & \\shortstack{$\\text{mAP}$\\\\$_{50}$} & \\shortstack{$\\text{mAP}$\\\\$_{50\\text{--}95}$} \\\\")
    tex.append("        \\midrule")

    for item in dados:
        m_bee = item["metricas"].get("bee", {})
        m_pol = item["metricas"].get("pollen", {})
        m_all = item["metricas"].get("TODAS", {})

        def fmt(val, is_max):
            txt = comum.fmt_num(val * 100, 2, lang=lang)
            return f"\\textbf{{{txt}}}" if is_max else txt

        b50_str = fmt(m_bee["ap50"], abs(m_bee["ap50"] - max_b50) < 1e-5)
        b95_str = fmt(m_bee["ap50_95"], abs(m_bee["ap50_95"] - max_b95) < 1e-5)
        p50_str = fmt(m_pol["ap50"], abs(m_pol["ap50"] - max_p50) < 1e-5)
        p95_str = fmt(m_pol["ap50_95"], abs(m_pol["ap50_95"] - max_p95) < 1e-5)
        a50_str = fmt(m_all["ap50"], abs(m_all["ap50"] - max_a50) < 1e-5)
        a95_str = fmt(m_all["ap50_95"], abs(m_all["ap50_95"] - max_a95) < 1e-5)

        lat_val = item["latencia_ms"]
        fps_val = item["fps_gpu"]
        lat_txt = comum.fmt_num(lat_val, 2, lang=lang)
        fps_txt = comum.fmt_num(fps_val, 1, lang=lang)
        gflops_txt = comum.fmt_num(item["gflops"], 1, lang=lang)

        # Distinção e marcação para inferência por fatia no SAHI
        if "sahi" in item["id"]:
            gflops_txt = f"{gflops_txt}*"
            lat_txt = f"{lat_txt}*"
            fps_txt = f"{fps_txt}*"

        lat_str = f"\\textbf{{{lat_txt}}}" if abs(lat_val - min_lat) < 1e-5 else lat_txt
        fps_str = f"\\textbf{{{fps_txt}}}" if abs(fps_val - max_fps) < 1e-5 else fps_txt
        nome_tex = item["nome_latex_en"] if is_en else item["nome_latex"]
        estrat = item["estrategia_en"] if is_en else item["estrategia"]

        tex.append(
            f"        {nome_tex} & {estrat} & {item['params_str']} & "
            f"{gflops_txt} & {lat_str} & {fps_str} & "
            f"{b50_str} & {b95_str} & {p50_str} & {p95_str} & {a50_str} & {a95_str} \\\\"
        )

    tex.append("        \\bottomrule")
    tex.append("    \\end{tabular}%")
    tex.append("    }")
    tex.append("    \\vspace{1.5mm}")
    if is_en:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Note:} Static inference evaluation ($B=1$, PyTorch FP32, \texttt{quantize=None}) performed on the test sets of Datasets V15, V16, and V20 (and the corresponding test split of V19 for RT-DETR-l). Reported latencies ($1.10\text{ ms}$ Custom; $2.50\text{ ms}$ YOLO11n; $3.00\text{ ms}$ Standard; $7.00\text{ ms}$ RT-DETR-l) correspond to the \texttt{inference} field of \texttt{model.val()} (forward pass in memory only), distinct from the $1.72\text{ ms}$ measured via \texttt{predict(stream=True)} in batch stress tests. $^*$In the YOLO26n SAHI row, GFLOPs, latency, and FPS values refer to the per-tile processing cost ($640 \times 640$); for the full frame decomposed into 6 tiles, the cumulative batch cost is $31.2\text{ GFLOPs}$ ($18.00\text{ ms}$ at $55.6\text{ FPS}$).}")
    else:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Nota:} Avaliação estática de inferência ($B=1$, PyTorch FP32, \texttt{quantize=None}) realizada sobre o conjunto de teste dos Datasets V15, V16 e V20 (e partição de teste correspondente no V19 para o RT-DETR-l). As latências reportadas ($1{,}10\text{ ms}$ Custom; $2{,}50\text{ ms}$ YOLO11n; $3{,}00\text{ ms}$ Standard; $7{,}00\text{ ms}$ RT-DETR-l) correspondem ao campo \texttt{inference} de \texttt{model.val()} (apenas \textit{forward} em memória), distinguindo-se dos $1{,}72\text{ ms}$ obtidos via \texttt{predict(stream=True)} nos ensaios de estresse em lote. $^*$Na linha do YOLO26n SAHI, os valores de GFLOPs, latência e FPS referem-se ao custo de processamento individual por fatia ($640 \times 640$); para o quadro integral decomposto em 6 fatias, o custo acumulado em lote é de $31{,}2\text{ GFLOPs}$ ($18{,}00\text{ ms}$ a $55{,}6\text{ FPS}$).}")
    tex.append("\\end{table*}")
    return "\n".join(tex)


def gerar_figura_tikz(dados, lang: str = "pt"):
    """Gera a Figura 5.1 em TikZ: Fronteira de Pareto estilo Ultralytics (Widescreen + Legenda com Sub-linhas).
    Totalmente dinâmico a partir dos dados extraídos dos CSVs e logs via comum.py."""
    is_en = comum.resolver_idioma(lang) == "en"

    short_names = {
        "yolo26n_custom": "Y-Cust",
        "yolo11n": "11n",
        "yolo26n_standard": "26n-Std",
        "yolo26n_sahi": "26n-SAHI",
        "yolo26n_nativo": "26n-Nat",
        "rtdetr_l": "RT-l",
        "yolo26x": "26x",
    }

    shapes_map = {
        "yolo26n_custom": "shape_custom",
        "yolo11n": "shape_nano",
        "yolo26n_standard": "shape_nano",
        "yolo26n_sahi": "shape_nano",
        "yolo26n_nativo": "shape_nano",
        "rtdetr_l": "shape_large",
        "yolo26x": "shape_xlarge",
    }

    # 1. Pontos para Abelha e Pólen
    pts_bee = []
    pts_pol = []
    nodes_bee_code = []
    nodes_pol_code = []

    for item in dados:
        m_id = item["id"]
        node_id = m_id.replace("_", "")
        lat = item["latencia_ms"]
        shape_style = shapes_map.get(m_id, "shape_nano")
        label_txt = short_names.get(m_id, item["nome_display"])

        # Abelha
        if "bee" in item["metricas"] and lat is not None:
            ap50_bee = item["metricas"]["bee"]["ap50"] * 100
            pts_bee.append({"x": lat, "y": ap50_bee, "id": m_id, "node": node_id})
            pos_bee = item.get("label_bee_pos", "above")
            nodes_bee_code.append(
                f"        \\node[cor_bee, {shape_style}] (b_{node_id}) at ({lat:.2f}, {ap50_bee:.2f}) {{}};\n"
                f"        \\node[{pos_bee}=3pt, font=\\scriptsize\\bfseries, text=blue!85!black] at (b_{node_id}) {{{label_txt}}};"
            )

        # Pólen
        if "pollen" in item["metricas"] and lat is not None:
            ap50_pol = item["metricas"]["pollen"]["ap50"] * 100
            pts_pol.append({"x": lat, "y": ap50_pol, "id": m_id, "node": node_id})
            pos_pol = item.get("label_pol_pos", "below")
            nodes_pol_code.append(
                f"        \\node[cor_pol, {shape_style}] (p_{node_id}) at ({lat:.2f}, {ap50_pol:.2f}) {{}};\n"
                f"        \\node[{pos_pol}=3pt, font=\\scriptsize\\bfseries, text=orange!90!black] at (p_{node_id}) {{{label_txt}}};"
            )

    # 2. Cálculo dinâmico da Fronteira de Pareto
    front_bee = comum.calcular_fronteira_pareto(pts_bee)
    front_pol = comum.calcular_fronteira_pareto(pts_pol)

    draw_pareto_bee = " -- ".join([f"(b_{p['node']}.center)" for p in front_bee])
    draw_pareto_pol = " -- ".join([f"(p_{p['node']}.center)" for p in front_pol])

    bloco_nodes_bee = "\n".join(nodes_bee_code)
    bloco_nodes_pol = "\n".join(nodes_pol_code)

    cabecalho_auditoria = comum.gerar_bloco_auditoria(
        "5.1",
        "Figure 5.1: Ultralytics-Style Pareto Frontier (mAP50 vs. Latency)" if is_en else "Figura 5.1: Fronteira de Pareto estilo Ultralytics (mAP50 vs. Latência)",
        FONTES_SUBSECAO_5_1,
        tipo="latex",
        lang=lang,
    )

    x_label = "GPU Latency ($B = 1$, FP32) [ms]" if is_en else "Latência GPU ($B = 1$, FP32) [ms]"
    zona_otima = r"Optimal Edge Zone \\ ($\le 3.5\text{ ms}$)" if is_en else r"Zona Ótima de Borda \\ ($\le 3{,}5\text{ ms}$)"
    pareto_bee_lbl = "Pareto (Bee)" if is_en else "Pareto (Abelha)"
    pareto_pol_lbl = "Pareto (Pollen)" if is_en else "Pareto (Pólen)"
    leg_classe_hdr = "CLASS:" if is_en else "CLASSE:"
    leg_bee = r"Bee (\textit{bee})" if is_en else r"Abelha (\textit{bee})"
    leg_pol = r"Pollen (\textit{pollen})" if is_en else r"Pólen (\textit{pollen})"
    leg_params_hdr = "PARAMETERS:" if is_en else "PARÂMETROS:"
    p_25 = r"$\approx 2.5\text{ M}$" if is_en else r"$\approx 2{,}5\text{ M}$"
    p_556 = r"$\approx 55.6\text{ M}$" if is_en else r"$\approx 55{,}6\text{ M}$"
    leg_models_hdr = "MODELS:" if is_en else "MODELOS:"
    caption_short = (
        "Pareto frontier between latency and mAP50 on RTX 5090 GPU"
        if is_en
        else "Fronteira de Pareto entre latência e mAP50 em GPU RTX 5090"
    )
    caption_full = (
        r"Pareto frontier relating inference latency on NVIDIA RTX 5090 GPU ($B=1$, FP32) and $\text{mAP}_{50}$ for the bee and pollen classes, highlighting the low-latency edge candidate region ($\le 3.5\text{ ms}$)."
        if is_en
        else r"Fronteira de Pareto relacionando latência de inferência em GPU NVIDIA RTX 5090 ($B=1$, FP32) e $\text{mAP}_{50}$ para as classes abelha e pólen, destacando a região de baixa latência para candidatos à borda ($\le 3{,}5\text{ ms}$)."
    )

    return f"""{cabecalho_auditoria}
% Tipo de teste: Avaliação estática de validação em GPU (sem vídeo contínuo)
% Requer no preâmbulo: \\usepackage{{tikz}} e \\usetikzlibrary{{arrows.meta, shapes.geometric}}
% ==========================================================================
\\begin{{figure*}}[htbp]
    \\centering
    \\resizebox{{\\textwidth}}{{!}}{{%
    \\begin{{tikzpicture}}[
        x=0.95cm, y=0.48cm,
        >=Stealth,
        every node/.style={{font=\\footnotesize}},
        % Paleta Ultralytics
        cor_bee/.style={{draw=blue!85!black, fill=blue!75!black}},
        cor_pol/.style={{draw=orange!90!black, fill=orange!85!black}},
        % Símbolos de escala paramétrica
        shape_custom/.style={{circle, minimum size=5pt, inner sep=0pt, thick}},
        shape_nano/.style={{regular polygon, regular polygon sides=4, minimum size=5.5pt, inner sep=0pt, thick}},
        shape_large/.style={{regular polygon, regular polygon sides=3, minimum size=6pt, inner sep=0pt, thick}},
        shape_xlarge/.style={{diamond, minimum size=6pt, inner sep=0pt, thick}},
        % Linhas de Fronteira
        linha_bee/.style={{very thick, draw=blue!85!black}},
        linha_pol/.style={{very thick, draw=orange!90!black}}
    ]

        % Moldura completa e grade fina (0 a 16 ms)
        \\draw[step=1cm, gray!15, very thin] (0, 80) grid (16.0, 100);
        \\draw[thick, gray!60] (0, 80) rectangle (16.0, 100);

        % Graduações Eixo Y
        \\foreach \\y in {{80, 85, 90, 95, 100}} {{
            \\draw[gray!60, thin] (0, \\y) -- (-0.15, \\y);
            \\node[left=2pt, font=\\scriptsize, text=gray!85] at (0, \\y) {{\\y.0}};
        }}
        \\node[rotate=90, font=\\small\\bfseries, text=black!90] at (-1.1, 90.0) {{$\\text{{mAP}}_{{50}}$ [\\%]}};

        % Graduações Eixo X (0 a 16 ms)
        \\foreach \\x in {{0, 2, 4, 6, 8, 10, 12, 14, 16}} {{
            \\draw[gray!60, thin] (\\x, 80) -- (\\x, 79.5);
            \\node[below=3pt, font=\\scriptsize, text=gray!85] at (\\x, 80) {{\\x}};
        }}
        \\node[below=18pt, font=\\small\\bfseries, text=black!90] at (8.0, 80) {{{x_label}}};

        % Zona de Eficiência / Borda GPU
        \\draw[fill=green!25, fill opacity=0.18, draw=green!60!black, dashed, thin] (0.3, 93.0) rectangle (3.6, 99.5);
        \\node[text=green!40!black, font=\\tiny\\bfseries, align=center] at (1.95, 98.7) {{{zona_otima}}};

        % ==================================================================
        % PONTOS E CURVAS: ABELHA (BEE) - CALCULADOS DINAMICAMENTE
        % ==================================================================
{bloco_nodes_bee}

        % Fronteira Pareto Abelha
        \\draw[linha_bee] {draw_pareto_bee};
        \\node[above, font=\\scriptsize\\bfseries\\itshape, text=blue!85!black] at (4.8, 97.6) {{{pareto_bee_lbl}}};

        % ==================================================================
        % PONTOS E CURVAS: PÓLEN (POLLEN) - CALCULADOS DINAMICAMENTE
        % ==================================================================
{bloco_nodes_pol}

        % Fronteira Pareto Pólen
        \\draw[linha_pol] {draw_pareto_pol};
        \\node[right=3pt, font=\\scriptsize\\bfseries\\itshape, text=orange!90!black] at (1.8, 87.0) {{{pareto_pol_lbl}}};

        % ==================================================================
        % LEGENDA EXPANDIDA COM SUB-LINHAS (CANTO INFERIOR DIREITO)
        % ==================================================================
        \\draw[fill=white, draw=gray!40, rounded corners=2pt, line width=0.6pt] (8.4, 84.2) rectangle (15.7, 95.6);
        
        % LINHA 1: Classes
        \\node[anchor=west, font=\\tiny\\bfseries, text=gray!90] at (8.6, 94.8) {{{leg_classe_hdr}}};

        \\draw[linha_bee, line width=1pt] (10.2, 94.8) -- (10.6, 94.8);
        \\node[cor_bee, circle, minimum size=3.5pt, inner sep=0pt] at (10.4, 94.8) {{}};
        \\node[anchor=west, font=\\tiny] at (10.7, 94.8) {{{leg_bee}}};

        \\draw[linha_pol, line width=1pt] (12.7, 94.8) -- (13.1, 94.8);
        \\node[cor_pol, circle, minimum size=3.5pt, inner sep=0pt] at (12.9, 94.8) {{}};
        \\node[anchor=west, font=\\tiny] at (13.2, 94.8) {{{leg_pol}}};

        \\draw[gray!20, thin] (8.6, 94.1) -- (15.5, 94.1);

        % LINHA 2: Parâmetros (Formato 2x2 com sub-linhas)
        \\node[anchor=west, font=\\tiny\\bfseries, text=gray!90] at (8.6, 93.3) {{{leg_params_hdr}}};

        % Sub-linha 1 de Parâmetros
        \\node[shape_custom, draw=gray!70, fill=gray!30] at (11.4, 93.3) {{}};
        \\node[anchor=west, font=\\tiny] at (11.6, 93.3) {{$\\le 109\\text{{ k}}$}};

        \\node[shape_nano, draw=gray!70, fill=gray!30] at (13.5, 93.3) {{}};
        \\node[anchor=west, font=\\tiny] at (13.6, 93.3) {{{p_25}}};

        % Sub-linha 2 de Parâmetros
        \\node[shape_large, draw=gray!70, fill=gray!30] at (11.4, 92.3) {{}};
        \\node[anchor=west, font=\\tiny] at (11.6, 92.3) {{$\\approx 32\\text{{ M}}$}};

        \\node[shape_xlarge, draw=gray!70, fill=gray!30] at (13.4, 92.3) {{}};
        \\node[anchor=west, font=\\tiny] at (13.6, 92.3) {{{p_556}}};

        \\draw[gray!20, thin] (8.6, 91.5) -- (15.5, 91.5);

        % LINHA 3: Modelos (Cada item em uma sub-linha individual)
        \\node[anchor=west, font=\\tiny\\bfseries, text=gray!90] at (8.6, 90.4) {{{leg_models_hdr}}};
        
        \\node[anchor=west, font=\\tiny] at (10.6, 90.4) {{\\textbf{{Y-Cust}}: YOLO Custom}};
        \\node[anchor=west, font=\\tiny] at (10.6, 89.2) {{\\textbf{{11n}}: YOLO11n}};
        \\node[anchor=west, font=\\tiny] at (10.6, 88.0) {{\\textbf{{26n-*}}: 26n (Std / SAHI / Nat)}};
        \\node[anchor=west, font=\\tiny] at (10.6, 86.8) {{\\textbf{{RT-l}}: RT-DETR-l}};
        \\node[anchor=west, font=\\tiny] at (10.6, 85.4) {{\\textbf{{26x}}: YOLO26x}};

    \\end{{tikzpicture}}%
    }}
    \\caption[{caption_short}]{{{caption_full}}}
    \\label{{fig:pareto_map_fps_gpu}}
\\end{{figure*}}"""


def main():
    lang = comum.parse_lang_arg(description="Geração da Subseção 5.1")
    is_en = lang == "en"
    out_dir = comum.obter_pasta_saida_idioma(lang, SCRIPT_DIR.name)

    print("=" * 80)
    print(f"🔍 EXTRAÇÃO DE MÉTRICAS VIA MÓDULO COMUM: SUBSEÇÃO 5.1 ({lang.upper()} -> {out_dir.parent.name}/{out_dir.name})")
    print("=" * 80)

    dados = extrair_todos_dados(lang=lang)
    print(f"✅ Dados carregados com sucesso para {len(dados)} modelos avaliados via comum.py.\n")

    tab_consolidada_md = gerar_tabela_consolidada_markdown(dados, lang=lang)
    if is_en:
        tab_global_md = gerar_tabela_markdown_classe(dados, "TODAS", "Overall (ALL)", lang=lang)
        tab_bee_md = gerar_tabela_markdown_classe(dados, "bee", "Bee (bee)", lang=lang)
        tab_pol_md = gerar_tabela_markdown_classe(dados, "pollen", "Pollen (pollen)", lang=lang)
    else:
        tab_global_md = gerar_tabela_markdown_classe(dados, "TODAS", "Global (TODAS)", lang=lang)
        tab_bee_md = gerar_tabela_markdown_classe(dados, "bee", "Abelha (bee)", lang=lang)
        tab_pol_md = gerar_tabela_markdown_classe(dados, "pollen", "Pólen (pollen)", lang=lang)

    print(tab_consolidada_md)
    print("\n" + "-" * 80 + "\n")
    print(tab_global_md)
    print("\n" + "-" * 80 + "\n")
    print(tab_bee_md)
    print("\n" + "-" * 80 + "\n")
    print(tab_pol_md)
    print("\n" + "=" * 80 + "\n")

    latex_tab = gerar_tabela_latex(dados, lang=lang)
    tikz_fig = gerar_figura_tikz(dados, lang=lang)

    output_md_path = out_dir / "tabela5_1_deteccao_estatica_gpu.md"
    output_tex_tab_path = out_dir / "tabela5_1_deteccao_estatica_gpu.tex"
    pasta_fig51 = out_dir / "figura5_1_pareto_gpu"

    # Compilação híbrida da Figura 5.1 na subpasta dedicada
    res_fig = comum.compilar_figura_hibrida_tikz(
        codigo_tikz_completo=tikz_fig,
        pasta_figura=pasta_fig51,
        nome_base="figura5_1_pareto_gpu",
        largura_latex=r"\textwidth",
        lang=lang,
    )

    with open(output_md_path, "w", encoding="utf-8") as f:
        if is_en:
            f.write("# Consolidated Metrics - Subsection 5.1\n\n")
            f.write(tab_consolidada_md + "\n\n")
            f.write(tab_global_md + "\n\n")
            f.write(tab_bee_md + "\n\n")
            f.write(tab_pol_md + "\n\n")
            f.write("## Figure 5.1: Ultralytics-Style Pareto Frontier (mAP50 vs. Latency)\n\n")
            f.write("![Figure 5.1](figura5_1_pareto_gpu/figura5_1_pareto_gpu.png)\n")
        else:
            f.write("# Métricas Consolidadas - Subseção 5.1\n\n")
            f.write(tab_consolidada_md + "\n\n")
            f.write(tab_global_md + "\n\n")
            f.write(tab_bee_md + "\n\n")
            f.write(tab_pol_md + "\n\n")
            f.write("## Figura 5.1: Fronteira de Pareto estilo Ultralytics (mAP50 vs. Latência)\n\n")
            f.write("![Figura 5.1](figura5_1_pareto_gpu/figura5_1_pareto_gpu.png)\n")

    with open(output_tex_tab_path, "w", encoding="utf-8") as f:
        f.write(latex_tab + "\n")

    print(f"💾 Relatório Markdown salvo em: {output_md_path}")
    print(f"💾 Tabela LaTeX salva em: {output_tex_tab_path}")
    print(f"💾 Figura 5.1 (Subpasta):")
    print(f"   • PDF: {res_fig['pdf']}")
    print(f"   • PNG: {res_fig['png']}")
    print(f"   • LaTeX Wrapper (Overleaf): {res_fig['tex_wrapper']}")
    print(f"   • TikZ Fonte Original: {res_fig['tex_fonte']}")
    print("\n🎉 Processamento modular da Subseção 5.1 concluído com sucesso!")


if __name__ == "__main__":
    main()
