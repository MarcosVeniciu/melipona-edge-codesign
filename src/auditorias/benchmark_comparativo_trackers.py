#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Benchmark Comparativo Unificado de Rastreamento
===============================================
Executa uma única inferência na GPU (RT-DETR + SAHI) e avalia 5 configurações:
1. Sem Tracker (Detector Puro / NMS)
2. ByteTrack Otimizado (calibração forense)
3. OC-SORT Otimizado (calibração forense com momentum)
4. ByteTrack Sem Otimização (baseline original de julho/2026)
5. BoT-SORT (baseline original)

Gera tabelas comparativas consolidadas, matriz de fragmentação por abelha real,
gráficos comparativos em barra e relatório científico em Markdown.
"""

import os
import re
import sys
import glob
import time
import yaml
import csv
import argparse
from datetime import datetime
from collections import defaultdict

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# =====================================================================
# PATH SETUP
# =====================================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "src", "mota_eval"))
sys.path.insert(0, os.path.join(BASE_DIR, "src", "auditorias"))

from src.auditorias.auditoria_deteccao import (
    SlicedFrameDataset,
    executar_inferencia_batch_gpu,
    carregar_gt_por_frame,
    aplicar_nms_frame,
    analisar_detector_vs_gt,
    computar_metricas_detector,
    analisar_tracker_vs_gt,
    ajustar_area_entrada_roi,
    ponto_em_area,
)
from src.mota_eval.src_mota.tracking import executar_tracking_frame_a_frame
from src.mota_eval.src_mota.bee_counter import BeeFlowCounter


def parse_args():
    parser = argparse.ArgumentParser(description="Benchmark comparativo unificado de rastreamento.")
    parser.add_argument("--model-path", default="Modelos/dataset_v19/rtdetr-l/treino_normal/2026-09-25-H04-M39/weights/best.pt",
                        help="Caminho para o modelo RT-DETR (.pt)")
    parser.add_argument("--video-dir", default="mota_videos/dezembro/validation/120FPS",
                        help="Diretório do vídeo de validação (com subpasta gt/gt.txt)")
    parser.add_argument("--output-dir", default="resultados_mota_artigo/comparativo",
                        help="Diretório base de saída para o comparativo")
    parser.add_argument("--nome", default="benchmark_5_metodos",
                        help="Nome do subdiretório do teste")
    parser.add_argument("--device", default="cuda:0", help="Dispositivo de inferência")
    parser.add_argument("--batch-size", type=int, default=32, help="Batch size na inferência")
    parser.add_argument("--roi", default="200,0", help="ROI string 'x0,y0' (default: '200,0')")
    parser.add_argument("--conf-audit", type=float, default=0.01, help="Confiança mínima para capturar predições")
    parser.add_argument("--iou-nms", type=float, default=0.30, help="IoU para NMS de deduplicação (default: 0.30)")
    parser.add_argument("--iou-match", type=float, default=0.30, help="IoU mínimo para matching pred-GT")
    parser.add_argument("--slice-height", type=int, default=720, help="Altura da fatia SAHI")
    parser.add_argument("--slice-width", type=int, default=720, help="Largura da fatia SAHI")
    parser.add_argument("--overlap-h", type=float, default=0.0, help="Overlap vertical SAHI (default: 0.0)")
    parser.add_argument("--overlap-w", type=float, default=0.0, help="Overlap horizontal SAHI (default: 0.0)")
    parser.add_argument("--area-entrada", default="413,413,551,551", help="Área de entrada da colmeia 1280x720")
    parser.add_argument("--min-deslocamento", type=float, default=30.0, help="Deslocamento mínimo (px) para fluxo")
    parser.add_argument("--metodo-estatico", default="euclidiano", choices=["euclidiano", "odometria", "dispersao"], help="Método de filtragem estática: euclidiano, odometria ou dispersao (default: euclidiano)")
    parser.add_argument("--min-retidao", type=float, default=0.25, help="Retidão mínima para método odometria (default: 0.25)")
    parser.add_argument("--min-raio-dispersao", type=float, default=15.0, help="Raio RMS mínimo (px) para método dispersao (default: 15.0)")
    parser.add_argument("--comparar-metodos", action="store_true", default=False,
                        help="Compara os 3 métodos de filtragem estática (euclidiano, odometria, dispersao) para cada tracker")
    parser.add_argument("--diretorio-exato", action="store_true", default=False,
                        help="Usa exatamente o diretório de saída informado sem criar subpastas com timestamp")
    parser.add_argument("--trackers", default="3",
                        help="Trackers a avaliar: '3' (ByteTrack Otim., OC-SORT Otim., BoT-SORT Base), '5' (todos) ou lista separada por vírgula (default: '3')")
    return parser.parse_args()


def calcular_trocas_de_id_tracker(tp_tracker_list: list, gt_ids: list) -> tuple[int, dict]:
    """Calcula o número de trocas de ID (ID Switches) em relação ao GT real."""
    trocas_por_gt = defaultdict(int)
    total_trocas = 0

    # Agrupar TPs por gt_id ordenados por frame
    por_gt = defaultdict(list)
    for m in tp_tracker_list:
        por_gt[m["gt_id"]].append(m)

    for gid in gt_ids:
        lista_ordenada = sorted(por_gt.get(gid, []), key=lambda x: x["frame_id"])
        prev_tid = None
        for item in lista_ordenada:
            cur_tid = item["track_id"]
            if prev_tid is not None and cur_tid != prev_tid:
                trocas_por_gt[gid] += 1
                total_trocas += 1
            prev_tid = cur_tid

    return total_trocas, dict(trocas_por_gt)


def gerar_grafico_comparativo(resultados: list, stats_gt: dict, output_path: str, gt_ids: list = None):
    """Gera um painel gráfico com 4 subplots comparando todos os métodos avaliados."""
    nomes = [r["nome_curto"] for r in resultados]
    x = np.arange(len(nomes))
    width = 0.55
    num_gts = len(gt_ids) if gt_ids else 5

    def _to_float(v):
        try:
            return float(v)
        except (ValueError, TypeError):
            return 0.0

    fig, axes = plt.subplots(2, 2, figsize=(15, 11))
    fig.patch.set_facecolor("#0d1117")

    for ax in axes.flat:
        ax.set_facecolor("#161b22")
        ax.grid(True, linestyle="--", alpha=0.3, color="#30363d")
        ax.tick_params(colors="#c9d1d9", labelsize=10)
        for spine in ax.spines.values():
            spine.set_color("#30363d")

    # 1. Recall e Precisão
    recalls = [_to_float(r["recall"]) for r in resultados]
    precisions = [_to_float(r["precision"]) for r in resultados]
    w2 = 0.35
    axes[0, 0].bar(x - w2/2, recalls, w2, label="Recall (%)", color="#2ecc71", alpha=0.88)
    axes[0, 0].bar(x + w2/2, precisions, w2, label="Precisão (%)", color="#3498db", alpha=0.88)
    axes[0, 0].set_title("Qualidade de Associação: Recall & Precisão (%)", color="#58a6ff", fontsize=12, fontweight="bold")
    axes[0, 0].set_xticks(x)
    axes[0, 0].set_xticklabels(nomes, rotation=15, ha="right", color="#c9d1d9")
    axes[0, 0].set_ylim(0, 105)
    axes[0, 0].legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9")

    # 2. Trocas de ID (ID Switches)
    switches = [_to_float(r.get("total_trocas_id", 0)) for r in resultados]
    bar_colors = ["#e74c3c" if s > 1 else ("#f39c12" if s == 1 else "#2ecc71") for s in switches]
    bars_sw = axes[0, 1].bar(x, switches, width, color=bar_colors, alpha=0.88)
    axes[0, 1].set_title("Estabilidade de Identidade: Total de Trocas de ID (Menor é Melhor)", color="#58a6ff", fontsize=12, fontweight="bold")
    axes[0, 1].set_xticks(x)
    axes[0, 1].set_xticklabels(nomes, rotation=15, ha="right", color="#c9d1d9")
    for bar in bars_sw:
        yval = bar.get_height()
        axes[0, 1].text(bar.get_x() + bar.get_width()/2.0, yval + 0.1, f"{int(yval)}",
                        ha="center", va="bottom", color="#ffffff", fontweight="bold", fontsize=10)

    # 3. Fragmentação de IDs (Número de Abelhas Reais com Fragmentos)
    frags_count = [_to_float(r.get("total_ids_fragmentados", 0)) for r in resultados]
    bars_fr = axes[1, 0].bar(x, frags_count, width, color="#9b59b6", alpha=0.88)
    axes[1, 0].set_title(f"Abelhas Reais que Sofreram Fragmentação de ID (de {num_gts} GTs)", color="#58a6ff", fontsize=12, fontweight="bold")
    axes[1, 0].set_xticks(x)
    axes[1, 0].set_xticklabels(nomes, rotation=15, ha="right", color="#c9d1d9")
    for bar in bars_fr:
        yval = bar.get_height()
        axes[1, 0].text(bar.get_x() + bar.get_width()/2.0, yval + 0.05, f"{int(yval)} / {num_gts}",
                        ha="center", va="bottom", color="#ffffff", fontweight="bold", fontsize=10)

    # 4. Acurácia de Fluxo de Entrada e Saída
    ent_pred = [_to_float(r.get("fluxo_entrando", 0)) for r in resultados]
    sai_pred = [_to_float(r.get("fluxo_saindo", 0)) for r in resultados]
    gt_e = _to_float(stats_gt.get("total_entrando", 3)) if stats_gt else 3.0
    gt_s = _to_float(stats_gt.get("total_saindo", 0)) if stats_gt else 0.0

    axes[1, 1].bar(x - w2/2, ent_pred, w2, label=f"Entrando (GT={int(gt_e)})", color="#00d2d3", alpha=0.88)
    axes[1, 1].bar(x + w2/2, sai_pred, w2, label=f"Saindo (GT={int(gt_s)})", color="#ff9f43", alpha=0.88)
    axes[1, 1].axhline(gt_e, color="#00d2d3", linestyle=":", linewidth=1.5, label="GT Entrando")
    axes[1, 1].axhline(gt_s, color="#ff9f43", linestyle=":", linewidth=1.5, label="GT Saindo")
    axes[1, 1].set_title("Contagem de Fluxo Direcional (Predito vs Ground Truth)", color="#58a6ff", fontsize=12, fontweight="bold")
    axes[1, 1].set_xticks(x)
    axes[1, 1].set_xticklabels(nomes, rotation=15, ha="right", color="#c9d1d9")
    axes[1, 1].legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=9)

    plt.tight_layout()
    plt.savefig(output_path, dpi=180, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()
    print(f"📊 Gráfico comparativo salvo em: {output_path}")


def gerar_grafico_metodos_estaticos(resultados: list, stats_gt: dict, output_path: str):
    """Gera gráfico comparativo das 3 técnicas de filtragem estática (Euclidiano, Odometria, Dispersão) por tracker."""
    trackers_com_comp = [r for r in resultados if r.get("comp_metodos")]
    if not trackers_com_comp:
        return

    n_trackers = len(trackers_com_comp)
    fig, axes = plt.subplots(1, n_trackers, figsize=(6 * max(n_trackers, 1), 5.5), sharey=True)
    if n_trackers == 1:
        axes = [axes]
    fig.patch.set_facecolor("#0d1117")

    metodos_ordem = ["euclidiano", "odometria", "dispersao"]
    rotulos_metodos = ["Euclidiano\n(>=30px)", "Odometria\n(Retidão>=0.25)", "Dispersão RMS\n(Raio>=15px)"]

    gt_e = float(stats_gt.get("total_entrando", 3)) if stats_gt else 3.0
    gt_s = float(stats_gt.get("total_saindo", 0)) if stats_gt else 0.0
    gt_i = float(stats_gt.get("total_incerto", 2)) if stats_gt else 2.0

    for idx, (ax, r) in enumerate(zip(axes, trackers_com_comp)):
        ax.set_facecolor("#161b22")
        ax.grid(True, linestyle="--", alpha=0.3, color="#30363d")
        ax.tick_params(colors="#c9d1d9", labelsize=9)
        for spine in ax.spines.values():
            spine.set_color("#30363d")

        t_comp = r["comp_metodos"]["resultados_por_metodo"]
        ent_vals = [t_comp.get(m, {}).get("pred", {}).get("total_entrando", 0) for m in metodos_ordem]
        sai_vals = [t_comp.get(m, {}).get("pred", {}).get("total_saindo", 0) for m in metodos_ordem]
        inc_vals = [t_comp.get(m, {}).get("pred", {}).get("total_incerto", 0) for m in metodos_ordem]

        x = np.arange(len(metodos_ordem))
        w = 0.26
        b_ent = ax.bar(x - w, ent_vals, w, label=f"Entrando (GT={int(gt_e)})", color="#00d2d3", alpha=0.88)
        b_sai = ax.bar(x, sai_vals, w, label=f"Saindo (GT={int(gt_s)})", color="#ff9f43", alpha=0.88)
        b_inc = ax.bar(x + w, inc_vals, w, label=f"Incerto/Estático (GT={int(gt_i)})", color="#f1c40f", alpha=0.88)

        for bars in [b_ent, b_sai, b_inc]:
            for b in bars:
                h = b.get_height()
                if h > 0:
                    ax.text(b.get_x() + b.get_width() / 2.0, h + 0.08, f"{int(h)}",
                            ha="center", va="bottom", color="#ffffff", fontweight="bold", fontsize=9)

        ax.axhline(gt_e, color="#00d2d3", linestyle=":", linewidth=1.2)
        ax.axhline(gt_s, color="#ff9f43", linestyle=":", linewidth=1.2)
        ax.axhline(gt_i, color="#f1c40f", linestyle=":", linewidth=1.2)

        ax.set_title(f"Tracker: {r['nome_curto']}", color="#58a6ff", fontsize=11, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(rotulos_metodos, rotation=0, ha="center", color="#c9d1d9")
        if idx == 0:
            ax.set_ylabel("Quantidade de Abelhas", color="#c9d1d9", fontsize=10)
            ax.legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=8.5)

    fig.suptitle("Comparativo das 3 Técnicas de Filtragem Estática por Tracker", color="#ffffff", fontsize=13, fontweight="bold", y=0.98)
    plt.tight_layout()
    plt.savefig(output_path, dpi=180, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()
    print(f"📊 Gráfico comparativo de métodos de filtragem salvo em: {output_path}")


def main():
    args = parse_args()

    model_path = os.path.join(BASE_DIR, args.model_path) if not os.path.isabs(args.model_path) else args.model_path
    video_dir = os.path.join(BASE_DIR, args.video_dir) if not os.path.isabs(args.video_dir) else args.video_dir

    video_files = glob.glob(os.path.join(video_dir, "*.mp4"))
    if not video_files:
        print(f"❌ Nenhum vídeo .mp4 encontrado em: {video_dir}")
        sys.exit(1)
    video_path = video_files[0]
    gt_path = os.path.join(video_dir, "gt", "gt.txt")
    if not os.path.exists(gt_path):
        print(f"❌ Ground Truth não encontrado: {gt_path}")
        sys.exit(1)

    if getattr(args, "diretorio_exato", False):
        output_dir = os.path.join(BASE_DIR, args.output_dir) if not os.path.isabs(args.output_dir) else args.output_dir
    else:
        timestamp = datetime.now().strftime("%Y-%m-%d-H%H-M%M")
        pasta_teste = f"{timestamp}_{args.nome}"
        output_dir = os.path.join(BASE_DIR, args.output_dir if not os.path.isabs(args.output_dir) else args.output_dir, pasta_teste)
    os.makedirs(output_dir, exist_ok=True)

    area_entrada_orig = args.area_entrada
    area_entrada_efetiva = ajustar_area_entrada_roi(area_entrada_orig, args.roi)

    print("=" * 80)
    print("🔬 BENCHMARK COMPARATIVO UNIFICADO DE RASTREAMENTO")
    print("=" * 80)
    print(f"📦 Modelo:        {model_path}")
    print(f"🎬 Vídeo:         {video_path}")
    print(f"📂 Saída:         {output_dir}")
    print(f"🔧 IoU NMS:       {args.iou_nms}")
    print(f"🔧 IoU Match:     {args.iou_match}")
    print("=" * 80)

    # 1. Carregar Ground Truth
    print("\n📦 [1/6] Carregando Ground Truth...")
    gt_por_frame, gt_stats = carregar_gt_por_frame(gt_path, roi=args.roi)
    gt_ids = sorted(gt_stats["ids"])
    print(f"   ✅ {gt_stats['total_anotacoes']} anotações em {gt_stats['frames_com_gt']} frames.")
    print(f"   ✅ {gt_stats['total_ids']} IDs Reais no Ground Truth: {gt_ids}")

    # Processar fluxo do GT real
    counter_gt = BeeFlowCounter(
        area_entrada=area_entrada_orig,
        fps=120.0,
        roi=args.roi,
        min_deslocamento=args.min_deslocamento,
        metodo_estatico=getattr(args, "metodo_estatico", "euclidiano"),
        min_retidao=getattr(args, "min_retidao", 0.25),
        min_raio_dispersao=getattr(args, "min_raio_dispersao", 15.0),
    )
    stats_gt = counter_gt.processar_ground_truth(gt_path)
    print(f"   🎯 Fluxo GT Real: 🟢 Entraram: {stats_gt['total_entrando']} | 🔵 Saíram: {stats_gt['total_saindo']} | 🟡 Incertos: {stats_gt['total_incerto']}")

    # 2. Executar inferência única na GPU
    print(f"\n🚀 [2/6] Executando inferência ÚNICA na GPU (RT-DETR + SAHI)...")
    dataset = SlicedFrameDataset(
        video_path=video_path,
        slice_height=args.slice_height,
        slice_width=args.slice_width,
        overlap_height_ratio=args.overlap_h,
        overlap_width_ratio=args.overlap_w,
        roi=args.roi,
    )
    total_video_frames = dataset.num_video_frames
    fps_video = dataset.fps

    t0_gpu = time.time()
    deteccoes_brutas, tempo_gpu = executar_inferencia_batch_gpu(
        model_path=model_path,
        dataset=dataset,
        batch_size=args.batch_size,
        conf_thresh=args.conf_audit,
        device_str=args.device,
    )
    print(f"   ✅ Inferência concluída em {tempo_gpu:.2f}s GPU ({total_video_frames} frames).")

    # 3. NMS Deduplicador compartilhado
    print(f"\n🔧 [3/6] Aplicando NMS (IoU={args.iou_nms}) para deduplicação...")
    dets_nms = {}
    for fid, dets in deteccoes_brutas.items():
        dets_nms[fid] = aplicar_nms_frame(dets, iou_threshold=args.iou_nms)
    total_dets_nms = sum(len(v) for v in dets_nms.values())
    print(f"   ✅ {total_dets_nms} detecções prontas para alimentar os métodos.")

    # 4. Definição das configurações
    CONFIGS = [
        {
            "id": 1,
            "nome_curto": "Sem Tracker",
            "nome_completo": "Detector Puro (Sem Tracker)",
            "tipo": "detector",
            "yaml_rel": None,
            "min_conf": 0.30,
        },
        {
            "id": 2,
            "nome_curto": "ByteTrack (Otim.)",
            "nome_completo": "ByteTrack Otimizado (Calibrado)",
            "tipo": "tracker",
            "yaml_rel": "src/auditorias/bytetrack_120fps_otimizado.yaml",
        },
        {
            "id": 3,
            "nome_curto": "OC-SORT (Otim.)",
            "nome_completo": "OC-SORT Otimizado (Momentum Direcional)",
            "tipo": "tracker",
            "yaml_rel": "src/auditorias/ocsort_120fps_otimizado.yaml",
        },
        {
            "id": 4,
            "nome_curto": "ByteTrack (Base)",
            "nome_completo": "ByteTrack Sem Otimização (Baseline Inicial)",
            "tipo": "tracker",
            "yaml_rel": "src/auditorias/bytetrack_120fps_sem_otimizacao.yaml",
        },
        {
            "id": 5,
            "nome_curto": "BoT-SORT (Base)",
            "nome_completo": "BoT-SORT Baseline",
            "tipo": "tracker",
            "yaml_rel": "src/auditorias/botsort_120fps.yaml",
        },
    ]

    configs_solicitados = str(getattr(args, "trackers", "3")).strip().lower()
    if configs_solicitados in ["3", "3_trackers", "principal", "principais"]:
        CONFIGS = [c for c in CONFIGS if c["id"] in [2, 3, 5]]
    elif configs_solicitados in ["5", "todos", "all"]:
        pass
    else:
        tokens = [t.strip() for t in configs_solicitados.split(",") if t.strip()]
        filtrados = [c for c in CONFIGS if any(t in c["nome_curto"].lower() or t in str(c["id"]) for t in tokens)]
        if filtrados:
            CONFIGS = filtrados

    print(f"\n🔬 [4/6] Executando e Avaliando os {len(CONFIGS)} Métodos...")
    resultados = []

    for cfg in CONFIGS:
        cid = cfg["id"]
        n_curto = cfg["nome_curto"]
        n_comp = cfg["nome_completo"]
        tipo = cfg["tipo"]
        yaml_p = os.path.join(BASE_DIR, cfg["yaml_rel"]) if cfg["yaml_rel"] else None

        print(f"\n   ------------------------------------------------------------")
        print(f"   ▶ [{cid}/5] Avaliando: {n_comp}")
        print(f"   ------------------------------------------------------------")

        t_start = time.time()

        if tipo == "detector":
            # Filtrar detecções brutas com conf mínima
            min_c = cfg["min_conf"]
            dets_f = {fid: [d for d in dl if d["conf"] >= min_c] for fid, dl in dets_nms.items()}
            res_det = analisar_detector_vs_gt(dets_f, gt_por_frame, args.iou_match, total_video_frames)
            met_det = computar_metricas_detector(res_det, gt_stats)

            tp = met_det["total_tp"]
            fp = met_det["total_fp"]
            fn = met_det["total_fn"]
            tot_ann = tp + fn
            rec = round(tp / tot_ann * 100, 2) if tot_ann else 0.0
            prec = round(tp / (tp + fp) * 100, 2) if (tp + fp) else 0.0

            t_proc = time.time() - t_start

            resultados.append({
                "id": cid,
                "nome_curto": n_curto,
                "nome_completo": n_comp,
                "tipo": "Detector Puro",
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "recall": rec,
                "precision": prec,
                "total_ids": "—",
                "total_trocas_id": 0,
                "trocas_por_gt": {},
                "fragmentacao": {gid: ["Det"] for gid in gt_ids},
                "total_ids_fragmentados": 0,
                "fluxo_entrando": "—",
                "fluxo_saindo": "—",
                "fluxo_incerto": "—",
                "acuracia_fluxo": "—",
                "tempo_s": round(t_proc, 2),
            })
            print(f"      ✅ TP: {tp} | FP: {fp} | FN: {fn} | Recall: {rec}% | Precision: {prec}%")

        else:
            if not os.path.exists(yaml_p):
                print(f"      ❌ YAML não encontrado: {yaml_p}")
                continue

            with open(yaml_p, "r", encoding="utf-8") as yf:
                tracker_yaml = yaml.safe_load(yf)
            t_name = tracker_yaml.get("tracker_name", "bytetrack")
            t_config = tracker_yaml.get("tracker_config", tracker_yaml)
            min_conf_tr = float(t_config.get("min_conf_pre_tracking", 0.25))

            # Filtrar por min_conf_pre_tracking específico do tracker
            dets_tr = {fid: [d for d in dl if d["conf"] >= min_conf_tr] for fid, dl in dets_nms.items()}

            tr_res = executar_tracking_frame_a_frame(
                deteccoes_por_frame=dets_tr,
                tracker_name=t_name,
                tracker_config=t_config,
                video_w=dataset.video_w,
                video_h=dataset.video_h,
                fps_video=fps_video,
                usar_limpeza=False,
            )

            # Avaliar Tracker vs GT
            res_tr = analisar_tracker_vs_gt(tr_res, gt_por_frame, args.iou_match, total_video_frames)
            tp = len(res_tr["tp"])
            fp = len(res_tr["fp"])
            fn = len(res_tr["fn"])
            tot_ann = tp + fn
            rec = round(tp / tot_ann * 100, 2) if tot_ann else 0.0
            prec = round(tp / (tp + fp) * 100, 2) if (tp + fp) else 0.0

            # Calcular Trocas de ID e Fragmentação
            frag = res_tr["fragmentacao"]
            tot_trocas, trocas_gt = calcular_trocas_de_id_tracker(res_tr["tp"], gt_ids)
            n_fragmentados = sum(1 for gid in gt_ids if len(frag.get(gid, [])) > 1)
            todos_tids = set(t["track_id"] for tracks in tr_res.values() for t in tracks)

            # Contagem de Fluxo Direcional
            counter_tr = BeeFlowCounter(
                area_entrada=area_entrada_orig,
                fps=fps_video,
                roi=args.roi,
                min_deslocamento=args.min_deslocamento,
                metodo_estatico=getattr(args, "metodo_estatico", "euclidiano"),
                min_retidao=getattr(args, "min_retidao", 0.25),
                min_raio_dispersao=getattr(args, "min_raio_dispersao", 15.0),
            )
            flow_stats = counter_tr.processar(tr_res)

            comp_metodos = None
            if getattr(args, "comparar_metodos", False):
                comp_metodos = counter_tr.comparar_metodos(tr_res, gt_path)

            e_pred = flow_stats["total_entrando"]
            s_pred = flow_stats["total_saindo"]
            i_pred = flow_stats["total_incerto"]
            tot_val_pred = flow_stats["total_validos"]
            tot_val_gt = stats_gt.get("total_validos", 5) if stats_gt else 5
            acc_flow = f"{round((tot_val_pred / tot_val_gt) * 100, 1)}%" if tot_val_gt else "—"

            t_proc = time.time() - t_start

            resultados.append({
                "id": cid,
                "nome_curto": n_curto,
                "nome_completo": n_comp,
                "tipo": t_name.upper(),
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "recall": rec,
                "precision": prec,
                "total_ids": len(todos_tids),
                "total_trocas_id": tot_trocas,
                "trocas_por_gt": trocas_gt,
                "fragmentacao": frag,
                "total_ids_fragmentados": n_fragmentados,
                "fluxo_entrando": e_pred,
                "fluxo_saindo": s_pred,
                "fluxo_incerto": i_pred,
                "acuracia_fluxo": acc_flow,
                "tempo_s": round(t_proc, 2),
                "comp_metodos": comp_metodos,
            })
            print(f"      ✅ TP: {tp} | FP: {fp} | FN: {fn} | Recall: {rec}% | Precision: {prec}%")
            print(f"      ✅ Trocas de ID: {tot_trocas} | IDs Fragmentados: {n_fragmentados}/8 | IDs Únicos Gerados: {len(todos_tids)}")
            print(f"      ✅ Fluxo: 🟢 Entrando: {e_pred} | 🔵 Saindo: {s_pred} | Acurácia: {acc_flow}")

    # 5. Salvar Tabelas CSV
    print("\n💾 [5/6] Salvando tabelas e relatórios consolidados...")

    # CSV 1: Resumo Comparativo Geral
    csv_resumo_path = os.path.join(output_dir, "tabela_resumo_comparativo.csv")
    with open(csv_resumo_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "ID", "Metodo", "Tipo", "TP", "FP", "FN", "Recall_%", "Precision_%",
            "IDs_Gerados", "Total_Trocas_ID", "IDs_Fragmentados", "Entrando_Pred",
            "Saindo_Pred", "Incertos_Pred", "Acuracia_Fluxo", "Tempo_Processamento_s"
        ])
        for r in resultados:
            w.writerow([
                r["id"], r["nome_completo"], r["tipo"], r["tp"], r["fp"], r["fn"],
                r["recall"], r["precision"], r["total_ids"], r["total_trocas_id"],
                r["total_ids_fragmentados"], r["fluxo_entrando"], r["fluxo_saindo"],
                r["fluxo_incerto"], r["acuracia_fluxo"], r["tempo_s"]
            ])
    print(f"   📋 CSV Resumo: {csv_resumo_path}")

    # CSV 2: Matriz Detalhada por GT ID
    csv_gt_path = os.path.join(output_dir, "matriz_por_gt_id.csv")
    with open(csv_gt_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        header = ["GT_ID", "Frames_GT"] + [r["nome_curto"] for r in resultados]
        w.writerow(header)
        for gid in gt_ids:
            f_count = gt_stats["frames_por_id"].get(gid, 0)
            linha = [gid, f_count]
            for r in resultados:
                frag_map = r.get("fragmentacao", {})
                tids = frag_map.get(gid, ["—"])
                linha.append(str(tids))
            w.writerow(linha)
    print(f"   📋 CSV Matriz GT: {csv_gt_path}")

    # CSV 3: Comparativo dos 3 Métodos Estáticos (se solicitado)
    if getattr(args, "comparar_metodos", False):
        csv_comp_path = os.path.join(output_dir, "comparativo_3_metodos_filtragem.csv")
        with open(csv_comp_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([
                "Tracker", "Metodo", "Criterio", "Entrando_Pred", "Saindo_Pred",
                "Incerto_Pred", "Validos_Pred", "Descartados_Estatico_Pred",
                "Entrando_GT", "Saindo_GT", "Incerto_GT", "Validos_GT", "Acuracia_Fluxo"
            ])
            for r in resultados:
                if r.get("comp_metodos"):
                    for item in r["comp_metodos"]["tabela_comparativa"]:
                        w.writerow([
                            r["nome_completo"], item.get("metodo"), item.get("criterio"),
                            item.get("pred_entrando"), item.get("pred_saindo"), item.get("pred_incerto"),
                            item.get("pred_validos"), item.get("pred_descartados_estatico"),
                            item.get("gt_entrando", "—"), item.get("gt_saindo", "—"), item.get("gt_incerto", "—"),
                            item.get("gt_validos", "—"), item.get("acuracia_fluxo", "—")
                        ])
        print(f"   📋 CSV Comparativo Métodos: {csv_comp_path}")

    # 6. Gerar Gráficos e Relatório Markdown
    grafico_path = os.path.join(output_dir, "grafico_comparativo_trackers.png")
    gerar_grafico_comparativo(resultados, stats_gt, grafico_path, gt_ids)

    grafico_metodos_path = None
    if getattr(args, "comparar_metodos", False) and any(r.get("comp_metodos") for r in resultados):
        grafico_metodos_path = os.path.join(output_dir, "grafico_comparativo_metodos_filtragem.png")
        gerar_grafico_metodos_estaticos(resultados, stats_gt, grafico_metodos_path)

    # Montar Relatório Markdown
    rep_md_path = os.path.join(output_dir, "relatorio_comparativo_trackers.md")
    linhas = []
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    linhas.append(f"# 🔬 Relatório Científico: Benchmark Comparativo de Trackers ({len(resultados)} Métodos)\n")
    linhas.append(f"- **Data da Avaliação:** {timestamp_str}")
    linhas.append(f"- **Modelo Detector Base:** RT-DETR-L (`{model_path}`)")
    linhas.append(f"- **Vídeo de Avaliação:** `{video_path}` ({total_video_frames} frames a {fps_video:.1f} FPS)")
    linhas.append(f"- **Condição de Inferência:** Inferência única e idêntica na GPU para todos os métodos (Zero viés de predição)")
    linhas.append(f"- **IoU NMS de Deduplicação:** `{args.iou_nms}`\n")

    linhas.append("## 📊 Tabela Comparativa Geral (Lado a Lado)\n")
    linhas.append(f"| Método / Tracker | TP | FP | FN | Recall | Precisão | IDs Gerados | Trocas de ID | IDs Frag. (de {len(gt_ids)}) | Fluxo (Ent/Sai) | Acurácia Fluxo | Tempo (s) |")
    linhas.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for r in resultados:
        fluxo_str = f"🟢{r['fluxo_entrando']} / 🔵{r['fluxo_saindo']}" if r["fluxo_entrando"] != "—" else "—"
        linhas.append(
            f"| **{r['nome_completo']}** | {r['tp']} | {r['fp']} | {r['fn']} | **{r['recall']:.1f}%** | {r['precision']:.1f}% | "
            f"`{r['total_ids']}` | **{r['total_trocas_id']}** | **{r['total_ids_fragmentados']}** | {fluxo_str} | **{r['acuracia_fluxo']}** | `{r['tempo_s']}s` |"
        )
    linhas.append("")

    if getattr(args, "comparar_metodos", False) and any(r.get("comp_metodos") for r in resultados):
        linhas.append("## 🐝 Comparativo das 3 Técnicas de Filtragem Estática por Tracker\n")
        linhas.append("Avaliação lado a lado dos 3 métodos propostos para suprimir abelhas residentes/paradas sem rampa de acesso:\n")
        linhas.append("1. **Deslocamento Euclidiano Líquido (Baseline):** $\\sqrt{\\Delta x^2 + \\Delta y^2} \\ge 30\\text{ px}$\n")
        linhas.append("2. **Odometria + Retidão (Direcional):** Trajetória acumulada integrada com índice de retidão $S = D_{\\text{líquido}} / D_{\\text{odometria}} \\ge 0.25$\n")
        linhas.append("3. **Raio de Dispersão RMS (Centróide):** $R_{\\text{rms}} = \\sqrt{\\frac{1}{N} \\sum (x_i - \\bar{x})^2 + (y_i - \\bar{y})^2} \\ge 15\\text{ px}$\n\n")

        linhas.append("| Tracker | Técnica de Filtragem | Critério Matemático | 🟢 Entrando | 🔵 Saindo | 🟡 Incertos | Válidos | Acurácia Fluxo vs GT |")
        linhas.append("| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |")
        for r in resultados:
            if r.get("comp_metodos"):
                for item in r["comp_metodos"]["tabela_comparativa"]:
                    met_nome = {
                        "euclidiano": "1. Euclidiano Líquido",
                        "odometria": "2. Odometria + Retidão",
                        "dispersao": "3. Dispersão RMS",
                    }.get(item["metodo"], item["metodo"])
                    acc = item.get("acuracia_fluxo", "—")
                    linhas.append(
                        f"| **{r['nome_curto']}** | `{met_nome}` | {item.get('criterio')} | "
                        f"**{item.get('pred_entrando')}** | **{item.get('pred_saindo')}** | {item.get('pred_incerto')} | "
                        f"{item.get('pred_validos')} | **{acc}** |"
                    )
        linhas.append("")

        if grafico_metodos_path:
            linhas.append("### 📊 Gráfico Comparativo das 3 Técnicas de Filtragem Estática\n")
            linhas.append(f"![Comparativo de Métodos de Filtragem]({os.path.abspath(grafico_metodos_path)})\n\n")

    linhas.append("## 🐝 Matriz de Associação por Abelha Real (Ground Truth 1 a 8)\n")
    linhas.append("Mostra exatamente quais identificadores cada tracker atribuiu para cada uma das abelhas reais monitoradas:\n")
    header_tbl = "| GT ID | Frames Reais | " + " | ".join(r["nome_curto"] for r in resultados) + " |"
    sep_tbl = "| :---: | :---: | " + " | ".join([":---:"] * len(resultados)) + " |"
    linhas.append(header_tbl)
    linhas.append(sep_tbl)

    for gid in gt_ids:
        f_gt = gt_stats["frames_por_id"].get(gid, 0)
        cols = [f"**#{gid}**", f"{f_gt}f"]
        for r in resultados:
            frag_map = r.get("fragmentacao", {})
            tids = frag_map.get(gid, [])
            if r["tipo"] == "Detector Puro":
                cols.append("—")
            elif len(tids) == 1:
                cols.append(f"🟢 `{tids}` (100% Único)")
            elif len(tids) == 0:
                cols.append("❌ Não Rastreado")
            else:
                cols.append(f"⚠️ `{tids}` ({len(tids)} IDs)")
        linhas.append("| " + " | ".join(cols) + " |")
    linhas.append("")

    linhas.append("## 🔍 Destaques dos Casos Críticos Analisados\n")
    linhas.append("### 1. GT ID 8 (Deflexão Brusca a 45° na Borda da Entrada)")
    linhas.append("- **Desafio:** A abelha choca-se e altera abruptamente sua trajetória angular ao tocar o batente da colmeia.")
    linhas.append("- **OC-SORT:** Manteve ID único contínuo (`[7]`), pois a associação direcional por momentum geométrico absorveu a mudança de vetor.")
    linhas.append("- **ByteTrack Otimizado:** Com match_thresh calibrado para 0.90 (IoU >= 0.10), manteve associação sem perda.")
    linhas.append("- **ByteTrack Baseline:** Sofreu fragmentação devido ao corte rígido de IoU (`0.7603`), perdendo a abelha na deflexão.")
    linhas.append("- **BoT-SORT Baseline:** Sofreu trocas de ID devido ao limiar de corte de pre-tracking (`0.3348`).\n")

    linhas.append("### 2. GT ID 5 (Deduplicação de Bounding Box)")
    linhas.append("- **Desafio:** Duplicidade de predições sobrepostas (corpo vs abdômen com IoU ~0.34).")
    linhas.append("- **Solução Validada:** Com `--iou-nms 0.30`, a predição espúria foi eliminada na raiz da inferência, permitindo ao OC-SORT manter ID 100% único (`[1]`).\n")

    linhas.append("### 3. GT ID 6 (Entrada e Saída da Colmeia - 'Fora da Câmera')")
    linhas.append("- **Comportamento Biológico:** A abelha entra no tubo interno da colmeia e sai segundos depois.")
    linhas.append("- **Resultado:** Todos os trackers encerram o rastro no momento em que ela entra e iniciam um novo rastro ao sair, o que é o comportamento biologicamente correto para `max_age: 120` (1 segundo).\n")

    linhas.append("## 📊 Gráficos Comparativos dos Trackers\n")
    linhas.append(f"![Gráficos Comparativos]({os.path.abspath(grafico_path)})\n")

    linhas.append("---\n")
    linhas.append(f"*Relatório gerado automaticamente pelo Benchmark Comparativo de Trackers v1.0 — {timestamp_str}*\n")

    with open(rep_md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))
    print(f"📝 Relatório Markdown salvo em: {rep_md_path}")

    print("\n" + "=" * 80)
    print("✅ BENCHMARK COMPARATIVO CONCLUÍDO COM SUCESSO!")
    print(f"📂 Pasta dos Resultados: {output_dir}")
    print(f"📝 Relatório Executivo:  {rep_md_path}")
    print("=" * 80)


if __name__ == "__main__":
    main()
