#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Extração de Métricas e Geração da Subseção 5.6 da Dissertação:
"Robustez Sazonal, Ciclo Circadiano e Mitigação de Deriva de Domínio (Domain Drift)"

Consome o módulo compartilhado 'comum.py' para carregar dados dos CSVs consolidados
da GPU (RTX 5090) e da NPU (Raspberry Pi 5 + Hailo-8L) nos testes de Março/2026 a 120 FPS:
1. Tabela 5.8 (tab:robustez_sazonal_marco_horarios): Desempenho detalhado por janela horária
   do ciclo circadiano (10h00, 12h00, 15h00, 17h00, 18h00 e Média Consolidada) a 120 FPS
   para RT-DETR-l (V19 GPU), YOLO26-Custom (V20 GPU/NPU) e YOLO26n Standard (V20 GPU/NPU).
2. Figura 5.6 (fig:desempenho_circadiano_marco): Painel gráfico em TikZ puro:
   (a) Dinâmica circadiana de rastreamento (HOTA e IDF1 ao longo do dia);
   (b) Efeito da adaptação de domínio (V19 vs. V20) e trade-off de erros (FP e FN).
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


def extrair_dados_subsecao5_6(lang: str = "pt"):
    """
    Carrega e estrutura os dados de Março a 120 FPS nas 5 janelas horárias do ciclo circadiano.
    """
    is_en = comum.resolver_idioma(lang) == "en"
    csv_gpu = comum.TESTES_GPU_DIR / "resultado_consolidado_bateria.csv"
    csv_npu = comum.TESTES_RASPBERRY_DIR / "resultado_consolidado_bateria_hef.csv"

    # Mapeamento canônico dos 5 vídeos do ciclo circadiano
    ordem_horarios = (
        [
            ("10h00_Manhã_Alta_120fps.mp4", "10:00", "Late Morning (Diffuse Sun)", "10h00"),
            ("12h00_Sol_a_Pino_120fps.mp4", "12:00", "Solar Noon (Harsh Shadows)", "12h00"),
            ("15h00_Sol_da_Tarde_120fps.mp4", "15:00", "Afternoon Sun (Lateral Glare)", "15h00"),
            ("17h00_Crepúsculo_Inicial_120fps.mp4", "17:00", "Dusk (Soft Light)", "17h00"),
            ("18h00_Penumbra_120fps.mp4", "18:00", "Deep Twilight (Low Light)", "18h00"),
        ]
        if is_en
        else [
            ("10h00_Manhã_Alta_120fps.mp4", "10h00", "Manhã Alta (Sol Difuso)", "10h00"),
            ("12h00_Sol_a_Pino_120fps.mp4", "12h00", "Sol a Pino (Sombras Duras)", "12h00"),
            ("15h00_Sol_da_Tarde_120fps.mp4", "15h00", "Sol da Tarde (Reflexo Lateral)", "15h00"),
            ("17h00_Crepúsculo_Inicial_120fps.mp4", "17h00", "Crepúsculo (Luz Suave)", "17h00"),
            ("18h00_Penumbra_120fps.mp4", "18h00", "Penumbra Crepuscular", "18h00"),
        ]
    )

    def parse_num(val, default=0.0):
        try:
            return float(val) if val and val.strip() != "" else default
        except ValueError:
            return default

    def carregar_dados_modelo(csv_path, modelo_chave):
        dados_por_video = {}
        with open(csv_path, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                mes = row.get("mes", "").strip().lower()
                fps = row.get("fps", "").strip().lower()
                classe = row.get("classe", "").strip().lower()
                if mes == "marco" and fps == "120fps" and classe == "todas":
                    teste = row["teste_nome"].strip()
                    m_key = teste.split("/")[0]
                    v_name = row.get("video_name", "").strip()
                    if m_key == modelo_chave:
                        dados_por_video[v_name] = {
                            "video_name": v_name,
                            "hota": parse_num(row.get("hota")),
                            "deta": parse_num(row.get("deta")),
                            "assa": parse_num(row.get("assa")),
                            "loca": parse_num(row.get("loca")),
                            "mota": parse_num(row.get("mota")),
                            "idf1": parse_num(row.get("idf1")),
                            "fp": int(parse_num(row.get("fp"))),
                            "fn": int(parse_num(row.get("fn"))),
                            "idsw": int(parse_num(row.get("idsw"))),
                            "total_gt_ids": int(parse_num(row.get("total_gt_ids"))),
                            "total_pred_ids": int(parse_num(row.get("total_pred_ids"))),
                            "fps_online": parse_num(row.get("fps_online_tracking")),
                        }
        return dados_por_video

    # Extração dos 5 modelos avaliados
    rtdetr_gpu = carregar_dados_modelo(csv_gpu, "rtdetr_l")
    custom_gpu = carregar_dados_modelo(csv_gpu, "yolo26n_custom")
    custom_npu = carregar_dados_modelo(csv_npu, "yolo26n_custom")
    standard_gpu = carregar_dados_modelo(csv_gpu, "yolo26n_standard")
    standard_npu = carregar_dados_modelo(csv_npu, "yolo26n_standard")

    ds_v19 = "ROI-Base: Control (No March)" if is_en else "ROI-Base: Controle sem Março"
    ds_v20 = "ROI-Adapt: $+3.4\\%$ Backgrounds" if is_en else "ROI-Adapt: $+3{,}4\\%$ Fundos"

    modelos_info = [
        {
            "id": "rtdetr_l_gpu",
            "nome": "RT-DETR-l (ROI-Base)",
            "plataforma": "GPU FP32 (RTX 5090)",
            "dataset": ds_v19,
            "dados": rtdetr_gpu,
        },
        {
            "id": "custom_gpu",
            "nome": "YOLO26-Custom ($P_3$-Only)",
            "plataforma": "GPU FP32 (RTX 5090)",
            "dataset": ds_v20,
            "dados": custom_gpu,
        },
        {
            "id": "custom_npu",
            "nome": "YOLO26-Custom ($P_3$-Only)",
            "plataforma": "NPU INT8 (Hailo-8L)",
            "dataset": ds_v20,
            "dados": custom_npu,
        },
        {
            "id": "standard_gpu",
            "nome": "YOLO26n Standard ($P_3$--$P_5$)",
            "plataforma": "GPU FP32 (RTX 5090)",
            "dataset": ds_v20,
            "dados": standard_gpu,
        },
        {
            "id": "standard_npu",
            "nome": "YOLO26n Standard ($P_3$--$P_5$)",
            "plataforma": "NPU INT8 (Hailo-8L)",
            "dataset": ds_v20,
            "dados": standard_npu,
        },
    ]

    # Processamento e cálculo de médias consolidadas para cada modelo
    resumo_modelos = []
    for m in modelos_info:
        linhas_horarios = []
        soma_hota = 0.0
        soma_deta = 0.0
        soma_assa = 0.0
        soma_idf1 = 0.0
        soma_mota = 0.0
        soma_fp = 0
        soma_fn = 0
        soma_idsw = 0
        soma_fps_online = 0.0
        n_videos = len(ordem_horarios)

        for v_file, h_tag, cond_desc, h_key in ordem_horarios:
            item = m["dados"].get(v_file, {})
            hota = item.get("hota", 0.0)
            deta = item.get("deta", 0.0)
            assa = item.get("assa", 0.0)
            idf1 = item.get("idf1", 0.0)
            mota = item.get("mota", 0.0)
            fp = item.get("fp", 0)
            fn = item.get("fn", 0)
            idsw = item.get("idsw", 0)
            fps_on = item.get("fps_online", 0.0)

            soma_hota += hota
            soma_deta += deta
            soma_assa += assa
            soma_idf1 += idf1
            soma_mota += mota
            soma_fp += fp
            soma_fn += fn
            soma_idsw += idsw
            soma_fps_online += fps_on

            linhas_horarios.append({
                "video_file": v_file,
                "horario": h_tag,
                "horario_key": h_key,
                "condicao": cond_desc,
                "hota": hota,
                "deta": deta,
                "assa": assa,
                "idf1": idf1,
                "mota": mota,
                "fp": fp,
                "fn": fn,
                "idsw": idsw,
                "fps_online": fps_on,
            })

        media_consolidada = {
            "horario": "Mean" if is_en else "Média",
            "condicao": "Overall Consolidated (5 Videos)" if is_en else "Consolidado Geral (5 Vídeos)",
            "hota": soma_hota / n_videos,
            "deta": soma_deta / n_videos,
            "assa": soma_assa / n_videos,
            "idf1": soma_idf1 / n_videos,
            "mota": soma_mota / n_videos,
            "fp_total": soma_fp,
            "fp_medio": soma_fp / n_videos,
            "fn_total": soma_fn,
            "fn_medio": soma_fn / n_videos,
            "idsw_total": soma_idsw,
            "fps_online": soma_fps_online / n_videos,
        }

        resumo_modelos.append({
            "meta": m,
            "horarios": linhas_horarios,
            "media": media_consolidada,
        })

    return ordem_horarios, resumo_modelos


# ==============================================================================
FONTES_SUBSECAO_5_6 = [
    "testes_gpu/resultado_consolidado_bateria.csv",
    "testes_raspberry/resultado_consolidado_bateria_hef.csv",
]


def gerar_tabela_5_8_markdown(resumo_modelos, lang: str = "pt") -> str:
    """Gera a Tabela 5.8 em formato Markdown GitHub Flavored."""
    is_en = comum.resolver_idioma(lang) == "en"
    if is_en:
        linhas = [
            "# Table 5.8: Diurnal Performance and Seasonal Robustness in March 2026 (120 FPS)",
            "",
            comum.gerar_bloco_auditoria("5.6", "Table 5.8: Diurnal Performance and Seasonal Robustness in March 2026 (120 FPS)", FONTES_SUBSECAO_5_6, tipo="markdown", lang=lang),
            "",
            "Evaluation of illumination and diurnal cycle effects across the 5 time windows of the March 2026 test set at 120 FPS.",
            "Compares the RT-DETR-l (ROI-Base, GPU FP32) baseline against YOLO26-Custom and YOLO26n Standard (ROI-Adapt, GPU FP32 and NPU INT8).",
            "",
            "| Model / Platform | Time | Lighting Condition | HOTA (%) | DetA (%) | AssA (%) | IDF1 (%) | MOTA (%) | FP | FN | IDSW | Online FPS |",
            "| :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    else:
        linhas = [
            "# Tabela 5.8: Desempenho Circadiano e Robustez Sazonal em Março/2026 (120 FPS)",
            "",
            comum.gerar_bloco_auditoria("5.6", "Tabela 5.8: Desempenho Circadiano e Robustez Sazonal em Março/2026 (120 FPS)", FONTES_SUBSECAO_5_6, tipo="markdown", lang=lang),
            "",
            "Avaliação do impacto de iluminação e ciclo circadiano nos 5 horários do conjunto de teste de Março/2026 a 120 FPS.",
            "Compara o baseline RT-DETR-l (ROI-Base, GPU FP32) com YOLO26-Custom e YOLO26n Standard (ROI-Adapt, GPU FP32 e NPU INT8).",
            "",
            "| Modelo / Plataforma | Horário | Condição Iluminação | HOTA (%) | DetA (%) | AssA (%) | IDF1 (%) | MOTA (%) | FP | FN | IDSW | FPS Online |",
            "| :--- | :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]

    for item in resumo_modelos:
        meta = item["meta"]
        header_mod = f"**{meta['nome']}** — {meta['plataforma']} ({meta['dataset']})"
        linhas.append(f"| **{header_mod}** | | | | | | | | | | | |")

        for h in item["horarios"]:
            linhas.append(
                f"| | {h['horario']} | {h['condicao']} | "
                f"{h['hota']:.2f}% | {h['deta']:.2f}% | {h['assa']:.2f}% | "
                f"{h['idf1']:.2f}% | {h['mota']:.2f}% | "
                f"{h['fp']} | {h['fn']} | {h['idsw']} | {h['fps_online']:.1f} |"
            )

        med = item["media"]
        mean_lbl = "Mean" if is_en else "Média"
        linhas.append(
            f"| | **{mean_lbl}** | **{med['condicao']}** | "
            f"**{med['hota']:.2f}%** | **{med['deta']:.2f}%** | **{med['assa']:.2f}%** | "
            f"**{med['idf1']:.2f}%** | **{med['mota']:.2f}%** | "
            f"**{med['fp_total']}** | **{med['fn_total']}** | **{med['idsw_total']}** | **{med['fps_online']:.1f}** |"
        )
        linhas.append("| | | | | | | | | | | | |")

    return "\n".join(linhas) + "\n"


def gerar_tabela_5_8_latex(resumo_modelos, lang: str = "pt") -> str:
    """Gera a Tabela 5.8 em formato LaTeX booktabs."""
    is_en = comum.resolver_idioma(lang) == "en"
    audit_title = (
        "Table 5.8: Diurnal Performance and Seasonal Robustness in March 2026 (120 FPS)"
        if is_en
        else "Tabela 5.8: Desempenho Circadiano e Robustez Sazonal em Março/2026 (120 FPS)"
    )
    cap_line = (
        "    \\caption[Diurnal performance and domain drift mitigation]{Diurnal performance in March 2026 at $120\\text{ FPS}$ and domain-drift mitigation by ROI-Adapt ($+3.4\\%$ static backgrounds) versus the ROI-Base control. Percentage values in (\\%).}"
        if is_en
        else "    \\caption[Desempenho circadiano e mitigação de deriva de domínio]{Desempenho circadiano em Março/2026 a $120\\text{ FPS}$ e mitigação de deriva de domínio (\\textit{domain drift}) pelo ROI-Adapt ($+3{,}4\\%$ de fundos estáticos) frente ao controle ROI-Base. Valores percentuais em (\\%).}"
    )
    hdr_line = (
        "        \\textbf{Model / Plat.} & \\textbf{Time} & \\textbf{Lighting Condition} & \\textbf{HOTA} & \\textbf{DetA} & \\textbf{AssA} & \\textbf{IDF1} & \\textbf{MOTA} & \\textbf{FP} & \\textbf{FN} & \\textbf{IDSW} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{on}}$} \\\\"
        if is_en
        else "        \\textbf{Modelo / Plat.} & \\textbf{Hora} & \\textbf{Condição de Iluminação} & \\textbf{HOTA} & \\textbf{DetA} & \\textbf{AssA} & \\textbf{IDF1} & \\textbf{MOTA} & \\textbf{FP} & \\textbf{FN} & \\textbf{IDSW} & \\shortstack{$\\text{FPS}$\\\\$_{\\text{on}}$} \\\\"
    )
    linhas = [
        comum.gerar_bloco_auditoria("5.6", audit_title, FONTES_SUBSECAO_5_6, tipo="latex", lang=lang),
        "\\begin{table*}[tbp]",
        "    \\centering",
        "    \\small",
        "    \\setlength{\\tabcolsep}{3.0pt}",
        cap_line,
        "    \\label{tab:robustez_sazonal_marco_horarios}",
        "    \\resizebox{\\textwidth}{!}{%",
        "    \\begin{tabular}{l c l c c c c c r r c r}",
        "        \\toprule",
        hdr_line,
        "        \\midrule",
    ]

    for idx, item in enumerate(resumo_modelos):
        meta = item["meta"]
        linhas.append(f"        \\multicolumn{{12}}{{l}}{{\\textit{{{meta['nome']} --- {meta['plataforma']} ({meta['dataset']})}}}} \\\\")
        linhas.append("        \\midrule")

        for h in item["horarios"]:
            hota_val = comum.fmt_num(h["hota"], 2, lang=lang)
            idf1_val = comum.fmt_num(h["idf1"], 2, lang=lang)
            mota_val = comum.fmt_num(h["mota"], 2, lang=lang)
            deta_val = comum.fmt_num(h["deta"], 2, lang=lang)
            assa_val = comum.fmt_num(h["assa"], 2, lang=lang)
            fps_on_val = comum.fmt_num(h["fps_online"], 1, lang=lang)
            fp_str = comum.fmt_int(h["fp"], lang=lang)
            fn_str = comum.fmt_int(h["fn"], lang=lang)

            h_key = h["horario_key"]
            hota_str = f"\\textbf{{{hota_val}}}" if (h_key == "18h00" and "rtdetr" in meta["id"]) else hota_val
            idf1_str = f"\\textbf{{{idf1_val}}}" if (h_key == "17h00" and "custom" in meta["id"]) else idf1_val
            mota_str = f"\\textbf{{{mota_val}}}" if (h_key == "17h00" and "custom" in meta["id"]) else mota_val
            if h_key == "18h00" and "rtdetr" in meta["id"]:
                fn_str = f"\\textbf{{{fn_str}}}"

            linhas.append(
                f"        & {h['horario']} & {h['condicao']} & "
                f"{hota_str} & {deta_val} & {assa_val} & "
                f"{idf1_str} & {mota_str} & "
                f"{fp_str} & {fn_str} & {h['idsw']} & {fps_on_val} \\\\"
            )

        med = item["media"]
        fp_tot_str = comum.fmt_int(med["fp_total"], lang=lang)
        fn_tot_str = comum.fmt_int(med["fn_total"], lang=lang)
        med_hota_val = comum.fmt_num(med["hota"], 2, lang=lang)
        med_deta_val = comum.fmt_num(med["deta"], 2, lang=lang)
        med_assa_val = comum.fmt_num(med["assa"], 2, lang=lang)
        med_idf1_val = comum.fmt_num(med["idf1"], 2, lang=lang)
        med_mota_val = comum.fmt_num(med["mota"], 2, lang=lang)
        med_fps_val = comum.fmt_num(med["fps_online"], 1, lang=lang)

        is_rtdetr = "rtdetr" in meta["id"]
        is_custom_npu = ("custom" in meta["id"] and "NPU" in meta["plataforma"])
        is_custom_gpu = ("custom" in meta["id"] and "GPU" in meta["plataforma"])

        med_hota_str = f"\\textbf{{{med_hota_val}}}" if is_rtdetr else med_hota_val
        med_idf1_str = f"\\textbf{{{med_idf1_val}}}" if is_rtdetr else med_idf1_val
        med_mota_str = f"\\textbf{{{med_mota_val}}}" if is_custom_npu else med_mota_val
        med_fp_str = f"\\textbf{{{fp_tot_str}}}" if is_custom_npu else fp_tot_str
        med_fn_str = f"\\textbf{{{fn_tot_str}}}" if is_rtdetr else fn_tot_str
        med_fps_str = f"\\textbf{{{med_fps_val}}}" if (is_custom_gpu or is_custom_npu) else med_fps_val

        mean_tex = r"\textbf{Mean} & \textbf{Overall Consolidated}" if is_en else r"\textbf{Média} & \textbf{Consolidado Geral}"
        linhas.append("        \\cmidrule(lr){2-12}")
        linhas.append(
            f"        & {mean_tex} & "
            f"{med_hota_str} & {med_deta_val} & {med_assa_val} & "
            f"{med_idf1_str} & {med_mota_str} & "
            f"{med_fp_str} & {med_fn_str} & {med['idsw_total']} & {med_fps_str} \\\\"
        )

        if idx < len(resumo_modelos) - 1:
            linhas.append("        \\midrule")

    nota_tex = (
        r"    \parbox{\textwidth}{\footnotesize \textit{Note:} Diurnal trials at $120\text{ FPS}$ conducted in March 2026 at 10:00 (late morning), 12:00 (solar noon), 15:00 (afternoon sun with lateral glare), 17:00 (early dusk), and 18:00 (deep twilight).}"
        if is_en
        else r"    \parbox{\textwidth}{\footnotesize \textit{Nota:} Ensaios circadianos a $120\text{ FPS}$ conduzidos em Março/2026 nos horários de 10h00 (manhã alta), 12h00 (sol a pino), 15h00 (sol da tarde com reflexo), 17h00 (crepúsculo inicial) e 18h00 (penumbra crepuscular).}"
    )
    linhas.extend([
        "        \\bottomrule",
        "    \\end{tabular}%",
        "    }",
        "    \\vspace{1.5mm}",
        nota_tex,
        "\\end{table*}",
        "",
    ])

    return "\n".join(linhas)


# ==============================================================================
# GERAÇÃO DA FIGURA 5.6 (TIKZ PURO COM ARROWS.META E PATTERNS)
# ==============================================================================
def gerar_figura_5_6_tikz(resumo_modelos, lang: str = "pt") -> str:
    """
    Gera a Figura 5.6 em TikZ puro com dois painéis:
    (a) Dinâmica Circadiana de Rastreamento: Curvas de HOTA e IDF1 ao longo do dia (10h às 18h).
    (b) Trade-off de Deriva de Domínio: Contagem de FPs e FNs comprovando a supressão de ruído no V20.
    """
    is_en = comum.resolver_idioma(lang) == "en"
    x_coords = {
        "10h00": 0.0,
        "12h00": 1.5,
        "15h00": 3.0,
        "17h00": 4.5,
        "18h00": 6.0,
    }

    modelos_map = {item["meta"]["id"]: item for item in resumo_modelos}

    def escala_y_perc(val, y_max_cm=4.5):
        val_clamped = max(0.0, min(100.0, val))
        return (val_clamped / 100.0) * y_max_cm

    def escala_y_erros(val, y_max_val=4000, y_max_cm=4.5):
        val_clamped = max(0.0, min(float(y_max_val), float(val)))
        return (val_clamped / float(y_max_val)) * y_max_cm

    # Pontos Painel (a): HOTA
    rtdetr_hota_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_perc(h['hota']):.2f})" for h in modelos_map["rtdetr_l_gpu"]["horarios"]])
    rtdetr_hota_fill = ", ".join([f"{x_coords[h['horario_key']]:.2f}/{escala_y_perc(h['hota']):.2f}" for h in modelos_map["rtdetr_l_gpu"]["horarios"]])

    custom_npu_hota_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_perc(h['hota']):.2f})" for h in modelos_map["custom_npu"]["horarios"]])
    custom_npu_hota_fill = ", ".join([f"{x_coords[h['horario_key']]:.2f}/{escala_y_perc(h['hota']):.2f}" for h in modelos_map["custom_npu"]["horarios"]])

    custom_gpu_hota_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_perc(h['hota']):.2f})" for h in modelos_map["custom_gpu"]["horarios"]])

    std_npu_hota_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_perc(h['hota']):.2f})" for h in modelos_map["standard_npu"]["horarios"]])
    std_npu_hota_fill = ", ".join([f"{x_coords[h['horario_key']]:.2f}/{escala_y_perc(h['hota']):.2f}" for h in modelos_map["standard_npu"]["horarios"]])

    # Pontos Painel (a): IDF1
    rtdetr_idf1_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_perc(h['idf1']):.2f})" for h in modelos_map["rtdetr_l_gpu"]["horarios"]])
    custom_npu_idf1_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_perc(h['idf1']):.2f})" for h in modelos_map["custom_npu"]["horarios"]])

    # Pontos Painel (b): Falsos Positivos (FP)
    rtdetr_fp_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_erros(h['fp']):.2f})" for h in modelos_map["rtdetr_l_gpu"]["horarios"]])
    rtdetr_fp_fill = ", ".join([f"{x_coords[h['horario_key']]:.2f}/{escala_y_erros(h['fp']):.2f}" for h in modelos_map["rtdetr_l_gpu"]["horarios"]])

    custom_npu_fp_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_erros(h['fp']):.2f})" for h in modelos_map["custom_npu"]["horarios"]])
    custom_npu_fp_fill = ", ".join([f"{x_coords[h['horario_key']]:.2f}/{escala_y_erros(h['fp']):.2f}" for h in modelos_map["custom_npu"]["horarios"]])

    std_npu_fp_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_erros(h['fp']):.2f})" for h in modelos_map["standard_npu"]["horarios"]])

    # Pontos Painel (b): Falsos Negativos (FN)
    rtdetr_fn_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_erros(h['fn']):.2f})" for h in modelos_map["rtdetr_l_gpu"]["horarios"]])
    custom_npu_fn_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_erros(h['fn']):.2f})" for h in modelos_map["custom_npu"]["horarios"]])
    std_npu_fn_pts = " -- ".join([f"({x_coords[h['horario_key']]:.2f}, {escala_y_erros(h['fn']):.2f})" for h in modelos_map["standard_npu"]["horarios"]])

    # Formatação de valores forenses
    fp_rtdetr_10h = comum.fmt_int(modelos_map["rtdetr_l_gpu"]["horarios"][0]["fp"], lang=lang)
    fp_custom_10h = comum.fmt_int(modelos_map["custom_npu"]["horarios"][0]["fp"], lang=lang)
    fp_rtdetr_18h = comum.fmt_int(modelos_map["rtdetr_l_gpu"]["horarios"][4]["fp"], lang=lang)
    idf1_custom_17h = comum.fmt_num(modelos_map["custom_npu"]["horarios"][3]["idf1"], 1, lang=lang, math_tex=True)

    audit_title = (
        "Figure 5.6: Diurnal Robustness and Domain Drift Mitigation in March"
        if is_en
        else "Figura 5.6: Robustez Circadiana e Mitigação de Deriva de Domínio em Março"
    )
    times_foreach = (
        r"            \foreach \x/\rot in {0.00/10:00, 1.50/12:00, 3.00/15:00, 4.50/17:00, 6.00/18:00} {"
        if is_en
        else r"            \foreach \x/\rot in {0.00/10h00, 1.50/12h00, 3.00/15h00, 4.50/17h00, 6.00/18h00} {"
    )
    err_ticks = (
        r"            \foreach \y/\rot in {0.00/0, 1.12/{1,000}, 2.25/{2,000}, 3.38/{3,000}, 4.50/{4,000}} {"
        if is_en
        else r"            \foreach \y/\rot in {0.00/0, 1.12/1.000, 2.25/2.000, 3.38/3.000, 4.50/4.000} {"
    )

    tex = [
        comum.gerar_bloco_auditoria("5.6", audit_title, FONTES_SUBSECAO_5_6, tipo="latex", lang=lang),
        "% Requer no preâmbulo: \\usetikzlibrary{arrows.meta,patterns}",
        "\\begin{figure*}[htbp]",
        "    \\centering",
        "    \\resizebox{\\textwidth}{!}{%",
        "    \\begin{tikzpicture}[",
        "        x=0.81cm, y=0.90cm,",
        "        >=Stealth,",
        "        every node/.style={font=\\small}",
        "    ]",
        "",
        "        % ==================================================================",
        "        % PAINEL (a): Dinâmica Circadiana de Rastreamento (HOTA e IDF1)",
        "        % ==================================================================",
        "        \\begin{scope}[shift={(0,0)}]",
        "            % Título Conciso do Painel (a)",
        "            \\node[font=\\normalsize\\bfseries, text=black!90] at (3.0, 6.85) {" + ("(a) Diurnal Tracking Dynamics" if is_en else "(a) Dinâmica Circadiana de Rastreio") + "};",
        "",
        "            % Legenda Painel (a) - Caixa Superior Externa (3 linhas x 2 colunas)",
        "            \\draw[fill=white, draw=gray!35, rounded corners=3pt] (-0.45, 4.85) rectangle (7.10, 6.45);",
        "            ",
        "            % Linha 1 da Legenda (y = 6.12)",
        "            \\draw[very thick, color=teal!85!black] (-0.25, 6.12) -- (0.25, 6.12);",
        "            \\fill[teal!85!black] (0.00, 6.12) circle (1.6pt);",
        "            \\node[right, font=\\scriptsize] at (0.30, 6.12) {HOTA (Cust. INT8)};",
        "",
        "            \\draw[very thick, color=purple!85!black] (3.65, 6.12) -- (4.15, 6.12);",
        "            \\fill[purple!85!black] (3.90 - 0.05, 6.12 - 0.05) rectangle (3.90 + 0.05, 6.12 + 0.05);",
        "            \\node[right, font=\\scriptsize] at (4.20, 6.12) {HOTA (RT-DETR-l)};",
        "",
        "            % Linha 2 da Legenda (y = 5.65)",
        "            \\draw[thick, dashed, color=teal!70!black] (-0.25, 5.65) -- (0.25, 5.65);",
        "            \\node[right, font=\\scriptsize] at (0.30, 5.65) {HOTA (Cust. FP32)};",
        "",
        "            \\draw[thick, dashdotted, color=blue!70!black] (3.65, 5.65) -- (4.15, 5.65);",
        "            \\node[right, font=\\scriptsize] at (4.20, 5.65) {IDF1 (Cust. INT8)};",
        "",
        "            % Linha 3 da Legenda (y = 5.18)",
        "            \\draw[thick, dotted, color=orange!90!black] (-0.25, 5.18) -- (0.25, 5.18);",
        "            \\fill[orange!90!black] (0.00, 5.18 + 0.07) -- (0.00 - 0.06, 5.18 - 0.05) -- (0.00 + 0.06, 5.18 - 0.05) -- cycle;",
        "            \\node[right, font=\\scriptsize] at (0.30, 5.18) {HOTA (Std. INT8)};",
        "",
        "            \\draw[thick, dashdotted, color=purple!50!gray] (3.65, 5.18) -- (4.15, 5.18);",
        "            \\node[right, font=\\scriptsize] at (4.20, 5.18) {IDF1 (RT-DETR-l)};",
        "",
        "            % Grade Horizontal de Score (0% a 100%)",
        "            \\draw[step=1cm, gray!20, very thin] (0, 0) grid (6.0, 4.5);",
        "            \\foreach \\y/\\rot in {0.00/0\\%, 0.90/20\\%, 1.80/40\\%, 2.70/60\\%, 3.60/80\\%, 4.50/100\\%} {",
        "                \\draw[gray!35, thin] (0, \\y) -- (6.0, \\y);",
        "                \\node[left, font=\\footnotesize, text=gray!85] at (-0.08, \\y) {\\rot};",
        "            }",
        times_foreach,
        "                \\draw[gray!35, thin] (\\x, 0) -- (\\x, 4.5);",
        "                \\node[below, font=\\footnotesize\\bfseries, text=black!85] at (\\x, -0.14) {\\rot};",
        "            }",
        "",
        "            % Eixos",
        "            \\draw[->, thick, color=black!85] (0, 0) -- (6.3, 0);",
        "            \\draw[->, thick, color=black!85] (0, 0) -- (0, 4.7);",
        "",
        "            % Rótulos dos Eixos",
        "            \\node[below, font=\\small\\bfseries, text=black!90] at (3.0, -0.62) {" + ("Time of Day" if is_en else "Horário") + "};",
        "            \\node[above, rotate=90, font=\\small\\bfseries, text=black!90] at (-1.00, 2.25) {" + ("Score [\\%]" if is_en else "Métrica [\\%]") + "};",
        "",
        "            % 1. RT-DETR-l GPU FP32 (HOTA)",
        f"            \\draw[very thick, color=purple!85!black] {rtdetr_hota_pts};",
        f"            \\foreach \\x/\\y in {{{rtdetr_hota_fill}}} {{",
        "                \\fill[purple!85!black] (\\x - 0.06, \\y - 0.06) rectangle (\\x + 0.06, \\y + 0.06);",
        "            }",
        "",
        "            % 2. YOLO26-Custom NPU INT8 (HOTA)",
        f"            \\draw[very thick, color=teal!85!black] {custom_npu_hota_pts};",
        f"            \\foreach \\x/\\y in {{{custom_npu_hota_fill}}} {{",
        "                \\fill[teal!85!black] (\\x, \\y) circle (2.0pt);",
        "            }",
        "",
        "            % 3. YOLO26-Custom GPU FP32 (HOTA)",
        f"            \\draw[thick, dashed, color=teal!70!black] {custom_gpu_hota_pts};",
        "",
        "            % 4. YOLO26n Standard NPU INT8 (HOTA)",
        f"            \\draw[thick, dotted, color=orange!90!black] {std_npu_hota_pts};",
        f"            \\foreach \\x/\\y in {{{std_npu_hota_fill}}} {{",
        "                \\fill[orange!90!black] (\\x, \\y + 0.08) -- (\\x - 0.07, \\y - 0.06) -- (\\x + 0.07, \\y - 0.06) -- cycle;",
        "            }",
        "",
        "            % 5. RT-DETR-l GPU FP32 (IDF1)",
        f"            \\draw[thick, dashdotted, color=purple!50!gray] {rtdetr_idf1_pts};",
        "",
        "            % 6. YOLO26-Custom NPU INT8 (IDF1)",
        f"            \\draw[thick, dashdotted, color=blue!70!black] {custom_npu_idf1_pts};",
        "",
        "            % Anotações de Fenômenos",
        "            \\node[align=center, font=\\scriptsize, text=purple!90!black, fill=white, inner sep=1.5pt, rounded corners=2pt, draw=purple!30] at (2.80, 1.05) {" + ("Global Attention\\\\(Preserves 18:00)" if is_en else "Atenção Global\\\\(Preserva 18h)") + "};",
        "            \\draw[->, thin, color=purple!80!black] (4.05, 1.15) -- (5.88, 1.70);",
        "",
        f"            \\node[align=center, font=\\scriptsize, text=teal!90!black, fill=white, inner sep=1.5pt, rounded corners=2pt, draw=teal!30] at (2.95, 4.00) {{{'Dusk Peak' if is_en else 'Pico Crepúsculo'}\\\\(${idf1_custom_17h}\\%$ IDF1)}};",
        "            \\draw[->, thin, color=teal!80!black] (3.85, 3.96) -- (4.42, 3.88);",
        "        \\end{scope}",
        "",
        "        % ==================================================================",
        "        % PAINEL (b): Mitigação de Deriva de Domínio (Contagem de FP e FN)",
        "        % ==================================================================",
        "        \\begin{scope}[shift={(9.6,0)}]",
        "            % Título Conciso do Painel (b)",
        "            \\node[font=\\normalsize\\bfseries, text=black!90] at (3.1, 6.85) {" + ("(b) Error Decomposition (FP vs. FN)" if is_en else "(b) Decomposição de Erros (FP vs. FN)") + "};",
        "",
        "            % Legenda Painel (b) - Caixa Superior Externa (3 linhas x 2 colunas)",
        "            \\draw[fill=white, draw=gray!35, rounded corners=3pt] (-1.00, 4.85) rectangle (8.05, 6.45);",
        "            ",
        "            % Linha 1 da Legenda (y = 6.12)",
        "            \\draw[very thick, color=red!80!black] (-0.80, 6.12) -- (-0.30, 6.12);",
        "            \\fill[red!80!black] (-0.55, 6.12) circle (1.6pt);",
        "            \\node[right, font=\\scriptsize] at (-0.25, 6.12) {FP: RT-DETR (ROI-Base)};",
        "",
        "            \\draw[thick, dashdotted, color=purple!80!black] (3.95, 6.12) -- (4.45, 6.12);",
        "            \\node[right, font=\\scriptsize] at (4.50, 6.12) {FN: RT-DETR (ROI-Base)};",
        "",
        "            % Linha 2 da Legenda (y = 5.65)",
        "            \\draw[very thick, color=teal!85!black] (-0.80, 5.65) -- (-0.30, 5.65);",
        "            \\fill[teal!85!black] (-0.55 - 0.05, 5.65 - 0.05) rectangle (-0.55 + 0.05, 5.65 + 0.05);",
        "            \\node[right, font=\\scriptsize] at (-0.25, 5.65) {FP: Cust. (ROI-Adapt)};",
        "",
        "            \\draw[thick, dashdotted, color=blue!80!black] (3.95, 5.65) -- (4.45, 5.65);",
        "            \\node[right, font=\\scriptsize] at (4.50, 5.65) {FN: Cust. (ROI-Adapt)};",
        "",
        "            % Linha 3 da Legenda (y = 5.18)",
        "            \\draw[thick, dashed, color=orange!90!black] (-0.80, 5.18) -- (-0.30, 5.18);",
        "            \\node[right, font=\\scriptsize] at (-0.25, 5.18) {FP: Std. (ROI-Adapt)};",
        "",
        "            \\draw[thick, dashdotted, color=orange!80!black] (3.95, 5.18) -- (4.45, 5.18);",
        "            \\node[right, font=\\scriptsize] at (4.50, 5.18) {FN: Std. (ROI-Adapt)};",
        "",
        "            % Grade Horizontal de Contagem de Erros (0 a 4000)",
        "            \\draw[step=1cm, gray!20, very thin] (0, 0) grid (6.0, 4.5);",
        err_ticks,
        "                \\draw[gray!35, thin] (0, \\y) -- (6.0, \\y);",
        "                \\node[left, font=\\footnotesize, text=gray!85] at (-0.08, \\y) {\\rot};",
        "            }",
        times_foreach,
        "                \\draw[gray!35, thin] (\\x, 0) -- (\\x, 4.5);",
        "                \\node[below, font=\\footnotesize\\bfseries, text=black!85] at (\\x, -0.14) {\\rot};",
        "            }",
        "",
        "            % Eixos",
        "            \\draw[->, thick, color=black!85] (0, 0) -- (6.3, 0);",
        "            \\draw[->, thick, color=black!85] (0, 0) -- (0, 4.7);",
        "",
        "            % Rótulos dos Eixos",
        "            \\node[below, font=\\small\\bfseries, text=black!90] at (3.0, -0.62) {" + ("Time of Day" if is_en else "Horário") + "};",
        "            \\node[above, rotate=90, font=\\small\\bfseries, text=black!90] at (-1.15, 2.25) {" + ("Error Count" if is_en else "Contagem de Erros") + "};",
        "",
        "            % Falso Positivo (FP) RT-DETR-l (V19 sem Março - Explosão de Ruído)",
        f"            \\draw[very thick, color=red!80!black] {rtdetr_fp_pts};",
        f"            \\foreach \\x/\\y in {{{rtdetr_fp_fill}}} {{",
        "                \\fill[red!80!black] (\\x, \\y) circle (2.0pt);",
        "            }",
        "",
        "            % Falso Positivo (FP) YOLO26-Custom NPU (V20 com Regularização)",
        f"            \\draw[very thick, color=teal!85!black] {custom_npu_fp_pts};",
        f"            \\foreach \\x/\\y in {{{custom_npu_fp_fill}}} {{",
        "                \\fill[teal!85!black] (\\x - 0.05, \\y - 0.05) rectangle (\\x + 0.05, \\y + 0.05);",
        "            }",
        "",
        "            % Falso Positivo (FP) YOLO26n Standard NPU (V20 com Regularização)",
        f"            \\draw[thick, dashed, color=orange!90!black] {std_npu_fp_pts};",
        "",
        "            % Falso Negativo (FN) RT-DETR-l",
        f"            \\draw[thick, dashdotted, color=purple!80!black] {rtdetr_fn_pts};",
        "",
        "            % Falso Negativo (FN) YOLO26-Custom NPU",
        f"            \\draw[thick, dashdotted, color=blue!80!black] {custom_npu_fn_pts};",
        "",
        "            % Falso Negativo (FN) YOLO26n Standard NPU",
        f"            \\draw[thick, dashdotted, color=orange!80!black] {std_npu_fn_pts};",
        "",
        "            % Anotações Forenses",
        f"            \\node[align=center, font=\\scriptsize, text=red!85!black, fill=white, inner sep=1.5pt, rounded corners=2pt, draw=red!30] at (1.50, 2.55) {{{'ROI-Base FP Explosion' if is_en else 'Explosão FP ROI-Base'}\\\\({fp_rtdetr_10h} FPs)}};",
        "            \\draw[->, thin, color=red!80!black] (0.85, 2.20) -- (0.08, 1.54);",
        "",
        f"            \\node[align=center, font=\\scriptsize, text=teal!90!black, fill=white, inner sep=1.5pt, rounded corners=2pt, draw=teal!30] at (1.72, 1.28) {{ROI-Adapt: $-93\\%$ FPs\\\\({fp_custom_10h} FPs)}};",
        "            \\draw[->, thin, color=teal!80!black] (0.78, 1.00) -- (0.10, 0.16);",
        "",
        f"            \\node[align=center, font=\\scriptsize, text=red!85!black, fill=white, inner sep=1.5pt, rounded corners=2pt, draw=red!30] at (4.45, 2.65) {{{'18:00 Hallucination' if is_en else 'Alucinação 18h'}\\\\({fp_rtdetr_18h} FPs)}};",
        "            \\draw[->, thin, color=red!80!black] (5.10, 2.30) -- (5.88, 1.78);",
        "        \\end{scope}",
        "",
        "    \\end{tikzpicture}%",
        "    }",
        (
            "    \\caption[Diurnal dynamics and false-positive mitigation]{Diurnal dynamics in March 2026 at $120\\text{ FPS}$: (a) HOTA and IDF1 variation between 10:00 and 18:00; (b) false-positive suppression by ROI-Adapt compared to the ROI-Base control.}"
            if is_en
            else "    \\caption[Dinâmica circadiana e mitigação de falsos positivos]{Dinâmica circadiana em Março/2026 a $120\\text{ FPS}$: (a) variação de HOTA e IDF1 entre 10h00 e 18h00; (b) contenção de falsos positivos pelo ROI-Adapt frente ao controle ROI-Base.}"
        ),
        "    \\label{fig:desempenho_circadiano_marco}",
        "\\end{figure*}",
        "",
    ]

    return "\n".join(tex)


# ==============================================================================
# EXECUÇÃO PRINCIPAL E PERSISTÊNCIA DOS ARTEFATOS
# ==============================================================================
def main():
    lang = comum.parse_lang_arg(description="Geração da Subseção 5.6")
    is_en = lang == "en"
    out_dir = comum.obter_pasta_saida_idioma(lang, SCRIPT_DIR.name)

    print("=" * 80)
    print(f"EXTRAÇÃO E GERAÇÃO DE ARTEFATOS — SUBSEÇÃO 5.6 DA DISSERTAÇÃO ({lang.upper()} -> {out_dir.parent.name}/{out_dir.name})")
    print("=" * 80)

    ordem_horarios, resumo_modelos = extrair_dados_subsecao5_6(lang=lang)
    print(f"✔ Dados consolidados de Março (120 FPS) carregados com sucesso.")
    print(f"  - Modelos processados: {len(resumo_modelos)}")
    print(f"  - Horários avaliados: {[h[1] for h in ordem_horarios]}")

    # 1. Tabela 5.8 (LaTeX)
    tab5_8_tex_path = out_dir / "tabela5_8_robustez_sazonal_marco_horarios.tex"
    tab5_8_tex_content = gerar_tabela_5_8_latex(resumo_modelos, lang=lang)
    with open(tab5_8_tex_path, mode="w", encoding="utf-8") as f:
        f.write(tab5_8_tex_content)
    print(f"✔ Tabela 5.8 (LaTeX) salva em: {tab5_8_tex_path}")

    # 2. Figura 5.6 (Híbrida em Subpasta)
    pasta_fig56 = out_dir / "figura5_6_desempenho_circadiano_marco"
    fig5_6_tex_content = gerar_figura_5_6_tikz(resumo_modelos, lang=lang)
    res_fig = comum.compilar_figura_hibrida_tikz(
        codigo_tikz_completo=fig5_6_tex_content,
        pasta_figura=pasta_fig56,
        nome_base="figura5_6_desempenho_circadiano_marco",
        largura_latex=r"\textwidth",
        lang=lang,
    )
    print(f"✔ Figura 5.6 (Subpasta):")
    print(f"   • PDF: {res_fig['pdf']}")
    print(f"   • PNG: {res_fig['png']}")
    print(f"   • LaTeX Wrapper (Overleaf): {res_fig['tex_wrapper']}")
    print(f"   • TikZ Fonte Original: {res_fig['tex_fonte']}")

    # 3. Tabela 5.8 e Figura 5.6 (Markdown)
    tab5_8_md_path = out_dir / "tabela5_8_robustez_sazonal_marco_horarios.md"
    tab5_8_md_content = gerar_tabela_5_8_markdown(resumo_modelos, lang=lang)
    if is_en:
        tab5_8_md_content += "\n\n## Figure 5.6: Diurnal Robustness and Domain Drift Mitigation in March\n\n"
        tab5_8_md_content += "![Figure 5.6](figura5_6_desempenho_circadiano_marco/figura5_6_desempenho_circadiano_marco.png)\n"
    else:
        tab5_8_md_content += "\n\n## Figura 5.6: Robustez Circadiana e Mitigação de Deriva de Domínio em Março\n\n"
        tab5_8_md_content += "![Figura 5.6](figura5_6_desempenho_circadiano_marco/figura5_6_desempenho_circadiano_marco.png)\n"
    with open(tab5_8_md_path, mode="w", encoding="utf-8") as f:
        f.write(tab5_8_md_content)
    print(f"✔ Tabela 5.8 (Markdown) salva em: {tab5_8_md_path}")

    # Exibição de Síntese Analítica no Terminal
    print("\n" + "-" * 80)
    print("RESUMO CONSOLIDADO — MÉDIAS GLOBAIS DE MARÇO/2026 (120 FPS):")
    print("-" * 80)
    for item in resumo_modelos:
        m = item["meta"]
        med = item["media"]
        print(f"• {m['nome']:<28} [{m['plataforma']:<21}]: HOTA={med['hota']:5.2f}% | MOTA={med['mota']:5.2f}% | IDF1={med['idf1']:5.2f}% | FPs={med['fp_total']:4d} | FNs={med['fn_total']:4d} | FPS_on={med['fps_online']:5.1f}")

    print("=" * 80)
    print("PROCESSO CONCLUÍDO COM SUCESSO!")
    print("=" * 80)


if __name__ == "__main__":
    main()
