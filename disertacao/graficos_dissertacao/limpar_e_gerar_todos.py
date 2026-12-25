#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Como executar este script:
#   /home/marcos.veniciu/melipona-tracking/.venv/bin/python /home/marcos.veniciu/melipona-tracking/disertacao/graficos_dissertacao/limpar_e_gerar_todos.py --lang en
#
# Flags disponíveis:
#   --lang, -l, --idioma {pt,en,all}
#       pt  -> Gera figuras e tabelas em português em figuras_portugues/figuras5_X/ (padrão)
#       en  -> Gera figuras e tabelas em inglês em figuras_ingles/figuras5_X/
#       all -> Gera ambos os idiomas em sequência (pt e en)
#   -h, --help -> Exibe a ajuda de linha de comando
#
# Exemplos:
#   .../python limpar_e_gerar_todos.py --lang pt
#   .../python limpar_e_gerar_todos.py --lang en
#   .../python limpar_e_gerar_todos.py --lang all
"""
Script Unificado de Limpeza e Geração Consolidada de Gráficos e Tabelas
Dissertação Melipona-Tracking

1. Realiza limpeza rigorosa de arquivos residuais e versões antigas de figuras espalhadas na raiz.
2. Executa em sequência os geradores das Subseções 5.1 a 5.7.
3. Garante que cada figura possua sua subpasta dedicada com:
   - <figura>.pdf (PDF vetorial pré-compilado para o Overleaf)
   - <figura>.png (PNG 300 DPI de alta fidelidade)
   - <figura>.tex (bloco LaTeX leve para inclusão no Overleaf)
   - <figura>_fonte_tikz.tex (código TikZ original editável, quando aplicável)
4. Mantém tabelas exclusivamente na raiz da subseção em formato .tex e .md.
"""

import os
import sys
import shutil
import argparse
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import comum

VENV_PYTHON = BASE_DIR.parent.parent / ".venv" / "bin" / "python"
PYTHON_BIN = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable

SUBSECOES = [
    ("Subseção 5.1: Desempenho Estático e Poda Estrutural em GPU", BASE_DIR / "figuras5_1" / "subsecao5_1.py"),
    ("Subseção 5.2: Quantização INT8 e Desempenho na NPU Hailo-8L", BASE_DIR / "figuras5_2" / "subsecao5_2.py"),
    ("Subseção 5.3: Comparativo de Rastreadores e Filtragem de Guardiãs", BASE_DIR / "figuras5_3" / "subsecao5_3.py"),
    ("Subseção 5.4: Rastreamento Multiobjeto e Vazão (ROI vs. SAHI)", BASE_DIR / "figuras5_4" / "subsecao5_4.py"),
    ("Subseção 5.5: Sensibilidade Amostral e Decomposição HOTA", BASE_DIR / "figuras5_5" / "subsecao5_5.py"),
    ("Subseção 5.6: Dinâmica Circadiana e Deriva de Domínio", BASE_DIR / "figuras5_6" / "subsecao5_6.py"),
    ("Subseção 5.7: Escalabilidade de Lote e Eficiência Energética", BASE_DIR / "figuras5_7" / "subsecao5_7.py"),
]


def limpar_arquivos_antigos():
    print("=" * 80)
    print("🧹 ETAPA 1: LIMPEZA DE ARQUIVOS OBSOLETOS E RESIDUAIS")
    print("=" * 80)

    # Limpa artefatos antigos das subpastas figuras5_1..figuras5_7 (mantendo apenas os scripts .py)
    for idx in range(1, 8):
        sub_dir = BASE_DIR / f"figuras5_{idx}"
        if not sub_dir.exists():
            continue
        for item in sub_dir.iterdir():
            if item.is_file() and item.suffix in {".tex", ".md", ".pdf", ".png"}:
                item.unlink()
                print(f"   🗑️ Removido artefato antigo da pasta de scripts: {sub_dir.name}/{item.name}")
            elif item.is_dir() and (item.name.startswith("figura5_") or item.name == "figuras"):
                shutil.rmtree(item)
                print(f"   🗑️ Removida subpasta antiga da pasta de scripts: {sub_dir.name}/{item.name}/")

    # Limpa eventuais artefatos antigos dentro de figuras_portugues/figuras5_X e figuras_ingles/figuras5_X
    for lang_folder in comum.LANG_DIRS.values():
        lang_root = BASE_DIR / lang_folder
        if not lang_root.exists():
            continue
        for item in lang_root.iterdir():
            if item.is_file() and item.suffix in {".tex", ".md", ".pdf", ".png"}:
                item.unlink()
                print(f"   🗑️ Removido arquivo solto da raiz: {lang_folder}/{item.name}")
            elif item.is_dir() and item.name.startswith("figura5_"):
                shutil.rmtree(item)
                print(f"   🗑️ Removida subpasta solta da raiz: {lang_folder}/{item.name}/")
            elif item.is_dir() and item.name.startswith("figuras5_"):
                shutil.rmtree(item)
                print(f"   🗑️ Removida subpasta antiga de saída: {lang_folder}/{item.name}/")

    # Limpeza de caches __pycache__
    for pycache in BASE_DIR.rglob("__pycache__"):
        if pycache.is_dir():
            shutil.rmtree(pycache)

    print("✔ Limpeza de arquivos residuais concluída com sucesso.\n")


def executar_geradores(lang: str):
    out_dir = comum.obter_pasta_saida_idioma(lang)
    print("=" * 80)
    print(f"🚀 ETAPA 2: GERAÇÃO HÍBRIDA ({lang.upper()} -> {out_dir.name}/figuras5_X) (SUBSEÇÕES 5.1 A 5.7)")
    print("=" * 80)

    for titulo, script_path in SUBSECOES:
        print(f"\n▶️ Executando: {titulo} [--lang {lang}]")
        print(f"   Script: {script_path.relative_to(BASE_DIR.parent)}")
        res = subprocess.run([PYTHON_BIN, str(script_path), "--lang", lang], capture_output=True, text=True)
        if res.returncode != 0:
            print(f"❌ ERRO ao executar {script_path.name}:")
            print(res.stderr)
            sys.exit(res.returncode)
        else:
            linhas = [l for l in res.stdout.strip().splitlines() if any(l.strip().startswith(prefix) for prefix in ("💾", "✔", "⚠️", "•", "❌"))]
            for l in linhas:
                print(f"   {l}")
            print(f"   ✅ {titulo} finalizado com sucesso.")


def validar_artefatos(lang: str):
    out_dir = comum.obter_pasta_saida_idioma(lang)
    print("\n" + "=" * 80)
    print(f"🔍 ETAPA 3: AUDITORIA DE INTEGRIDADE DOS ARTEFATOS ({lang.upper()} -> {out_dir.name}/)")
    print("=" * 80)

    figuras_esperadas = [
        ("Subseção 5.1", out_dir / "figuras5_1" / "figura5_1_pareto_gpu", "figura5_1_pareto_gpu"),
        ("Subseção 5.2", out_dir / "figuras5_2" / "figura5_2_curvas_confianca_fp32_int8", "figura5_2_curvas_confianca_fp32_int8"),
        ("Subseção 5.2", out_dir / "figuras5_2" / "figura5_2_curvas_confianca_fp32_int8_1x2", "figura5_2_curvas_confianca_fp32_int8_1x2"),
        ("Subseção 5.3", out_dir / "figuras5_3" / "figura5_3_trajetorias_espaciais", "figura5_3_trajetorias_espaciais"),
        ("Subseção 5.3", out_dir / "figuras5_3" / "figura5_3_trajetorias_espaciais_1x2", "figura5_3_trajetorias_espaciais_1x2"),
        ("Subseção 5.3", out_dir / "figuras5_3" / "figura5_3b_ciclo_vida_gt_id_9", "figura5_3b_ciclo_vida_gt_id_9"),
        ("Subseção 5.3", out_dir / "figuras5_3" / "figura5_3c_frames_baixa_confianca_id9", "figura5_3c_frames_baixa_confianca_id9"),
        ("Subseção 5.4", out_dir / "figuras5_4" / "figura5_4_decomposicao_tempos_pipeline", "figura5_4_decomposicao_tempos_pipeline"),
        ("Subseção 5.5", out_dir / "figuras5_5" / "figura5_5_curvas_sensibilidade_fps", "figura5_5_curvas_sensibilidade_fps"),
        ("Subseção 5.5", out_dir / "figuras5_5" / "figura5_5_curvas_sensibilidade_fps_1x2", "figura5_5_curvas_sensibilidade_fps_1x2"),
        ("Subseção 5.6", out_dir / "figuras5_6" / "figura5_6_desempenho_circadiano_marco", "figura5_6_desempenho_circadiano_marco"),
        ("Subseção 5.7", out_dir / "figuras5_7" / "figura5_7_escalabilidade_lote_energia", "figura5_7_escalabilidade_lote_energia"),
        ("Subseção 5.7", out_dir / "figuras5_7" / "figura5_7_escalabilidade_lote_energia_1x2", "figura5_7_escalabilidade_lote_energia_1x2"),
    ]

    print(f"\n📦 FIGURAS HÍBRIDAS EM {out_dir.name}/figuras5_X/:")
    print("-" * 80)
    tudo_ok = True
    for sub, pasta, nome in figuras_esperadas:
        pdf_ok = (pasta / f"{nome}.pdf").exists()
        png_ok = (pasta / f"{nome}.png").exists()
        tex_ok = (pasta / f"{nome}.tex").exists()
        ok = pdf_ok and png_ok and tex_ok
        tudo_ok = tudo_ok and ok
        status = "✅ OK" if ok else "❌ INCOMPLETO"
        print(f"[{status}] {sub:<14} | Subpasta: {pasta.parent.name}/{pasta.name:<38} | PDF: {'✔' if pdf_ok else '✗'} | PNG: {'✔' if png_ok else '✗'} | TeX: {'✔' if tex_ok else '✗'}")

    tabelas_esperadas = [
        ("Subseção 5.1", out_dir / "figuras5_1" / "tabela5_1_deteccao_estatica_gpu.tex", out_dir / "figuras5_1" / "tabela5_1_deteccao_estatica_gpu.md"),
        ("Subseção 5.2", out_dir / "figuras5_2" / "tabela5_2_pareamento_fp32_int8.tex", out_dir / "figuras5_2" / "tabela5_2_e_5_3_npu_auditoria.md"),
        ("Subseção 5.2", out_dir / "figuras5_2" / "tabela5_3_auditoria_forense_deteccao.tex", None),
        ("Subseção 5.3", out_dir / "figuras5_3" / "tabela5_4_comparativo_trackers_filtros.tex", out_dir / "figuras5_3" / "tabela5_4_e_5_5_trackers_filtros.md"),
        ("Subseção 5.3", out_dir / "figuras5_3" / "tabela5_5_perfis_cinematicos_gt.tex", None),
        ("Subseção 5.4", out_dir / "figuras5_4" / "tabela5_6_mot_dezembro_120fps.tex", out_dir / "figuras5_4" / "tabela5_6_mot_dezembro_120fps.md"),
        ("Subseção 5.5", out_dir / "figuras5_5" / "tabela5_7_decomposicao_hota_fps.tex", out_dir / "figuras5_5" / "tabela5_7_decomposicao_hota_fps.md"),
        ("Subseção 5.6", out_dir / "figuras5_6" / "tabela5_8_robustez_sazonal_marco_horarios.tex", out_dir / "figuras5_6" / "tabela5_8_robustez_sazonal_marco_horarios.md"),
        ("Subseção 5.7", out_dir / "figuras5_7" / "tabela5_9_stress_batch_gpu_npu.tex", out_dir / "figuras5_7" / "tabela5_9_stress_batch_gpu_npu.md"),
        ("Subseção 5.7", out_dir / "figuras5_7" / "tabela5_10_comparativo_transversal_borda_gpu.tex", out_dir / "figuras5_7" / "tabela5_10_comparativo_transversal_borda_gpu.md"),
    ]

    print(f"\n📊 TABELAS LATEX E MARKDOWN EM {out_dir.name}/figuras5_X/:")
    print("-" * 80)
    for sub, tex_path, md_path in tabelas_esperadas:
        tex_ok = tex_path.exists()
        md_ok = md_path.exists() if md_path is not None else True
        ok = tex_ok and md_ok
        tudo_ok = tudo_ok and ok
        md_info = f" | MD: {'✔' if md_ok else '✗'}" if md_path is not None else ""
        print(f"[{'✅ OK' if ok else '❌ AUSENTE'}] {sub:<14} | TeX: {tex_path.name}{md_info}")

    print("=" * 80)
    if not tudo_ok:
        print(f"⚠️ ATENÇÃO: Alguns artefatos em {out_dir.name}/ estão incompletos!")
        sys.exit(1)
    print(f"🎉 DIRETÓRIO {out_dir.name}/ 100% ATUALIZADO E ORGANIZADO!")
    print("=" * 80)


def main():
    parser = argparse.ArgumentParser(description="Limpa e gera todas as figuras e tabelas.")
    parser.add_argument(
        "--lang",
        "-l",
        "--idioma",
        dest="lang",
        default="pt",
        help="Idioma de geração: 'pt' (português), 'en' (inglês) ou 'all' (ambos).",
    )
    args = parser.parse_args()
    raw_lang = args.lang.strip().lower()
    idiomas = ["pt", "en"] if raw_lang == "all" else [comum.resolver_idioma(raw_lang)]

    limpar_arquivos_antigos()
    for lang in idiomas:
        executar_geradores(lang)
        validar_artefatos(lang)


if __name__ == "__main__":
    main()
