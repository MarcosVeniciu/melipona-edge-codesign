#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Extração de Métricas e Geração da Subseção 5.3 da Dissertação:
"Rastreamento em Colmeia sem Rampa: Comparativo de Rastreadores e Filtragem de Guardiãs"

Consome o módulo compartilhado 'comum.py' para carregar dados dos CSVs e relatórios:
1. Tabela 5.4 (tab:comparativo_trackers_filtros): Comparativo de Trackers (ByteTrack, OC-SORT, BoT-SORT)
   e ablação das 3 técnicas de filtragem estática (Euclidiano, Odometria e Raio RMS).
2. Tabela 5.5 (tab:perfis_cinematicos_gt): Perfil cinemático forense das trajetórias do Ground Truth
   (duração, deslocamento líquido, retidão S, raio RMS e fusão de identidades).
3. Figura 5.3 (fig:trajetorias_espaciais_trackers): Imagem vetorial composta em 2 painéis
   (mapa espacial cartesiano na ROI 720x720 e separação cinemática por raio RMS r_RMS).
"""

import os
import sys
import re
import shutil
from pathlib import Path

# Importação do módulo compartilhado
SCRIPT_DIR = Path(__file__).resolve().parent
GRAFICOS_DIR = SCRIPT_DIR.parent
DISSERTACAO_DIR = GRAFICOS_DIR.parent
sys.path.append(str(GRAFICOS_DIR))

import json

# Configuração e importação do Matplotlib
try:
    import matplotlib
    import matplotlib.pyplot as plt
    import matplotlib.patches as patches
    import matplotlib.image as mpimg
except ImportError:
    venv_site = Path("/home/marcos.veniciu/Treinamento_abelhas/venv_abelha/lib/python3.12/site-packages")
    if venv_site.exists() and str(venv_site) not in sys.path:
        sys.path.append(str(venv_site))
    import matplotlib
    import matplotlib.pyplot as plt
    import matplotlib.patches as patches
    import matplotlib.image as mpimg

import comum

comum._garantir_venv_site_packages()


def extrair_metadados_video(dir_exp: Path = None, lang: str = "pt") -> dict:
    """
    Extrai dinamicamente nome, data, horário e taxa de quadros do vídeo de teste
    a partir do relatório Markdown de auditoria ou inspecionando os arquivos do benchmark.
    """
    is_en = comum.resolver_idioma(lang) == "en"
    video_path_str = None
    if dir_exp is None:
        dir_exp = comum.COMPARACAO_TRACKERS_DIR / "bytetrack_otimizado"

    relatorio_md = dir_exp / "bytetrack_otimizado.md"
    if relatorio_md.exists():
        with open(relatorio_md, "r", encoding="utf-8") as f:
            for line in f:
                if "**Vídeo**" in line:
                    parts = line.split("|")
                    if len(parts) >= 3:
                        video_path_str = parts[2].strip().replace("`", "")
                        break

    if not video_path_str:
        video_dir = comum.PROJECT_ROOT / "mota_videos" / "dezembro" / "validation" / "120FPS"
        if video_dir.exists():
            videos = list(video_dir.glob("*.mp4"))
            if videos:
                video_path_str = str(videos[0])

    video_name = Path(video_path_str).name if video_path_str else "2025_12_12_h14_M59_S50_120FPS.mp4"

    # Parsing do padrão: YYYY_MM_DD_hHH_MMM_SSS_XXFPS.mp4
    match = re.search(r"(\d{4})_(\d{2})_(\d{2})_h(\d{2})_M(\d{2})_S(\d{2})_(\d+FPS)", video_name)
    meses_pt = {
        "01": "Janeiro", "02": "Fevereiro", "03": "Março", "04": "Abril",
        "05": "Maio", "06": "Junho", "07": "Julho", "08": "Agosto",
        "09": "Setembro", "10": "Outubro", "11": "Novembro", "12": "Dezembro"
    }
    meses_en = {
        "01": "January", "02": "February", "03": "March", "04": "April",
        "05": "May", "06": "June", "07": "July", "08": "August",
        "09": "September", "10": "October", "11": "November", "12": "December"
    }
    if match:
        ano, mes_num, dia, hora, minuto, seg, fps_str = match.groups()
        if is_en:
            mes_nome = meses_en.get(mes_num, "December")
            mes_ano = f"{mes_nome} {ano}"
            horario = f"{hora}:{minuto}"
        else:
            mes_nome = meses_pt.get(mes_num, "Dezembro")
            mes_ano = f"{mes_nome}/{ano}"
            horario = f"{hora}h{minuto}"
        fps_val = fps_str.replace("FPS", "")
        fps = f"{fps_val} FPS"
        fps_math = f"${fps_val}\\text{{ FPS}}$"
    else:
        mes_ano = "December 2025" if is_en else "Dezembro/2025"
        horario = "14:59" if is_en else "14h59"
        fps = "120 FPS"
        fps_math = r"$120\text{ FPS}$"

    return {
        "video_name": video_name,
        "video_name_tex": video_name.replace("_", r"\_"),
        "mes_ano": mes_ano,
        "horario": horario,
        "fps": fps,
        "fps_math": fps_math,
    }


FONTES_SUBSECAO_5_3 = [
    "disertacao/relatorio_comparativo_trackers_fluxo.md",
    "comparacao_trackers/bytetrack_otimizado/metricas_por_gt_id.csv",
    "comparacao_trackers/ocsort_otimizado/metricas_por_gt_id.csv",
    "comparacao_trackers/botsort_baseline/metricas_por_gt_id.csv",
    "comparacao_trackers/bytetrack_otimizado/bytetrack_otimizado.md",
    "disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/metadados_auditoria.json",
    "disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/analise_falhas_gt_id_9.md",
    "disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/ciclo_vida_gt_id_9.html",
    "disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07028_baixa_confianca.png",
    "disertacao/testes_gpu/rtdetr_l/auditoria/dezembro_120fps/gt_id_9/frames_falha/frame_07069_baixa_confianca.png",
]


def extrair_dados_subsecao5_3(lang: str = "pt"):
    """Carrega os dados de rastreamento, contagem de fluxo e cinemática do Ground Truth dinamicamente."""
    
    # Caminhos dos experimentos de comparação
    dir_byte = comum.COMPARACAO_TRACKERS_DIR / "bytetrack_otimizado"
    dir_ocsort = comum.COMPARACAO_TRACKERS_DIR / "ocsort_otimizado"
    dir_botsort = comum.COMPARACAO_TRACKERS_DIR / "botsort_baseline"

    # Metadados do vídeo extraídos dinamicamente
    meta_video = extrair_metadados_video(dir_byte, lang=lang)

    # Leitura dos CSVs de GT ID para complementar dados de recall e IDs
    gt_byte = comum.carregar_metricas_por_gt_id(dir_byte / "metricas_por_gt_id.csv")
    gt_ocsort = comum.carregar_metricas_por_gt_id(dir_ocsort / "metricas_por_gt_id.csv")
    gt_botsort = comum.carregar_metricas_por_gt_id(dir_botsort / "metricas_por_gt_id.csv")

    # Extração dinâmica a partir da Fonte Primária Oficial (relatorio_comparativo_trackers_fluxo.md)
    relatorio_dados = comum.carregar_relatorio_trackers_fluxo()
    perfis_gt = relatorio_dados["perfis_gt"]
    trackers_comparativo = relatorio_dados["trackers_comparativo"]
    geometria_orificio = relatorio_dados["geometria_orificio"]

    # Mescla IDs dos CSVs se disponíveis
    for p in perfis_gt:
        gid = p["gt_id"]
        if gid in gt_byte and gt_byte[gid].get("tracker_ids"):
            p["byte_ids"] = gt_byte[gid]["tracker_ids"]
        if gid in gt_ocsort and gt_ocsort[gid].get("tracker_ids"):
            p["ocsort_ids"] = gt_ocsort[gid]["tracker_ids"]
        if gid in gt_botsort and gt_botsort[gid].get("tracker_ids"):
            p["botsort_ids"] = gt_botsort[gid]["tracker_ids"]

    return {
        "perfis_gt": perfis_gt,
        "trackers_comparativo": trackers_comparativo,
        "geometria_orificio": geometria_orificio,
        "metadados_video": meta_video,
    }


def _traduzir_nome_tracker(nome: str, lang: str = "pt") -> str:
    if comum.resolver_idioma(lang) != "en":
        return nome
    return nome.replace("(Otimizado)", "(Optimized)")


def _traduzir_papel_biologico(papel: str, lang: str = "pt") -> str:
    if comum.resolver_idioma(lang) != "en":
        return papel.replace("Forrageira", "Campeira")
    mapa = {
        "Sentinela Estática (Início)": "Static Guard (Start)",
        "Forrageira Entrando": "Inbound Forager",
        "Campeira Entrando": "Inbound Forager",
        "Sentinela Contínua (Interior)": "Continuous Guard (Interior)",
    }
    if papel in mapa:
        return mapa[papel]
    return (
        papel.replace("Sentinela Estática", "Static Guard")
        .replace("Sentinela Contínua", "Continuous Guard")
        .replace("Forrageira Entrando", "Inbound Forager")
        .replace("Campeira Entrando", "Inbound Forager")
    )


def gerar_tabela_5_4_markdown(dados, lang: str = "pt"):
    """Gera a Tabela 5.4 consolidada em Markdown comparando os rastreadores e filtros."""
    is_en = comum.resolver_idioma(lang) == "en"
    meta = dados["metadados_video"]
    md = []
    if is_en:
        md.append("## Table 5.4: Tracker Comparison and Static Filtering Technique Ablation")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.3", "Table 5.4: Tracker Comparison and Filtering Ablation", FONTES_SUBSECAO_5_3, tipo="markdown", lang=lang))
        md.append("")
        md.append(f"*Validation clip in rampless hive: `{meta['video_name']}` ({meta['mes_ano']}, {meta['horario']}, {meta['fps']}, internal subsegment 44–55 s / frames 5,281–6,600 [1,320 frames, 18.4% of full 7,157-frame test video], RT-DETR-l detector).*")
        md.append("")
        md.append("| Tracker | GPU Time | HOTA | IDF1 | Recall | Filtering Technique | Cutoff Criterion | In | Out | Unc | Flow Accuracy |")
    else:
        md.append("## Tabela 5.4: Comparativo de Rastreadores e Ablação de Técnicas de Filtragem Estática")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.3", "Tabela 5.4: Comparativo de Rastreadores e Ablação de Filtragem", FONTES_SUBSECAO_5_3, tipo="markdown", lang=lang))
        md.append("")
        md.append(f"*Recorte de validação em colmeia sem rampa: `{meta['video_name']}` ({meta['mes_ano']}, {meta['horario']}, {meta['fps']}, subsegmento interno 44–55 s / quadros 5.281–6.600 [1.320 quadros, 18,4% do vídeo integral de 7.157 quadros], detector RT-DETR-l).*")
        md.append("")
        md.append("| Rastreador | Tempo GPU | HOTA | IDF1 | Recall | Técnica de Filtragem | Critério de Corte | In | Out | Inc | Acurácia Fluxo |")
    md.append("| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

    filtros_nomes = (
        [
            ("euclidiano", "1. Net Euclidean", "$\\Delta_{\\text{net}} \\ge 30.0\\text{ px}$"),
            ("odometria", "2. Odometry / Straightness", "$S_{\\text{str}} \\ge 0.25 \\land \\Delta_{\\text{net}} \\ge 10\\text{ px}$"),
            ("dispersao_rms", "3. RMS Dispersion", "$r_{\\text{RMS}} \\ge 15.0\\text{ px}$"),
        ]
        if is_en
        else [
            ("euclidiano", "1. Euclidiano Líquido", "$\\Delta_{\\text{net}} \\ge 30{,}0\\text{ px}$"),
            ("odometria", "2. Odometria / Retidão", "$S_{\\text{ret}} \\ge 0{,}25 \\land \\Delta_{\\text{net}} \\ge 10\\text{ px}$"),
            ("dispersao_rms", "3. Dispersão RMS", "$r_{\\text{RMS}} \\ge 15{,}0\\text{ px}$"),
        ]
    )

    for trk in dados["trackers_comparativo"]:
        nome = _traduzir_nome_tracker(trk["nome"], lang=lang)
        t_gpu = f"{trk['tempo_gpu_sec']:.2f} s"
        hota = f"{trk['hota']:.2f}%"
        idf1 = f"{trk['idf1']:.2f}%"
        rec = f"{trk['recall']:.1f}%"

        for f_key, f_label, f_crit in filtros_nomes:
            f_data = trk["filtros"][f_key]
            acc_str = f"**{f_data['acc']:.1f}%** ({f_data['razao']})" if f_data["acc"] == 100.0 else f"{f_data['acc']:.1f}% ({f_data['razao']})"
            md.append(
                f"| {nome} | {t_gpu} | {hota} | {idf1} | {rec} | "
                f"{f_label} | {f_crit} | {f_data['in']} | {f_data['out']} | {f_data['inc']} | {acc_str} |"
            )
    md.append("")
    return "\n".join(md)


def gerar_tabela_5_4_latex(dados, lang: str = "pt"):
    """
    Gera a Tabela 5.4 em código LaTeX com booktabs harmonizada com dissertacao_v5.md.
    """
    is_en = comum.resolver_idioma(lang) == "en"
    tex = []
    audit_title = (
        "Table 5.4: Tracker Comparison and Static Filtering Methods"
        if is_en
        else "Tabela 5.4: Comparativo de Trackers e Métodos de Filtragem Estática"
    )
    tex.append(comum.gerar_bloco_auditoria("5.3", audit_title, FONTES_SUBSECAO_5_3, tipo="latex", lang=lang))
    tex.append("\\begin{table*}[tbp]")
    tex.append("    \\centering")
    tex.append("    \\small")
    tex.append("    \\setlength{\\tabcolsep}{3.8pt}")
    if is_en:
        tex.append("    \\caption[Tracker comparison and kinematic filter ablation]{Comparative performance of trackers and ablation of kinematic filters for flow counting at a rampless entrance (December 2025 internal validation subsegment 44--55\\,s, frames 5,281--6,600, $1,320$ frames [$18.4\\%$ of the $7,157$-frame test video], $5$ ground-truth trajectories, RT-DETR-l detector). Percentage values in (\\%).}")
    else:
        tex.append("    \\caption[Comparativo de rastreadores e ablação de filtros cinemáticos]{Desempenho comparativo de rastreadores e ablação de filtros cinemáticos para contagem de fluxo em entrada sem rampa (subsegmento interno de validação de Dezembro/2025, $44\\text{--}55\\text{ s}$, quadros $5.281\\text{--}6.600$, $1.320$ quadros [$18{,}4\\%$ do vídeo de $7.157$ quadros], $5$ trajetórias de referência, detector RT-DETR-l). Valores percentuais em (\\%).}")
    tex.append("    \\label{tab:comparativo_trackers_filtros}")
    tex.append("    \\resizebox{\\textwidth}{!}{%")
    tex.append("    \\begin{tabular}{c c c c c c c c c c c}")
    tex.append("        \\toprule")
    if is_en:
        tex.append("        \\textbf{Tracker} & \\textbf{Time (s)} & \\textbf{HOTA (\\%)} & \\textbf{IDF1 (\\%)} & \\textbf{Recall (\\%)} & \\textbf{Filtering Technique} & \\textbf{Cutoff Criterion} & \\textbf{In} & \\textbf{Out} & \\textbf{Unc} & \\textbf{Flow Accuracy (\\%)} \\\\")
    else:
        tex.append("        \\textbf{Rastreador} & \\textbf{Tempo (s)} & \\textbf{HOTA (\\%)} & \\textbf{IDF1 (\\%)} & \\textbf{Recall (\\%)} & \\textbf{Técnica de Filtragem} & \\textbf{Critério de Corte} & \\textbf{In} & \\textbf{Out} & \\textbf{Inc} & \\textbf{Acurácia Fluxo (\\%)} \\\\")
    tex.append("        \\midrule")

    filtros_ordem = (
        [
            ("euclidiano", "Net Euclidean", "$\\Delta_{\\text{net}} \\ge 30.0\\text{ px}$"),
            ("odometria", "Odometry / Straightness", "$S_{\\text{str}} \\ge 0.25 \\land \\Delta_{\\text{net}} \\ge 10\\text{ px}$"),
            ("dispersao_rms", "RMS Dispersion", "$r_{\\text{RMS}} \\ge 15.0\\text{ px}$"),
        ]
        if is_en
        else [
            ("euclidiano", "Euclidiano Líquido", "$\\Delta_{\\text{net}} \\ge 30{,}0\\text{ px}$"),
            ("odometria", "Odometria / Retidão", "$S_{\\text{ret}} \\ge 0{,}25 \\land \\Delta_{\\text{net}} \\ge 10\\text{ px}$"),
            ("dispersao_rms", "Dispersão RMS", "$r_{\\text{RMS}} \\ge 15{,}0\\text{ px}$"),
        ]
    )

    for trk in dados["trackers_comparativo"]:
        nome = _traduzir_nome_tracker(trk["nome"], lang=lang)
        t_gpu_str = comum.fmt_num(trk["tempo_gpu_sec"], 2, lang=lang)
        tempo_str = f"\\textbf{{{t_gpu_str}}}" if "ByteTrack" in nome else t_gpu_str
        hota_val = comum.fmt_num(trk["hota"], 2, lang=lang)
        hota_str = f"\\textbf{{{hota_val}}}" if "OC-SORT" in nome else hota_val
        idf1_val = comum.fmt_num(trk["idf1"], 2, lang=lang)
        idf1_str = f"\\textbf{{{idf1_val}}}" if "OC-SORT" in nome else idf1_val
        rec_str = comum.fmt_num(trk["recall"], 1, lang=lang)

        for i, (f_key, f_label, f_crit) in enumerate(filtros_ordem):
            f_data = trk["filtros"][f_key]
            acc_val = comum.fmt_num(f_data["acc"], 1, lang=lang)
            acc_str = f"\\textbf{{{acc_val}}}" if f_data["acc"] == 100.0 else acc_val

            if i == 0:
                tex.append(f"        \\multirow{{3}}{{*}}{{{nome}}} & \\multirow{{3}}{{*}}{{{tempo_str}}} & \\multirow{{3}}{{*}}{{{hota_str}}} & \\multirow{{3}}{{*}}{{{idf1_str}}} & \\multirow{{3}}{{*}}{{{rec_str}}} & {f_label} & {f_crit} & {f_data['in']} & {f_data['out']} & {f_data['inc']} & {acc_str} \\\\")
            else:
                tex.append(f"        & & & & & {f_label} & {f_crit} & {f_data['in']} & {f_data['out']} & {f_data['inc']} & {acc_str} \\\\")
        tex.append("        \\midrule")

    tex[-1] = "        \\bottomrule"
    tex.append("    \\end{tabular}%")
    tex.append("    }")
    tex.append("    \\vspace{1.5mm}")
    if is_en:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Note:} Evaluated on the internal $44\text{--}55\text{ s}$ subsegment (frames $5,281\text{--}6,600$, $1,320$ frames, $18.4\%$ overlap) of the full December 2025 test video ($7,157$ frames, Table~\ref{tab:mot_dezembro_120fps_geral}). Straightness index $S_{\text{str}} = \Delta_{\text{net}} / D_{\text{odo}}$. Configuration asymmetry: \textbf{ByteTrack (Optimized)} ($\tau_{\text{high}}=0.35$, $\tau_{\text{low}}=0.15$, $\tau_{\text{match}}=0.90$, buffer $120$, $\text{min\_conf}=0.15$, tuned via forensic inspection of \texttt{GT \#8}) and \textbf{OC-SORT (Optimized)} ($\text{det\_thresh}=0.35$, $\Delta t=3$, $\text{inertia}=0.20$, $\text{iou}=0.30$, $\text{max\_age}=120$, $\text{use\_byte}=\text{True}$, $\text{min\_conf}=0.15$) share the $0.15$ pre-filter, whereas \textbf{BoT-SORT (Baseline)} uses $\text{track\_high}=0.52$, $\text{match}=0.83$, buffer $84$, $\text{min\_conf}=0.33$, $\text{with\_reid}=\text{False}$, and $\text{use\_cmc}=\text{False}$. Acronyms: \textbf{In} = Forager entries; \textbf{Out} = Exits; \textbf{Unc} = Uncertain trajectories / static guards.}")
    else:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Nota:} Avaliado sobre o subsegmento interno de $44\text{--}55\text{ s}$ (quadros $5.281\text{--}6.600$, $1.320$ quadros, $18{,}4\%$ de sobreposição) do vídeo integral de teste de Dezembro/2025 ($7.157$ quadros, Tabela~\ref{tab:mot_dezembro_120fps_geral}). Índice de retidão $S_{\text{ret}} = \Delta_{\text{net}} / D_{\text{odo}}$. Assimetria de configuração: \textbf{ByteTrack (Otimizado)} ($\tau_{\text{high}}=0{,}35$, $\tau_{\text{low}}=0{,}15$, $\tau_{\text{match}}=0{,}90$, buffer $120$, $\text{min\_conf}=0{,}15$, ajustado por inspeção forense de \texttt{GT \#8}) e \textbf{OC-SORT (Otimizado)} ($\text{det\_thresh}=0{,}35$, $\Delta t=3$, $\text{inertia}=0{,}20$, $\text{iou}=0{,}30$, $\text{max\_age}=120$, $\text{use\_byte}=\text{True}$, $\text{min\_conf}=0{,}15$) operam com pré-filtro $0{,}15$, enquanto \textbf{BoT-SORT (Baseline)} usa $\text{track\_high}=0{,}52$, $\text{match}=0{,}83$, buffer $84$, $\text{min\_conf}=0{,}33$, $\text{with\_reid}=\text{False}$ e $\text{use\_cmc}=\text{False}$. Siglas: \textbf{In} = Entradas de campeiras; \textbf{Out} = Saídas; \textbf{Inc} = Trajetórias incertas / sentinelas estáticas.}")
    tex.append("\\end{table*}")
    return "\n".join(tex)


def gerar_tabela_5_5_markdown(dados, lang: str = "pt"):
    """Gera a Tabela 5.5 em Markdown com os perfis cinemáticos forenses do Ground Truth."""
    is_en = comum.resolver_idioma(lang) == "en"
    meta = dados["metadados_video"]
    md = []
    if is_en:
        md.append("## Table 5.5: Kinematic Profile of Ground Truth Trajectories and Identity Bleeding")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.3", "Table 5.5: Kinematic Profile of Ground Truth Trajectories", FONTES_SUBSECAO_5_3, tipo="markdown", lang=lang))
        md.append("")
        md.append(f"*Test video: `{meta['video_name']}` ({meta['mes_ano']}, {meta['horario']}, {meta['fps']}).*")
        md.append("*Individual analysis of the 5 ground-truth trajectories showing RMS dispersion radius $r_{\\text{RMS}}$ separation and identity bleeding.*")
        md.append("")
        md.append("| # GT | Biological Role | Duration (frm / s) | $\\Delta_{\\text{net}}$ (px) | Straightness ($S_{\\text{str}}$) | $r_{\\text{RMS}}$ (px) | RMS Classification | BoT-SORT IDs | OC-SORT IDs | ByteTrack IDs | Forensic Diagnosis |")
    else:
        md.append("## Tabela 5.5: Perfil Cinemático das Trajetórias Reais do Ground Truth e Identity Bleeding")
        md.append("")
        md.append(comum.gerar_bloco_auditoria("5.3", "Tabela 5.5: Perfil Cinemático das Trajetórias Reais do Ground Truth", FONTES_SUBSECAO_5_3, tipo="markdown", lang=lang))
        md.append("")
        md.append(f"*Vídeo de teste: `{meta['video_name']}` ({meta['mes_ano']}, {meta['horario']}, {meta['fps']}).*")
        md.append("*Análise individual das 5 trajetórias reais mostrando a separação do raio de dispersão $r_{\\text{RMS}}$ e a fusão de identidades.*")
        md.append("")
        md.append("| # GT | Papel Biológico | Duração (qds / s) | $\\Delta_{\\text{net}}$ (px) | Retidão ($S_{\\text{ret}}$) | $r_{\\text{RMS}}$ (px) | Classificação RMS | BoT-SORT IDs | OC-SORT IDs | ByteTrack IDs | Diagnóstico Forense |")
    md.append("| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |")

    for p in dados["perfis_gt"]:
        gt_id = f"**#{p['gt_id']}**"
        dur = f"{p['frames']} ({p['tempo_sec']:.2f}s)"
        d_net = f"{p['desloc_net']:.1f}"
        s_ret = f"{p['retidao_s']:.2f}"
        r_rms = f"**{p['raio_rms']:.2f}**"
        if is_en:
            status_rms = "**Discarded**" if p["raio_rms"] < 15.0 else "**Approved**"
        else:
            status_rms = "**Descartado**" if p["raio_rms"] < 15.0 else "**Aprovado**"

        b_ids = str(p['botsort_ids']).replace("[", "").replace("]", "").replace("'", "")
        o_ids = str(p['ocsort_ids']).replace("[", "").replace("]", "").replace("'", "")
        byte_clean = str(p['byte_ids']).replace("[", "").replace("]", "").replace("'", "")
        by_ids = f"**{byte_clean}**"

        papel_str = _traduzir_papel_biologico(p["papel"], lang=lang)

        if is_en:
            if p["gt_id"] in [1, 6]:
                diag = "Static guard isolated at entrance (RMS suppresses noise)"
            elif p["gt_id"] == 5:
                diag = "Merged with guard in BoT/OC-SORT; Decoupled in ByteTrack"
            elif p["gt_id"] == 8:
                diag = "Sharp edge deflection; recovered on ByteTrack Track #10"
            else:
                diag = "High-speed ballistic entry with clean traversal"
        else:
            if p["gt_id"] in [1, 6]:
                diag = "Guardiã estática isolada no orifício (RMS suprime ruído)"
            elif p["gt_id"] == 5:
                diag = "Fusão com guardiã em BoT/OC-SORT; Desacoplado no ByteTrack"
            elif p["gt_id"] == 8:
                diag = "Deflexão brusca na borda; recuperado no Track #10 do ByteTrack"
            else:
                diag = "Entrada balística em alta velocidade com travessia limpa"

        md.append(
            f"| {gt_id} | {papel_str} | {dur} | {d_net} | {s_ret} | {r_rms} | {status_rms} | "
            f"`{b_ids}` | `{o_ids}` | `{by_ids}` | {diag} |"
        )
    md.append("")
    if is_en:
        md.append(f"> **Note:** Evaluation on the approach clip from the {meta['mes_ano']} campaign at {meta['horario']} ({meta['fps']}). Multiple IDs indicate fragmentation; repeated IDs between guards and foragers evidence undue identity transfer (identity bleeding).")
    else:
        md.append(f"> **Nota:** Avaliação sobre o recorte de aproximação da campanha de {meta['mes_ano']} às {meta['horario']} ({meta['fps']}). Múltiplos IDs denotam fragmentação; IDs repetidos entre sentinelas e campeiras evidenciam a transferência indevida de identidade (identity bleeding).")
    md.append("")
    return "\n".join(md)


def gerar_tabela_5_5_latex(dados, lang: str = "pt"):
    r"""
    Gera a Tabela 5.5 em código LaTeX com booktabs harmonizada com dissertacao_v5.md.
    """
    is_en = comum.resolver_idioma(lang) == "en"
    tex = []
    audit_title = (
        "Table 5.5: Kinematic Profile of Ground Truth Trajectories"
        if is_en
        else "Tabela 5.5: Perfil Cinemático das Trajetórias Reais do Ground Truth"
    )
    tex.append(comum.gerar_bloco_auditoria("5.3", audit_title, FONTES_SUBSECAO_5_3, tipo="latex", lang=lang))
    tex.append("\\begin{table*}[tbp]")
    tex.append("    \\centering")
    tex.append("    \\small")
    tex.append("    \\setlength{\\tabcolsep}{4.5pt}")
    if is_en:
        tex.append("    \\caption[Kinematic profile of ground-truth trajectories]{Kinematic profile of reference trajectories (\\textit{Ground Truth}, December 2025, $120\\text{ FPS}$): spatial dispersion ($r_{\\text{RMS}}$), identity bleeding, and track fragmentation.}")
    else:
        tex.append("    \\caption[Perfil cinemático das trajetórias de referência]{Perfil cinemático das trajetórias de referência (\\textit{Ground Truth}, Dezembro/2025, $120\\text{ FPS}$): dispersão espacial ($r_{\\text{RMS}}$), transferência de identidade (\\textit{identity bleeding}) e fragmentação de trilhas.}")
    tex.append("    \\label{tab:perfis_cinematicos_gt}")
    tex.append("    \\resizebox{\\textwidth}{!}{%")
    tex.append("    \\begin{tabular}{c l c r c c c c c c}")
    tex.append("        \\toprule")
    if is_en:
        tex.append("        \\multirow{2}{*}{\\textbf{\\# GT ID}} & ")
        tex.append("        \\multirow{2}{*}{\\textbf{Biological Role}} & ")
        tex.append("        \\multirow{2}{*}{\\textbf{Duration (frm / s)}} & ")
        tex.append("        \\multirow{2}{*}{$\\Delta_{\\text{net}}$ \\textbf{(px)}} & ")
        tex.append("        \\multirow{2}{*}{\\textbf{Straightness ($S_{\\text{str}}$)}} & ")
        tex.append("        \\multirow{2}{*}{$r_{\\text{RMS}}$ \\textbf{(px)}} & ")
        tex.append("        \\multirow{2}{*}{\\textbf{RMS Class.}} & ")
        tex.append("        \\multicolumn{3}{c}{\\textbf{Assigned Track IDs}} \\\\")
    else:
        tex.append("        \\multirow{2}{*}{\\textbf{\\# GT ID}} & ")
        tex.append("        \\multirow{2}{*}{\\textbf{Papel Biológico}} & ")
        tex.append("        \\multirow{2}{*}{\\textbf{Duração (qds / s)}} & ")
        tex.append("        \\multirow{2}{*}{$\\Delta_{\\text{net}}$ \\textbf{(px)}} & ")
        tex.append("        \\multirow{2}{*}{\\textbf{Retidão ($S_{\\text{ret}}$)}} & ")
        tex.append("        \\multirow{2}{*}{$r_{\\text{RMS}}$ \\textbf{(px)}} & ")
        tex.append("        \\multirow{2}{*}{\\textbf{Classificação RMS}} & ")
        tex.append("        \\multicolumn{3}{c}{\\textbf{IDs Atribuídos (\\textit{Track IDs})}} \\\\")
    tex.append("        \\cmidrule(lr){8-10}")
    tex.append("        & & & & & & & \\textbf{BoT-SORT} & \\textbf{OC-SORT} & \\textbf{ByteTrack} \\\\")
    tex.append("        \\midrule")

    for p in dados["perfis_gt"]:
        gt_id = f"\\#{p['gt_id']}"
        tempo_sec_str = comum.fmt_num(p["tempo_sec"], 2, lang=lang)
        dur = f"{p['frames']} ({tempo_sec_str}\\,s)"
        d_net = comum.fmt_num(p["desloc_net"], 1, lang=lang)
        s_ret = comum.fmt_num(p["retidao_s"], 2, lang=lang)
        r_rms_val = comum.fmt_num(p["raio_rms"], 2, lang=lang)
        r_rms = f"\\textbf{{{r_rms_val}}}"
        if is_en:
            status_rms = "\\textcolor{red!70!black}{Discarded}" if p["raio_rms"] < 15.0 else "\\textcolor{green!60!black}{Approved}"
        else:
            status_rms = "\\textcolor{red!70!black}{Descartado}" if p["raio_rms"] < 15.0 else "\\textcolor{green!60!black}{Aprovado}"

        b_ids = str(p['botsort_ids']).replace("[", "").replace("]", "").replace("'", "")
        o_ids = str(p['ocsort_ids']).replace("[", "").replace("]", "").replace("'", "")
        byte_clean = str(p['byte_ids']).replace("[", "").replace("]", "").replace("'", "")
        by_ids = f"\\textbf{{{byte_clean}}}"

        papel_str = _traduzir_papel_biologico(p["papel"], lang=lang)

        tex.append(
            f"        {gt_id} & {papel_str} & {dur} & {d_net} & {s_ret} & {r_rms} & {status_rms} & "
            f"\\texttt{{{b_ids}}} & \\texttt{{{o_ids}}} & \\texttt{{{by_ids}}} \\\\"
        )

    tex.append("        \\bottomrule")
    tex.append("    \\end{tabular}%")
    tex.append("    }")
    tex.append("    \\vspace{1mm}")
    if is_en:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Note:} Evaluation on the internal $44\text{--}55\text{ s}$ subsegment (frames $5,281\text{--}6,600$, $120\text{ FPS}$) of the December 2025 test video, with straightness index $S_{\text{str}} = \Delta_{\text{net}} / D_{\text{odo}}$. In the tracker columns, multiple IDs for the same \#~GT denote trajectory fragmentation; repeated IDs between guards (\#1, \#6) and foragers (\#5, \#7, \#8) evidence undue identity transfer (\textit{identity bleeding}).}")
    else:
        tex.append(r"    \parbox{\textwidth}{\footnotesize \textit{Nota:} Avaliação sobre o subsegmento interno de $44\text{--}55\text{ s}$ (quadros $5.281\text{--}6.600$, $120\text{ FPS}$) do vídeo de teste de Dezembro/2025, com índice de retidão $S_{\text{ret}} = \Delta_{\text{net}} / D_{\text{odo}}$. Na seção de rastreadores, a presença de múltiplos IDs para um mesmo \#~GT denota fragmentação de trajetória; IDs repetidos entre sentinelas (\#1, \#6) e campeiras (\#5, \#7, \#8) evidenciam a ocorrência de transferência indevida de identidade (\textit{identity bleeding}).}")
    tex.append("\\end{table*}")
    return "\n".join(tex)


def gerar_figura_5_3_imagem(dados, output_pdf_path: Path, output_png_path: Path = None, lang: str = "pt", layout: str = "2x1"):
    """
    Gera a Figura 5.3 em imagem vetorial (PDF) e raster (PNG 300 DPI) com Matplotlib.
    Estruturada em 2 painéis complementares (layout '2x1' empilhado ou '1x2' lado a lado):
    - Painel (a): Mapa Cartesiano da ROI (720x720 px) mostrando a parede da colmeia,
                  zona retangular R_in (138x138 px), dispersão confinada de sentinelas e vetores balísticos entrando pela borda direita.
    - Painel (b): Gráfico de barras de separação por raio de dispersão RMS (r_RMS)
                  com linha de corte crítica em tau = 15.0 px evidenciando a supressão de ruído.
    """
    if layout not in ("2x1", "1x2"):
        raise ValueError(f"Layout inválido: '{layout}'. Use '2x1' ou '1x2'.")
    is_en = comum.resolver_idioma(lang) == "en"
    # Configuração de estilo acadêmico dimensionada para padrão IEEE
    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 8.0,
        "axes.labelsize": 8.5,
        "axes.titlesize": 9.0,
        "xtick.labelsize": 7.5,
        "ytick.labelsize": 7.5,
        "legend.fontsize": 7.5,
        "figure.titlesize": 9.5,
    })

    if layout == "2x1":
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.95, 6.80), gridspec_kw={'height_ratios': [1.15, 1.0]})
    else:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.45, 3.25), gridspec_kw={'width_ratios': [1.15, 1.0]})

    def fmt_n(val, dec=1, math_tex=False):
        return comum.fmt_num(val, dec, lang=lang, math_tex=math_tex)

    def _ponto_borda_direita(orig, dest, x_borda=720.0):
        """Interpola o cruzamento da trajetória na borda direita da ROI (x = 720 px)."""
        ox, oy = orig
        dx, dy = dest
        if ox <= x_borda or abs(dx - ox) < 1e-9:
            return orig
        t = (x_borda - ox) / (dx - ox)
        return (x_borda, oy + t * (dy - oy))

    # ==============================================================================
    # PAINEL (a): Mapa Cartesiano da ROI (720 x 720 px)
    # ==============================================================================
    ax1.set_xlim(0, 720)
    ax1.set_ylim(720, 0)  # Invertido: convenção de coordenadas de imagem (origem no topo-esquerdo)
    ax1.set_xticks([0, 150, 300, 450, 600, 720])
    ax1.set_yticks([0, 150, 300, 450, 600, 720])

    # 1. Parede de madeira e zona retangular de entrada R_in (geometria real 138x138 px)
    geom_orf = dados["geometria_orificio"]
    ox1, oy1, ox2, oy2 = geom_orf["bbox_roi"]
    w_orf = ox2 - ox1
    h_orf = oy2 - oy1
    cx_orf = (ox1 + ox2) / 2.0

    # Parede da colmeia estende-se do lado esquerdo da ROI até x ≈ 420 px
    madeira = patches.Rectangle((8, 305), 404, 365, linewidth=1.2, edgecolor='#B8860B', facecolor='#FFF8DC', alpha=0.55, linestyle='--', zorder=1)
    ax1.add_patch(madeira)
    ax1.text(282, 320, "Hive Wall" if is_en else "Parede da Colmeia", color='#8B6508', ha='center', va='top', fontsize=7.5, weight='bold', zorder=3)

    # Zona retangular real R_in: (213, 413) -> (351, 551) na ROI 720x720
    rect_rin = patches.Rectangle((ox1, oy1), w_orf, h_orf, linewidth=1.4, edgecolor='#4b5563', facecolor='#e5e7eb', alpha=0.85, zorder=2)
    ax1.add_patch(rect_rin)
    rin_lbl = (
        rf"Zone $\mathcal{{R}}_{{\mathrm{{in}}}}$ ({w_orf:.0f}$\times${h_orf:.0f} px)"
        if is_en
        else rf"Zona $\mathcal{{R}}_{{\mathrm{{in}}}}$ ({w_orf:.0f}$\times${h_orf:.0f} px)"
    )
    ax1.text(cx_orf, oy1 - 12, rin_lbl, color='#1f2937', ha='center', va='bottom', fontsize=7.2, weight='bold', zorder=4)

    # 2. Sentinelas e Forrageiras (extraídos dinamicamente de dados['perfis_gt'])
    p_map = {p["gt_id"]: p for p in dados["perfis_gt"]}
    s_sym = r"S_{\mathrm{str}}" if is_en else r"S_{\mathrm{ret}}"

    # Sentinelas (Dispersão confinada no orifício)
    if 1 in p_map:
        p1 = p_map[1]
        x1, y1 = p1["origem"]
        ax1.scatter([x1], [y1], color='#D9381E', s=20, zorder=5)
        circ_gt1 = patches.Circle((x1, y1), 15, linewidth=0.9, edgecolor='#D9381E', facecolor='#FFC0CB', alpha=0.5, linestyle=':', zorder=3)
        ax1.add_patch(circ_gt1)
        ax1.annotate(
            rf"#1 ($r_{{\mathrm{{RMS}}}}={fmt_n(p1['raio_rms'], 1, math_tex=True)}$ px)",
            xy=(x1, y1), xytext=(220, 610),
            arrowprops=dict(arrowstyle="->", color='#D9381E', lw=0.9),
            fontsize=7.0, color='#D9381E', weight='bold', ha='center', va='top', zorder=6,
        )

    if 6 in p_map:
        p6 = p_map[6]
        x6, y6 = p6["origem"]
        ax1.scatter([x6], [y6], color='#D9381E', s=20, zorder=5)
        circ_gt6 = patches.Circle((x6, y6), 22, linewidth=0.9, edgecolor='#D9381E', facecolor='#FFC0CB', alpha=0.5, linestyle=':', zorder=3)
        ax1.add_patch(circ_gt6)
        ax1.annotate(
            rf"#6" + "\n" + rf"($r_{{\mathrm{{RMS}}}}={fmt_n(p6['raio_rms'], 1, math_tex=True)}$ px)",
            xy=(x6, y6), xytext=(110, 475),
            arrowprops=dict(arrowstyle="->", color='#D9381E', lw=0.9),
            fontsize=6.8, color='#D9381E', weight='bold', ha='center', va='center', zorder=6,
        )

    # 3. Trajetórias Balísticas das Forrageiras (entrando pela borda direita x = 720 px)
    if 5 in p_map:
        p5 = p_map[5]
        orig5 = p5["origem"]
        dest5 = p5["destino"]
        if not dest5:
            raise ValueError("Destino de GT #5 ausente no relatório!")
        borda5 = _ponto_borda_direita(orig5, dest5)
        ax1.annotate("", xy=dest5, xytext=borda5,
                     arrowprops=dict(arrowstyle="-|>", color='#1F77B4', lw=1.6, mutation_scale=10), zorder=5)
        ax1.scatter([borda5[0] - 4], [borda5[1]], color='#1F77B4', marker='<', s=22, zorder=6)
        ax1.annotate(
            rf"#5 (${s_sym}={fmt_n(p5['retidao_s'], 2, math_tex=True)}$)",
            xy=(560, (borda5[1] + dest5[1]) / 2.0 - 2), xytext=(565, 410),
            arrowprops=dict(arrowstyle="->", color='#1F77B4', lw=0.8),
            color='#1F77B4', fontsize=7.0, weight='bold', ha='center', va='bottom', zorder=6,
        )

    if 7 in p_map:
        p7 = p_map[7]
        orig7 = p7["origem"]
        dest7 = p7["destino"]
        if not dest7:
            raise ValueError("Destino de GT #7 ausente no relatório!")
        borda7 = _ponto_borda_direita(orig7, dest7)
        ax1.annotate("", xy=dest7, xytext=borda7,
                     arrowprops=dict(arrowstyle="-|>", color='#008080', lw=1.6, mutation_scale=10), zorder=5)
        ax1.scatter([borda7[0] - 4], [borda7[1]], color='#008080', marker='<', s=22, zorder=6)
        ax1.annotate(
            rf"#7 (${s_sym}={fmt_n(p7['retidao_s'], 2, math_tex=True)}$)",
            xy=(495, 521), xytext=(450, 608),
            arrowprops=dict(arrowstyle="->", color='#008080', lw=0.8),
            color='#008080', fontsize=7.0, weight='bold', ha='center', va='top', zorder=6,
        )

    if 8 in p_map:
        p8 = p_map[8]
        orig8 = p8["origem"]
        dest8 = p8["destino"]
        if not dest8:
            raise ValueError("Destino de GT #8 ausente no relatório!")
        joelho8 = (320.0, 525.0)
        borda8 = _ponto_borda_direita(orig8, joelho8)
        ax1.plot([borda8[0], joelho8[0], dest8[0]], [borda8[1], joelho8[1], dest8[1]], color='#800080', lw=1.6, linestyle='-', zorder=5)
        ax1.annotate("", xy=dest8, xytext=(300, 515),
                     arrowprops=dict(arrowstyle="-|>", color='#800080', lw=1.6, mutation_scale=10), zorder=5)
        ax1.scatter([borda8[0] - 4], [borda8[1]], color='#800080', marker='<', s=22, zorder=6)
        deflex_lbl = (
            rf"#8 (Deflection," + "\n" + rf"${s_sym}={fmt_n(p8['retidao_s'], 2, math_tex=True)}$)"
            if is_en
            else rf"#8 (Deflexão," + "\n" + rf"${s_sym}={fmt_n(p8['retidao_s'], 2, math_tex=True)}$)"
        )
        ax1.annotate(
            deflex_lbl, xy=(625, 545), xytext=(620, 668),
            color='#800080', fontsize=7.0, weight='bold',
            ha='center', va='center',
            arrowprops=dict(arrowstyle="->", color='#800080', lw=0.8), zorder=6,
        )

    ax1.set_xlabel("X Coordinate (pixels)" if is_en else "Coordenada X (pixels)")
    ax1.set_ylabel("Y Coordinate (pixels)" if is_en else "Coordenada Y (pixels)")
    ax1.set_title(r"(a) Trajectories in the ROI Plane ($720 \times 720$ px)" if is_en else r"(a) Trajetórias no Plano da ROI ($720 \times 720$ px)")
    ax1.grid(True, linestyle=':', alpha=0.6)

    # ==============================================================================
    # PAINEL (b): Separação de Forrageamento por Dispersão RMS (r_RMS)
    # ==============================================================================
    instancias = sorted(dados["perfis_gt"], key=lambda p: p["raio_rms"])
    nome_map = (
        {
            1: '#1\nGuard',
            6: '#6\nGuard',
            5: '#5\nInb. 1',
            8: '#8\nDefl.',
            7: '#7\nInb. 2',
        }
        if is_en
        else {
            1: '#1\nSent.',
            6: '#6\nSent.',
            5: '#5\nEntr. 1',
            8: '#8\nDeflex.',
            7: '#7\nEntr. 2',
        }
    )
    cor_map = {
        1: '#D9381E',  # Vermelho para sentinela
        6: '#D9381E',  # Vermelho para sentinela
        5: '#1F77B4',  # Azul para entrada 1
        8: '#800080',  # Roxo para deflexão
        7: '#008080',  # Verde-azulado para entrada 2
    }

    ids = [nome_map.get(inst["gt_id"], f"#{inst['gt_id']}") for inst in instancias]
    r_rms = [inst["raio_rms"] for inst in instancias]
    cores = [cor_map.get(inst["gt_id"], '#1F77B4') for inst in instancias]

    barras = ax2.bar(ids, r_rms, color=cores, width=0.55, edgecolor='black', linewidth=0.7, alpha=0.85)

    # Linha de corte do filtro RMS
    tau_txt = fmt_n(15.0, 1, math_tex=True)
    thresh_lbl = rf'Threshold $\tau_{{\mathrm{{RMS}}}} = {tau_txt}$ px' if is_en else rf'Limiar $\tau_{{\mathrm{{RMS}}}} = {tau_txt}$ px'
    ax2.axhline(15.0, color='black', linestyle='--', linewidth=1.2, label=thresh_lbl)

    # Rótulos de valor nas barras com proteção de sobreposição
    for bar in barras:
        yval = bar.get_height()
        y_pos = yval + 11.0 if (7.0 <= yval <= 12.0) else yval + 4.5
        ax2.text(
            bar.get_x() + bar.get_width() / 2.0,
            y_pos,
            f"{fmt_n(yval, 1)} px",
            ha='center',
            va='bottom',
            fontsize=7.0,
            weight='bold',
            bbox=dict(boxstyle="round,pad=0.12", facecolor='white', edgecolor='none', alpha=0.85)
        )

    # Anotações de região (posicionadas totalmente livres das barras e dos rótulos)
    noise_lbl = (
        r"NOISE ZONE" + "\n" + r"(Discarded: $r_{\mathrm{RMS}} < 15$ px)"
        if is_en
        else r"ZONA DE RUÍDO" + "\n" + r"(Descarte: $r_{\mathrm{RMS}} < 15$ px)"
    )
    valid_lbl = (
        r"VALID INBOUND FLOW" + "\n" + r"(Approved: $r_{\mathrm{RMS}} \gg 15$ px)"
        if is_en
        else r"FLUXO DE ENTRADA VÁLIDO" + "\n" + r"(Aprovação: $r_{\mathrm{RMS}} \gg 15$ px)"
    )
    ax2.text(0.55, 50, noise_lbl, color='#D9381E', fontsize=6.8, ha='center', va='center', weight='bold',
             bbox=dict(boxstyle="round,pad=0.25", edgecolor='#D9381E', facecolor='#FFF0F0', alpha=0.9))

    ax2.text(2.65, 196, valid_lbl, color='#1F77B4', fontsize=6.6, ha='center', va='center', weight='bold',
             bbox=dict(boxstyle="round,pad=0.25", edgecolor='#1F77B4', facecolor='#F0F8FF', alpha=0.9))

    ax2.set_ylabel(r"RMS Dispersion Radius ($r_{\mathrm{RMS}}$) [px]" if is_en else r"Raio de Dispersão RMS ($r_{\mathrm{RMS}}$) [px]")
    ax2.set_xlabel("Ground Truth Instances" if is_en else "Instâncias do Ground Truth")
    ax2.set_title(r"(b) Spatial Dispersion Contrast ($r_{\mathrm{RMS}}$)" if is_en else r"(b) Contraste de Dispersão Espacial ($r_{\mathrm{RMS}}$)")
    ax2.set_ylim(0, 248)
    ax2.tick_params(axis='x', labelsize=6.8)
    ax2.grid(True, axis='y', linestyle=':', alpha=0.6)
    ax2.legend(loc='upper left', fontsize=7.2, framealpha=0.92)

    if layout == "2x1":
        plt.tight_layout(h_pad=1.2)
    else:
        plt.tight_layout()
    output_pdf_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(output_pdf_path), bbox_inches='tight', pad_inches=0.04, dpi=300)

    if output_png_path:
        output_png_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(str(output_png_path), bbox_inches='tight', pad_inches=0.04, dpi=300)

    plt.close(fig)


def gerar_figura_5_3_latex(dados, lang: str = "pt", layout: str = "2x1"):
    r"""
    Gera o bloco LaTeX para inclusão limpa da Figura 5.3 com \includegraphics.
    layout: '2x1' (empilhado, nome padrão) ou '1x2' (lado a lado, sufixo _1x2).
    """
    if layout not in ("2x1", "1x2"):
        raise ValueError(f"Layout inválido: '{layout}'. Use '2x1' ou '1x2'.")
    is_en = comum.resolver_idioma(lang) == "en"
    nome_base = "figura5_3_trajetorias_espaciais" if layout == "2x1" else "figura5_3_trajetorias_espaciais_1x2"
    largura_latex = r"0.60\textwidth" if layout == "2x1" else r"0.95\textwidth"
    label_fig = "fig:trajetorias_espaciais_trackers" if layout == "2x1" else "fig:trajetorias_espaciais_trackers_1x2"
    tex = []
    audit_title = (
        "Figure 5.3: Spatial Mapping and Kinematic Separation of Trajectories"
        if is_en
        else "Figura 5.3: Mapeamento Espacial e Separação Cinemática de Trajetórias"
    )
    tex.append(comum.gerar_bloco_auditoria("5.3", audit_title, FONTES_SUBSECAO_5_3, tipo="latex", lang=lang))
    tex.append("% ==========================================================================")
    if is_en:
        tex.append(f"% LIGHTWEIGHT LATEX BLOCK FOR OVERLEAF — {nome_base}")
        tex.append("% Directly imports the pre-compiled vector PDF for instant compilation.")
    else:
        tex.append(f"% BLOCO LATEX LEVE PARA OVERLEAF — {nome_base}")
        tex.append("% Importa diretamente o PDF vetorial pré-compilado para compilação instantânea.")
    tex.append("% ==========================================================================")
    tex.append(r"\begin{figure*}[htbp]")
    tex.append(r"    \centering")
    tex.append(f"    \\includegraphics[width={largura_latex}]{{figuras/{nome_base}/{nome_base}.pdf}}")
    if is_en:
        tex.append(r"    % If your figures are placed directly in the figuras/ root folder, use:")
    else:
        tex.append(r"    % Caso suas figuras estejam diretamente na raiz de figuras/, use:")
    tex.append(f"    % \\includegraphics[width={largura_latex}]{{figuras/{nome_base}.pdf}}")
    if is_en:
        tex.append(r"    \caption[Kinematic characterization of trajectories at 120 FPS]{Kinematic characterization in December 2025 ($120\text{ FPS}$): (a) trajectories in the ROI window ($720 \times 720\text{ pixels}$) converging toward the entrance hole $\mathcal{R}_{\text{in}}$; (b) separation between guard bees ($r_{\text{RMS}} \le 8.37\text{ pixels}$) and inbound flights ($r_{\text{RMS}} \ge 138.21\text{ pixels}$) via the threshold $r_{\text{RMS}} \ge 15.0\text{ pixels}$.}")
    else:
        tex.append(r"    \caption[Caracterização cinemática das trajetórias a 120 FPS]{Caracterização cinemática em Dezembro/2025 ($120\text{ FPS}$): (a) trajetórias na janela ROI ($720 \times 720\text{ pixels}$) convergindo para o orifício de entrada $\mathcal{R}_{\text{in}}$; (b) separação entre abelhas guardiãs ($r_{\text{RMS}} \le 8{,}37\text{ pixels}$) e voos de entrada ($r_{\text{RMS}} \ge 138{,}21\text{ pixels}$) pelo limiar $r_{\text{RMS}} \ge 15{,}0\text{ pixels}$.}")
    tex.append(f"    \\label{{{label_fig}}}")
    tex.append(r"\end{figure*}")
    return "\n".join(tex)


def extrair_dados_auditoria_id9(dir_auditoria: Path = None, lang: str = "pt") -> dict:
    """
    Extrai dinamicamente as métricas, dados do ciclo de vida e caminhos dos frames
    do indivíduo Ground Truth #9 a partir da auditoria forense do RT-DETR-l em Dezembro (120 FPS).
    """
    is_en = comum.resolver_idioma(lang) == "en"
    if dir_auditoria is None:
        dir_auditoria = comum.TESTES_GPU_DIR / "rtdetr_l" / "auditoria" / "dezembro_120fps"

    pasta_id9 = dir_auditoria / "gt_id_9"
    meta_json_path = dir_auditoria / "metadados_auditoria.json"
    html_path = pasta_id9 / "ciclo_vida_gt_id_9.html"
    frames_dir = pasta_id9 / "frames_falha"

    # 1. Metadados do vídeo da auditoria
    meta_auditoria = {
        "video_path": "/home/marcos.veniciu/melipona-tracking/mota_videos/dezembro/test/120FPS/2025_12_12_h14_M59_S50_120FPS.mp4",
        "total_frames": 7157,
        "video_name": "2025_12_12_h14_M59_S50_120FPS.mp4",
        "video_name_tex": r"2025\_12\_12\_h14\_M59\_S50\_120FPS.mp4",
        "mes_ano": "December 2025" if is_en else "Dezembro/2025",
        "horario": "14:59" if is_en else "14h59",
        "fps": "120 FPS",
        "fps_math": r"$120\text{ FPS}$",
        "modelo": "RT-DETR-l",
        "tempo_inferencia_sec": 80.81,
    }
    if meta_json_path.exists():
        try:
            with open(meta_json_path, "r", encoding="utf-8") as f:
                m = json.load(f)
                meta_auditoria["video_path"] = m.get("video_path", meta_auditoria["video_path"])
                meta_auditoria["total_frames"] = m.get("total_frames", meta_auditoria["total_frames"])
                meta_auditoria["tempo_inferencia_sec"] = m.get("tempo_inferencia_sec", meta_auditoria["tempo_inferencia_sec"])
                vname = Path(meta_auditoria["video_path"]).name
                meta_auditoria["video_name"] = vname
                meta_auditoria["video_name_tex"] = vname.replace("_", r"\_")
        except Exception as e:
            print(f"⚠️ Aviso ao ler metadados_auditoria.json: {e}")

    # 2. Dados brutos do ciclo de vida (extraídos do HTML ou fallback auditado)
    frames_gt = list(range(7027, 7078))  # 51 frames: 7027 a 7077
    frames_det = list(range(7028, 7078))
    confs_det = [
        0.0323, 0.8828, 0.8857, 0.8824, 0.8817, 0.8810, 0.8869, 0.8784, 0.8822, 0.8718,
        0.8668, 0.8478, 0.8490, 0.8469, 0.8396, 0.8323, 0.8220, 0.7933, 0.8151, 0.7914,
        0.7960, 0.7922, 0.7749, 0.7682, 0.7698, 0.7622, 0.7815, 0.0172, 0.7773, 0.7706,
        0.7673, 0.7705, 0.7677, 0.7627, 0.7689, 0.7824, 0.7775, 0.7714, 0.7734, 0.7830,
        0.7731, 0.0173, 0.7731, 0.7652, 0.7642, 0.7709, 0.7626, 0.7579, 0.7629, 0.7701
    ]
    miss_frame = 7027

    if html_path.exists():
        try:
            with open(html_path, "r", encoding="utf-8") as f:
                html_text = f.read()
            m_data = re.search(r"var pData\s*=\s*(\[.*?\]);\s*var pLayout", html_text, re.DOTALL)
            if m_data:
                p_data = json.loads(m_data.group(1))
                if len(p_data) >= 2:
                    frames_gt = p_data[0].get("x", frames_gt)
                    frames_det = p_data[1].get("x", frames_det)
                    confs_det = p_data[1].get("y", confs_det)
                if len(p_data) >= 3 and p_data[2].get("x"):
                    miss_frame = p_data[2]["x"][0]
        except Exception as e:
            print(f"⚠️ Aviso ao parsear HTML do ciclo de vida: {e}")

    # 3. Caminhos dos frames de baixa confiança
    frame28_path = frames_dir / "frame_07028_baixa_confianca.png"
    frame69_path = frames_dir / "frame_07069_baixa_confianca.png"

    return {
        "meta_auditoria": meta_auditoria,
        "pasta_id9": pasta_id9,
        "frames_gt": frames_gt,
        "frames_det": frames_det,
        "confs_det": confs_det,
        "miss_frame": miss_frame,
        "frame28_path": frame28_path,
        "frame69_path": frame69_path,
    }


def gerar_figura_ciclo_vida_id9(dados_id9: dict, output_pdf_path: Path, output_png_path: Path = None, lang: str = "pt"):
    """
    Gera a Figura do Ciclo de Vida e Nível de Confiança do Ground Truth ID #9 em Fundo Branco puro.
    """
    is_en = comum.resolver_idioma(lang) == "en"
    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 10,
        "axes.labelsize": 10.5,
        "axes.titlesize": 11,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 8.5
    })

    fig, ax = plt.subplots(figsize=(11.0, 5.2))
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')
    ax.set_axisbelow(True)
    ax.grid(True, linestyle=':', alpha=0.55, color='#D0D0D0', zorder=1)

    frames_gt = dados_id9["frames_gt"]
    frames_det = dados_id9["frames_det"]
    confs_det = dados_id9["confs_det"]
    miss_frame = dados_id9["miss_frame"]

    # 1. Faixas Sombreadas de Contexto Espacial
    ax.axvspan(7026.5, 7029.5, color='#E3F2FD', alpha=0.75, zorder=2)
    ax.axvline(7026.5, color='#1976D2', linestyle='--', linewidth=1.2, alpha=0.75, zorder=2)
    ax.axvline(7029.5, color='#1976D2', linestyle='--', linewidth=1.2, alpha=0.75, zorder=2)
    ax.text(7028.0, 1.05, "Image Border\n(F7027–7029)" if is_en else "Borda da Imagem\n(F7027–7029)",
            ha='center', va='bottom', fontsize=7.5, weight='bold', color='#0D47A1')

    ax.axvspan(7037.5, 7077.5, color='#FFFDE7', alpha=0.75, zorder=2)
    ax.axvline(7037.5, color='#FBC02D', linestyle='--', linewidth=1.2, alpha=0.75, zorder=2)
    ax.axvline(7077.5, color='#FBC02D', linestyle='--', linewidth=1.2, alpha=0.75, zorder=2)
    ax.text(7057.5, 1.05, "Entrance Area (F7038–7077)" if is_en else "Área da entrada (F7038–7077)",
            ha='center', va='bottom', fontsize=8.5, weight='bold', color='#B78103')

    # 2. Linhas Horizontais de Limiares Operacionais
    ax.axhline(0.35, color='#E65100', linestyle='--', linewidth=1.4, zorder=3, alpha=0.85,
               label=r'bytetrack_thresh (0.35)')
    ax.text(7079.7, 0.35, "bytetrack_thresh (0.35)", color='#E65100', va='bottom', ha='right', fontsize=7.8)

    ax.axhline(0.15, color='#C62828', linestyle='--', linewidth=1.4, zorder=3, alpha=0.85,
               label=r'min_conf (0.15)')
    ax.text(7079.7, 0.15, "min_conf (0.15)", color='#C62828', va='bottom', ha='right', fontsize=7.8)

    # 3. Ground Truth (Presença Real: linha pontilhada verde em y=1.0)
    ax.plot(frames_gt, [1.0] * len(frames_gt), color='#2E7D32', linestyle=':', linewidth=2.8, zorder=4, alpha=0.9,
            label='Ground Truth (Actual Presence)' if is_en else 'Ground Truth (Presença Real)')

    # 4. Confiança do Detector RT-DETR
    ax.plot(frames_det, confs_det, color='#1F77B4', linewidth=1.8, zorder=4, alpha=0.9,
            label='Model Confidence (RT-DETR)' if is_en else 'Confiança do Modelo (RT-DETR)')

    fora_x, fora_y = [], []
    dentro_x, dentro_y = [], []
    for f_num, c_val in zip(frames_det, confs_det):
        if f_num < 7038:
            fora_x.append(f_num)
            fora_y.append(c_val)
        else:
            dentro_x.append(f_num)
            dentro_y.append(c_val)

    ax.scatter(fora_x, fora_y, color='#90A4AE', edgecolor='#263238', linewidth=0.8, s=32, zorder=5)
    ax.scatter(dentro_x, dentro_y, color='#FDD835', edgecolor='#E65100', linewidth=0.8, s=32, zorder=5)

    # 5. Falso Negativo (Miss / FN no Quadro 7027 em y=0.0)
    ax.scatter([miss_frame], [0.0], marker='X', color='#D32F2F', s=110, linewidth=1.5,
               edgecolor='darkred', zorder=6, label='Model Failures (Miss / FN)' if is_en else 'Falhas do Modelo (Miss / FN)')

    # 6. Configurações dos Eixos e Títulos
    ax.set_xlim(7024, 7080)
    ax.set_xticks([7030, 7040, 7050, 7060, 7070, 7080])
    ax.set_ylim(-0.06, 1.22)
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2])

    ax.set_xlabel("Frame Number" if is_en else "Número do Frame", fontsize=10.5, labelpad=8)
    ax.set_ylabel("Detection Confidence Score" if is_en else "Nível de Confiança da Identificação", fontsize=10.5)
    ax.set_title("Lifecycle & Confidence Score — Ground Truth ID 9 (51 frames)" if is_en else "Ciclo de Vida & Nível de Confiança — Ground Truth ID 9 (51 frames)",
                 fontsize=11.5, weight='bold', pad=14)

    # 7. Legenda ABAIXO do eixo do gráfico
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.16), ncol=3, frameon=True,
              framealpha=0.95, fontsize=8.5, edgecolor='#CCCCCC')

    plt.tight_layout()
    output_pdf_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(output_pdf_path), bbox_inches='tight', pad_inches=0.04, dpi=300)

    if output_png_path:
        output_png_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(str(output_png_path), bbox_inches='tight', pad_inches=0.04, dpi=300)

    plt.close(fig)


def gerar_figura_montagem_frames_falha(dados_id9: dict, output_pdf_path: Path, output_png_path: Path = None, lang: str = "pt"):
    """
    Gera a montagem em 2 painéis horizontais dos quadros com falha de confiança (Frame 7028 e Frame 7069)
    do indivíduo GT #9, com títulos acadêmicos explicativos, molduras suaves e resolução 300 DPI.
    """
    is_en = comum.resolver_idioma(lang) == "en"
    frame28_path = dados_id9["frame28_path"]
    frame69_path = dados_id9["frame69_path"]

    if not frame28_path.exists():
        raise FileNotFoundError(f"Frame 7028 não encontrado em: {frame28_path}")
    if not frame69_path.exists():
        raise FileNotFoundError(f"Frame 7069 não encontrado em: {frame69_path}")

    img28 = mpimg.imread(str(frame28_path))
    img69 = mpimg.imread(str(frame69_path))

    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 10,
    })

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 6.2))
    fig.patch.set_facecolor('white')

    # Painel (a): Frame 7028
    ax1.imshow(img28)
    title_a = (
        "(a) Frame 7028 (58.57 s) — Right-Border Truncation\n(conf = 0.032 < 0.15, No Track)"
        if is_en
        else "(a) Quadro 7028 (58,57 s) — Truncamento na Borda Direita\n(conf = 0,032 < 0,15, Sem Track)"
    )
    ax1.set_title(title_a, fontsize=9.5, weight='bold', pad=10)
    for spine in ax1.spines.values():
        spine.set_visible(True)
        spine.set_color('#CCCCCC')
        spine.set_linewidth(1.0)
    ax1.set_xticks([])
    ax1.set_yticks([])

    # Painel (b): Frame 7069
    ax2.imshow(img69)
    title_b = (
        "(b) Frame 7069 (58.91 s) — Occlusion in Entrance Cavity\n(conf = 0.017 < 0.15, Track ID #32)"
        if is_en
        else "(b) Quadro 7069 (58,91 s) — Oclusão na Cavidade do Orifício\n(conf = 0,017 < 0,15, Track ID #32)"
    )
    ax2.set_title(title_b, fontsize=9.5, weight='bold', pad=10)
    for spine in ax2.spines.values():
        spine.set_visible(True)
        spine.set_color('#CCCCCC')
        spine.set_linewidth(1.0)
    ax2.set_xticks([])
    ax2.set_yticks([])

    plt.subplots_adjust(wspace=0.08)
    plt.tight_layout()
    output_pdf_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(str(output_pdf_path), bbox_inches='tight', pad_inches=0.04, dpi=300)

    if output_png_path:
        output_png_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(str(output_png_path), bbox_inches='tight', pad_inches=0.04, dpi=300)

    plt.close(fig)


def gerar_figura_ciclo_vida_latex(dados_id9: dict, lang: str = "pt") -> str:
    """
    Gera o bloco LaTeX para inclusão limpa da Figura do Ciclo de Vida do GT ID #9.
    """
    is_en = comum.resolver_idioma(lang) == "en"
    tex = []
    audit_title = (
        "Figure 5.3b: Lifecycle and Confidence Oscillation of Ground Truth ID #9"
        if is_en
        else "Figura 5.3b: Ciclo de Vida e Oscilação de Confiança do Ground Truth ID #9"
    )
    tex.append(comum.gerar_bloco_auditoria("5.3", audit_title, FONTES_SUBSECAO_5_3, tipo="latex", lang=lang))
    tex.append("% ==========================================================================")
    if is_en:
        tex.append("% LIGHTWEIGHT LATEX BLOCK FOR OVERLEAF — figura5_3b_ciclo_vida_gt_id_9")
        tex.append("% Directly imports the pre-compiled vector PDF for instant compilation.")
    else:
        tex.append("% BLOCO LATEX LEVE PARA OVERLEAF — figura5_3b_ciclo_vida_gt_id_9")
        tex.append("% Importa diretamente o PDF vetorial pré-compilado para compilação instantânea.")
    tex.append("% ==========================================================================")
    tex.append(r"\begin{figure*}[htbp]")
    tex.append(r"    \centering")
    tex.append(r"    \includegraphics[width=0.95\textwidth]{figuras/figura5_3b_ciclo_vida_gt_id_9/figura5_3b_ciclo_vida_gt_id_9.pdf}")
    if is_en:
        tex.append(r"    % If your figures are placed directly in the figuras/ root folder, use:")
    else:
        tex.append(r"    % Caso suas figuras estejam diretamente na raiz de figuras/, use:")
    tex.append(r"    % \includegraphics[width=0.95\textwidth]{figuras/figura5_3b_ciclo_vida_gt_id_9.pdf}")
    if is_en:
        tex.append(r"    \caption[Lifecycle and confidence score of individual GT #9]{Lifecycle and confidence score of individual \texttt{GT \#9} (51 frames, $120\text{ FPS}$, RT-DETR-l), illustrating retention of \textit{Track ID \#32} by ByteTrack during confidence drops at frames 7028, 7055, and 7069.}")
    else:
        tex.append(r"    \caption[Ciclo de vida e escore de confiança do indivíduo GT #9]{Ciclo de vida e escore de confiança do indivíduo \texttt{GT \#9} (51 quadros, $120\text{ FPS}$, RT-DETR-l), ilustrando a retenção do identificador \textit{Track ID \#32} pelo ByteTrack durante quedas de confiança nos quadros 7028, 7055 e 7069.}")
    tex.append(r"    \label{fig:ciclo_vida_gt_id_9}")
    tex.append(r"\end{figure*}")
    return "\n".join(tex)


def gerar_figura_montagem_frames_latex(dados_id9: dict, lang: str = "pt") -> str:
    """
    Gera o bloco LaTeX para inclusão limpa da Montagem dos Frames de Baixa Confiança do GT ID #9.
    """
    is_en = comum.resolver_idioma(lang) == "en"
    tex = []
    audit_title = (
        "Figure 5.3c: Frame-by-Frame Visual Evidence of Confidence Drops on GT #9"
        if is_en
        else "Figura 5.3c: Evidências Visuais Quadro a Quadro das Falhas de Confiança no GT #9"
    )
    tex.append(comum.gerar_bloco_auditoria("5.3", audit_title, FONTES_SUBSECAO_5_3, tipo="latex", lang=lang))
    tex.append("% ==========================================================================")
    if is_en:
        tex.append("% LIGHTWEIGHT LATEX BLOCK FOR OVERLEAF — figura5_3c_frames_baixa_confianca_id9")
        tex.append("% Directly imports the pre-compiled vector PDF for instant compilation.")
    else:
        tex.append("% BLOCO LATEX LEVE PARA OVERLEAF — figura5_3c_frames_baixa_confianca_id9")
        tex.append("% Importa diretamente o PDF vetorial pré-compilado para compilação instantânea.")
    tex.append("% ==========================================================================")
    tex.append(r"\begin{figure*}[htbp]")
    tex.append(r"    \centering")
    tex.append(r"    \includegraphics[width=0.95\textwidth]{figuras/figura5_3c_frames_baixa_confianca_id9/figura5_3c_frames_baixa_confianca_id9.pdf}")
    if is_en:
        tex.append(r"    % If your figures are placed directly in the figuras/ root folder, use:")
    else:
        tex.append(r"    % Caso suas figuras estejam diretamente na raiz de figuras/, use:")
    tex.append(r"    % \includegraphics[width=0.95\textwidth]{figuras/figura5_3c_frames_baixa_confianca_id9.pdf}")
    if is_en:
        tex.append(r"    \caption[Low-confidence records during tracking of GT #9]{Low-confidence records during tracking of \texttt{GT \#9}: (a) frame 7028 ($s_d = 0.032$, truncation at the right image border); (b) frame 7069 ($s_d = 0.017$, shadow occlusion inside the entrance cavity $\mathcal{R}_{\text{in}}$).}")
    else:
        tex.append(r"    \caption[Registros de baixa confiança no rastreamento de GT #9]{Registros de baixa confiança no rastreamento de \texttt{GT \#9}: (a) quadro 7028 ($s_d = 0{,}032$, truncamento na borda direita da imagem); (b) quadro 7069 ($s_d = 0{,}017$, oclusão por sombra na cavidade de entrada $\mathcal{R}_{\text{in}}$).}")
    tex.append(r"    \label{fig:frames_baixa_confianca_id9}")
    tex.append(r"\end{figure*}")
    return "\n".join(tex)


def main():
    lang = comum.parse_lang_arg(description="Geração da Subseção 5.3")
    is_en = lang == "en"
    out_dir = comum.obter_pasta_saida_idioma(lang, SCRIPT_DIR.name)

    print("=" * 80)
    print(f"🔍 EXTRAÇÃO MODULAR DE DADOS: SUBSEÇÃO 5.3 (TRACKERS E FILTRAGEM CINEMÁTICA) ({lang.upper()} -> {out_dir.parent.name}/{out_dir.name})")
    print("=" * 80)

    # 1. Carregar dados comparativos e metadados
    dados = extrair_dados_subsecao5_3(lang=lang)
    meta = dados["metadados_video"]
    print("✅ Dados comparativos de trackers e Ground Truth cinemático carregados com sucesso.")
    print(f"📹 Metadados do Vídeo (Benchmark Trackers): {meta['video_name']} | {meta['mes_ano']} | {meta['horario']} ({meta['fps']})\n")

    # 2. Carregar dados da auditoria forense do vídeo de dezembro (GT ID #9)
    dados_id9 = extrair_dados_auditoria_id9(lang=lang)
    meta_aud = dados_id9["meta_auditoria"]
    print("✅ Dados da Auditoria Forense do GT ID #9 carregados com sucesso.")
    print(f"📹 Metadados do Vídeo (Auditoria Forense): {meta_aud['video_name']} ({meta_aud['total_frames']} quadros, {meta_aud['fps']})\n")

    # 3. Gerar tabelas Markdown
    tab54_md = gerar_tabela_5_4_markdown(dados, lang=lang)
    tab55_md = gerar_tabela_5_5_markdown(dados, lang=lang)

    print(tab54_md)
    print("\n" + "-" * 80 + "\n")
    print(tab55_md)
    print("\n" + "=" * 80 + "\n")

    # 4. Gerar artefatos LaTeX das tabelas e Figura 5.3 principal (2x1 padrão e 1x2 lado a lado)
    tab54_tex = gerar_tabela_5_4_latex(dados, lang=lang)
    tab55_tex = gerar_tabela_5_5_latex(dados, lang=lang)
    fig53_tex = gerar_figura_5_3_latex(dados, lang=lang, layout="2x1")
    fig53_1x2_tex = gerar_figura_5_3_latex(dados, lang=lang, layout="1x2")

    # 5. Definição das subpastas dedicadas para cada figura dentro de out_dir
    pasta_fig53 = out_dir / "figura5_3_trajetorias_espaciais"
    pasta_fig53_1x2 = out_dir / "figura5_3_trajetorias_espaciais_1x2"
    pasta_fig53b = out_dir / "figura5_3b_ciclo_vida_gt_id_9"
    pasta_fig53c = out_dir / "figura5_3c_frames_baixa_confianca_id9"

    pasta_fig53.mkdir(parents=True, exist_ok=True)
    pasta_fig53_1x2.mkdir(parents=True, exist_ok=True)
    pasta_fig53b.mkdir(parents=True, exist_ok=True)
    pasta_fig53c.mkdir(parents=True, exist_ok=True)

    # 6. Gerar Figura 5.3 Principal nas subpastas (2x1 padrão e 1x2 lado a lado)
    fig53_pdf = pasta_fig53 / "figura5_3_trajetorias_espaciais.pdf"
    fig53_png = pasta_fig53 / "figura5_3_trajetorias_espaciais.png"
    gerar_figura_5_3_imagem(dados, fig53_pdf, fig53_png, lang=lang, layout="2x1")
    with open(pasta_fig53 / "figura5_3_trajetorias_espaciais.tex", "w", encoding="utf-8") as f:
        f.write(fig53_tex + "\n")

    fig53_1x2_pdf = pasta_fig53_1x2 / "figura5_3_trajetorias_espaciais_1x2.pdf"
    fig53_1x2_png = pasta_fig53_1x2 / "figura5_3_trajetorias_espaciais_1x2.png"
    gerar_figura_5_3_imagem(dados, fig53_1x2_pdf, fig53_1x2_png, lang=lang, layout="1x2")
    with open(pasta_fig53_1x2 / "figura5_3_trajetorias_espaciais_1x2.tex", "w", encoding="utf-8") as f:
        f.write(fig53_1x2_tex + "\n")

    # 7. Gerar Figura 5.3b (Ciclo de Vida GT #9) na subpasta
    fig_ciclo_pdf = pasta_fig53b / "figura5_3b_ciclo_vida_gt_id_9.pdf"
    fig_ciclo_png = pasta_fig53b / "figura5_3b_ciclo_vida_gt_id_9.png"
    gerar_figura_ciclo_vida_id9(dados_id9, fig_ciclo_pdf, fig_ciclo_png, lang=lang)
    fig_ciclo_tex = gerar_figura_ciclo_vida_latex(dados_id9, lang=lang)
    with open(pasta_fig53b / "figura5_3b_ciclo_vida_gt_id_9.tex", "w", encoding="utf-8") as f:
        f.write(fig_ciclo_tex + "\n")

    # 8. Gerar Figura 5.3c (Montagem dos Frames) na subpasta
    fig_frames_pdf = pasta_fig53c / "figura5_3c_frames_baixa_confianca_id9.pdf"
    fig_frames_png = pasta_fig53c / "figura5_3c_frames_baixa_confianca_id9.png"
    gerar_figura_montagem_frames_falha(dados_id9, fig_frames_pdf, fig_frames_png, lang=lang)
    fig_frames_tex = gerar_figura_montagem_frames_latex(dados_id9, lang=lang)
    with open(pasta_fig53c / "figura5_3c_frames_baixa_confianca_id9.tex", "w", encoding="utf-8") as f:
        f.write(fig_frames_tex + "\n")

    # 9. Salvar Tabelas e Atualizar Markdown Consolidado
    output_md_path = out_dir / "tabela5_4_e_5_5_trackers_filtros.md"
    output_tex_tab54 = out_dir / "tabela5_4_comparativo_trackers_filtros.tex"
    output_tex_tab55 = out_dir / "tabela5_5_perfis_cinematicos_gt.tex"

    with open(output_md_path, "w", encoding="utf-8") as f:
        if is_en:
            f.write("# Consolidated Metrics - Subsection 5.3\n\n")
            f.write(tab54_md + "\n\n")
            f.write(tab55_md + "\n\n")
            f.write("## Figure 5.3: Spatial Mapping and Kinematic Separation of Trajectories\n\n")
            f.write("![Figure 5.3](figura5_3_trajetorias_espaciais/figura5_3_trajetorias_espaciais.png)\n\n")
            f.write("## Figure 5.3b: Lifecycle and Confidence Oscillation of Ground Truth ID #9\n\n")
            f.write("![Figure 5.3b - GT #9 Lifecycle](figura5_3b_ciclo_vida_gt_id_9/figura5_3b_ciclo_vida_gt_id_9.png)\n\n")
            f.write("## Figure 5.3c: Frame-by-Frame Visual Evidence of Confidence Drops on GT #9\n\n")
            f.write("![Figure 5.3c - Frame Montage](figura5_3c_frames_baixa_confianca_id9/figura5_3c_frames_baixa_confianca_id9.png)\n")
        else:
            f.write("# Métricas Consolidadas - Subseção 5.3\n\n")
            f.write(tab54_md + "\n\n")
            f.write(tab55_md + "\n\n")
            f.write("## Figura 5.3: Mapeamento Espacial e Separação Cinemática de Trajetórias\n\n")
            f.write("![Figura 5.3](figura5_3_trajetorias_espaciais/figura5_3_trajetorias_espaciais.png)\n\n")
            f.write("## Figura 5.3b: Ciclo de Vida e Oscilação de Confiança do Ground Truth ID #9\n\n")
            f.write("![Figura 5.3b - Ciclo de Vida GT #9](figura5_3b_ciclo_vida_gt_id_9/figura5_3b_ciclo_vida_gt_id_9.png)\n\n")
            f.write("## Figura 5.3c: Evidências Visuais Quadro a Quadro das Falhas de Confiança no GT #9\n\n")
            f.write("![Figura 5.3c - Montagem dos Frames](figura5_3c_frames_baixa_confianca_id9/figura5_3c_frames_baixa_confianca_id9.png)\n")

    with open(output_tex_tab54, "w", encoding="utf-8") as f:
        f.write(tab54_tex + "\n")

    with open(output_tex_tab55, "w", encoding="utf-8") as f:
        f.write(tab55_tex + "\n")

    print(f"💾 Relatório Markdown consolidado salvo em: {output_md_path}")
    print(f"💾 Tabela 5.4 LaTeX salva em: {output_tex_tab54}")
    print(f"💾 Tabela 5.5 LaTeX salva em: {output_tex_tab55}")
    print(f"💾 Figura 5.3 (Subpasta 2x1): {pasta_fig53}")
    print(f"💾 Figura 5.3 (Subpasta 1x2): {pasta_fig53_1x2}")
    print(f"💾 Figura 5.3b (Subpasta): {pasta_fig53b}")
    print(f"💾 Figura 5.3c (Subpasta): {pasta_fig53c}")
    print("\n🎉 Processamento da Subseção 5.3 com figuras em subpastas concluído com sucesso!")


if __name__ == "__main__":
    main()

