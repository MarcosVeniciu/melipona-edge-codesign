#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Auditoria de Detecção e Rastreamento
=====================================
Diagnóstico forense da qualidade de detecção e rastreamento comparando
as saídas brutas do modelo (sem tracker) e do tracker (ByteTrack) contra
o Ground Truth (GT) frame a frame.

Uso:
    python src/auditorias/auditoria_deteccao.py \
        --model-path "Modelos/dataset_v19/rtdetr-l/.../best.pt" \
        --video-dir "mota_videos/dezembro/validation/120FPS" \
        --tracker-config "tracker_configs/dezembro/120FPS/.../bytetrack_120FPS_dezembro.yaml" \
        --output-dir "resultados_mota_artigo/validation" \
        --roi "200,0" --device "cuda:0" --batch-size 32
"""

import os
import re
import sys
import glob
import cv2
import argparse
import yaml
import json
import time
import csv
from datetime import datetime
from collections import defaultdict
from tqdm import tqdm

try:
    from src.utils.video_utils import otimizar_video_mp4
except ImportError:
    try:
        from utils.video_utils import otimizar_video_mp4
    except ImportError:
        otimizar_video_mp4 = lambda p: False

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# =====================================================================
# PATH SETUP
# =====================================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "src", "mota_eval"))

from src_mota.dataset import SlicedFrameDataset
from src_mota.inference import executar_inferencia_batch_gpu, executar_inferencia_batch_hef
from src_mota.tracking import aplicar_nms_frame, executar_tracking_frame_a_frame
from src_mota.mot_evaluator import carregar_gt_dataframe
from src_mota.bee_counter import BeeFlowCounter
from src.utils.model_complexity import extrair_gops_modelo


# =====================================================================
# CLI ARGUMENTS
# =====================================================================
def parse_args():
    parser = argparse.ArgumentParser(
        description="Auditoria forense de detecção e rastreamento contra Ground Truth."
    )
    parser.add_argument("--bateria-yaml", default=None,
                        help="Caminho do arquivo YAML contendo a bateria de auditorias em lote")
    parser.add_argument("--model-path", default=None, help="Caminho para o modelo (.pt ou .hef)")
    parser.add_argument("--video-dir", default=None, help="Diretório do vídeo de validação (com gt/)")
    parser.add_argument("--tracker-config", default=None, help="YAML de configuração do tracker")
    parser.add_argument("--output-dir", default="resultados_mota_artigo/validation",
                        help="Diretório de saída (base ou exato se combinado com --diretorio-exato)")
    parser.add_argument("--diretorio-exato", action="store_true", default=False,
                        help="Salva diretamente no --output-dir sem criar subpasta adicional de timestamp")
    parser.add_argument("--gops", type=float, default=None,
                        help="Quantidade de GOPs (Giga-Operações) ou GFLOPs teóricos do modelo na resolução analisada")
    parser.add_argument("--nome", default=None, help="Nome identificador do teste")
    parser.add_argument("--device", default="cuda:0", help="Device de inferência (cuda:0, cpu, hailo)")
    parser.add_argument("--batch-size", type=int, default=32, help="Batch size para inferência GPU/NPU")
    parser.add_argument("--roi", default=None, help="ROI string 'x0,y0' (ex: '200,0')")
    parser.add_argument("--conf-audit", type=float, default=0.01,
                        help="Confiança mínima na inferência para capturar todas as predições (default: 0.01)")
    parser.add_argument("--iou-nms", type=float, default=0.50, help="IoU para NMS de deduplicação (default: 0.50)")
    parser.add_argument("--iou-match", type=float, default=0.30,
                        help="IoU mínimo para matching Húngaro pred↔GT (default: 0.30)")
    parser.add_argument("--slice-height", type=int, default=720, help="Altura da fatia SAHI")
    parser.add_argument("--slice-width", type=int, default=720, help="Largura da fatia SAHI")
    parser.add_argument("--overlap-h", type=float, default=0.0, help="Overlap vertical SAHI")
    parser.add_argument("--overlap-w", type=float, default=0.0, help="Overlap horizontal SAHI")
    parser.add_argument("--salvar-video", action="store_true", help="Salva vídeo anotado com tracking e GT")
    parser.add_argument("--slow-motion", type=float, default=12.0,
                        help="Fator de redução de velocidade (default: 12.0 -> 1/12x, ex: 120 FPS grava a 10 FPS)")
    parser.add_argument("--mostrar-gt", action="store_true", default=True, help="Exibe caixas do Ground Truth no vídeo")
    parser.add_argument("--ocultar-gt", action="store_false", dest="mostrar_gt", help="Oculta caixas do Ground Truth no vídeo")
    parser.add_argument("--area-entrada", default="413,413,551,551",
                        help="Coordenadas da área de entrada da colmeia no vídeo original 1280x720 (default: '413,413,551,551')")
    parser.add_argument("--min-deslocamento", type=float, default=30.0,
                        help="Deslocamento euclidiano mínimo (px) para classificar fluxo (default: 30.0)")
    parser.add_argument("--metodo-estatico", default="euclidiano", choices=["euclidiano", "odometria", "dispersao"],
                        help="Método de filtragem estática: 'euclidiano' (ponta a ponta), 'odometria' (retidão) ou 'dispersao' (raio RMS) (default: 'euclidiano')")
    parser.add_argument("--min-retidao", type=float, default=0.25,
                        help="Índice de retidão mínimo para método 'odometria' (default: 0.25)")
    parser.add_argument("--min-raio-dispersao", type=float, default=15.0,
                        help="Raio de dispersão RMS mínimo (px) para método 'dispersao' (default: 15.0)")
    parser.add_argument("--comparar-metodos", action="store_true", default=False,
                        help="Executa e inclui o comparativo das 3 técnicas de filtragem estática no relatório")
    parser.add_argument("--salvar-videos-id", action="store_true", default=True,
                        help="Salva vídeos específicos individuais para cada GT ID real (default: True)")
    parser.add_argument("--nao-salvar-videos-id", action="store_false", dest="salvar_videos_id",
                        help="Desativa a geração de vídeos individuais por GT ID")
    parser.add_argument("--margem-video-id", type=int, default=30,
                        help="Margem de frames antes e depois da vida do GT ID nos vídeos individuais (default: 30 frames; use -1 para vídeo completo sem corte)")
    parser.add_argument("--gerar-graficos-html", action="store_true", default=True,
                        help="Gera gráficos interativos Plotly HTML de ciclo de vida e confiança por GT ID")
    parser.add_argument("--min-conf-falha", type=float, default=None,
                        help="Limiar mínimo de confiança para considerar falha/baixa confiança (default: min_conf_pre_tracking do tracker)")
    parser.add_argument("--salvar-frames-falha", action="store_true", default=True,
                        help="Salva imagens anotadas dos frames de falha (miss/baixa confiança) com zoom 3x por GT ID (default: True)")
    parser.add_argument("--nao-salvar-frames-falha", action="store_false", dest="salvar_frames_falha",
                        help="Desativa o salvamento de imagens dos frames de falha")
    args = parser.parse_args()
    if not args.bateria_yaml and not (args.model_path and args.video_dir and args.tracker_config):
        parser.error("É necessário fornecer (--model-path, --video-dir, --tracker-config) OU --bateria-yaml.")
    return args


# =====================================================================
# UTILITÁRIOS DE COORDENADAS E ROI
# =====================================================================
def parse_coordenadas(coord):
    """Converte string 'x1,y1,x2,y2' ou lista/tupla em tupla de inteiros."""
    if coord is None:
        return None
    if isinstance(coord, (list, tuple)):
        return tuple(int(round(x)) for x in coord)
    if isinstance(coord, str):
        parts = [int(p.strip()) for p in coord.split(",") if p.strip()]
        return tuple(parts)
    return None


def ajustar_area_entrada_roi(area_orig, roi):
    """Ajusta as coordenadas da área da colmeia da resolução original para o recorte ROI."""
    if area_orig is None:
        return None
    area_parsed = parse_coordenadas(area_orig)
    if area_parsed is None or roi is None:
        return area_parsed
    roi_tuple = parse_coordenadas(roi)
    if roi_tuple is None:
        return area_parsed
    rx, ry = roi_tuple[0], roi_tuple[1]
    ax1, ay1, ax2, ay2 = area_parsed
    return (ax1 - rx, ay1 - ry, ax2 - rx, ay2 - ry)


def ponto_em_area(ponto, area):
    """Verifica se um ponto (x, y) está dentro de uma área (x1, y1, x2, y2)."""
    if area is None or ponto is None:
        return False
    px, py = ponto
    x1, y1, x2, y2 = area
    return x1 <= px <= x2 and y1 <= py <= y2


# =====================================================================
# GROUND TRUTH
# =====================================================================
def carregar_gt_por_frame(gt_path: str, roi=None) -> tuple[dict, dict]:
    """Carrega o GT e retorna estrutura por frame + estatísticas.

    Returns:
        gt_por_frame: {frame_id: [{bbox_xyxy, gt_id, class_id}]}
        stats: {total_anotacoes, total_ids, ids, frames_com_gt, frames_por_id}
    """
    df_gt = carregar_gt_dataframe(gt_path)

    if roi is not None and not df_gt.empty:
        if isinstance(roi, str):
            parts = [int(p.strip()) for p in roi.split(",") if p.strip()]
            x0, y0 = parts[0], parts[1]
        else:
            x0, y0 = int(roi[0]), int(roi[1])
        df_gt["x"] = df_gt["x"] - x0
        df_gt["y"] = df_gt["y"] - y0
        df_gt = df_gt[
            (df_gt["x"] + df_gt["w"] > 0)
            & (df_gt["x"] < 720)
            & (df_gt["y"] + df_gt["h"] > 0)
            & (df_gt["y"] < 720)
        ].copy()

    gt_por_frame = {}
    for _, row in df_gt.iterrows():
        fid = int(row["frame_id"])
        x1, y1 = float(row["x"]), float(row["y"])
        x2, y2 = x1 + float(row["w"]), y1 + float(row["h"])
        gt_por_frame.setdefault(fid, []).append(
            {
                "bbox": [x1, y1, x2, y2],
                "bbox_xyxy": [x1, y1, x2, y2],
                "gt_id": int(row["track_id"]),
                "class_id": int(row["class_id"]),
            }
        )

    frames_por_id = df_gt.groupby("track_id")["frame_id"].nunique().to_dict()
    stats = {
        "total_anotacoes": len(df_gt),
        "total_ids": int(df_gt["track_id"].nunique()),
        "ids": sorted(df_gt["track_id"].unique().tolist()),
        "frames_com_gt": int(df_gt["frame_id"].nunique()),
        "frames_por_id": {int(k): int(v) for k, v in frames_por_id.items()},
    }
    return gt_por_frame, stats


# =====================================================================
# IoU E MATCHING HÚNGARO
# =====================================================================
def calcular_iou_matrix(boxes1: np.ndarray, boxes2: np.ndarray) -> np.ndarray:
    """Calcula a matriz IoU entre dois conjuntos de caixas em formato xyxy."""
    if len(boxes1) == 0 or len(boxes2) == 0:
        return np.empty((len(boxes1), len(boxes2)))
    b1 = np.asarray(boxes1, dtype=np.float64)
    b2 = np.asarray(boxes2, dtype=np.float64)
    x1 = np.maximum(b1[:, 0:1], b2[:, 0:1].T)
    y1 = np.maximum(b1[:, 1:2], b2[:, 1:2].T)
    x2 = np.minimum(b1[:, 2:3], b2[:, 2:3].T)
    y2 = np.minimum(b1[:, 3:4], b2[:, 3:4].T)
    inter = np.maximum(0.0, x2 - x1) * np.maximum(0.0, y2 - y1)
    area1 = (b1[:, 2] - b1[:, 0]) * (b1[:, 3] - b1[:, 1])
    area2 = (b2[:, 2] - b2[:, 0]) * (b2[:, 3] - b2[:, 1])
    union = area1[:, None] + area2[None, :] - inter
    return np.where(union > 0, inter / union, 0.0)


def matching_hungaro_frame(dets: list, gts: list, iou_thresh: float = 0.3) -> tuple[list, list, list]:
    """Matching bipartido (Húngaro) entre detecções e GT em um frame.

    Returns:
        matched: list de dicts {det_idx, gt_idx, iou, conf, gt_id}
        fp_indices: índices de detecções não casadas (Falsos Positivos)
        fn_indices: índices de GTs não casados (Falsos Negativos / Misses)
    """
    if not dets or not gts:
        return [], list(range(len(dets))), list(range(len(gts)))

    det_boxes = np.array([d["bbox"] for d in dets])
    gt_boxes = np.array([g["bbox_xyxy"] for g in gts])
    iou_mat = calcular_iou_matrix(det_boxes, gt_boxes)
    row_ind, col_ind = linear_sum_assignment(1.0 - iou_mat)

    matched, matched_det, matched_gt = [], set(), set()
    for r, c in zip(row_ind, col_ind):
        if iou_mat[r, c] >= iou_thresh:
            matched.append(
                {
                    "det_idx": r,
                    "gt_idx": c,
                    "iou": float(iou_mat[r, c]),
                    "conf": float(dets[r]["conf"]),
                    "gt_id": gts[c]["gt_id"],
                    "det_bbox": dets[r]["bbox"],
                    "gt_bbox": gts[c]["bbox_xyxy"],
                }
            )
            matched_det.add(r)
            matched_gt.add(c)

    fp_indices = [i for i in range(len(dets)) if i not in matched_det]
    fn_indices = [i for i in range(len(gts)) if i not in matched_gt]
    return matched, fp_indices, fn_indices


# =====================================================================
# ANÁLISE A: DETECTOR VS GT (SEM TRACKER)
# =====================================================================
def analisar_detector_vs_gt(
    dets_por_frame: dict, gt_por_frame: dict, iou_thresh: float, total_video_frames: int
) -> dict:
    """Compara detecções brutas (pós-NMS) contra GT frame a frame."""
    all_tp, all_fp, all_fn = [], [], []
    frames_com_gt_sem_det = []

    for fid in range(1, total_video_frames + 1):
        dets = dets_por_frame.get(fid, [])
        gts = gt_por_frame.get(fid, [])

        if not gts:
            for d in dets:
                all_fp.append({"conf": d["conf"], "frame_id": fid, "det_bbox": d["bbox"]})
            continue

        if not dets:
            for g in gts:
                all_fn.append({"gt_id": g["gt_id"], "frame_id": fid, "gt_bbox": g["bbox_xyxy"]})
            frames_com_gt_sem_det.append(fid)
            continue

        matched, fp_idx, fn_idx = matching_hungaro_frame(dets, gts, iou_thresh)

        for m in matched:
            all_tp.append({**m, "frame_id": fid})
        for i in fp_idx:
            all_fp.append({"conf": dets[i]["conf"], "frame_id": fid, "det_bbox": dets[i]["bbox"]})
        for i in fn_idx:
            all_fn.append({"gt_id": gts[i]["gt_id"], "frame_id": fid, "gt_bbox": gts[i]["bbox_xyxy"]})

        if not matched and gts:
            frames_com_gt_sem_det.append(fid)

    return {"tp": all_tp, "fp": all_fp, "fn": all_fn, "frames_com_gt_sem_det": frames_com_gt_sem_det}


# =====================================================================
# ANÁLISE B: TRACKER VS GT
# =====================================================================
def analisar_tracker_vs_gt(
    tracker_results: dict, gt_por_frame: dict, iou_thresh: float, total_video_frames: int
) -> dict:
    """Compara saídas do tracker contra GT e analisa fragmentação."""
    all_tp, all_fp, all_fn = [], [], []
    gt_id_to_tracker_ids = defaultdict(set)
    tracker_id_to_gt_ids = defaultdict(set)
    frames_tracker_por_gt_id = defaultdict(set)

    for fid in range(1, total_video_frames + 1):
        tracks = tracker_results.get(fid, [])
        gts = gt_por_frame.get(fid, [])

        # Adaptar formato do tracker para o matching
        dets_fmt = [{"bbox": t["bbox"], "conf": t.get("conf", 1.0), "track_id": t["track_id"]} for t in tracks]

        if not gts:
            for d in dets_fmt:
                all_fp.append({"conf": d["conf"], "frame_id": fid, "track_id": d["track_id"]})
            continue

        if not dets_fmt:
            for g in gts:
                all_fn.append({"gt_id": g["gt_id"], "frame_id": fid})
            continue

        matched, fp_idx, fn_idx = matching_hungaro_frame(dets_fmt, gts, iou_thresh)

        for m in matched:
            det_i = m["det_idx"]
            track_id = dets_fmt[det_i]["track_id"]
            gt_id = m["gt_id"]
            all_tp.append({**m, "frame_id": fid, "track_id": track_id})
            gt_id_to_tracker_ids[gt_id].add(track_id)
            tracker_id_to_gt_ids[track_id].add(gt_id)
            frames_tracker_por_gt_id[gt_id].add(fid)

        for i in fp_idx:
            all_fp.append({"conf": dets_fmt[i]["conf"], "frame_id": fid, "track_id": dets_fmt[i]["track_id"]})
        for i in fn_idx:
            all_fn.append({"gt_id": gts[i]["gt_id"], "frame_id": fid})

    fragmentacao = {
        int(gt_id): sorted([int(x) for x in tids]) for gt_id, tids in gt_id_to_tracker_ids.items()
    }

    return {
        "tp": all_tp,
        "fp": all_fp,
        "fn": all_fn,
        "fragmentacao": fragmentacao,
        "frames_tracker_por_gt_id": {int(k): len(v) for k, v in frames_tracker_por_gt_id.items()},
    }


# =====================================================================
# MÉTRICAS DE RESUMO
# =====================================================================
def _stats_lista(valores: list) -> dict:
    """Estatísticas descritivas de uma lista de floats."""
    if not valores:
        return {"count": 0, "mean": 0.0, "median": 0.0, "std": 0.0, "min": 0.0, "max": 0.0}
    arr = np.array(valores)
    return {
        "count": len(arr),
        "mean": round(float(arr.mean()), 4),
        "median": round(float(np.median(arr)), 4),
        "std": round(float(arr.std()), 4),
        "min": round(float(arr.min()), 4),
        "max": round(float(arr.max()), 4),
    }


def computar_metricas_detector(resultado_det: dict, gt_stats: dict) -> dict:
    """Computa métricas de resumo para a análise do detector."""
    tp, fp, fn = resultado_det["tp"], resultado_det["fp"], resultado_det["fn"]

    conf_tp = _stats_lista([t["conf"] for t in tp])
    conf_fp = _stats_lista([f["conf"] for f in fp])
    iou_stats = _stats_lista([t["iou"] for t in tp])

    # Por GT ID
    per_id = {}
    for gt_id in gt_stats["ids"]:
        frames_gt = gt_stats["frames_por_id"].get(gt_id, 0)
        tp_id = [t for t in tp if t["gt_id"] == gt_id]
        frames_detected = len(set(t["frame_id"] for t in tp_id))
        confs_id = [t["conf"] for t in tp_id]
        ious_id = [t["iou"] for t in tp_id]
        per_id[gt_id] = {
            "frames_gt": frames_gt,
            "frames_detected": frames_detected,
            "recall": round(frames_detected / frames_gt * 100, 2) if frames_gt > 0 else 0.0,
            "conf_mean": round(float(np.mean(confs_id)), 4) if confs_id else 0.0,
            "conf_min": round(float(np.min(confs_id)), 4) if confs_id else 0.0,
            "conf_max": round(float(np.max(confs_id)), 4) if confs_id else 0.0,
            "iou_mean": round(float(np.mean(ious_id)), 4) if ious_id else 0.0,
        }

    # Recall@confidence curve
    total_gt_annotations = len(tp) + len(fn)
    thresholds = np.arange(0.00, 1.01, 0.01)
    recall_at_conf = []
    for t in thresholds:
        tp_above = sum(1 for x in tp if x["conf"] >= t)
        fp_above = sum(1 for x in fp if x["conf"] >= t)
        total_above = tp_above + fp_above
        recall = tp_above / total_gt_annotations * 100 if total_gt_annotations > 0 else 0
        precision = tp_above / total_above * 100 if total_above > 0 else 0
        recall_at_conf.append({
            "threshold": round(float(t), 2),
            "recall": round(recall, 2),
            "precision": round(precision, 2),
            "tp": tp_above,
            "fp": fp_above,
        })

    return {
        "conf_tp": conf_tp,
        "conf_fp": conf_fp,
        "iou_stats": iou_stats,
        "per_id": per_id,
        "frames_com_gt_sem_det": len(resultado_det["frames_com_gt_sem_det"]),
        "total_tp": len(tp),
        "total_fp": len(fp),
        "total_fn": len(fn),
        "recall_at_conf": recall_at_conf,
    }


# =====================================================================
# GRÁFICOS
# =====================================================================
def gerar_graficos(metricas_det: dict, resultado_det: dict, output_dir: str):
    """Gera gráficos PNG da auditoria."""
    plt.style.use("seaborn-v0_8-darkgrid")

    # --- 1. Histograma de Confiança: TP vs FP ---
    fig, ax = plt.subplots(figsize=(10, 5))
    tp_confs = [t["conf"] for t in resultado_det["tp"]]
    fp_confs = [f["conf"] for f in resultado_det["fp"]]
    bins = np.linspace(0, 1, 51)
    ax.hist(tp_confs, bins=bins, alpha=0.7, label=f"TP (n={len(tp_confs)})", color="#2ecc71", edgecolor="white")
    ax.hist(fp_confs, bins=bins, alpha=0.7, label=f"FP (n={len(fp_confs)})", color="#e74c3c", edgecolor="white")

    # Linhas verticais para médias
    if tp_confs:
        ax.axvline(np.mean(tp_confs), color="#27ae60", linestyle="--", linewidth=2, label=f"Média TP: {np.mean(tp_confs):.3f}")
    if fp_confs:
        ax.axvline(np.mean(fp_confs), color="#c0392b", linestyle="--", linewidth=2, label=f"Média FP: {np.mean(fp_confs):.3f}")

    ax.set_xlabel("Confiança", fontsize=12)
    ax.set_ylabel("Quantidade", fontsize=12)
    ax.set_title("Distribuição de Confiança: True Positives vs False Positives", fontsize=14, fontweight="bold")
    ax.legend(fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "distribuicao_confianca_tp_fp.png"), dpi=150)
    plt.close()

    # --- 2. Recall@Confidence + Precision ---
    recall_data = metricas_det["recall_at_conf"]
    thresholds = [d["threshold"] for d in recall_data]
    recalls = [d["recall"] for d in recall_data]
    precisions = [d["precision"] for d in recall_data]

    fig, ax1 = plt.subplots(figsize=(10, 5))
    ax1.plot(thresholds, recalls, color="#3498db", linewidth=2, label="Recall (%)")
    ax1.set_xlabel("Limiar de Confiança", fontsize=12)
    ax1.set_ylabel("Recall (%)", fontsize=12, color="#3498db")
    ax1.tick_params(axis="y", labelcolor="#3498db")
    ax1.set_ylim(0, 105)

    ax2 = ax1.twinx()
    ax2.plot(thresholds, precisions, color="#e67e22", linewidth=2, linestyle="--", label="Precision (%)")
    ax2.set_ylabel("Precision (%)", fontsize=12, color="#e67e22")
    ax2.tick_params(axis="y", labelcolor="#e67e22")
    ax2.set_ylim(0, 105)

    # Linhas de referência para thresholds conhecidos
    for thr_val, thr_label, thr_color in [
        (0.10, "conf=0.10", "#95a5a6"),
        (0.25, "conf=0.25", "#7f8c8d"),
        (0.33, "conf≈0.33 (atual)", "#e74c3c"),
    ]:
        ax1.axvline(thr_val, color=thr_color, linestyle=":", alpha=0.7)
        ax1.text(thr_val + 0.01, 2, thr_label, fontsize=8, color=thr_color, rotation=90)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="center right", fontsize=10)
    ax1.set_title("Recall e Precision por Limiar de Confiança", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "recall_precision_por_confianca.png"), dpi=150)
    plt.close()

    # --- 3. Recall por GT ID (barras) ---
    per_id = metricas_det["per_id"]
    if per_id:
        ids_sorted = sorted(per_id.keys())
        labels = [f"ID {gid}" for gid in ids_sorted]
        frames_gt_vals = [per_id[gid]["frames_gt"] for gid in ids_sorted]
        frames_det_vals = [per_id[gid]["frames_detected"] for gid in ids_sorted]
        recall_vals = [per_id[gid]["recall"] for gid in ids_sorted]

        fig, (ax_bar, ax_recall) = plt.subplots(1, 2, figsize=(14, 5))

        x = np.arange(len(labels))
        width = 0.35
        ax_bar.bar(x - width / 2, frames_gt_vals, width, label="Frames GT", color="#3498db", edgecolor="white")
        ax_bar.bar(x + width / 2, frames_det_vals, width, label="Frames Detectados", color="#2ecc71", edgecolor="white")
        ax_bar.set_xlabel("Ground Truth ID")
        ax_bar.set_ylabel("Nº de Frames")
        ax_bar.set_title("Frames no GT vs Detectados pelo Modelo")
        ax_bar.set_xticks(x)
        ax_bar.set_xticklabels(labels)
        ax_bar.legend()

        colors = ["#2ecc71" if r >= 90 else "#e67e22" if r >= 70 else "#e74c3c" for r in recall_vals]
        ax_recall.bar(x, recall_vals, color=colors, edgecolor="white")
        ax_recall.set_xlabel("Ground Truth ID")
        ax_recall.set_ylabel("Recall (%)")
        ax_recall.set_title("Recall por GT ID")
        ax_recall.set_xticks(x)
        ax_recall.set_xticklabels(labels)
        ax_recall.set_ylim(0, 105)
        for i, v in enumerate(recall_vals):
            ax_recall.text(i, v + 1, f"{v:.1f}%", ha="center", fontsize=9, fontweight="bold")

        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "deteccao_por_gt_id.png"), dpi=150)
        plt.close()

    # --- 4. Distribuição de IoU nos TPs ---
    tp_ious = [t["iou"] for t in resultado_det["tp"]]
    if tp_ious:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.hist(tp_ious, bins=30, color="#9b59b6", edgecolor="white", alpha=0.8)
        ax.axvline(np.mean(tp_ious), color="#8e44ad", linestyle="--", linewidth=2,
                   label=f"Média IoU: {np.mean(tp_ious):.3f}")
        ax.set_xlabel("IoU", fontsize=12)
        ax.set_ylabel("Quantidade", fontsize=12)
        ax.set_title("Distribuição de IoU nas Detecções Corretas (TP)", fontsize=14, fontweight="bold")
        ax.legend(fontsize=10)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "distribuicao_iou_tp.png"), dpi=150)
        plt.close()

    # --- 5. Mapa Espacial de Falsos Positivos ---
    if resultado_det["fp"]:
        fp_centers = []
        for f in resultado_det["fp"]:
            b = f["det_bbox"]
            cx = (b[0] + b[2]) / 2
            cy = (b[1] + b[3]) / 2
            fp_centers.append((cx, cy))

        fig, ax = plt.subplots(figsize=(8, 8))
        xs = [c[0] for c in fp_centers]
        ys = [c[1] for c in fp_centers]
        confs = [f["conf"] for f in resultado_det["fp"]]
        scatter = ax.scatter(xs, ys, c=confs, cmap="YlOrRd", alpha=0.4, s=8, edgecolors="none")
        plt.colorbar(scatter, ax=ax, label="Confiança")
        ax.set_xlim(0, 720)
        ax.set_ylim(720, 0)  # Inverter Y para corresponder à imagem
        ax.set_xlabel("X (pixels)")
        ax.set_ylabel("Y (pixels)")
        ax.set_title("Mapa Espacial dos Falsos Positivos (centroide)", fontsize=14, fontweight="bold")
        ax.set_aspect("equal")
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "mapa_espacial_fp.png"), dpi=150)
        plt.close()

    print(f"📊 Gráficos salvos em: {output_dir}")


# =====================================================================
# CSV EXPORTS
# =====================================================================
def salvar_csvs(metricas_det: dict, resultado_det: dict, resultado_tracker: dict, gt_stats: dict, output_dir: str):
    """Salva CSVs com dados granulares."""

    # 1. Métricas por GT ID
    per_id = metricas_det["per_id"]
    tracker_frames = resultado_tracker["frames_tracker_por_gt_id"]
    fragmentacao = resultado_tracker["fragmentacao"]

    with open(os.path.join(output_dir, "metricas_por_gt_id.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "gt_id", "frames_gt", "frames_detector", "recall_detector_%",
            "conf_media", "conf_min", "conf_max", "iou_media",
            "frames_tracker", "recall_tracker_%", "tracker_ids", "n_fragmentos",
        ])
        for gid in sorted(per_id.keys()):
            p = per_id[gid]
            tr_frames = tracker_frames.get(gid, 0)
            tr_recall = round(tr_frames / p["frames_gt"] * 100, 2) if p["frames_gt"] > 0 else 0.0
            frag = fragmentacao.get(gid, [])
            w.writerow([
                gid, p["frames_gt"], p["frames_detected"], p["recall"],
                p["conf_mean"], p["conf_min"], p["conf_max"], p["iou_mean"],
                tr_frames, tr_recall, str(frag), len(frag),
            ])

    # 2. Recall por confiança
    with open(os.path.join(output_dir, "recall_por_confianca.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["threshold", "recall_%", "precision_%", "tp", "fp"])
        for row in metricas_det["recall_at_conf"]:
            w.writerow([row["threshold"], row["recall"], row["precision"], row["tp"], row["fp"]])

    # 3. Detecções individuais (TP e FP) — útil para debug granular
    with open(os.path.join(output_dir, "deteccoes_classificadas.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["frame_id", "tipo", "conf", "iou", "gt_id", "x1", "y1", "x2", "y2"])
        for t in resultado_det["tp"]:
            b = t["det_bbox"]
            w.writerow([t["frame_id"], "TP", round(t["conf"], 4), round(t["iou"], 4), t["gt_id"],
                        round(b[0], 1), round(b[1], 1), round(b[2], 1), round(b[3], 1)])
        for f_item in resultado_det["fp"]:
            b = f_item["det_bbox"]
            w.writerow([f_item["frame_id"], "FP", round(f_item["conf"], 4), "", "",
                        round(b[0], 1), round(b[1], 1), round(b[2], 1), round(b[3], 1)])

    # 4. Fragmentação do tracker
    with open(os.path.join(output_dir, "fragmentacao_tracker.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["gt_id", "n_tracker_ids", "tracker_ids"])
        for gid in sorted(fragmentacao.keys()):
            tids = fragmentacao[gid]
            w.writerow([gid, len(tids), str(tids)])

    print(f"📋 CSVs salvos em: {output_dir}")


# =====================================================================
# RENDERIZAÇÃO DE VÍDEO (SLOW-MOTION)
# =====================================================================
CORES_TRACKS_BGR = [
    (107, 107, 255),  # Coral
    (196, 205, 78),   # Turquesa
    (109, 230, 255),  # Amarelo
    (92, 83, 26),     # Petróleo
    (28, 159, 255),   # Laranja
    (182, 89, 155),   # Roxo
    (219, 152, 52),   # Azul
    (113, 204, 46),   # Verde esmeralda
    (34, 126, 230),   # Laranja escuro
    (60, 76, 231),    # Vermelho
    (15, 196, 241),   # Dourado
    (173, 68, 142),   # Violeta
    (255, 192, 203),  # Rosa
    (0, 215, 255),    # Ouro
    (255, 144, 30),   # Dodger blue
]


def obter_cor_track_bgr(track_id: int):
    return CORES_TRACKS_BGR[int(track_id) % len(CORES_TRACKS_BGR)]


def identificar_falhas_deteccao_gt(
    gt_por_frame: dict,
    resultado_det: dict,
    min_conf_limiar: float,
    gt_stats: dict,
    area_entrada_efetiva: tuple = None,
    resultado_tracker: dict = None,
    fps_video: float = 120.0,
    largura_frame: float = 720.0,
) -> dict:
    """Identifica frames com falha (miss/FN ou confiança abaixo do limiar) para cada GT ID real."""
    # Calcular largura média das caixas do GT para calibrar a zona da borda direita
    larguras_boxes_gt = []
    for fid_scan, gts_scan in gt_por_frame.items():
        for g_scan in gts_scan:
            box_scan = g_scan.get("bbox") or g_scan.get("bbox_xyxy")
            if box_scan:
                w_box = float(box_scan[2] - box_scan[0])
                if w_box > 0:
                    larguras_boxes_gt.append(w_box)
    media_largura_box = float(np.mean(larguras_boxes_gt)) if larguras_boxes_gt else 53.0
    limiar_borda_x = float(largura_frame) - media_largura_box

    tp_det_map = {}
    if resultado_det and resultado_det.get("tp"):
        for m in resultado_det["tp"]:
            tp_det_map[(m["gt_id"], m["frame_id"])] = m

    tp_tr_map = {}
    if resultado_tracker and resultado_tracker.get("tp"):
        for m in resultado_tracker["tp"]:
            tp_tr_map[(m["gt_id"], m["frame_id"])] = m

    mapa_falhas = {}
    for gid in sorted(gt_stats["ids"]):
        falhas_gid = []
        frames_gt_gid = sorted([fid for fid, gts in gt_por_frame.items() if any(g["gt_id"] == gid for g in gts)])
        for fid in frames_gt_gid:
            g_match = next((g for g in gt_por_frame[fid] if g["gt_id"] == gid), None)
            if not g_match:
                continue

            g_box = g_match.get("bbox") or g_match.get("bbox_xyxy")
            cx = (g_box[0] + g_box[2]) / 2.0
            cy = (g_box[1] + g_box[3]) / 2.0
            dentro_entrada = ponto_em_area((cx, cy), area_entrada_efetiva) if area_entrada_efetiva else False

            # Borda lateral direita: abelha cortada pelo limite direito ou dentro da faixa de entrada lateral
            na_borda_direita = (g_box[2] >= float(largura_frame)) or (g_box[0] >= limiar_borda_x)

            tp_det = tp_det_map.get((gid, fid))
            tp_tr = tp_tr_map.get((gid, fid))

            if tp_det is None:
                falhas_gid.append({
                    "gt_id": gid,
                    "frame_id": fid,
                    "tempo_s": fid / fps_video,
                    "tipo": "miss_fn",
                    "descricao": "Abelha Real não detectada pelo modelo (FN)",
                    "conf": 0.0,
                    "iou": 0.0,
                    "gt_bbox": g_box,
                    "det_bbox": None,
                    "dentro_entrada": dentro_entrada,
                    "na_borda_direita": na_borda_direita,
                    "limiar_borda_x": limiar_borda_x,
                    "media_largura_box": media_largura_box,
                    "tracked_id": tp_tr["track_id"] if tp_tr else None,
                    "tracked_conf": tp_tr["conf"] if tp_tr else None,
                })
            elif float(tp_det["conf"]) < min_conf_limiar:
                falhas_gid.append({
                    "gt_id": gid,
                    "frame_id": fid,
                    "tempo_s": fid / fps_video,
                    "tipo": "baixa_confianca",
                    "descricao": f"Confiança ({float(tp_det['conf']):.3f}) abaixo do limiar mínimo ({min_conf_limiar:.2f})",
                    "conf": float(tp_det["conf"]),
                    "iou": float(tp_det["iou"]),
                    "gt_bbox": g_box,
                    "det_bbox": tp_det["det_bbox"],
                    "dentro_entrada": dentro_entrada,
                    "na_borda_direita": na_borda_direita,
                    "limiar_borda_x": limiar_borda_x,
                    "media_largura_box": media_largura_box,
                    "tracked_id": tp_tr["track_id"] if tp_tr else None,
                    "tracked_conf": tp_tr["conf"] if tp_tr else None,
                })
        mapa_falhas[gid] = falhas_gid
    return mapa_falhas


def gerar_imagem_falha(
    frame: np.ndarray,
    falha: dict,
    min_conf_limiar: float,
    area_entrada_efetiva: tuple = None,
) -> np.ndarray:
    """Gera imagem anotada detalhada do frame com falha (miss ou baixa confiança) com zoom 3x PiP."""
    canvas = frame.copy()
    h, w = canvas.shape[:2]
    gid = falha["gt_id"]
    fid = falha["frame_id"]
    tipo = falha["tipo"]
    conf = falha["conf"]
    iou = falha["iou"]
    tempo_s = falha["tempo_s"]
    dentro_entrada = falha["dentro_entrada"]
    g_box = falha["gt_bbox"]
    gx1, gy1, gx2, gy2 = [int(round(v)) for v in g_box]

    # 1. Área da Entrada da Colmeia
    if area_entrada_efetiva is not None:
        e_x1, e_y1, e_x2, e_y2 = [int(round(v)) for v in area_entrada_efetiva]
        overlay_ent = canvas.copy()
        cv2.rectangle(overlay_ent, (e_x1, e_y1), (e_x2, e_y2), (0, 215, 255), -1)
        cv2.addWeighted(overlay_ent, 0.12, canvas, 0.88, 0, canvas)
        cv2.rectangle(canvas, (e_x1, e_y1), (e_x2, e_y2), (0, 215, 255), 1, cv2.LINE_AA)

    # 2. Bounding Box do Ground Truth (Verde-limão)
    cv2.rectangle(canvas, (gx1, gy1), (gx2, gy2), (50, 205, 50), 2, cv2.LINE_AA)
    lbl_gt = f"GT #{gid} (Real)"
    (gw, gh), _ = cv2.getTextSize(lbl_gt, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
    cv2.rectangle(canvas, (gx1, max(0, gy1 - gh - 6)), (gx1 + gw + 6, gy1), (50, 205, 50), -1)
    cv2.putText(canvas, lbl_gt, (gx1 + 3, gy1 - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)

    # 3. Predição do modelo ou marcador de Miss
    if tipo == "baixa_confianca" and falha["det_bbox"] is not None:
        dx1, dy1, dx2, dy2 = [int(round(v)) for v in falha["det_bbox"]]
        cv2.rectangle(canvas, (dx1, dy1), (dx2, dy2), (0, 140, 255), 2, cv2.LINE_AA)
        lbl_det = f"Pred conf={conf:.3f} IoU={iou:.2f} (< {min_conf_limiar:.2f})"
        (dw, dh), _ = cv2.getTextSize(lbl_det, cv2.FONT_HERSHEY_SIMPLEX, 0.40, 1)
        cv2.rectangle(canvas, (dx1, max(0, dy1 - dh - 6)), (dx1 + dw + 6, dy1), (0, 140, 255), -1)
        cv2.putText(canvas, lbl_det, (dx1 + 3, dy1 - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (255, 255, 255), 1, cv2.LINE_AA)
    else:
        lbl_miss = "FAILURE: NOT DETECTED (MISS / FN)"
        (mw, mh), _ = cv2.getTextSize(lbl_miss, cv2.FONT_HERSHEY_SIMPLEX, 0.40, 1)
        cv2.rectangle(canvas, (gx1, min(h, gy2)), (gx1 + mw + 6, min(h, gy2 + mh + 6)), (40, 40, 220), -1)
        cv2.putText(canvas, lbl_miss, (gx1 + 3, min(h, gy2 + mh + 3)), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (255, 255, 255), 1, cv2.LINE_AA)

    # 4. Top Status Header (Dark Bar)
    header_h = 56
    overlay_top = canvas.copy()
    cv2.rectangle(overlay_top, (0, 0), (w, header_h), (15, 15, 20), -1)
    cv2.addWeighted(overlay_top, 0.85, canvas, 0.15, 0, canvas)
    cv2.line(canvas, (0, header_h), (w, header_h), (60, 60, 70), 1)

    na_borda_direita = falha.get("na_borda_direita", False)
    if dentro_entrada:
        local_str = "INSIDE ENTRANCE"
        local_col = (0, 215, 255)
    elif na_borda_direita:
        local_str = "IMAGE BORDER (RIGHT EDGE - PARTIAL BEE)"
        local_col = (255, 180, 50)
    else:
        local_str = "FREE FLIGHT (OUTSIDE ENTRANCE)"
        local_col = (200, 200, 200)

    if tipo == "miss_fn":
        st_title = "FAILURE: MISS / FN (Real Bee Not Detected)"
        st_col = (60, 60, 240)
    else:
        st_title = f"FAILURE: LOW CONFIDENCE (conf={conf:.3f} < threshold {min_conf_limiar:.2f})"
        st_col = (0, 165, 255)

    cv2.putText(canvas, f"FRAME {fid:05d} ({tempo_s:.2f}s) | GT #{gid} | {st_title}",
                (14, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.44, st_col, 1, cv2.LINE_AA)

    tr_info = f"Tracker: ID #{falha['tracked_id']}" if falha['tracked_id'] is not None else "Tracker: No Track"
    cv2.putText(canvas, f"Location: {local_str} | {tr_info} | Min Conf: {min_conf_limiar:.2f}",
                (14, 44), cv2.FONT_HERSHEY_SIMPLEX, 0.40, local_col, 1, cv2.LINE_AA)

    # 5. Picture-in-Picture (PiP) Zoom 3x Inset no canto superior esquerdo (alinhado abaixo do cabeçalho)
    try:
        bcx = int((gx1 + gx2) / 2)
        bcy = int((gy1 + gy2) / 2)
        raio = max(35, int(max(gx2 - gx1, gy2 - gy1) * 1.0))
        rx1, rx2 = max(0, bcx - raio), min(w, bcx + raio)
        ry1, ry2 = max(0, bcy - raio), min(h, bcy + raio)
        crop = frame[ry1:ry2, rx1:rx2]

        if crop.size > 0 and crop.shape[0] > 5 and crop.shape[1] > 5:
            zoom_size = 180
            zoom_img = cv2.resize(crop, (zoom_size, zoom_size), interpolation=cv2.INTER_CUBIC)

            pip_x1 = 12
            pip_y1 = header_h + 10  # Alinhado no canto superior esquerdo logo abaixo da legenda
            pip_x2 = pip_x1 + zoom_size
            pip_y2 = pip_y1 + zoom_size

            cv2.rectangle(canvas, (pip_x1 - 2, pip_y1 - 2), (pip_x2 + 2, pip_y2 + 2), (20, 20, 20), -1)
            canvas[pip_y1:pip_y2, pip_x1:pip_x2] = zoom_img
            cv2.rectangle(canvas, (pip_x1, pip_y1), (pip_x2, pip_y2), (50, 205, 50), 2, cv2.LINE_AA)

            z_lbl = f"Zoom 3x (GT #{gid})"
            (zw, zh), _ = cv2.getTextSize(z_lbl, cv2.FONT_HERSHEY_SIMPLEX, 0.36, 1)
            cv2.rectangle(canvas, (pip_x1, pip_y1), (pip_x1 + zw + 6, pip_y1 + zh + 6), (20, 20, 20), -1)
            cv2.putText(canvas, z_lbl, (pip_x1 + 3, pip_y1 + zh + 2), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (50, 255, 50), 1, cv2.LINE_AA)
    except Exception:
        pass

    return canvas


def salvar_relatorio_falhas_gt_id(
    gid: int,
    falhas_gid: list,
    total_frames_gt: int,
    pasta_id: str,
    min_conf_limiar: float,
    tracker_nome: str,
    video_nome: str = None,
    html_nome: str = None,
) -> str:
    """Gera um relatório forense Markdown específico das falhas para o GT ID."""
    qtd_miss = sum(1 for f in falhas_gid if f["tipo"] == "miss_fn")
    qtd_baixa = sum(1 for f in falhas_gid if f["tipo"] == "baixa_confianca")
    qtd_borda = sum(1 for f in falhas_gid if f.get("na_borda_direita", False))
    qtd_total_falhas = len(falhas_gid)
    taxa_falha = (qtd_total_falhas / total_frames_gt * 100) if total_frames_gt > 0 else 0.0
    taxa_sucesso = 100.0 - taxa_falha

    linhas = []
    linhas.append(f"# 🔍 Análise Forense de Falhas — Ground Truth ID #{gid}\n")
    linhas.append(f"- **ID Real Monitorado:** `GT #{gid}`")
    linhas.append(f"- **Total de Frames de Vida Real:** {total_frames_gt}")
    linhas.append(f"- **Limiar Mínimo de Confiança:** `{min_conf_limiar:.2f}`")
    linhas.append(f"- **Tracker:** `{tracker_nome}`\n")

    linhas.append("## 📊 Resumo de Qualidade de Detecção\n")
    linhas.append("| Métrica | Quantidade | Percentual (%) |")
    linhas.append("| :--- | :---: | :---: |")
    linhas.append(f"| ✅ **Detecções Válidas (conf ≥ {min_conf_limiar:.2f})** | {total_frames_gt - qtd_total_falhas} | {taxa_sucesso:.1f}% |")
    linhas.append(f"| ❌ **Não Detectado (Miss / FN)** | {qtd_miss} | {(qtd_miss / total_frames_gt * 100) if total_frames_gt else 0:.1f}% |")
    linhas.append(f"| ⚠️ **Baixa Confiança (conf < {min_conf_limiar:.2f})** | {qtd_baixa} | {(qtd_baixa / total_frames_gt * 100) if total_frames_gt else 0:.1f}% |")
    linhas.append(f"| 🟦 **Falhas na Borda da Imagem (Imagem Parcial)** | {qtd_borda} | {(qtd_borda / qtd_total_falhas * 100) if qtd_total_falhas else 0:.1f}% das falhas |")
    linhas.append(f"| 🔬 **Total de Frames com Falha** | {qtd_total_falhas} | {taxa_falha:.1f}% |\n")

    if qtd_borda > 0 and falhas_gid:
        media_w = falhas_gid[0].get("media_largura_box", 53.0)
        lim_x = falhas_gid[0].get("limiar_borda_x", 667.0)
        pct_borda_falhas = (qtd_borda / qtd_total_falhas * 100) if qtd_total_falhas else 0.0
        linhas.append(
            f"> [!NOTE]\n"
            f"> **Diagnóstico de Borda da Imagem (Imagem Parcial):**\n"
            f"> **{qtd_borda}** das **{qtd_total_falhas}** falhas deste ID ({pct_borda_falhas:.1f}%) ocorreram na faixa de entrada da lateral direita (x ≥ {lim_x:.0f}px), que corresponde à largura média das abelhas ({media_w:.1f}px). Nesses frames, a abelha estava entrando no campo de visão com apenas uma fração do corpo ou ponta da asa visível, explicando de forma fisicamente coerente a confiança reduzida ou miss inicial do detector.\n"
        )

    linhas.append("## 📁 Arquivos Deste ID\n")
    if video_nome:
        linhas.append(f"- 📹 **Vídeo Câmera Lenta:** [{video_nome}]({video_nome})")
    if html_nome:
        linhas.append(f"- 📈 **Gráfico Interativo Plotly:** [{html_nome}]({html_nome})")
    linhas.append(f"- 🖼️ **Pasta de Imagens das Falhas:** [frames_falha/](frames_falha/)\n")

    linhas.append("## 📋 Registro Granular dos Frames com Falha\n")
    if not falhas_gid:
        linhas.append(f"> [!TIP]\n> **Excelente!** Nenhuma falha detectada para o GT ID #{gid}. O detector manteve confiança ≥ {min_conf_limiar:.2f} em 100% dos frames reais da abelha.\n")
    else:
        linhas.append("| Frame | Tempo (s) | Tipo de Falha | Confiança | IoU Match | Localização | Status Tracker | Imagem Anotada |")
        linhas.append("| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |")
        for f in falhas_gid:
            tipo_label = "❌ Miss / FN" if f["tipo"] == "miss_fn" else "⚠️ Baixa Conf"
            conf_str = f"`{f['conf']:.4f}`" if f["tipo"] == "baixa_confianca" else "—"
            iou_str = f"`{f['iou']:.4f}`" if f["tipo"] == "baixa_confianca" else "—"
            if f["dentro_entrada"]:
                loc_str = "🟡 Área da Entrada"
            elif f.get("na_borda_direita", False):
                loc_str = "🟦 Borda Direita (Parcial)"
            else:
                loc_str = "Centro / Fora Entrada"
            tr_str = f"ID #{f['tracked_id']}" if f["tracked_id"] is not None else "❌ Sem Track"
            img_nome = f"frame_{f['frame_id']:05d}_{f['tipo']}.png"
            linhas.append(
                f"| `{f['frame_id']}` | `{f['tempo_s']:.2f}s` | {tipo_label} | {conf_str} | {iou_str} | {loc_str} | {tr_str} | [{img_nome}](frames_falha/{img_nome}) |"
            )
        linhas.append("")

    report_id_path = os.path.join(pasta_id, f"analise_falhas_gt_id_{gid}.md")
    with open(report_id_path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(linhas))
    return report_id_path


def extrair_frames_falha_standalone(
    video_path: str,
    mapa_falhas: dict,
    output_dir: str,
    min_conf_limiar: float,
    roi=None,
    area_entrada=None,
):
    """Extrai e salva imagens anotadas dos frames de falha quando a gravação de vídeo não está habilitada."""
    falhas_por_frame = defaultdict(list)
    if mapa_falhas:
        for gid_f, f_list in mapa_falhas.items():
            for falha in f_list:
                falhas_por_frame[falha["frame_id"]].append(falha)

    if not falhas_por_frame:
        print("   ℹ️  Nenhuma falha para extrair frames.")
        return

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Não foi possível abrir o vídeo para extração de frames de falha: {video_path}")
        return

    x0, y0 = 0, 0
    crop_roi = False
    if roi is not None:
        if isinstance(roi, str):
            parts = [int(p.strip()) for p in roi.split(",") if p.strip()]
            x0, y0 = parts[0], parts[1]
            crop_roi = True
        elif isinstance(roi, (list, tuple)):
            x0, y0 = int(roi[0]), int(roi[1])
            crop_roi = True

    area_entrada_efetiva = None
    if area_entrada is not None:
        area_entrada_efetiva = ajustar_area_entrada_roi(area_entrada, roi) if crop_roi else parse_coordenadas(area_entrada)

    w_out = 720 if crop_roi else int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h_out = 720 if crop_roi else int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frames_alvo = sorted(falhas_por_frame.keys())
    print(f"   🖼️  Extraindo {sum(len(v) for v in falhas_por_frame.values())} imagens de falha em {len(frames_alvo)} frames distintos...")

    fid = 1
    with tqdm(total=total_frames, desc="🖼️ Extraindo falhas", unit="frame") as pbar:
        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                break
            if fid in falhas_por_frame:
                frame_crop = frame[y0 : y0 + h_out, x0 : x0 + w_out] if crop_roi else frame
                for falha in falhas_por_frame[fid]:
                    gid_f = falha["gt_id"]
                    tipo_f = falha["tipo"]
                    pasta_falha = os.path.join(output_dir, f"gt_id_{gid_f}", "frames_falha")
                    os.makedirs(pasta_falha, exist_ok=True)
                    img_f = gerar_imagem_falha(frame_crop, falha, min_conf_limiar, area_entrada_efetiva)
                    out_img_p = os.path.join(pasta_falha, f"frame_{fid:05d}_{tipo_f}.png")
                    cv2.imwrite(out_img_p, img_f)
            pbar.update(1)
            fid += 1

    cap.release()
    print("   ✅ Imagens de falha salvas com sucesso.")


def renderizar_video_tracking(
    video_path: str,
    tracker_results: dict,
    gt_por_frame: dict,
    output_video_path: str,
    output_dir: str = None,
    roi=None,
    area_entrada=None,
    fps_original: float = 120.0,
    slow_motion_factor: float = 12.0,
    mostrar_gt: bool = True,
    tamanho_rastro: int = 45,
    placar_acumulado_por_frame: dict = None,
    resultado_tracker: dict = None,
    resultado_det: dict = None,
    salvar_videos_por_id: bool = True,
    output_dir_videos_id: str = None,
    margem_frames_id: int = 30,
    salvar_frames_falha: bool = True,
    mapa_falhas: dict = None,
    min_conf_limiar: float = 0.15,
):
    """Gera o vídeo anotado completo (todas as abelhas) e vídeos específicos para cada GT ID real,
    onde aparecem apenas a caixa real e as estimadas pelo modelo para o ID monitorado, em câmera lenta.
    Também salva imagens detalhadas dos frames com falha (miss/baixa confiança).
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Não foi possível abrir o vídeo para renderização: {video_path}")
        return None, []

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps_in = cap.get(cv2.CAP_PROP_FPS) or fps_original
    fps_out = max(1.0, round(fps_in / slow_motion_factor, 2))

    # Parse ROI
    x0, y0 = 0, 0
    crop_roi = False
    if roi is not None:
        if isinstance(roi, str):
            parts = [int(p.strip()) for p in roi.split(",") if p.strip()]
            x0, y0 = parts[0], parts[1]
            crop_roi = True
        elif isinstance(roi, (list, tuple)):
            x0, y0 = int(roi[0]), int(roi[1])
            crop_roi = True

    # Parse Área de Entrada da Colmeia
    area_entrada_efetiva = None
    if area_entrada is not None:
        area_entrada_efetiva = ajustar_area_entrada_roi(area_entrada, roi) if crop_roi else parse_coordenadas(area_entrada)

    w_out = 720 if crop_roi else int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h_out = 720 if crop_roi else int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = None
    if output_video_path:
        writer = cv2.VideoWriter(output_video_path, fourcc, fps_out, (w_out, h_out))
        if not writer.isOpened():
            print(f"❌ Erro ao criar VideoWriter para: {output_video_path}")
            cap.release()
            return None, []

    # Mapeamentos e inicialização dos vídeos individuais por GT ID
    tp_tracker_map = {}
    if resultado_tracker and resultado_tracker.get("tp"):
        for m in resultado_tracker["tp"]:
            tp_tracker_map[(m["gt_id"], m["frame_id"])] = m

    tp_det_map = {}
    if resultado_det and resultado_det.get("tp"):
        for m in resultado_det["tp"]:
            tp_det_map[(m["gt_id"], m["frame_id"])] = m

    frames_gt_map = defaultdict(list)
    for f, gts in gt_por_frame.items():
        for g in gts:
            frames_gt_map[g["gt_id"]].append(f)

    gt_ids = sorted(list(frames_gt_map.keys()))
    writers_id = {}
    videos_id_paths = []

    if salvar_videos_por_id and (output_dir or output_dir_videos_id) and gt_ids:
        for gid in gt_ids:
            if output_dir:
                pasta_id = os.path.join(output_dir, f"gt_id_{gid}")
                os.makedirs(pasta_id, exist_ok=True)
                out_p = os.path.join(pasta_id, f"video_tracking_gt_id_{gid}.mp4")
            else:
                os.makedirs(output_dir_videos_id, exist_ok=True)
                out_p = os.path.join(output_dir_videos_id, f"video_tracking_gt_id_{gid}.mp4")

            f_list = frames_gt_map[gid]
            f_min, f_max = min(f_list), max(f_list)
            if margem_frames_id < 0:
                f_start, f_end = 1, total_frames
            else:
                f_start = max(1, f_min - margem_frames_id)
                f_end = min(total_frames, f_max + margem_frames_id)

            writers_id[gid] = {
                "gt_id": gid,
                "path": out_p,
                "writer": None,
                "f_start": f_start,
                "f_end": f_end,
                "total_frames_gt": len(f_list),
                "rastro_gt": [],
                "rastro_pred": [],
            }
            videos_id_paths.append(out_p)

    falhas_por_frame = defaultdict(list)
    if salvar_frames_falha and mapa_falhas:
        for gid_f, f_list in mapa_falhas.items():
            for falha in f_list:
                falhas_por_frame[falha["frame_id"]].append(falha)

    print(f"\n🎬 Renderizando vídeos de rastreamento em câmera lenta (1/{int(slow_motion_factor)}x - {fps_out:.1f} FPS)...")
    print(f"   📹 Vídeo Completo: {output_video_path}")
    if videos_id_paths:
        print(f"   🔬 Vídeos por GT ID: {len(videos_id_paths)} vídeos específicos organizados nas pastas individuais (gt_id_<ID>/)")
    if salvar_frames_falha and falhas_por_frame:
        print(f"   🖼️  Frames de falha: {sum(len(v) for v in falhas_por_frame.values())} imagens com zoom 3x ativadas")

    # Histórico de posições por track_id no vídeo completo: {track_id: [(cx, cy), ...]}
    historico_rastros = defaultdict(list)
    frames_desde_ultimo_visto = defaultdict(int)

    fid = 1
    with tqdm(total=total_frames, desc=f"🎬 Renderizando ({fps_out:.1f} FPS)", unit="frame") as pbar:
        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                break

            # Recorte de ROI para focar exatamente na área avaliada
            if crop_roi:
                frame = frame[y0 : y0 + h_out, x0 : x0 + w_out]

            canvas = frame.copy()

            # 0. Desenhar Área de Entrada da Colmeia (destaque âmbar translúcido)
            if area_entrada_efetiva is not None:
                e_x1, e_y1, e_x2, e_y2 = [int(round(v)) for v in area_entrada_efetiva]
                overlay_ent = canvas.copy()
                cv2.rectangle(overlay_ent, (e_x1, e_y1), (e_x2, e_y2), (0, 215, 255), -1)
                cv2.addWeighted(overlay_ent, 0.15, canvas, 0.85, 0, canvas)
                cv2.rectangle(canvas, (e_x1, e_y1), (e_x2, e_y2), (0, 215, 255), 2, cv2.LINE_AA)
                label_ent = "Entrada da Colmeia"
                (etw, eth), _ = cv2.getTextSize(label_ent, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)
                cv2.rectangle(canvas, (e_x1, max(0, e_y1 - eth - 4)), (e_x1 + etw + 4, e_y1), (0, 215, 255), -1)
                cv2.putText(canvas, label_ent, (e_x1 + 2, max(eth, e_y1 - 2)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 1, cv2.LINE_AA)

            # 1. Desenhar Ground Truth se habilitado (retângulo verde-limão)
            if mostrar_gt and fid in gt_por_frame:
                for g in gt_por_frame[fid]:
                    g_box = g.get("bbox") or g.get("bbox_xyxy")
                    gx1, gy1, gx2, gy2 = [int(round(v)) for v in g_box]
                    gt_id = g["gt_id"]
                    cv2.rectangle(canvas, (gx1, gy1), (gx2, gy2), (50, 205, 50), 1, cv2.LINE_AA)
                    cv2.putText(
                        canvas, f"GT:{gt_id}", (gx1, max(gy1 - 4, 12)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (50, 205, 50), 1, cv2.LINE_AA
                    )

            # 2. Tracks ativos no frame (vídeo completo)
            tracks_atuais = tracker_results.get(fid, [])
            tids_ativos_frame = set()

            for t in tracks_atuais:
                tid = t["track_id"]
                tids_ativos_frame.add(tid)
                frames_desde_ultimo_visto[tid] = 0
                t_box = t.get("bbox") or t.get("bbox_xyxy")
                bx1, by1, bx2, by2 = [int(round(v)) for v in t_box]
                conf = float(t.get("conf", 1.0))
                cor = obter_cor_track_bgr(tid)

                cx = int((bx1 + bx2) / 2)
                cy = int((by1 + by2) / 2)
                historico_rastros[tid].append((cx, cy))
                if len(historico_rastros[tid]) > tamanho_rastro:
                    historico_rastros[tid].pop(0)

                # Desenhar Bounding Box do Tracker
                cv2.rectangle(canvas, (bx1, by1), (bx2, by2), cor, 2, cv2.LINE_AA)

                # Label com fundo preenchido
                label = f"ID {tid} ({conf:.2f})"
                (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
                label_y1 = max(by1 - th - 6, 0)
                label_y2 = label_y1 + th + 6
                label_x2 = min(bx1 + tw + 6, w_out)
                cv2.rectangle(canvas, (bx1, label_y1), (label_x2, label_y2), cor, -1)
                cv2.putText(
                    canvas, label, (bx1 + 3, label_y2 - 4),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA
                )

            # 3. Desenhar rastros de trajetória com suavização de espessura (vídeo completo)
            for tid, pontos in list(historico_rastros.items()):
                if tid not in tids_ativos_frame:
                    frames_desde_ultimo_visto[tid] += 1
                    if frames_desde_ultimo_visto[tid] > 20:
                        del historico_rastros[tid]
                        del frames_desde_ultimo_visto[tid]
                        continue

                cor = obter_cor_track_bgr(tid)
                n_pts = len(pontos)
                for i in range(1, n_pts):
                    pt1 = pontos[i - 1]
                    pt2 = pontos[i]
                    espessura = max(1, int(1 + 2 * (i / n_pts)))
                    cv2.line(canvas, pt1, pt2, cor, espessura, cv2.LINE_AA)

            # 4. HUD informativo no canto superior (vídeo completo)
            has_placar = placar_acumulado_por_frame is not None
            hud_w = 420 if has_placar else 320
            hud_h = 98 if has_placar else 75
            overlay = canvas.copy()
            cv2.rectangle(overlay, (10, 10), (10 + hud_w, 10 + hud_h), (20, 20, 20), -1)
            cv2.addWeighted(overlay, 0.70, canvas, 0.30, 0, canvas)
            cv2.rectangle(canvas, (10, 10), (10 + hud_w, 10 + hud_h), (80, 80, 80), 1, cv2.LINE_AA)

            tempo_real_s = fid / fps_in
            cv2.putText(
                canvas, f"Frame: {fid}/{total_frames} ({tempo_real_s:.2f}s real)",
                (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA
            )
            cv2.putText(
                canvas, f"Camera Lenta: {fps_out:.1f} FPS (1/{int(slow_motion_factor)}x)",
                (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 230, 255), 1, cv2.LINE_AA
            )
            gt_count = len(gt_por_frame.get(fid, []))
            tr_count = len(tracks_atuais)
            cv2.putText(
                canvas, f"Tracker: {tr_count} ativas" + (f" | GT: {gt_count}" if mostrar_gt else ""),
                (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (180, 255, 180), 1, cv2.LINE_AA
            )

            # Placar de Fluxo de Abelhas (como no mota_eval)
            if has_placar:
                placar = placar_acumulado_por_frame.get(fid, {"entrando": 0, "saindo": 0, "incerto": 0})
                hud_placar = f"ENTRANDO: {placar['entrando']} | SAINDO: {placar['saindo']} | INCERTO: {placar['incerto']}"
                cv2.putText(
                    canvas, hud_placar,
                    (20, 91), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (0, 255, 255), 2, cv2.LINE_AA
                )

            if writer is not None:
                writer.write(canvas)

            # 5. Renderizar vídeos específicos para cada GT ID (apenas caixas reais e estimadas para o ID monitorado)
            if writers_id:
                for gid, w_info in writers_id.items():
                    if w_info["f_start"] <= fid <= w_info["f_end"]:
                        if w_info["writer"] is None:
                            w_info["writer"] = cv2.VideoWriter(w_info["path"], fourcc, fps_out, (w_out, h_out))

                        canvas_id = frame.copy()

                        # A. Desenhar Área de Entrada da Colmeia
                        if area_entrada_efetiva is not None:
                            e_x1, e_y1, e_x2, e_y2 = [int(round(v)) for v in area_entrada_efetiva]
                            overlay_ent = canvas_id.copy()
                            cv2.rectangle(overlay_ent, (e_x1, e_y1), (e_x2, e_y2), (0, 215, 255), -1)
                            cv2.addWeighted(overlay_ent, 0.15, canvas_id, 0.85, 0, canvas_id)
                            cv2.rectangle(canvas_id, (e_x1, e_y1), (e_x2, e_y2), (0, 215, 255), 2, cv2.LINE_AA)
                            label_ent = "Entrada da Colmeia"
                            (etw, eth), _ = cv2.getTextSize(label_ent, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)
                            cv2.rectangle(canvas_id, (e_x1, max(0, e_y1 - eth - 4)), (e_x1 + etw + 4, e_y1), (0, 215, 255), -1)
                            cv2.putText(canvas_id, label_ent, (e_x1 + 2, max(eth, e_y1 - 2)),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 1, cv2.LINE_AA)

                        # B. Box Real do Ground Truth para este ID
                        g_match = next((g for g in gt_por_frame.get(fid, []) if g["gt_id"] == gid), None)
                        gt_center = None
                        if g_match:
                            g_box = g_match.get("bbox") or g_match.get("bbox_xyxy")
                            gx1, gy1, gx2, gy2 = [int(round(v)) for v in g_box]
                            gt_center = (int((gx1 + gx2) / 2), int((gy1 + gy2) / 2))
                            w_info["rastro_gt"].append(gt_center)
                            if len(w_info["rastro_gt"]) > tamanho_rastro * 2:
                                w_info["rastro_gt"].pop(0)

                            cv2.rectangle(canvas_id, (gx1, gy1), (gx2, gy2), (50, 205, 50), 2, cv2.LINE_AA)
                            label_gt = f"GT #{gid}"
                            (gtw, gth), _ = cv2.getTextSize(label_gt, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
                            cv2.rectangle(canvas_id, (gx1, max(0, gy1 - gth - 5)), (gx1 + gtw + 4, gy1), (50, 205, 50), -1)
                            cv2.putText(canvas_id, label_gt, (gx1 + 2, max(gth, gy1 - 3)),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)

                        # C. Box Estimada pelo Modelo (Tracker) para este ID
                        tp_t = tp_tracker_map.get((gid, fid))
                        tp_d = tp_det_map.get((gid, fid))
                        pred_center = None

                        if tp_t:
                            t_box = tp_t["det_bbox"]
                            bx1, by1, bx2, by2 = [int(round(v)) for v in t_box]
                            tid = tp_t["track_id"]
                            conf = float(tp_t["conf"])
                            iou = float(tp_t["iou"])
                            cor = obter_cor_track_bgr(tid)
                            pred_center = (int((bx1 + bx2) / 2), int((by1 + by2) / 2))
                            w_info["rastro_pred"].append((pred_center, cor))
                            if len(w_info["rastro_pred"]) > tamanho_rastro:
                                w_info["rastro_pred"].pop(0)

                            cv2.rectangle(canvas_id, (bx1, by1), (bx2, by2), cor, 2, cv2.LINE_AA)
                            label_pred = f"ID {tid} ({conf:.2f}) IoU={iou:.2f}"
                            (ptw, pth), _ = cv2.getTextSize(label_pred, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
                            lbl_y1 = max(0, by1 - pth - 6)
                            lbl_y2 = lbl_y1 + pth + 6
                            lbl_x2 = min(w_out, bx1 + ptw + 6)
                            cv2.rectangle(canvas_id, (bx1, lbl_y1), (lbl_x2, lbl_y2), cor, -1)
                            cv2.putText(canvas_id, label_pred, (bx1 + 3, lbl_y2 - 4),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)

                            status_msg = f"RASTREADO (TP) | ID: {tid} | Conf: {conf:.2f} | IoU: {iou:.2f}"
                            status_bgr = (0, 255, 128)
                        elif g_match:
                            if tp_d:
                                d_conf = float(tp_d["conf"])
                                d_iou = float(tp_d["iou"])
                                status_msg = f"PERDIDO NO TRACKER (Detector OK: conf={d_conf:.2f}, IoU={d_iou:.2f})"
                                status_bgr = (0, 165, 255)
                            else:
                                status_msg = "NÃO DETECTADO (Detector FN / Oclusão)"
                                status_bgr = (50, 50, 255)
                        else:
                            status_msg = "INTERVALO DE MARGEM (GT inativo neste frame)"
                            status_bgr = (180, 180, 180)

                        # D. Desenhar Rastros de Trajetória
                        for i in range(1, len(w_info["rastro_gt"])):
                            cv2.line(canvas_id, w_info["rastro_gt"][i - 1], w_info["rastro_gt"][i], (50, 205, 50), 1, cv2.LINE_AA)

                        for i in range(1, len(w_info["rastro_pred"])):
                            pt1, _ = w_info["rastro_pred"][i - 1]
                            pt2, c2 = w_info["rastro_pred"][i]
                            esp = max(1, int(1 + 2 * (i / max(1, len(w_info["rastro_pred"])))))
                            cv2.line(canvas_id, pt1, pt2, c2, esp, cv2.LINE_AA)

                        # E. Verificar Localização em relação à Entrada da Colmeia
                        pos_ref = pred_center or gt_center
                        loc_str = "Fora da Entrada"
                        loc_bgr = (200, 200, 200)
                        if pos_ref and area_entrada_efetiva:
                            if ponto_em_area(pos_ref, area_entrada_efetiva):
                                loc_str = "DENTRO DA ENTRADA DA COLMEIA"
                                loc_bgr = (0, 215, 255)

                        # F. HUD informativo específico para o ID monitorado
                        hud_id_w, hud_id_h = 440, 95
                        overlay_id = canvas_id.copy()
                        cv2.rectangle(overlay_id, (10, 10), (10 + hud_id_w, 10 + hud_id_h), (20, 20, 20), -1)
                        cv2.addWeighted(overlay_id, 0.75, canvas_id, 0.25, 0, canvas_id)
                        cv2.rectangle(canvas_id, (10, 10), (10 + hud_id_w, 10 + hud_id_h), (80, 80, 80), 1, cv2.LINE_AA)

                        cv2.putText(
                            canvas_id, f"Frame: {fid}/{total_frames} ({tempo_real_s:.2f}s) | 1/{int(slow_motion_factor)}x ({fps_out:.1f} FPS)",
                            (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA
                        )
                        cv2.putText(
                            canvas_id, f"MONITORANDO: GT ID #{gid} (Total: {w_info['total_frames_gt']} frames reais)",
                            (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (50, 255, 50), 1, cv2.LINE_AA
                        )
                        cv2.putText(
                            canvas_id, f"Status: {status_msg}",
                            (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.38, status_bgr, 1, cv2.LINE_AA
                        )
                        cv2.putText(
                            canvas_id, f"Local: {loc_str}",
                            (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.38, loc_bgr, 1, cv2.LINE_AA
                        )

                        w_info["writer"].write(canvas_id)

                        if fid == w_info["f_end"]:
                            w_info["writer"].release()
                            w_info["writer"] = None

            # 6. Salvar frames anotados de falha (miss/baixa confiança) se habilitado
            if salvar_frames_falha and output_dir and falhas_por_frame and fid in falhas_por_frame:
                for falha_item in falhas_por_frame[fid]:
                    gid_f = falha_item["gt_id"]
                    tipo_f = falha_item["tipo"]
                    pasta_falha = os.path.join(output_dir, f"gt_id_{gid_f}", "frames_falha")
                    os.makedirs(pasta_falha, exist_ok=True)
                    img_falha = gerar_imagem_falha(frame, falha_item, min_conf_limiar, area_entrada_efetiva)
                    out_img_p = os.path.join(pasta_falha, f"frame_{fid:05d}_{tipo_f}.png")
                    cv2.imwrite(out_img_p, img_falha)

            pbar.update(1)
            fid += 1

    cap.release()
    if writer is not None:
        writer.release()
        if output_video_path:
            otimizar_video_mp4(output_video_path)

    for w_info in writers_id.values():
        if w_info["writer"] is not None:
            w_info["writer"].release()
            w_info["writer"] = None
            if "path" in w_info:
                otimizar_video_mp4(w_info["path"])

    if output_video_path and writer is not None:
        print(f"   ✅ Vídeo completo salvo em: {output_video_path}")
    if videos_id_paths:
        print(f"   ✅ {len(videos_id_paths)} vídeos específicos salvos nas pastas individuais (gt_id_<ID>/)")
    if salvar_frames_falha and falhas_por_frame:
        total_img_falhas = sum(len(v) for v in falhas_por_frame.values())
        print(f"   ✅ {total_img_falhas} imagens de falha salvas em suas respectivas pastas (gt_id_<ID>/frames_falha/)")

    return output_video_path, videos_id_paths


# =====================================================================
# GRÁFICOS INTERATIVOS PLOTLY (HTML) — CICLO DE VIDA E CONFIANÇA
# =====================================================================
CORES_TRACKS_HEX = [
    "#e74c3c", "#3498db", "#2ecc71", "#9b59b6", "#f39c12",
    "#1abc9c", "#d35400", "#e67e22", "#27ae60", "#2980b9",
    "#8e44ad", "#16a085", "#f1c40f", "#c0392b", "#e91e63",
    "#00bcd4", "#ff5722", "#795548", "#607d8b", "#9c27b0"
]


def _obter_cor_track_hex(track_id):
    if track_id is None or track_id == "Sem Track":
        return "#7f8c8d"
    return CORES_TRACKS_HEX[int(track_id) % len(CORES_TRACKS_HEX)]


def _gerar_html_template_plotly(dados_grafico: dict, titulo: str, subtitulo: str = "") -> str:
    data_json = json.dumps(dados_grafico["data"], ensure_ascii=False)
    layout_json = json.dumps(dados_grafico["layout"], ensure_ascii=False)
    config_json = json.dumps(dados_grafico.get("config", {"responsive": True, "displayModeBar": True}), ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{titulo}</title>
    <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
            background-color: #0d1117;
            color: #c9d1d9;
            margin: 0;
            padding: 24px;
        }}
        .header {{
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 18px 24px;
            margin-bottom: 20px;
        }}
        .header h1 {{ margin: 0 0 8px 0; font-size: 22px; color: #58a6ff; }}
        .header p {{ margin: 4px 0; font-size: 14px; color: #8b949e; }}
        .badges {{ margin-top: 10px; display: flex; flex-wrap: wrap; gap: 8px; }}
        .badge {{
            padding: 4px 10px;
            font-size: 12px;
            font-weight: 600;
            border-radius: 12px;
        }}
        .badge-real {{ background: rgba(46, 204, 113, 0.2); color: #2ecc71; border: 1px solid #2ecc71; }}
        .badge-entry {{ background: rgba(241, 196, 15, 0.2); color: #f1c40f; border: 1px solid #f1c40f; }}
        .badge-switch {{ background: rgba(231, 76, 60, 0.2); color: #e74c3c; border: 1px solid #e74c3c; }}
        .badge-thresh {{ background: rgba(230, 126, 34, 0.2); color: #e67e22; border: 1px solid #e67e22; }}
        .chart-box {{
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 16px;
            box-shadow: 0 4px 16px rgba(0,0,0,0.4);
        }}
        #plotly-div {{ width: 100%; height: 680px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔬 {titulo}</h1>
        <p>{subtitulo}</p>
        <div class="badges">
            <span class="badge badge-real">🟩 Ground Truth (Abelha Real)</span>
            <span class="badge badge-entry">🟨 Área da Entrada da Colmeia</span>
            <span class="badge badge-switch">⚠️ Trocas de ID do Tracker</span>
            <span class="badge badge-thresh">📏 Limiares: byte_track_thresh / min_conf</span>
        </div>
    </div>
    <div class="chart-box">
        <div id="plotly-div"></div>
    </div>
    <script>
        var pData = {data_json};
        var pLayout = {layout_json};
        var pConfig = {config_json};
        Plotly.newPlot('plotly-div', pData, pLayout, pConfig);
    </script>
</body>
</html>
"""


def _gerar_html_dashboard_todos(todos_dados: dict, output_path: str, tracker_nome: str):
    dados_json_map = {str(k): v for k, v in todos_dados.items()}
    primeiro_id = sorted(todos_dados.keys(), key=lambda x: int(x))[0] if todos_dados else "1"
    ids_options_html = "\n".join(
        f'<option value="{gid}">Ground Truth ID {gid} ({v["qtd_frames"]} frames)</option>'
        for gid, v in sorted(todos_dados.items(), key=lambda x: int(x[0]))
    )

    full_json = json.dumps(dados_json_map, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard Interativo — Ciclo de Vida & Confiança por ID</title>
    <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
            background-color: #0d1117;
            color: #c9d1d9;
            margin: 0;
            padding: 24px;
        }}
        .header {{
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 18px 24px;
            margin-bottom: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 16px;
        }}
        .header h1 {{ margin: 0 0 6px 0; font-size: 22px; color: #58a6ff; }}
        .header p {{ margin: 0; font-size: 14px; color: #8b949e; }}
        .select-box {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        select {{
            background: #21262d;
            color: #58a6ff;
            border: 1px solid #30363d;
            padding: 8px 14px;
            font-size: 15px;
            font-weight: 600;
            border-radius: 6px;
            cursor: pointer;
            outline: none;
        }}
        select:focus {{ border-color: #58a6ff; }}
        .badges {{ margin-top: 10px; display: flex; flex-wrap: wrap; gap: 8px; }}
        .badge {{
            padding: 4px 10px;
            font-size: 12px;
            font-weight: 600;
            border-radius: 12px;
        }}
        .badge-real {{ background: rgba(46, 204, 113, 0.2); color: #2ecc71; border: 1px solid #2ecc71; }}
        .badge-entry {{ background: rgba(241, 196, 15, 0.2); color: #f1c40f; border: 1px solid #f1c40f; }}
        .badge-switch {{ background: rgba(231, 76, 60, 0.2); color: #e74c3c; border: 1px solid #e74c3c; }}
        .badge-thresh {{ background: rgba(230, 126, 34, 0.2); color: #e67e22; border: 1px solid #e67e22; }}
        .chart-box {{
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 16px;
            box-shadow: 0 4px 16px rgba(0,0,0,0.4);
        }}
        #plotly-div {{ width: 100%; height: 700px; }}
    </style>
</head>
<body>
    <div class="header">
        <div>
            <h1>🔬 Dashboard Interativo — Ciclo de Vida & Confiança ({tracker_nome})</h1>
            <p>Análise de confiança do modelo, presença real e trocas de ID na área de entrada</p>
            <div class="badges">
                <span class="badge badge-real">🟩 Ground Truth (Abelha Real)</span>
                <span class="badge badge-entry">🟨 Área da Entrada da Colmeia</span>
                <span class="badge badge-switch">⚠️ Trocas de ID do Tracker</span>
                <span class="badge badge-thresh">📏 Limiares de Corte do Tracker</span>
            </div>
        </div>
        <div class="select-box">
            <label for="idSelect"><b>Selecionar Abelha:</b></label>
            <select id="idSelect" onchange="selecionarId(this.value)">
                {ids_options_html}
            </select>
        </div>
    </div>
    <div class="chart-box">
        <div id="plotly-div"></div>
    </div>
    <script>
        var todosOsDados = {full_json};
        var currentId = "{primeiro_id}";
        var pConfig = {{responsive: true, displayModeBar: true}};

        function selecionarId(idEscolhido) {{
            currentId = idEscolhido;
            var item = todosOsDados[currentId];
            if (item) {{
                Plotly.react('plotly-div', item.data, item.layout, pConfig);
            }}
        }}

        // Inicializar com o primeiro ID
        if (todosOsDados[currentId]) {{
            Plotly.newPlot('plotly-div', todosOsDados[currentId].data, todosOsDados[currentId].layout, pConfig);
        }}
    </script>
</body>
</html>
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    return output_path


def gerar_graficos_plotly_ciclo_vida(
    resultado_det: dict,
    resultado_tracker: dict,
    gt_por_frame: dict,
    gt_stats: dict,
    tracker_config: dict,
    tracker_nome: str,
    area_entrada_efetiva: tuple,
    output_dir: str,
    largura_frame: float = 720.0,
) -> list[str]:
    """Gera gráficos interativos Plotly HTML de ciclo de vida e nível de confiança por GT ID."""
    # Calcular largura média das caixas do GT para calibrar a zona de borda direita
    larguras_boxes_gt = []
    for fid_scan, gts_scan in gt_por_frame.items():
        for g_scan in gts_scan:
            box_scan = g_scan.get("bbox") or g_scan.get("bbox_xyxy")
            if box_scan:
                w_box = float(box_scan[2] - box_scan[0])
                if w_box > 0:
                    larguras_boxes_gt.append(w_box)
    media_largura_box = float(np.mean(larguras_boxes_gt)) if larguras_boxes_gt else 53.0
    limiar_borda_x = float(largura_frame) - media_largura_box

    if tracker_nome.lower() == "bytetrack":
        track_thresh = float(tracker_config.get("byte_track_thresh", 0.35))
        thresh_label = "byte_track_thresh"
    elif tracker_nome.lower() == "ocsort":
        track_thresh = float(tracker_config.get("ocsort_det_thresh", 0.40))
        thresh_label = "ocsort_det_thresh"
    elif tracker_nome.lower() == "botsort":
        track_thresh = float(tracker_config.get("botsort_track_high_thresh", 0.40))
        thresh_label = "botsort_track_high_thresh"
    else:
        track_thresh = float(tracker_config.get("track_thresh", tracker_config.get("det_thresh", 0.35)))
        thresh_label = "det_thresh"
    min_conf_pre_tracking = float(tracker_config.get("min_conf_pre_tracking", 0.15))

    tp_det_map = defaultdict(dict)
    for t in resultado_det["tp"]:
        tp_det_map[t["gt_id"]][t["frame_id"]] = t

    tp_tr_map = defaultdict(dict)
    for t in resultado_tracker["tp"]:
        tp_tr_map[t["gt_id"]][t["frame_id"]] = t

    arquivos_html = []
    todos_dados_dashboard = {}

    for gt_id in sorted(gt_stats["ids"]):
        frames_gt = sorted([fid for fid, gts in gt_por_frame.items() if any(g["gt_id"] == gt_id for g in gts)])
        if not frames_gt:
            continue

        f_min = min(frames_gt)
        f_max = max(frames_gt)

        # Identificar frames dentro da área de entrada da colmeia
        frames_dentro_entrada = set()
        for fid in frames_gt:
            g = next((x for x in gt_por_frame[fid] if x["gt_id"] == gt_id), None)
            if g and area_entrada_efetiva:
                gbox = g.get("bbox") or g.get("bbox_xyxy")
                cx = (gbox[0] + gbox[2]) / 2.0
                cy = (gbox[1] + gbox[3]) / 2.0
                if ponto_em_area((cx, cy), area_entrada_efetiva):
                    frames_dentro_entrada.add(fid)

        # Identificar frames na borda lateral direita (entrada em cena / imagem parcial)
        frames_borda_direita = set()
        for fid in frames_gt:
            g = next((x for x in gt_por_frame[fid] if x["gt_id"] == gt_id), None)
            if g:
                gbox = g.get("bbox") or g.get("bbox_xyxy")
                if (gbox[2] >= float(largura_frame)) or (gbox[0] >= limiar_borda_x):
                    frames_borda_direita.add(fid)

        # Intervalos contínuos dentro da área da entrada
        intervalos_entrada = []
        if frames_dentro_entrada:
            f_sorted = sorted(frames_dentro_entrada)
            cur_s = f_sorted[0]
            cur_p = f_sorted[0]
            for f in f_sorted[1:]:
                if f == cur_p + 1:
                    cur_p = f
                else:
                    intervalos_entrada.append((cur_s, cur_p))
                    cur_s = f
                    cur_p = f
            intervalos_entrada.append((cur_s, cur_p))

        # Intervalos contínuos na borda lateral direita
        intervalos_borda = []
        if frames_borda_direita:
            f_sorted = sorted(frames_borda_direita)
            cur_s = f_sorted[0]
            cur_p = f_sorted[0]
            for f in f_sorted[1:]:
                if f == cur_p + 1:
                    cur_p = f
                else:
                    intervalos_borda.append((cur_s, cur_p))
                    cur_s = f
                    cur_p = f
            intervalos_borda.append((cur_s, cur_p))

        # Detectar períodos fora da câmera (gaps na presença da abelha)
        gaps_fora_camera = []
        for i in range(len(frames_gt) - 1):
            f_prev = frames_gt[i]
            f_next = frames_gt[i + 1]
            if f_next > f_prev + 1:
                gap_start = f_prev + 1
                gap_end = f_next - 1
                estava_na_entrada = f_prev in frames_dentro_entrada
                gaps_fora_camera.append({
                    "f_start": gap_start,
                    "f_end": gap_end,
                    "dentro_colmeia": estava_na_entrada,
                })

        # Detectar trocas de ID no Tracker para este GT ID
        tr_map_id = tp_tr_map[gt_id]
        trocas_id = []
        prev_tid = None
        for fid in sorted(tr_map_id.keys()):
            cur_tid = tr_map_id[fid]["track_id"]
            if prev_tid is not None and cur_tid != prev_tid:
                conf_val = tp_det_map[gt_id].get(fid, {}).get("conf", 0.5)
                dentro = fid in frames_dentro_entrada
                trocas_id.append({
                    "frame_id": fid,
                    "antigo": prev_tid,
                    "novo": cur_tid,
                    "conf": conf_val,
                    "dentro_entrada": dentro,
                })
            prev_tid = cur_tid

        # Montar séries do gráfico com quebras nos gaps fora da câmera
        gt_x = []
        gt_y = []
        gt_hover = []
        for i, fid in enumerate(frames_gt):
            if i > 0 and fid > frames_gt[i - 1] + 1:
                gt_x.append(None)
                gt_y.append(None)
                gt_hover.append(None)
            gt_x.append(fid)
            gt_y.append(1.0)
            gt_hover.append(f"Frame {fid}: Abelha Real Presente")

        det_x, det_y, det_hover, det_colors = [], [], [], []
        miss_x, miss_y, miss_hover = [], [], []

        for fid in frames_gt:
            if fid in tp_det_map[gt_id]:
                t_item = tp_det_map[gt_id][fid]
                conf = round(float(t_item["conf"]), 4)
                iou = round(float(t_item["iou"]), 4)
                tr_item = tr_map_id.get(fid)
                tid_val = tr_item["track_id"] if tr_item else "Sem Track"
                if fid in frames_dentro_entrada:
                    local_str = "Dentro da Entrada"
                elif fid in frames_borda_direita:
                    local_str = f"Borda da Imagem (Lateral Direita — Imagem Parcial)"
                else:
                    local_str = "Fora da Entrada"

                det_x.append(fid)
                det_y.append(conf)
                det_hover.append(
                    f"<b>Frame {fid}</b><br>"
                    f"Confiança: <b>{conf:.4f}</b><br>"
                    f"IoU com GT: {iou:.4f}<br>"
                    f"Tracker ID: <b>{tid_val}</b><br>"
                    f"Local: <i>{local_str}</i>"
                )
                det_colors.append(_obter_cor_track_hex(tid_val))
            else:
                miss_x.append(fid)
                miss_y.append(0.0)
                if fid in frames_borda_direita:
                    miss_hover.append(
                        f"<b>Frame {fid}: MODELO NÃO ACHOU NADA (Miss / FN)!</b><br>"
                        f"Local: <b>Borda da Imagem (Lateral Direita — Imagem Parcial)</b><br>"
                        f"<i>Ground Truth Real Presente (asa/corpo na borda x ≥ {limiar_borda_x:.0f}px)</i>"
                    )
                elif fid in frames_dentro_entrada:
                    miss_hover.append(
                        f"<b>Frame {fid}: MODELO NÃO ACHOU NADA (Miss / FN)!</b><br>"
                        f"Local: <b>Dentro da Entrada da Colmeia</b><br>"
                        f"Ground Truth Real Presente"
                    )
                else:
                    miss_hover.append(
                        f"<b>Frame {fid}: MODELO NÃO ACHOU NADA (Miss / FN)!</b><br>"
                        f"Local: Fora da Entrada<br>Ground Truth Real Presente"
                    )

        # Shapes (retângulos da entrada, borda da imagem, gaps fora da câmera e linhas de corte)
        shapes = []
        annotations = []

        # 1. Regiões e rótulos para quando a abelha está dentro da área da entrada
        for f_in, f_out in intervalos_entrada:
            shapes.append({
                "type": "rect",
                "xref": "x",
                "yref": "y",
                "x0": f_in - 0.5,
                "x1": f_out + 0.5,
                "y0": 0.0,
                "y1": 1.05,
                "fillcolor": "rgba(241, 196, 15, 0.18)",
                "line": {"color": "#f1c40f", "width": 1.5, "dash": "dot"},
                "layer": "below",
            })
            shapes.append({
                "type": "line",
                "xref": "x",
                "yref": "y",
                "x0": f_in,
                "x1": f_in,
                "y0": 0.0,
                "y1": 1.05,
                "line": {"color": "#f1c40f", "width": 1.5, "dash": "dash"},
            })
            shapes.append({
                "type": "line",
                "xref": "x",
                "yref": "y",
                "x0": f_out,
                "x1": f_out,
                "y0": 0.0,
                "y1": 1.05,
                "line": {"color": "#f1c40f", "width": 1.5, "dash": "dash"},
            })

            mid_ent = (f_in + f_out) / 2.0
            texto_ent = f"Área da entrada (F{f_in}-{f_out})" if f_in != f_out else f"Área da entrada (F{f_in})"
            annotations.append({
                "x": mid_ent,
                "y": 1.07,
                "xref": "x",
                "yref": "y",
                "text": texto_ent,
                "showarrow": False,
                "align": "center",
                "font": {"color": "#f1c40f", "size": 11, "weight": "bold"},
            })

        # 2. Regiões e rótulos para quando a abelha está na borda da imagem (lateral direita / imagem parcial)
        for f_in, f_out in intervalos_borda:
            shapes.append({
                "type": "rect",
                "xref": "x",
                "yref": "y",
                "x0": f_in - 0.5,
                "x1": f_out + 0.5,
                "y0": 0.0,
                "y1": 1.05,
                "fillcolor": "rgba(52, 152, 219, 0.16)",
                "line": {"color": "#3498db", "width": 1.5, "dash": "dot"},
                "layer": "below",
            })
            shapes.append({
                "type": "line",
                "xref": "x",
                "yref": "y",
                "x0": f_in,
                "x1": f_in,
                "y0": 0.0,
                "y1": 1.05,
                "line": {"color": "#3498db", "width": 1.5, "dash": "dash"},
            })
            shapes.append({
                "type": "line",
                "xref": "x",
                "yref": "y",
                "x0": f_out,
                "x1": f_out,
                "y0": 0.0,
                "y1": 1.05,
                "line": {"color": "#3498db", "width": 1.5, "dash": "dash"},
            })

            mid_borda = (f_in + f_out) / 2.0
            texto_borda = (
                f"Borda da Imagem (F{f_in}-{f_out})<br><span style='font-size:9px;color:#5dade2;'>Imagem Parcial (x ≥ {limiar_borda_x:.0f}px)</span>"
                if f_in != f_out else
                f"Borda da Imagem (F{f_in})<br><span style='font-size:9px;color:#5dade2;'>Imagem Parcial (x ≥ {limiar_borda_x:.0f}px)</span>"
            )
            annotations.append({
                "x": mid_borda,
                "y": 1.12,
                "xref": "x",
                "yref": "y",
                "text": texto_borda,
                "showarrow": False,
                "align": "center",
                "font": {"color": "#3498db", "size": 10, "weight": "bold"},
            })

        # 3. Regiões e rótulos para períodos fora da câmera (gaps de visibilidade)
        for gap in gaps_fora_camera:
            g_s = gap["f_start"]
            g_e = gap["f_end"]
            dentro = gap["dentro_colmeia"]

            fill_c = "rgba(155, 89, 182, 0.22)" if dentro else "rgba(108, 122, 137, 0.20)"
            border_c = "#9b59b6" if dentro else "#7f8c8d"
            sub_txt = "Dentro da Colmeia (Não Visível)" if dentro else "Fora do Campo de Visão (720x720)"
            dur_gap = g_e - g_s + 1

            shapes.append({
                "type": "rect",
                "xref": "x",
                "yref": "y",
                "x0": g_s - 0.5,
                "x1": g_e + 0.5,
                "y0": 0.0,
                "y1": 1.05,
                "fillcolor": fill_c,
                "line": {"color": border_c, "width": 1.5, "dash": "dashdot"},
                "layer": "below",
            })

            mid_gap = (g_s + g_e) / 2.0
            texto_gap = f"Fora da Câmera (F{g_s}-{g_e})<br><span style='font-size:9px;color:{border_c};'>({sub_txt} · {dur_gap}f)</span>" if g_s != g_e else f"Fora da Câmera (F{g_s})"
            annotations.append({
                "x": mid_gap,
                "y": 1.07,
                "xref": "x",
                "yref": "y",
                "text": texto_gap,
                "showarrow": False,
                "align": "center",
                "font": {"color": border_c, "size": 10, "weight": "bold"},
            })

        # Linhas horizontais de corte
        shapes.append({
            "type": "line",
            "xref": "x",
            "yref": "y",
            "x0": f_min - 2,
            "x1": f_max + 2,
            "y0": track_thresh,
            "y1": track_thresh,
            "line": {"color": "#f39c12", "width": 1.5, "dash": "dash"},
        })
        shapes.append({
            "type": "line",
            "xref": "x",
            "yref": "y",
            "x0": f_min - 2,
            "x1": f_max + 2,
            "y0": min_conf_pre_tracking,
            "y1": min_conf_pre_tracking,
            "line": {"color": "#e74c3c", "width": 1.5, "dash": "dash"},
        })

        # Rótulos horizontais de corte na margem direita
        annotations.append({
            "x": f_max + 1,
            "y": track_thresh,
            "xref": "x",
            "yref": "y",
            "text": f"{thresh_label} ({track_thresh})",
            "showarrow": False,
            "xanchor": "left",
            "font": {"color": "#f39c12", "size": 10},
        })
        annotations.append({
            "x": f_max + 1,
            "y": min_conf_pre_tracking,
            "xref": "x",
            "yref": "y",
            "text": f"min_conf ({min_conf_pre_tracking})",
            "showarrow": False,
            "xanchor": "left",
            "font": {"color": "#e74c3c", "size": 10},
        })

        # Anotações para as Trocas de ID do Tracker
        for t_sw in trocas_id:
            fid_sw = t_sw["frame_id"]
            conf_sw = t_sw["conf"]
            onde_str = "DENTRO da Entrada" if t_sw["dentro_entrada"] else "Fora da Entrada"
            annotations.append({
                "x": fid_sw,
                "y": min(0.95, max(0.15, conf_sw)),
                "xref": "x",
                "yref": "y",
                "text": f"⚠️ Troca ID: {t_sw['antigo']} ➔ {t_sw['novo']}<br>(Frame {fid_sw} | {onde_str})",
                "showarrow": True,
                "arrowhead": 2,
                "arrowsize": 1,
                "arrowcolor": "#e74c3c",
                "ax": 0,
                "ay": -45,
                "bgcolor": "#3d1618",
                "bordercolor": "#e74c3c",
                "borderwidth": 1,
                "font": {"size": 11, "color": "#f1948a"},
            })

        # Construir traces
        data_traces = [
            {
                "x": gt_x,
                "y": gt_y,
                "mode": "lines",
                "name": "Ground Truth (Presença Real)",
                "line": {"color": "#2ecc71", "width": 3, "dash": "dot"},
                "connectgaps": False,
                "hoverinfo": "text",
                "text": [f"Frame {f}: Abelha Real Presente" if f is not None else "" for f in gt_x],
            },
            {
                "x": det_x,
                "y": det_y,
                "mode": "lines+markers",
                "name": "Confiança do Modelo (RT-DETR)",
                "line": {"color": "#3498db", "width": 2.2},
                "marker": {"size": 7, "color": det_colors, "line": {"color": "#ffffff", "width": 1}},
                "hoverinfo": "text",
                "text": det_hover,
            },
        ]

        if miss_x:
            data_traces.append({
                "x": miss_x,
                "y": miss_y,
                "mode": "markers",
                "name": "Falhas do Modelo (Miss / FN)",
                "marker": {"size": 12, "symbol": "x", "color": "#e74c3c", "line": {"width": 3, "color": "#e74c3c"}},
                "hoverinfo": "text",
                "text": miss_hover,
            })

        layout = {
            "title": {
                "text": f"Ciclo de Vida & Nível de Confiança — Ground Truth ID {gt_id} ({len(frames_gt)} frames)",
                "font": {"size": 18, "color": "#58a6ff"},
            },
            "paper_bgcolor": "#161b22",
            "plot_bgcolor": "#0d1117",
            "font": {"color": "#c9d1d9", "family": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"},
            "xaxis": {
                "title": "Número do Frame",
                "gridcolor": "#21262d",
                "zerolinecolor": "#30363d",
                "showgrid": True,
                "range": [f_min - 4, f_max + 12],
            },
            "yaxis": {
                "title": "Nível de Confiança da Identificação",
                "range": [-0.08, 1.22],
                "gridcolor": "#21262d",
                "zerolinecolor": "#30363d",
                "showgrid": True,
            },
            "hovermode": "closest",
            "legend": {
                "orientation": "h",
                "y": 1.18,
                "x": 0.0,
                "font": {"color": "#c9d1d9", "size": 12},
            },
            "shapes": shapes,
            "annotations": annotations,
        }

        # Salvar HTML individual por GT ID na pasta dedicada gt_id_<ID>/
        pasta_id = os.path.join(output_dir, f"gt_id_{gt_id}")
        os.makedirs(pasta_id, exist_ok=True)
        arquivo_id = os.path.join(pasta_id, f"ciclo_vida_gt_id_{gt_id}.html")
        html_content = _gerar_html_template_plotly(
            dados_grafico={"data": data_traces, "layout": layout},
            titulo=f"Ciclo de Vida & Confiança — GT ID {gt_id}",
            subtitulo=f"Span: Frame {f_min} a {f_max} ({len(frames_gt)} frames reais) | Tracker: {tracker_nome}",
        )
        with open(arquivo_id, "w", encoding="utf-8") as f:
            f.write(html_content)
        arquivos_html.append(arquivo_id)

        todos_dados_dashboard[str(gt_id)] = {
            "qtd_frames": len(frames_gt),
            "data": data_traces,
            "layout": layout,
        }

    # Salvar Dashboard Unificado com seletor dropdown mantido na raiz do output_dir
    if todos_dados_dashboard:
        dash_path = os.path.join(output_dir, "ciclo_vida_todos_ids.html")
        _gerar_html_dashboard_todos(todos_dados_dashboard, dash_path, tracker_nome)
        arquivos_html.insert(0, dash_path)
        print(f"📊 Gráficos interativos Plotly HTML salvos por ID em: {output_dir}")
        print(f"   🌐 Dashboard unificado mantido na raiz: {dash_path}")

    return arquivos_html


# =====================================================================
# RELATÓRIO MARKDOWN
# =====================================================================
def gerar_relatorio_md(
    args, metricas_det: dict, resultado_det: dict, resultado_tracker: dict,
    gt_stats: dict, tracker_config: dict, tracker_nome: str,
    video_path: str, total_frames: int, tempo_inferencia: float, output_dir: str,
    video_renderizado_path: str = None,
    graficos_html: list = None,
    bee_stats: dict = None,
    stats_gt: dict = None,
    videos_por_id_paths: list = None,
    mapa_falhas: dict = None,
    min_conf_limiar: float = 0.15,
    relatorios_falhas_paths: dict = None,
    gops_val: float = None,
    gops_origem: str = "",
    device_efetivo: str = None,
):
    """Gera o relatório completo da auditoria em Markdown."""
    norm_path = os.path.normpath(args.model_path)
    partes_modelo = norm_path.split(os.sep)
    is_hef = args.model_path.endswith(".hef")

    if is_hef:
        descricao_modelo = os.path.splitext(os.path.basename(args.model_path))[0]
    else:
        nome_modelo_pasta = os.path.basename(os.path.dirname(os.path.dirname(args.model_path)))
        descricao_modelo = nome_modelo_pasta
        for i, p in enumerate(partes_modelo):
            if p in ("rtdetr-l", "rtdetr-x", "yolov8", "yolov9", "yolov10", "yolov11") or "rtdetr" in p:
                if i + 2 < len(partes_modelo):
                    descricao_modelo = f"{p} ({partes_modelo[i+2]})"
                else:
                    descricao_modelo = p
                break

    nome_pasta = os.path.basename(output_dir)
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    gops_str = f"`{gops_val:.2f} GOPs` ({gops_origem})" if gops_val is not None else "Não informado (defina via `--gops`)"

    linhas = []
    linhas.append(f"# 🔬 Relatório de Auditoria — {nome_pasta}\n")
    linhas.append(f"- **Teste / Execução:** `{nome_pasta}`")
    linhas.append(f"- **Modelo Avaliado:** `{descricao_modelo}` (`{args.model_path}`)")
    linhas.append(f"- **Complexidade Teórica:** {gops_str}")
    linhas.append(f"- **Data da Auditoria:** {timestamp_str}\n")

    # Configuração
    linhas.append("## 📋 Configuração do Teste\n")
    linhas.append("| Item | Valor |")
    linhas.append("| :--- | :--- |")
    linhas.append(f"| **Nome do Teste (Pasta)** | `{nome_pasta}` |")
    linhas.append(f"| **Modelo** | `{descricao_modelo}` |")
    linhas.append(f"| **Formato** | `{'Hailo Executable Format (.hef)' if is_hef else 'PyTorch (.pt)'}` |")
    linhas.append(f"| **Pesos do Modelo** | `{args.model_path}` |")
    linhas.append(f"| **Complexidade Teórica (GOPs)** | {gops_str} |")
    linhas.append(f"| **Tracker** | `{tracker_nome}` |")
    linhas.append(f"| **Tracker Config** | `{args.tracker_config}` |")
    linhas.append(f"| **Vídeo** | `{video_path}` |")
    linhas.append(f"| **Total Frames** | {total_frames} |")
    linhas.append(f"| **ROI** | `{args.roi or 'Nenhum (frame completo)'}` |")
    linhas.append(f"| **Área Entrada Colmeia** | `{args.area_entrada or 'Nenhuma'}` |")
    linhas.append(f"| **Conf Mínima (Auditoria)** | `{args.conf_audit}` |")
    linhas.append(f"| **IoU NMS** | `{args.iou_nms}` |")
    linhas.append(f"| **IoU Matching (Húngaro)** | `{args.iou_match}` |")
    linhas.append(f"| **SAHI** | `{args.slice_width}x{args.slice_height}` overlap=`{args.overlap_h}` |")
    dev_final = device_efetivo or args.device
    linhas.append(f"| **Dispositivo de Inferência** | `{dev_final}` |")
    rotulo_hardware = "NPU Hailo" if is_hef else "GPU"
    linhas.append(f"| **Tempo Inferência Hardware ({rotulo_hardware})** | `{tempo_inferencia:.2f}s` |")
    linhas.append("")

    # Tracker config detalhes
    linhas.append("### Parâmetros do Tracker\n")
    linhas.append("| Parâmetro | Valor |")
    linhas.append("| :--- | :--- |")
    for k, v in sorted(tracker_config.items()):
        if not k.startswith("_"):
            linhas.append(f"| `{k}` | `{v}` |")
    linhas.append("")

    # GT Stats
    linhas.append("## 📦 Ground Truth\n")
    linhas.append(f"- **Total de anotações:** {gt_stats['total_anotacoes']}")
    linhas.append(f"- **IDs únicos:** {gt_stats['total_ids']} → `{gt_stats['ids']}`")
    linhas.append(f"- **Frames com GT:** {gt_stats['frames_com_gt']} de {total_frames}")
    linhas.append("")
    linhas.append("| GT ID | Frames |")
    linhas.append("| :---: | :---: |")
    for gid in sorted(gt_stats["frames_por_id"].keys()):
        linhas.append(f"| {gid} | {gt_stats['frames_por_id'][gid]} |")
    linhas.append("")

    # Análise do Detector
    m = metricas_det
    linhas.append("## 🎯 Análise do Detector (Sem Tracker)\n")
    linhas.append("### Confiança nas Detecções\n")
    linhas.append("| Tipo | Qtd | Média | Mediana | Std | Mín | Máx |")
    linhas.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: |")
    ct = m["conf_tp"]
    cf = m["conf_fp"]
    linhas.append(f"| **TP** (Abelhas Reais) | {ct['count']} | {ct['mean']:.4f} | {ct['median']:.4f} | {ct['std']:.4f} | {ct['min']:.4f} | {ct['max']:.4f} |")
    linhas.append(f"| **FP** (Alucinações) | {cf['count']} | {cf['mean']:.4f} | {cf['median']:.4f} | {cf['std']:.4f} | {cf['min']:.4f} | {cf['max']:.4f} |")
    linhas.append("")

    linhas.append("### Qualidade de Localização (IoU nos TPs)\n")
    iou = m["iou_stats"]
    linhas.append(f"- **IoU Médio:** {iou['mean']:.4f}")
    linhas.append(f"- **IoU Mediano:** {iou['median']:.4f}")
    linhas.append(f"- **IoU Mínimo:** {iou['min']:.4f}")
    linhas.append("")

    linhas.append("### Resumo Global\n")
    linhas.append(f"- **Total TP:** {m['total_tp']}")
    linhas.append(f"- **Total FP:** {m['total_fp']}")
    linhas.append(f"- **Total FN (Misses):** {m['total_fn']}")
    total_gt_ann = m["total_tp"] + m["total_fn"]
    recall_global = m["total_tp"] / total_gt_ann * 100 if total_gt_ann > 0 else 0
    precision_global = m["total_tp"] / (m["total_tp"] + m["total_fp"]) * 100 if (m["total_tp"] + m["total_fp"]) > 0 else 0
    linhas.append(f"- **Recall Global:** {recall_global:.2f}%")
    linhas.append(f"- **Precision Global:** {precision_global:.2f}%")
    linhas.append(f"- **Frames com GT mas sem detecção:** {m['frames_com_gt_sem_det']}")
    linhas.append("")

    # Per GT ID
    linhas.append("### Detecção por GT ID\n")
    linhas.append("| GT ID | Frames GT | Detector | Recall | Conf Média | Conf Mín | Conf Máx | IoU Médio |")
    linhas.append("| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for gid in sorted(m["per_id"].keys()):
        p = m["per_id"][gid]
        linhas.append(
            f"| {gid} | {p['frames_gt']} | {p['frames_detected']} | {p['recall']:.1f}% "
            f"| {p['conf_mean']:.4f} | {p['conf_min']:.4f} | {p['conf_max']:.4f} | {p['iou_mean']:.4f} |"
        )
    linhas.append("")

    # Recall@confidence — thresholds chave
    linhas.append("### Recall por Limiar de Confiança (Thresholds-Chave)\n")
    linhas.append("| Limiar | Recall | Precision | TPs | FPs |")
    linhas.append("| :---: | ---: | ---: | ---: | ---: |")
    key_thresholds = [0.01, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90]
    for row in m["recall_at_conf"]:
        if row["threshold"] in key_thresholds:
            linhas.append(f"| {row['threshold']:.2f} | {row['recall']:.1f}% | {row['precision']:.1f}% | {row['tp']} | {row['fp']} |")
    linhas.append("")

    # Análise do Tracker
    linhas.append(f"## 🔄 Análise do Tracker ({tracker_nome.upper()})\n")
    linhas.append(f"- **Total TP (Tracker):** {len(resultado_tracker['tp'])}")
    linhas.append(f"- **Total FP (Tracker):** {len(resultado_tracker['fp'])}")
    linhas.append(f"- **Total FN (Tracker):** {len(resultado_tracker['fn'])}")
    linhas.append("")

    # Tracker por GT ID
    linhas.append("### Cobertura do Tracker por GT ID\n")
    linhas.append("| GT ID | Frames GT | Detector | Tracker | Recall Detector | Recall Tracker | IDs Tracker | Fragmentos |")
    linhas.append("| :---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |")
    frag = resultado_tracker["fragmentacao"]
    tr_frames = resultado_tracker["frames_tracker_por_gt_id"]
    for gid in sorted(m["per_id"].keys()):
        p = m["per_id"][gid]
        t_frames = tr_frames.get(gid, 0)
        t_recall = round(t_frames / p["frames_gt"] * 100, 1) if p["frames_gt"] > 0 else 0.0
        frag_ids = frag.get(gid, [])
        linhas.append(
            f"| {gid} | {p['frames_gt']} | {p['frames_detected']} | {t_frames} "
            f"| {p['recall']:.1f}% | {t_recall:.1f}% | `{frag_ids}` | {len(frag_ids)} |"
        )
    linhas.append("")

    # Contagem de Fluxo de Abelhas (Entrada / Saída / Incerto)
    if bee_stats:
        tot_e = bee_stats["total_entrando"]
        tot_s = bee_stats["total_saindo"]
        tot_i = bee_stats["total_incerto"]
        total_validos = bee_stats["total_validos"]

        metodo_usado = bee_stats.get("metodo_estatico", "euclidiano")
        if metodo_usado == "odometria":
            criterio_estatico_desc = f"Retidão Mínima: `{bee_stats.get('min_retidao', 0.25)}` & Desloc Mínimo: `10.0 px`"
        elif metodo_usado == "dispersao":
            criterio_estatico_desc = f"Raio de Dispersão RMS Mínimo: `{bee_stats.get('min_raio_dispersao', 15.0)} px`"
        else:
            criterio_estatico_desc = f"Deslocamento Mínimo: `{bee_stats['min_deslocamento']} px`"

        linhas.append("## 🐝 Contagem e Fluxo de Abelhas (Entrada / Saída / Incerto)\n")
        linhas.append(f"- **Área da Entrada (Original 1280x720):** `{bee_stats['area_entrada_orig']}`")
        linhas.append(f"- **Recorte ROI (x0, y0):** `{bee_stats['roi'] if bee_stats['roi'] else 'Nenhum (Vídeo Completo)'}`")
        linhas.append(f"- **Área da Entrada (Efetiva no Frame):** `{bee_stats['area_entrada_efetiva']}`")
        linhas.append(f"- **Método de Filtragem Estática:** `{metodo_usado}` ({criterio_estatico_desc})")
        linhas.append(f"- **Persistência Mínima:** `{bee_stats['min_frames_vida']} frames`\n")

        # Inclusão da tabela comparativa das 3 técnicas se gerada
        comp_dict = bee_stats.get("comparativo_metodos")
        if comp_dict and "tabela_comparativa" in comp_dict:
            linhas.extend([
                f"### 🔬 Comparativo das 3 Técnicas de Filtragem Estática\n",
                f"| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |",
                f"| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
            ])
            for row in comp_dict["tabela_comparativa"]:
                m_nome = row["metodo"].capitalize()
                crit_desc = row["criterio"]
                p_e = row["pred_entrando"]
                p_s = row["pred_saindo"]
                p_i = row["pred_incerto"]
                desc_est = row["pred_descartados_estatico"]
                val = row["pred_validos"]
                acc = row.get("acuracia_fluxo", "—")
                linhas.append(
                    f"| **{m_nome}** | {crit_desc} | `{p_e}` | `{p_s}` | `{p_i}` | `{desc_est}` | `{val}` | **{acc}** |"
                )
            linhas.extend([
                f"\n> [!TIP]",
                f"> **Interpretação das Técnicas:**",
                f"> - **Euclidiano:** Deslocamento ponta a ponta ($\\|P_N - P_1\\|$). Rápido, mas vulnerável a jitter de caixas em abelhas sentinelas longas.",
                f"> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de oscilações aleatórias.",
                f"> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.\n",
            ])

        if stats_gt and stats_gt.get("total_validos", 0) >= 0:
            gt_e = stats_gt.get("total_entrando", 0)
            gt_s = stats_gt.get("total_saindo", 0)
            gt_i = stats_gt.get("total_incerto", 0)
            gt_validos = stats_gt.get("total_validos", 0)

            acc_e = f"{round((tot_e / gt_e) * 100.0, 1)}%" if gt_e > 0 else ("100.0%" if tot_e == 0 else "N/A")
            acc_s = f"{round((tot_s / gt_s) * 100.0, 1)}%" if gt_s > 0 else ("100.0%" if tot_s == 0 else "N/A")
            acc_tot = f"{round((total_validos / gt_validos) * 100.0, 1)}%" if gt_validos > 0 else ("100.0%" if total_validos == 0 else "N/A")

            linhas.extend([
                f"### 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)\n",
                f"| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |",
                f"| :--- | :---: | :---: | :---: |",
                f"| 🟢 **Entrando na Colmeia** | `{tot_e}` | `{gt_e}` | `{acc_e}` |",
                f"| 🔵 **Saindo da Colmeia** | `{tot_s}` | `{gt_s}` | `{acc_s}` |",
                f"| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `{tot_i}` | `{gt_i}` | — |",
                f"| **Total Válido Analisado** | `{total_validos}` | `{gt_validos}` | `{acc_tot}` |\n",
                f"> [!NOTE]",
                f"> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**",
                f"> - **Total de IDs Rastreados:** {bee_stats['total_ids']} (Predito) | {stats_gt['total_ids']} (Ground Truth Real)",
                f"> - **Descartados por Poucos Frames (< {bee_stats['min_frames_vida']}f):** {bee_stats['descartados_ruido_frames']} (Predito) | {stats_gt['descartados_ruido_frames']} (GT)",
                f"> - **Descartados por Movimento Estático:** {bee_stats['descartados_deslocamento']} (Predito) | {stats_gt['descartados_deslocamento']} (GT)",
                f"> - **IDs Classificados com Fluxo Válido:** {total_validos} (Predito) | {gt_validos} (GT)\n",
            ])
        else:
            pct_e = round((tot_e / total_validos) * 100.0, 1) if total_validos > 0 else 0.0
            pct_s = round((tot_s / total_validos) * 100.0, 1) if total_validos > 0 else 0.0
            pct_i = round((tot_i / total_validos) * 100.0, 1) if total_validos > 0 else 0.0
            linhas.extend([
                f"### 📊 Resumo Executivo da Contagem\n",
                f"| Categoria de Fluxo | Total de Abelhas | Percentual (%) |",
                f"| :--- | :---: | :---: |",
                f"| 🟢 **Entrando na Colmeia** | `{tot_e}` | `{pct_e}%` |",
                f"| 🔵 **Saindo da Colmeia** | `{tot_s}` | `{pct_s}%` |",
                f"| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `{tot_i}` | `{pct_i}%` |",
                f"| **Total Válido Analisado** | `{total_validos}` | `100.0%` |\n",
                f"> [!NOTE]",
                f"> **Estatísticas de Filtragem de Ruído:**",
                f"> - **Total de IDs Rastreados:** {bee_stats['total_ids']}",
                f"> - **Descartados por Poucos Frames (< {bee_stats['min_frames_vida']}f):** {bee_stats['descartados_ruido_frames']}",
                f"> - **Descartados por Movimento Estático:** {bee_stats['descartados_deslocamento']}",
                f"> - **IDs Classificados:** {total_validos}\n",
            ])

        linhas.extend([
            f"### 📋 Registro Granular de Trajetórias do Rastreador (Por ID)\n",
            f"| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |",
            f"| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ])
        for t in bee_stats["trajetorias"]:
            status_icone = (
                f"🟢 {t['status']}" if t['status'] == "Entrando"
                else (f"🔵 {t['status']}" if t['status'] == "Saindo" else f"🟡 {t['status']}")
            )
            orig_txt = f"{t['origem']} ({'Dentro' if t['origem_dentro'] else 'Fora'})"
            dest_txt = f"{t['destino']} ({'Dentro' if t['fim_dentro'] else 'Fora'})"
            frame_txt = f"{t['frame_inicio']} -> {t['frame_fim']} ({t['total_frames']}f)"
            tempo_txt = f"`{t['tempo_inicio']} -> {t['tempo_fim']}`"
            desloc_txt = f"`{t['deslocamento']} px`"
            retidao_txt = f"`{t.get('retidao', 0.0):.2f}`"
            disp_txt = f"`{t.get('raio_dispersao', 0.0)} px`"
            linhas.append(
                f"| `#{t['track_id']}` | {status_icone} | {desloc_txt} | {retidao_txt} | {disp_txt} | {tempo_txt} | {frame_txt} | {orig_txt} | {dest_txt} |"
            )
        if not bee_stats["trajetorias"]:
            linhas.append("| — | Nenhuma abelha atendeu aos critérios de deslocamento e persistência | — | — | — | — | — | — | — |")
        linhas.append("")

        if stats_gt and stats_gt.get("trajetorias"):
            linhas.extend([
                f"### 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)\n",
                f"| ID Real | Status Real | Deslocamento | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |",
                f"| :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ])
            for tgt in stats_gt["trajetorias"]:
                st_ico = (
                    f"🟢 {tgt['status']}" if tgt['status'] == "Entrando"
                    else (f"🔵 {tgt['status']}" if tgt['status'] == "Saindo" else f"🟡 {tgt['status']}")
                )
                orig_t = f"{tgt['origem']} ({'Dentro' if tgt['origem_dentro'] else 'Fora'})"
                dest_t = f"{tgt['destino']} ({'Dentro' if tgt['fim_dentro'] else 'Fora'})"
                frm_t = f"{tgt['frame_inicio']} -> {tgt['frame_fim']} ({tgt['total_frames']}f)"
                tmp_t = f"`{tgt['tempo_inicio']} -> {tgt['tempo_fim']}`"
                dsl_t = f"`{tgt['deslocamento']} px`"
                linhas.append(
                    f"| `#{tgt['track_id']}` | {st_ico} | {dsl_t} | {tmp_t} | {frm_t} | {orig_t} | {dest_t} |"
                )
            linhas.append("")

    # Vídeos renderizados (se gerados)
    if video_renderizado_path and os.path.exists(video_renderizado_path):
        fps_in = 120.0
        fps_out = max(1.0, round(fps_in / args.slow_motion, 2))
        rel_vid = os.path.basename(video_renderizado_path)
        linhas.append("## 🎬 Vídeos Anotados do Rastreamento (Câmera Lenta)\n")
        linhas.append("### 🎥 Vídeo Completo (Todas as Abelhas)\n")
        linhas.append(f"- **Arquivo:** [{rel_vid}]({os.path.abspath(video_renderizado_path)})")
        linhas.append(f"- **Redução de Velocidade:** 1/{int(args.slow_motion)}x (Playback a {fps_out} FPS)")
        linhas.append(f"- **Visualização:** Caixas do Tracker coloridas por ID com rastro de trajetória + Ground Truth verde + Placar de Fluxo em tempo real")
        linhas.append(f"- **Caminho absoluto:** `{os.path.abspath(video_renderizado_path)}`\n")

        if videos_por_id_paths or mapa_falhas:
            linhas.append("### 🔬 Pastas Forenses e Arquivos por GT ID\n")
            linhas.append(f"Para cada abelha real do Ground Truth, foi criada uma pasta individual `gt_id_<ID>/` contendo seu vídeo em câmera lenta, gráfico interativo HTML e galeria de imagens para frames com falha (miss/FN ou confiança abaixo de `{min_conf_limiar:.2f}`):\n")
            linhas.append(f"| GT ID | Pasta do ID | Vídeo Individual | Ciclo de Vida HTML | Relatório de Falhas | Frames Reais | Misses (FN) | Baixa Conf (< {min_conf_limiar:.2f}) | Tracker Recall | IDs Tracker |")
            linhas.append("| :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |")

            tr_frames = resultado_tracker.get("frames_tracker_por_gt_id", {})
            frag = resultado_tracker.get("fragmentacao", {})
            per_id = metricas_det.get("per_id", {})

            for gid in sorted(gt_stats["ids"]):
                p = per_id.get(gid, {})
                f_gt = p.get("frames_gt", gt_stats.get("frames_por_id", {}).get(gid, "-"))
                t_frames = tr_frames.get(gid, 0)
                t_rec = f"{round(t_frames / f_gt * 100, 1)}%" if isinstance(f_gt, (int, float)) and f_gt > 0 else "-"
                frag_ids = frag.get(gid, [])

                pasta_rel = f"gt_id_{gid}"
                vid_rel = f"{pasta_rel}/video_tracking_gt_id_{gid}.mp4"
                html_rel = f"{pasta_rel}/ciclo_vida_gt_id_{gid}.html"
                rep_rel = f"{pasta_rel}/analise_falhas_gt_id_{gid}.md"

                falhas_gid = mapa_falhas.get(gid, []) if mapa_falhas else []
                n_miss = sum(1 for f in falhas_gid if f["tipo"] == "miss_fn")
                n_baixa = sum(1 for f in falhas_gid if f["tipo"] == "baixa_confianca")

                vid_link = f"[📹 Vídeo]({vid_rel})" if os.path.exists(os.path.join(output_dir, vid_rel)) else "—"
                html_link = f"[📈 Gráfico]({html_rel})" if os.path.exists(os.path.join(output_dir, html_rel)) else "—"
                rep_link = f"[🔬 Relatório]({rep_rel})" if os.path.exists(os.path.join(output_dir, rep_rel)) else "—"

                linhas.append(
                    f"| **#{gid}** | [📂 `{pasta_rel}/`]({pasta_rel}/) | {vid_link} | {html_link} | {rep_link} | {f_gt} | {n_miss} | {n_baixa} | {t_rec} | `{frag_ids}` |"
                )
            linhas.append("")

    # Gráficos Interativos Plotly HTML
    if graficos_html:
        linhas.append("## 📈 Ciclo de Vida & Nível de Confiança por ID (Plotly Interativo)\n")
        linhas.append("Gráficos interativos em HTML para inspecionar a dinâmica temporal, trocas de ID e passagem pela área da colmeia:\n")
        linhas.append("- 🌐 **Dashboard Unificado (Todos os IDs):** [ciclo_vida_todos_ids.html](ciclo_vida_todos_ids.html)\n")
        linhas.append("### Gráficos Individuais por ID:\n")
        for gid in sorted(gt_stats["ids"]):
            h_rel = f"gt_id_{gid}/ciclo_vida_gt_id_{gid}.html"
            linhas.append(f"- [GT #{gid} — ciclo_vida_gt_id_{gid}.html]({h_rel})")
        linhas.append("")

    # Gráficos embutidos
    linhas.append("## 📊 Gráficos\n")
    for fname, caption in [
        ("distribuicao_confianca_tp_fp.png", "Distribuição de confiança: TP vs FP"),
        ("recall_precision_por_confianca.png", "Recall e Precision por limiar de confiança"),
        ("deteccao_por_gt_id.png", "Detecção por GT ID"),
        ("distribuicao_iou_tp.png", "Distribuição de IoU nos TPs"),
        ("mapa_espacial_fp.png", "Mapa espacial dos Falsos Positivos"),
    ]:
        fpath = os.path.join(output_dir, fname)
        if os.path.exists(fpath):
            linhas.append(f"### {caption}\n")
            linhas.append(f"![{caption}]({os.path.abspath(fpath)})\n")

    # Footer
    linhas.append("---\n")
    linhas.append(f"*Relatório gerado automaticamente pela Auditoria de Detecção v1.0 — {timestamp_str}*\n")

    nome_pasta = os.path.basename(output_dir)
    report_path = os.path.join(output_dir, f"{nome_pasta}.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))

    # Cópia com prefixo para retrocompatibilidade
    relatorio_legado_path = os.path.join(output_dir, f"relatorio_auditoria_{nome_pasta}.md")
    with open(relatorio_legado_path, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))

    print(f"📝 Relatório salvo em: {report_path}")
    return report_path


# =====================================================================
# EXECUÇÃO INDIVIDUAL DE AUDITORIA
# =====================================================================
def executar_auditoria_individual(args):
    """Executa o pipeline completo de auditoria forense para um único cenário."""
    # Resolver caminhos
    model_path = os.path.join(BASE_DIR, args.model_path) if not os.path.isabs(args.model_path) else args.model_path
    video_dir = os.path.join(BASE_DIR, args.video_dir) if not os.path.isabs(args.video_dir) else args.video_dir
    tracker_config_path = os.path.join(BASE_DIR, args.tracker_config) if not os.path.isabs(args.tracker_config) else args.tracker_config

    # Encontrar vídeo e GT
    video_files = glob.glob(os.path.join(video_dir, "*.mp4"))
    if not video_files:
        print(f"❌ Nenhum vídeo .mp4 encontrado em: {video_dir}")
        sys.exit(1)
    video_path = video_files[0]
    gt_path = os.path.join(video_dir, "gt", "gt.txt")
    if not os.path.exists(gt_path):
        print(f"❌ Ground Truth não encontrado: {gt_path}")
        sys.exit(1)

    # Carregar tracker config
    with open(tracker_config_path, "r", encoding="utf-8") as f:
        tracker_yaml = yaml.safe_load(f)
    tracker_nome = tracker_yaml.get("tracker_name", "bytetrack")
    tracker_config = tracker_yaml.get("tracker_config", tracker_yaml)
    min_conf_tracker = float(tracker_config.get("min_conf_pre_tracking", 0.25))
    min_conf_limiar = args.min_conf_falha if args.min_conf_falha is not None else min_conf_tracker

    is_hef = model_path.endswith(".hef")

    # Extração ou estimativa de GOPs do modelo para a resolução analisada
    gops_val, params_val, gops_origem = extrair_gops_modelo(
        model_path=model_path,
        slice_w=args.slice_width,
        slice_h=args.slice_height,
        gops_manual=args.gops,
    )

    # Resolução de diretório de saída: se --diretorio-exato foi solicitado, usa diretamente args.output_dir
    if args.diretorio_exato:
        output_dir = os.path.abspath(args.output_dir) if os.path.isabs(args.output_dir) else os.path.abspath(os.path.join(BASE_DIR, args.output_dir))
        nome_teste = args.nome or os.path.basename(output_dir)
    else:
        # Output directory com timestamp + nome_teste em uma única pasta descritiva
        timestamp = datetime.now().strftime("%Y-%m-%d-H%H-M%M")
        if args.nome:
            nome_teste = args.nome
        elif is_hef:
            nome_teste = os.path.splitext(os.path.basename(model_path))[0]
        else:
            nome_teste = os.path.basename(os.path.dirname(os.path.dirname(model_path)))

        if re.match(r"^\d{4}-\d{2}-\d{2}-H\d{2}-M\d{2}", nome_teste):
            pasta_teste = nome_teste
        else:
            pasta_teste = f"{timestamp}_{nome_teste}"

        output_dir = os.path.join(
            BASE_DIR, args.output_dir if not os.path.isabs(args.output_dir) else args.output_dir,
            pasta_teste,
        )
    os.makedirs(output_dir, exist_ok=True)
    if tracker_config_path and os.path.exists(tracker_config_path):
        import shutil
        shutil.copy2(tracker_config_path, os.path.join(output_dir, os.path.basename(tracker_config_path)))

    # Dispositivo efetivo de inferência
    if is_hef:
        device_efetivo = "Hailo-8L NPU" if args.device == "cuda:0" else args.device
    else:
        device_efetivo = args.device

    # Área da entrada da colmeia
    area_entrada_orig = args.area_entrada or tracker_config.get("area_entrada", "413,413,551,551")
    area_entrada_efetiva = ajustar_area_entrada_roi(area_entrada_orig, args.roi)

    print("=" * 70)
    print("🔬 AUDITORIA DE DETECÇÃO E RASTREAMENTO")
    print("=" * 70)
    print(f"📦 Modelo:          {model_path} ({'Hailo .hef' if is_hef else 'PyTorch .pt'})")
    if gops_val is not None:
        print(f"⚡ Complexidade:    {gops_val:.2f} GOPs ({gops_origem})")
    else:
        print(f"⚡ Complexidade:    Não informada (defina com --gops)")
    print(f"🎬 Vídeo:           {video_path}")
    print(f"📋 Tracker Config:  {tracker_config_path}")
    print(f"📂 Output:          {output_dir}")
    print(f"🚪 Área Entrada:    {area_entrada_orig} (ROI: {area_entrada_efetiva})")
    print(f"🔧 Conf Auditoria:  {args.conf_audit}")
    print(f"🔧 Conf Tracker:    {min_conf_tracker}")
    print(f"🔧 Limiar Falha:    {min_conf_limiar} (frames com conf < {min_conf_limiar} ou FN)")
    print(f"🔧 IoU NMS:         {args.iou_nms}")
    print(f"🔧 IoU Match:       {args.iou_match}")
    print(f"🖥️  Device:          {device_efetivo}")
    print("=" * 70)

    # ──────── ETAPA 1: Carregar GT ────────
    print("\n📦 Carregando Ground Truth...")
    gt_por_frame, gt_stats = carregar_gt_por_frame(gt_path, roi=args.roi)
    print(f"   ✅ {gt_stats['total_anotacoes']} anotações, {gt_stats['total_ids']} IDs: {gt_stats['ids']}")
    print(f"   ✅ Frames com GT: {gt_stats['frames_com_gt']}")

    # ──────── ETAPA 2: Inferência (conf baixa) ────────
    dataset = SlicedFrameDataset(
        video_path=video_path,
        slice_height=args.slice_height,
        slice_width=args.slice_width,
        overlap_height_ratio=args.overlap_h,
        overlap_width_ratio=args.overlap_w,
        roi=args.roi,
    )
    total_video_frames = dataset.num_video_frames
    video_w = dataset.video_w
    video_h = dataset.video_h
    fps_video = dataset.fps

    if is_hef:
        print(f"\n🚀 Executando inferência Hailo NPU (.hef) com conf_thresh={args.conf_audit}...")
        deteccoes_brutas, tempo_hardware = executar_inferencia_batch_hef(
            model_path_or_runner=model_path,
            dataset=dataset,
            batch_size=args.batch_size,
            conf_thresh=args.conf_audit,
        )
        hardware_label = "NPU Hailo"
    else:
        print(f"\n🚀 Executando inferência GPU ({device_efetivo}) com conf_thresh={args.conf_audit}...")
        deteccoes_brutas, tempo_hardware = executar_inferencia_batch_gpu(
            model_path=model_path,
            dataset=dataset,
            batch_size=args.batch_size,
            conf_thresh=args.conf_audit,
            device_str=device_efetivo,
        )
        hardware_label = "GPU"

    total_dets_brutas = sum(len(v) for v in deteccoes_brutas.values())
    print(f"   ✅ {total_dets_brutas} detecções brutas em {len(deteccoes_brutas)} frames ({tempo_hardware:.2f}s {hardware_label})")

    # ──────── ETAPA 3: NMS para deduplicação ────────
    print(f"\n🔧 Aplicando NMS (IoU={args.iou_nms})...")
    dets_nms = {}
    for fid, dets in deteccoes_brutas.items():
        dets_nms[fid] = aplicar_nms_frame(dets, iou_threshold=args.iou_nms)
    total_dets_nms = sum(len(v) for v in dets_nms.values())
    print(f"   ✅ {total_dets_nms} detecções após NMS (removidas {total_dets_brutas - total_dets_nms})")

    # ──────── ETAPA 4: Análise A — Detector vs GT ────────
    print(f"\n🎯 Análise do Detector vs GT (IoU match ≥ {args.iou_match})...")
    resultado_det = analisar_detector_vs_gt(dets_nms, gt_por_frame, args.iou_match, total_video_frames)
    metricas_det = computar_metricas_detector(resultado_det, gt_stats)
    print(f"   ✅ TP={metricas_det['total_tp']}, FP={metricas_det['total_fp']}, FN={metricas_det['total_fn']}")
    print(f"   ✅ Conf TP média: {metricas_det['conf_tp']['mean']:.4f}")
    print(f"   ✅ Conf FP média: {metricas_det['conf_fp']['mean']:.4f}")

    # ──────── ETAPA 5: Filtrar e Executar Tracker ────────
    print(f"\n🔄 Executando Tracker ({tracker_nome}) com min_conf={min_conf_tracker}...")
    # Filtrar detecções pela confiança do tracker (simula o pipeline real)
    dets_para_tracker = {}
    for fid, dets in dets_nms.items():
        filtradas = [d for d in dets if d["conf"] >= min_conf_tracker]
        if filtradas:
            dets_para_tracker[fid] = filtradas

    tracker_results = executar_tracking_frame_a_frame(
        deteccoes_por_frame=dets_para_tracker,
        tracker_name=tracker_nome,
        tracker_config=tracker_config,
        video_w=video_w,
        video_h=video_h,
        fps_video=fps_video,
        usar_limpeza=False,
    )

    # ──────── ETAPA 6: Análise B — Tracker vs GT ────────
    print(f"\n🔄 Análise do Tracker vs GT...")
    resultado_tracker = analisar_tracker_vs_gt(tracker_results, gt_por_frame, args.iou_match, total_video_frames)
    print(f"   ✅ TP={len(resultado_tracker['tp'])}, FP={len(resultado_tracker['fp'])}, FN={len(resultado_tracker['fn'])}")
    print(f"   ✅ Fragmentação: {resultado_tracker['fragmentacao']}")

    # ──────── ETAPA 6.5: Contagem de Fluxo de Abelhas (Entrada / Saída / Incerto) ────────
    bee_stats = None
    stats_gt = None
    counter = None
    if area_entrada_orig:
        print(f"\n🐝 Analisando fluxo direcional de abelhas (Entrada / Saída / Incerto)...")
        counter = BeeFlowCounter(
            area_entrada=area_entrada_orig,
            fps=fps_video,
            roi=args.roi,
            min_deslocamento=args.min_deslocamento,
            min_frames_vida=3,
            metodo_estatico=getattr(args, "metodo_estatico", "euclidiano"),
            min_retidao=getattr(args, "min_retidao", 0.25),
            min_raio_dispersao=getattr(args, "min_raio_dispersao", 15.0),
        )
        bee_stats = counter.processar(tracker_results)
        if os.path.exists(gt_path):
            stats_gt = counter.processar_ground_truth(gt_path)

        comparativo_metodos_dict = None
        if getattr(args, "comparar_metodos", False):
            print(f"   🔬 Executando comparativo das 3 técnicas de filtragem estática (Euclidiano vs Odometria vs Dispersão)...")
            comparativo_metodos_dict = counter.comparar_metodos(tracker_results, gt_path if os.path.exists(gt_path) else None)
            bee_stats["comparativo_metodos"] = comparativo_metodos_dict

        print(f"   🟢 Entraram: {bee_stats['total_entrando']} | 🔵 Saíram: {bee_stats['total_saindo']} | 🟡 Incertos: {bee_stats['total_incerto']}")
        if stats_gt:
            print(f"   🎯 GT Real:  🟢 Entraram: {stats_gt['total_entrando']} | 🔵 Saíram: {stats_gt['total_saindo']} | 🟡 Incertos: {stats_gt['total_incerto']}")

        # Salvar relatório específico de fluxo no padrão mota_eval
        base_vname = os.path.splitext(os.path.basename(video_path))[0]
        md_fluxo_path = os.path.join(output_dir, f"contagem_fluxo_{base_vname}.md")
        counter.salvar_relatorio_markdown(
            md_fluxo_path,
            os.path.basename(video_path),
            bee_stats,
            metricas_eval=None,
            stats_gt=stats_gt,
            comparativo_metodos=comparativo_metodos_dict,
        )
        print(f"   💾 Relatório de fluxo salvo em: {md_fluxo_path}")

    # ──────── ETAPA 6.6: Identificação de Falhas de Detecção por GT ID ────────
    largura_frame_efetiva = float(getattr(args, "slice_width", 720) or 720.0)
    print(f"\n🔍 Analisando falhas de detecção por GT ID (limiar min_conf={min_conf_limiar:.2f})...")
    mapa_falhas = identificar_falhas_deteccao_gt(
        gt_por_frame=gt_por_frame,
        resultado_det=resultado_det,
        min_conf_limiar=min_conf_limiar,
        gt_stats=gt_stats,
        area_entrada_efetiva=area_entrada_efetiva,
        resultado_tracker=resultado_tracker,
        fps_video=fps_video,
        largura_frame=largura_frame_efetiva,
    )
    total_falhas_global = sum(len(v) for v in mapa_falhas.values())
    total_miss_global = sum(sum(1 for f in v if f["tipo"] == "miss_fn") for v in mapa_falhas.values())
    total_baixa_global = total_falhas_global - total_miss_global
    print(f"   ⚠️  Total de falhas encontradas: {total_falhas_global} (Misses/FN: {total_miss_global}, Baixa Confiança: {total_baixa_global})")
    for gid in sorted(mapa_falhas.keys()):
        f_list = mapa_falhas[gid]
        m_count = sum(1 for f in f_list if f["tipo"] == "miss_fn")
        b_count = len(f_list) - m_count
        print(f"      - GT #{gid}: {len(f_list)} falhas ({m_count} misses, {b_count} baixa conf)")

    # Gerar relatórios forenses individuais por GT ID
    relatorios_falhas_paths = {}
    for gid, f_list in mapa_falhas.items():
        pasta_id = os.path.join(output_dir, f"gt_id_{gid}")
        os.makedirs(pasta_id, exist_ok=True)
        vid_name = f"video_tracking_gt_id_{gid}.mp4" if args.salvar_videos_id else None
        html_name = f"ciclo_vida_gt_id_{gid}.html" if args.gerar_graficos_html else None
        rep_p = salvar_relatorio_falhas_gt_id(
            gid=gid,
            falhas_gid=f_list,
            total_frames_gt=gt_stats["frames_por_id"].get(gid, len(f_list)),
            pasta_id=pasta_id,
            min_conf_limiar=min_conf_limiar,
            tracker_nome=tracker_nome,
            video_nome=vid_name,
            html_nome=html_name,
        )
        relatorios_falhas_paths[gid] = rep_p

    # ──────── ETAPA 7: Salvar resultados globais ────────
    print("\n💾 Salvando resultados...")
    salvar_csvs(metricas_det, resultado_det, resultado_tracker, gt_stats, output_dir)
    gerar_graficos(metricas_det, resultado_det, output_dir)

    # ──────── ETAPA 8: Renderizar Vídeo (Câmera Lenta) ────────
    video_renderizado_path = None
    videos_por_id_paths = []
    if args.salvar_video or args.salvar_videos_id:
        video_nome = f"video_tracking_slowmotion_{int(args.slow_motion)}x.mp4" if args.salvar_video else None
        video_out_path = os.path.join(output_dir, video_nome) if video_nome else None
        placar_acumulado = bee_stats["placar_acumulado_por_frame"] if bee_stats else None
        video_renderizado_path, videos_por_id_paths = renderizar_video_tracking(
            video_path=video_path,
            tracker_results=tracker_results,
            gt_por_frame=gt_por_frame,
            output_video_path=video_out_path,
            output_dir=output_dir,
            roi=args.roi,
            area_entrada=area_entrada_orig,
            fps_original=fps_video,
            slow_motion_factor=args.slow_motion,
            mostrar_gt=args.mostrar_gt,
            placar_acumulado_por_frame=placar_acumulado,
            resultado_tracker=resultado_tracker,
            resultado_det=resultado_det,
            salvar_videos_por_id=args.salvar_videos_id,
            margem_frames_id=args.margem_video_id,
            salvar_frames_falha=args.salvar_frames_falha,
            mapa_falhas=mapa_falhas,
            min_conf_limiar=min_conf_limiar,
        )
    elif args.salvar_frames_falha:
        print("\n🖼️  Extraindo e salvando frames anotados de falha com zoom 3x...")
        extrair_frames_falha_standalone(
            video_path=video_path,
            mapa_falhas=mapa_falhas,
            output_dir=output_dir,
            min_conf_limiar=min_conf_limiar,
            roi=args.roi,
            area_entrada=area_entrada_orig,
        )

    # ──────── ETAPA 9: Gráficos Interativos Plotly HTML ────────
    graficos_html = []
    if args.gerar_graficos_html:
        print("\n📊 Gerando gráficos interativos Plotly HTML (Ciclo de Vida)...")
        graficos_html = gerar_graficos_plotly_ciclo_vida(
            resultado_det=resultado_det,
            resultado_tracker=resultado_tracker,
            gt_por_frame=gt_por_frame,
            gt_stats=gt_stats,
            tracker_config=tracker_config,
            tracker_nome=tracker_nome,
            area_entrada_efetiva=area_entrada_efetiva,
            output_dir=output_dir,
            largura_frame=largura_frame_efetiva,
        )

    report_path = gerar_relatorio_md(
        args, metricas_det, resultado_det, resultado_tracker,
        gt_stats, tracker_config, tracker_nome,
        video_path, total_video_frames, tempo_hardware, output_dir,
        video_renderizado_path=video_renderizado_path,
        graficos_html=graficos_html,
        bee_stats=bee_stats,
        stats_gt=stats_gt,
        videos_por_id_paths=videos_por_id_paths,
        mapa_falhas=mapa_falhas,
        min_conf_limiar=min_conf_limiar,
        relatorios_falhas_paths=relatorios_falhas_paths,
        gops_val=gops_val,
        gops_origem=gops_origem,
        device_efetivo=device_efetivo,
    )

    # ──────── ETAPA 10: Salvar Metadados da Execução ────────
    metadados = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "model_path": model_path,
        "formato": "hef" if is_hef else "pt",
        "gops": gops_val,
        "gops_origem": gops_origem,
        "device": device_efetivo,
        "tempo_inferencia_sec": round(tempo_hardware, 3),
        "video_path": video_path,
        "total_frames": total_video_frames,
        "output_dir": output_dir,
        "slice_width": args.slice_width,
        "slice_height": args.slice_height,
    }
    with open(os.path.join(output_dir, "metadados_auditoria.json"), "w", encoding="utf-8") as f_meta:
        json.dump(metadados, f_meta, indent=2, ensure_ascii=False)

    print("\n" + "=" * 70)
    print("✅ AUDITORIA CONCLUÍDA COM SUCESSO!")
    print(f"📂 Resultados: {output_dir}")
    print(f"📝 Relatório:  {report_path}")
    print("=" * 70)

    tr_rec_vals = list(resultado_tracker.get("recall_por_gt_id", {}).values()) if resultado_tracker else []
    mean_tracker_rec = float(np.mean(tr_rec_vals)) if tr_rec_vals else 0.0

    return {
        "teste_nome": nome_teste,
        "model_path": model_path,
        "modelo": os.path.basename(model_path),
        "formato": "hef" if is_hef else "pt",
        "gops": gops_val,
        "gops_origem": gops_origem,
        "device": device_efetivo,
        "recall_detector": round(float(metricas_det.get("recall_global", 0.0)), 4),
        "conf_tp_media": round(float(metricas_det.get("conf_media_tp", 0.0)), 4),
        "conf_fp_media": round(float(metricas_det.get("conf_media_fp", 0.0)), 4),
        "gap_confianca": round(float(metricas_det.get("gap_conf", 0.0)), 4),
        "frames_gt_total": gt_stats.get("frames_com_gt", 0),
        "frames_sem_det": len(metricas_det.get("frames_sem_det", [])),
        "total_alucinacoes_fp": metricas_det.get("total_fp", 0),
        "tracker_recall_medio": round(mean_tracker_rec, 4),
        "total_trocas_id": sum(len(ids) - 1 for ids in resultado_tracker.get("fragmentacao", {}).values() if len(ids) > 1),
        "output_dir": output_dir,
        "report_path": report_path,
    }


def carregar_bateria_yaml(yaml_path: str) -> dict:
    caminho = os.path.join(BASE_DIR, yaml_path) if not os.path.isabs(yaml_path) else yaml_path
    if not os.path.exists(caminho):
        print(f"❌ Arquivo de bateria YAML não encontrado: {caminho}")
        sys.exit(1)
    with open(caminho, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _df_para_tabela_markdown(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    header = "| " + " | ".join(str(c) for c in cols) + " |"
    separator = "| " + " | ".join(["---"] * len(cols)) + "|"
    rows = []
    for _, row in df.iterrows():
        row_str = "| " + " | ".join(str(val) for val in row.values) + " |"
        rows.append(row_str)
    return "\n".join([header, separator] + rows)


def main():
    args = parse_args()

    # MODO 1: BATERIA VIA YAML
    if args.bateria_yaml:
        bateria_cfg = carregar_bateria_yaml(args.bateria_yaml)
        output_dir_base = bateria_cfg.get("output_dir", args.output_dir)
        device_global = bateria_cfg.get("device", args.device)
        salvar_video_global = bateria_cfg.get("salvar_video", bateria_cfg.get("save_video", args.salvar_video))
        salvar_videos_id_global = bateria_cfg.get("salvar_videos_id", args.salvar_videos_id)
        gerar_graficos_html_global = bateria_cfg.get("gerar_graficos_html", args.gerar_graficos_html)
        tracker_config_global = bateria_cfg.get("tracker_config", args.tracker_config)
        area_entrada_global = bateria_cfg.get("area_entrada", args.area_entrada)
        roi_global = bateria_cfg.get("roi", args.roi)
        min_desloc_global = bateria_cfg.get("min_deslocamento", args.min_deslocamento)
        slice_h_global = bateria_cfg.get("slice_height", args.slice_height)
        slice_w_global = bateria_cfg.get("slice_width", args.slice_width)
        overlap_h_global = bateria_cfg.get("overlap_h", bateria_cfg.get("overlap_height_ratio", args.overlap_h))
        overlap_w_global = bateria_cfg.get("overlap_w", bateria_cfg.get("overlap_width_ratio", args.overlap_w))
        conf_audit_global = bateria_cfg.get("conf_audit", args.conf_audit)
        iou_nms_global = bateria_cfg.get("iou_nms", args.iou_nms)
        iou_match_global = bateria_cfg.get("iou_match", args.iou_match)
        min_conf_falha_global = bateria_cfg.get("min_conf_falha", args.min_conf_falha)
        slow_motion_global = bateria_cfg.get("slow_motion", args.slow_motion)
        salvar_frames_falha_global = bateria_cfg.get("salvar_frames_falha", args.salvar_frames_falha)
        margem_video_id_global = bateria_cfg.get("margem_video_id", args.margem_video_id)
        mostrar_gt_global = bateria_cfg.get("mostrar_gt", args.mostrar_gt)
        batch_size_global = bateria_cfg.get("batch_size", bateria_cfg.get("batch", args.batch_size))
        diretorio_exato_global = bool(bateria_cfg.get("diretorio_exato", args.diretorio_exato))
        metodo_estatico_global = bateria_cfg.get("metodo_estatico", getattr(args, "metodo_estatico", "euclidiano"))
        min_retidao_global = bateria_cfg.get("min_retidao", getattr(args, "min_retidao", 0.25))
        min_raio_dispersao_global = bateria_cfg.get("min_raio_dispersao", getattr(args, "min_raio_dispersao", 15.0))
        comparar_metodos_global = bool(bateria_cfg.get("comparar_metodos", getattr(args, "comparar_metodos", False)))

        testes_list = bateria_cfg.get("testes", [])
        if not testes_list:
            print("❌ Nenhum teste configurado na lista 'testes' do YAML de bateria.")
            sys.exit(1)

        timestamp_str = datetime.now().strftime("%Y-%m-%d-H%H-M%M")
        print("=" * 70)
        print(f"🔬 INICIANDO BATERIA DE AUDITORIA FORENSE VIA YAML: {args.bateria_yaml}")
        print(f"📋 Total de cenários a auditar: {len(testes_list)}")
        print("=" * 70)

        resultados_bateria = []

        for idx, t_cfg in enumerate(testes_list, start=1):
            nome_teste = t_cfg.get("nome", f"teste_{idx}")
            m_path = t_cfg.get("model_path") or t_cfg.get("model-path")
            t_cfg_path = t_cfg.get("tracker_config") or t_cfg.get("tracker-config") or tracker_config_global
            v_dir = t_cfg.get("video_dir") or t_cfg.get("video-dir") or t_cfg.get("test_dir") or t_cfg.get("test-dir")


            t_diretorio_exato = bool(t_cfg.get("diretorio_exato", diretorio_exato_global))
            if t_diretorio_exato:
                out_dir_teste = os.path.join(output_dir_base, nome_teste)
            else:
                out_dir_teste = os.path.join(output_dir_base, timestamp_str, nome_teste)

            sub_args = argparse.Namespace(
                model_path=m_path,
                video_dir=v_dir,
                tracker_config=t_cfg_path,
                output_dir=out_dir_teste,
                diretorio_exato=True,
                gops=t_cfg.get("gops", None),
                nome=nome_teste,
                device=t_cfg.get("device", device_global),
                batch_size=t_cfg.get("batch_size", t_cfg.get("batch", batch_size_global)),
                roi=t_cfg.get("roi", roi_global),
                conf_audit=t_cfg.get("conf_audit", conf_audit_global),
                iou_nms=t_cfg.get("iou_nms", iou_nms_global),
                iou_match=t_cfg.get("iou_match", iou_match_global),
                slice_height=t_cfg.get("slice_height", slice_h_global),
                slice_width=t_cfg.get("slice_width", slice_w_global),
                overlap_h=t_cfg.get("overlap_h", t_cfg.get("overlap_height_ratio", overlap_h_global)),
                overlap_w=t_cfg.get("overlap_w", t_cfg.get("overlap_width_ratio", overlap_w_global)),
                salvar_video=t_cfg.get("salvar_video", t_cfg.get("save_video", salvar_video_global)),
                slow_motion=t_cfg.get("slow_motion", slow_motion_global),
                mostrar_gt=t_cfg.get("mostrar_gt", mostrar_gt_global),
                area_entrada=t_cfg.get("area_entrada", area_entrada_global),
                min_deslocamento=t_cfg.get("min_deslocamento", min_desloc_global),
                salvar_videos_id=t_cfg.get("salvar_videos_id", salvar_videos_id_global),
                margem_video_id=t_cfg.get("margem_video_id", margem_video_id_global),
                gerar_graficos_html=t_cfg.get("gerar_graficos_html", gerar_graficos_html_global),
                min_conf_falha=t_cfg.get("min_conf_falha", min_conf_falha_global),
                salvar_frames_falha=t_cfg.get("salvar_frames_falha", salvar_frames_falha_global),
                metodo_estatico=t_cfg.get("metodo_estatico", metodo_estatico_global),
                min_retidao=t_cfg.get("min_retidao", min_retidao_global),
                min_raio_dispersao=t_cfg.get("min_raio_dispersao", min_raio_dispersao_global),
                comparar_metodos=bool(t_cfg.get("comparar_metodos", comparar_metodos_global)),
            )

            print(f"\n▶️ [{idx}/{len(testes_list)}] Executando Auditoria: {nome_teste}")
            res = executar_auditoria_individual(sub_args)
            resultados_bateria.append(res)

        if diretorio_exato_global:
            pasta_consolidado = output_dir_base
        else:
            pasta_consolidado = os.path.join(output_dir_base, timestamp_str)
        os.makedirs(pasta_consolidado, exist_ok=True)

        csv_cons = os.path.join(pasta_consolidado, "resultado_consolidado_bateria.csv")
        df_cons = pd.DataFrame(resultados_bateria)
        df_cons.to_csv(csv_cons, index=False, encoding="utf-8-sig")

        md_cons = os.path.join(pasta_consolidado, "resultado_consolidado_bateria.md")
        linhas_md = [
            "# 📊 Resumo Consolidado da Bateria de Auditoria Forense\n",
            f"- **Data da Execução:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"- **Arquivo YAML:** `{args.bateria_yaml}`",
            f"- **Total de Testes:** {len(testes_list)}\n",
            "## 📈 Tabela Comparativa de Modelos\n",
        ]
        cols_exibir = [
            "teste_nome", "modelo", "formato", "gops",
            "recall_detector", "conf_tp_media", "conf_fp_media", "gap_confianca",
            "tracker_recall_medio", "total_trocas_id", "total_alucinacoes_fp"
        ]
        cols_presentes = [c for c in cols_exibir if c in df_cons.columns]
        linhas_md.append(_df_para_tabela_markdown(df_cons[cols_presentes]))
        linhas_md.append("\n---\n*Gerado automaticamente pelo framework de auditoria.*")
        with open(md_cons, "w", encoding="utf-8") as f:
            f.write("\n".join(linhas_md))

        print("\n" + "=" * 70)
        print("🎉 BATERIA DE AUDITORIA FINALIZADA COM SUCESSO!")
        print(f"💾 CSV Consolidado:      {csv_cons}")
        print(f"📝 Relatório Markdown:  {md_cons}")
        print("=" * 70 + "\n")

    # MODO 2: EXECUÇÃO INDIVIDUAL
    else:
        executar_auditoria_individual(args)


if __name__ == "__main__":
    main()
