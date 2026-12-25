# -*- coding: utf-8 -*-
"""
Script para Ajuste de Hiperparâmetros de Tracking usando Otimização Bayesiana (scikit-optimize).

Métrica Otimizada: HOTA (Higher Order Tracking Accuracy)
Entrada: Diretório de validação com subdiretórios de FPS (ex: 30FPS, 60FPS, etc.)
Saída: Arquivos YAML com a melhor configuração encontrada salvos em:
       tracker_configs/{mes}/{fps}FPS/{timestamp}/{tracker_name}_{fps}FPS_{mes}.yaml
"""

import os
import sys
import subprocess
from datetime import datetime

# --- ISOLAMENTO DE CUDA ANTES DE IMPORTAR O TORCH ---
if "--device" in sys.argv:
    idx = sys.argv.index("--device")
    req_device = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "GPU"
else:
    req_device = "GPU"

req_device_upper = req_device.strip().upper()
if req_device_upper == "GPU" or req_device_upper.startswith("CUDA"):
    test_cmd = [sys.executable, "-c", "import torch; t = torch.zeros(1, device='cuda:0'); _ = t + 1"]
    res = subprocess.run(test_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("⚠️ GPU detectada é incompatível com os kernels CUDA do PyTorch atual. Isolando GPU (CUDA_VISIBLE_DEVICES='') e forçando CPU!")
        os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse
import glob
import pickle
import re
import shutil
import cv2
import matplotlib
matplotlib.use("Agg") # Evita erro sem display gráfico
import numpy as np
import pandas as pd
import torch
import torchvision
import torchvision.ops
import yaml
from tqdm import tqdm

# --- CPU FALLBACK DE NMS PARA TORCHVISION ---
def cpu_nms(boxes, scores, iou_threshold):
    if boxes.numel() == 0:
        return torch.empty((0,), dtype=torch.int64, device=boxes.device)
    x1 = boxes[:, 0]
    y1 = boxes[:, 1]
    x2 = boxes[:, 2]
    y2 = boxes[:, 3]
    areas = (x2 - x1) * (y2 - y1)
    _, order = scores.sort(0, descending=True)
    keep = []
    while order.numel() > 0:
        if order.numel() == 1:
            i = order.item()
            keep.append(i)
            break
        i = order[0].item()
        keep.append(i)
        xx1 = torch.maximum(x1[i], x1[order[1:]])
        yy1 = torch.maximum(y1[i], y1[order[1:]])
        xx2 = torch.minimum(x2[i], x2[order[1:]])
        yy2 = torch.minimum(y2[i], y2[order[1:]])
        w = torch.clamp(xx2 - xx1, min=0.0)
        h = torch.clamp(yy2 - yy1, min=0.0)
        inter = w * h
        ovr = inter / (areas[i] + areas[order[1:]] - inter)
        inds = torch.where(ovr <= iou_threshold)[0]
        order = order[inds + 1]
    return torch.tensor(keep, dtype=torch.int64, device=boxes.device)

_orig_tv_nms = torchvision.ops.nms

def _safe_tv_nms(boxes, scores, iou_threshold):
    try:
        return _orig_tv_nms(boxes, scores, iou_threshold)
    except Exception as e:
        if "CUDA" in str(e) or "kernel image" in str(e) or "device" in str(e):
            return cpu_nms(boxes.cpu(), scores.cpu(), iou_threshold)
        raise e

torchvision.ops.nms = _safe_tv_nms

# --- PATCH DE COMPATIBILIDADE NUMPY 2.0+ PARA MOTMETRICS ---
if not hasattr(np, "asfarray"):
    np.asfarray = lambda a, dtype=float: np.asarray(a, dtype=dtype)

import motmetrics as mm
from ensemble_boxes import nms, non_maximum_weighted, weighted_boxes_fusion
from scipy.optimize import linear_sum_assignment


# =====================================================================
# FUNÇÃO OFICIAL PARA CÁLCULO DE HOTA (Higher Order Tracking Accuracy)
# =====================================================================

def calcular_hota(df_gt, df_pred, alpha_thresholds=None):
    """
    Calcula a métrica HOTA (Higher Order Tracking Accuracy) e suas componentes
    (DetA: Detection Accuracy, AssA: Association Accuracy, LocA: Localization Accuracy)
    com base na formulação oficial de Luiten et al. (IJCV 2021).
    """
    if alpha_thresholds is None:
        alpha_thresholds = np.linspace(0.05, 0.95, 19)

    empty_res = {"hota": 0.0, "deta": 0.0, "assa": 0.0, "loca": 0.0}
    if df_gt.empty or df_pred.empty:
        return empty_res

    # Converter bounding boxes (x, y, w, h) -> (x1, y1, x2, y2) por frame
    gt_frames = {}
    for f_id, group in df_gt.groupby("frame_id"):
        boxes = group[["x", "y", "w", "h"]].values.copy()
        boxes[:, 2] += boxes[:, 0]
        boxes[:, 3] += boxes[:, 1]
        gt_frames[f_id] = {
            "ids": group["track_id"].values,
            "boxes": boxes
        }

    pred_frames = {}
    for f_id, group in df_pred.groupby("frame_id"):
        boxes = group[["x", "y", "w", "h"]].values.copy()
        boxes[:, 2] += boxes[:, 0]
        boxes[:, 3] += boxes[:, 1]
        pred_frames[f_id] = {
            "ids": group["track_id"].values,
            "boxes": boxes
        }

    todos_frame_ids = sorted(list(set(gt_frames.keys()).union(set(pred_frames.keys()))))

    hota_alpha_list = []
    deta_alpha_list = []
    assa_alpha_list = []
    loca_alpha_list = []

    def iou_batch(boxes1, boxes2):
        if len(boxes1) == 0 or len(boxes2) == 0:
            return np.empty((len(boxes1), len(boxes2)))
        x1 = np.maximum(boxes1[:, 0:1], boxes2[:, 0:1].T)
        y1 = np.maximum(boxes1[:, 1:2], boxes2[:, 1:2].T)
        x2 = np.minimum(boxes1[:, 2:3], boxes2[:, 2:3].T)
        y2 = np.minimum(boxes1[:, 3:4], boxes2[:, 3:4].T)

        inter = np.maximum(0.0, x2 - x1) * np.maximum(0.0, y2 - y1)
        area1 = (boxes1[:, 2] - boxes1[:, 0]) * (boxes1[:, 3] - boxes1[:, 1])
        area2 = (boxes2[:, 2] - boxes2[:, 0]) * (boxes2[:, 3] - boxes2[:, 1])
        union = area1[:, None] + area2[None, :] - inter
        return np.where(union > 0, inter / union, 0.0)

    for alpha in alpha_thresholds:
        matches_per_frame = []
        total_gt_count = 0
        total_pred_count = 0

        gt_id_total_occurrences = {}
        pred_id_total_occurrences = {}

        for f_id in todos_frame_ids:
            gt_data = gt_frames.get(f_id, {"ids": np.array([]), "boxes": np.empty((0, 4))})
            pred_data = pred_frames.get(f_id, {"ids": np.array([]), "boxes": np.empty((0, 4))})

            gt_ids = gt_data["ids"]
            pred_ids = pred_data["ids"]
            gt_boxes = gt_data["boxes"]
            pred_boxes = pred_data["boxes"]

            total_gt_count += len(gt_ids)
            total_pred_count += len(pred_ids)

            for gid in gt_ids:
                gt_id_total_occurrences[gid] = gt_id_total_occurrences.get(gid, 0) + 1
            for pid in pred_ids:
                pred_id_total_occurrences[pid] = pred_id_total_occurrences.get(pid, 0) + 1

            if len(gt_ids) == 0 or len(pred_ids) == 0:
                continue

            iou_mat = iou_batch(gt_boxes, pred_boxes)
            row_ind, col_ind = linear_sum_assignment(-iou_mat)

            for r, c in zip(row_ind, col_ind):
                iou_val = iou_mat[r, c]
                if iou_val >= alpha:
                    matches_per_frame.append((f_id, gt_ids[r], pred_ids[c], iou_val))

        num_tp = len(matches_per_frame)
        num_fn = total_gt_count - num_tp
        num_fp = total_pred_count - num_tp

        denom_det = num_tp + num_fn + num_fp
        if denom_det == 0 or num_tp == 0:
            deta_alpha_list.append(0.0)
            assa_alpha_list.append(0.0)
            hota_alpha_list.append(0.0)
            loca_alpha_list.append(0.0)
            continue

        deta_a = num_tp / float(denom_det)

        tpa_counts = {}
        for _, gid, pid, _ in matches_per_frame:
            pair = (gid, pid)
            tpa_counts[pair] = tpa_counts.get(pair, 0) + 1

        ass_scores = []
        iou_scores = []

        for _, gid, pid, iou_val in matches_per_frame:
            tpa = tpa_counts[(gid, pid)]
            fpa = pred_id_total_occurrences[pid] - tpa
            fna = gt_id_total_occurrences[gid] - tpa
            a_score = tpa / float(tpa + fpa + fna)
            ass_scores.append(a_score)
            iou_scores.append(iou_val)

        assa_a = np.mean(ass_scores) if ass_scores else 0.0
        hota_a = np.sqrt(deta_a * assa_a)
        loca_a = np.mean(iou_scores) if iou_scores else 0.0

        deta_alpha_list.append(deta_a)
        assa_alpha_list.append(assa_a)
        hota_alpha_list.append(hota_a)
        loca_alpha_list.append(loca_a)

    return {
        "hota": float(round(np.mean(hota_alpha_list) * 100.0, 2)),
        "deta": float(round(np.mean(deta_alpha_list) * 100.0, 2)),
        "assa": float(round(np.mean(assa_alpha_list) * 100.0, 2)),
        "loca": float(round(np.mean(loca_alpha_list) * 100.0, 2)),
    }

# Importação resiliente dos Trackers BoxMOT
try:
    from boxmot.trackers.bbox.bytetrack import ByteTrack
except Exception:
    try:
        from boxmot import ByteTrack
    except Exception:
        try:
            from boxmot.trackers.bytetrack.bytetrack import BYTETracker as ByteTrack
        except Exception:
            try:
                from boxmot.trackers.bytetrack.bytetrack import ByteTrack
            except Exception:
                try:
                    from boxmot.trackers.bystrack.bystrack import BysTrack as ByteTrack
                except Exception:
                    from boxmot.trackers.bbox.bytetrack import BYTETracker as ByteTrack

try:
    from boxmot.trackers.bbox.ocsort import OcSort as OCSORT
except Exception:
    try:
        from boxmot import OCSORT
    except Exception:
        try:
            from boxmot.trackers.ocsort.ocsort import OCSORT
        except Exception:
            OCSORT = None

try:
    from boxmot.trackers.bbox.botsort import BotSort as BoTSORT
except Exception:
    try:
        from boxmot import BoTSORT
    except Exception:
        try:
            from boxmot.trackers.botsort.botsort import BoTSORT
        except Exception:
            BoTSORT = None

from sahi.predict import predict
from skopt import gp_minimize
from skopt.space import Categorical, Real, Integer
from skopt.utils import use_named_args


# =====================================================================
# CARREGAMENTO DO ESPAÇO DE BUSCA DOS TRACKERS VIA YAML
# =====================================================================

def carregar_search_space_yaml(yaml_path, tracker_name):
    if not os.path.exists(yaml_path):
        raise FileNotFoundError(f"Arquivo YAML de espaços de busca não encontrado: {yaml_path}")
    
    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if tracker_name not in data:
        raise ValueError(f"Tracker '{tracker_name}' não encontrado no arquivo {yaml_path}")

    params_config = data[tracker_name].get("params", {})
    dimensions = []
    param_names = []

    for name, pdata in params_config.items():
        ptype = pdata.get("type", "").lower()
        param_names.append(name)
        if ptype == "categorical":
            dimensions.append(Categorical(pdata["categories"], name=name))
        elif ptype == "real":
            dimensions.append(Real(pdata["bounds"][0], pdata["bounds"][1], name=name))
        elif ptype == "integer":
            dimensions.append(Integer(pdata["bounds"][0], pdata["bounds"][1], name=name))
        else:
            raise ValueError(f"Tipo de parâmetro desconhecido '{ptype}' para {name}")

    return dimensions, param_names


# =====================================================================
# INSTANCIAÇÃO DE TRACKERS
# =====================================================================

def instanciar_tracker(tracker_name, fps_video, params):
    if tracker_name == "bytetrack":
        try:
            tracker = ByteTrack(
                track_thresh=params.get("byte_track_thresh", 0.4),
                match_thresh=params.get("byte_match_thresh", 0.8),
                track_buffer=int(params.get("track_buffer", 120)),
                frame_rate=fps_video,
            )
        except Exception:
            tracker = ByteTrack()
        if hasattr(tracker, "det_thresh") and "byte_track_thresh" in params:
            tracker.det_thresh = params["byte_track_thresh"] + 0.10
        if hasattr(tracker, "low_thresh") and "min_conf_pre_tracking" in params:
            tracker.low_thresh = params["min_conf_pre_tracking"]
        return tracker

    elif tracker_name == "norfair":
        try:
            from norfair import Tracker
        except ImportError:
            raise ImportError("O pacote 'norfair' não está instalado. Instale usando: pip install norfair")
        return Tracker(
            distance_function="euclidean",
            distance_threshold=params.get("norfair_distance_threshold", 30.0),
            initialization_delay=1,
            hit_counter_max=int(params.get("norfair_hit_counter_max", 30))
        )

    elif tracker_name == "ocsort":
        if OCSORT is None:
            raise ImportError("OCSORT não está disponível na versão instalada do BoxMOT.")
        try:
            return OCSORT(
                det_thresh=params.get("ocsort_det_thresh", 0.4),
                max_age=int(params.get("ocsort_max_age", 30)),
                iou_threshold=params.get("ocsort_iou_threshold", 0.3),
                delta_t=3,
                asso_func="iou",
                inertia=0.2,
                use_byte=True,
            )
        except Exception as e:
            raise RuntimeError(f"Erro ao instanciar OCSORT: {e}")

    elif tracker_name == "botsort":
        if BoTSORT is None:
            raise ImportError("BoTSORT não está disponível na versão instalada do BoxMOT.")
        try:
            # Decisão de Projeto:
            # 1. use_cmc=False: A câmera é fixa na entrada da colmeia, eliminando a necessidade de
            #    Camera Motion Compensation (ECC) e evitando warnings de não-convergência e sobrecarga computacional.
            # 2. with_reid=False: Rastreamento puramente geométrico (IoU + Kalman Filter), sem necessidade de modelo de ReID.
            return BoTSORT(
                track_high_thresh=params.get("botsort_track_high_thresh", 0.4),
                track_buffer=int(params.get("botsort_track_buffer", 30)),
                match_thresh=params.get("botsort_match_thresh", 0.8),
                frame_rate=fps_video,
                use_cmc=False,
                with_reid=False,
                reid_model=None,
            )
        except Exception as e:
            raise RuntimeError(f"Erro ao instanciar BoTSORT: {e}")

    else:
        raise ValueError(f"Tracker desconhecido: {tracker_name}")


# =====================================================================
# TÉCNICAS DE LIMPEZA E PRÉ/PÓS PROCESSAMENTO
# =====================================================================

def filtrar_por_confianca(df, min_conf=0.40):
    return df[df["conf"] >= min_conf].copy()


def filtrar_por_tamanho_area(df, min_area=350, max_area=20000):
    area = df["w"] * df["h"]
    return df[(area >= min_area) & (area <= max_area)].copy()


def filtrar_por_proporcao(df, max_aspect_ratio=3.5):
    proporcao = np.maximum(df["w"], df["h"]) / np.maximum(
        np.minimum(df["w"], df["h"]), 1e-5
    )
    return df[proporcao <= max_aspect_ratio].copy()


def filtrar_artefatos_borda_video(df, largura_video=1280, altura_video=720, margem_px=2):
    na_borda = (
        (df["x"] <= margem_px)
        | (df["y"] <= margem_px)
        | ((df["x"] + df["w"]) >= (largura_video - margem_px))
        | ((df["y"] + df["h"]) >= (altura_video - margem_px))
    )
    area = df["w"] * df["h"]
    fragmento_borda = na_borda & (area < 50)
    return df[~fragmento_borda].copy()


def executar_pipeline_limpeza_deteccoes(df, config):
    df_limpo = df.copy()

    if config.get("usar_filtro_confianca", True):
        df_limpo = filtrar_por_confianca(df_limpo, min_conf=config["min_conf"])

    if config.get("usar_filtro_tamanho", True):
        df_limpo = filtrar_por_tamanho_area(
            df_limpo,
            min_area=config.get("min_area", 350),
            max_area=config.get("max_area", 20000),
        )

    if config.get("usar_filtro_proporcao", True):
        df_limpo = filtrar_por_proporcao(
            df_limpo, max_aspect_ratio=config.get("max_aspect_ratio", 3.5)
        )

    if config.get("usar_filtro_bordas", False):
        df_limpo = filtrar_artefatos_borda_video(
            df_limpo,
            largura_video=config.get("largura_video", 1280),
            altura_video=config.get("altura_video", 720),
            margem_px=config.get("margem_px", 2),
        )

    return df_limpo


def filtrar_alucinacoes_estaticas(df_tracked, limiar_movimento_px=5.0, min_frames=60):
    if df_tracked.empty or "track_id" not in df_tracked.columns:
        return df_tracked

    ids_validos = []
    for track_id, group in df_tracked.groupby("track_id"):
        if len(group) < min_frames:
            ids_validos.append(track_id)
            continue

        deslocamento_x = group["x"].max() - group["x"].min()
        deslocamento_y = group["y"].max() - group["y"].min()
        deslocamento_total = np.sqrt(deslocamento_x**2 + deslocamento_y**2)

        if deslocamento_total >= limiar_movimento_px:
            ids_validos.append(track_id)

    return df_tracked[df_tracked["track_id"].isin(ids_validos)].copy()


# =====================================================================
# AUXILIARES DE EXTRAÇÃO E RESOLUÇÃO DE GPU
# =====================================================================

def extrair_mes(validation_dir: str) -> str:
    m = re.search(
        r"(janeiro|fevereiro|marco|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)",
        validation_dir,
        re.IGNORECASE,
    )
    return m.group(1).lower() if m else "desconhecido"


def extrair_numero_frame(filepath: str) -> int:
    m = re.search(r"_(\d+)\.pickle$", filepath)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d+)", os.path.basename(filepath))
    return int(m.group(1)) if m else 0


def resolver_dispositivo_final(device_arg: str) -> str:
    device_arg_clean = device_arg.strip()
    if device_arg_clean.upper() == "GPU":
        target_device = "cuda:0"
    elif device_arg_clean.upper() == "CPU":
        target_device = "cpu"
    else:
        target_device = device_arg_clean

    if target_device.startswith("cuda"):
        if not torch.cuda.is_available() or os.environ.get("CUDA_VISIBLE_DEVICES") == "":
            print(f"⚠️ GPU não está disponível para PyTorch nesta sessão. Redirecionando de '{device_arg}' para 'cpu'.")
            return "cpu"
    return target_device


# =====================================================================
# OTIMIZAÇÃO POR DIRETÓRIO DE FPS
# =====================================================================

def descobrir_cenas_validacao(fps_dir: str) -> list:
    """
    Descobre todas as cenas de vídeo e seus respectivos arquivos GT no diretório do FPS.
    Suporta subpastas por horário (ex: validation/30FPS/11h/, 14h/...) ou vídeo direto na pasta.
    """
    cenas = []
    subdirs = [
        os.path.join(fps_dir, d) for d in sorted(os.listdir(fps_dir))
        if os.path.isdir(os.path.join(fps_dir, d)) and d.lower() != "gt" and not d.startswith(".")
    ]
    
    subdirs_com_video = []
    for sd in subdirs:
        mp4s = glob.glob(os.path.join(sd, "*.mp4")) or glob.glob(os.path.join(sd, "**", "*.mp4"), recursive=True)
        if mp4s:
            subdirs_com_video.append(sd)

    if subdirs_com_video:
        for sd in subdirs_com_video:
            nome_cena = os.path.basename(sd)
            mp4s = glob.glob(os.path.join(sd, "*.mp4")) or glob.glob(os.path.join(sd, "**", "*.mp4"), recursive=True)
            video_path = mp4s[0]
            gt_file = None
            potenciais_gts = [
                os.path.join(sd, "gt", "gt.txt"),
                os.path.join(sd, "gt.txt"),
            ] + glob.glob(os.path.join(sd, "**", "gt.txt"), recursive=True)
            for cand in potenciais_gts:
                if os.path.exists(cand):
                    gt_file = cand
                    break
            if video_path and gt_file:
                cenas.append({
                    "nome_cena": nome_cena,
                    "video_path": video_path,
                    "gt_file": gt_file,
                })
    else:
        mp4s = glob.glob(os.path.join(fps_dir, "*.mp4")) or glob.glob(os.path.join(fps_dir, "**", "*.mp4"), recursive=True)
        if mp4s:
            video_path = mp4s[0]
            gt_file = None
            potenciais_gts = [
                os.path.join(fps_dir, "gt", "gt.txt"),
                os.path.join(fps_dir, "gt.txt"),
            ] + glob.glob(os.path.join(fps_dir, "**", "gt.txt"), recursive=True)
            for cand in potenciais_gts:
                if os.path.exists(cand):
                    gt_file = cand
                    break
            if video_path and gt_file:
                cenas.append({
                    "nome_cena": os.path.basename(fps_dir),
                    "video_path": video_path,
                    "gt_file": gt_file,
                })

    return cenas


def carregar_rotulos_labels_txt(gt_path: str) -> list:
    """
    Busca o arquivo labels.txt associado ao Ground Truth para determinar os nomes
    e ordem das classes no padrão MOT (onde linha 1 = class_id 1, linha 2 = class_id 2).
    """
    diretorio = os.path.dirname(gt_path)
    candidatos = [
        os.path.join(diretorio, "labels.txt"),
        os.path.join(diretorio, "gt", "labels.txt"),
    ]
    for cand in candidatos:
        if os.path.exists(cand):
            try:
                with open(cand, "r", encoding="utf-8") as f:
                    rotulos = [line.strip().lower() for line in f if line.strip()]
                    if rotulos:
                        return rotulos
            except Exception:
                pass
    return ["bee", "pollen"]


def otimizar_fps_directory(fps_dir, model_path, mes_str, args, device_final, trackers_para_rodar):
    fps_dir_name = os.path.basename(fps_dir)
    m_fps = re.search(r"(\d+)", fps_dir_name)
    fps_num = int(m_fps.group(1)) if m_fps else 30

    print(f"\n" + "=" * 80)
    print(f"📂 PROCESSANDO DIRETÓRIO: {fps_dir_name} ({fps_num} FPS)")
    print("=" * 80)

    # 1. Descobrir todas as cenas de validação (horários múltiplos ou vídeo único)
    cenas = descobrir_cenas_validacao(fps_dir)
    if not cenas:
        print(f"⚠️ Pulando {fps_dir_name}: Nenhum par de Vídeo (.mp4) + Ground Truth (.txt) encontrado.")
        return

    print(f"🎬 Cenas/Horários encontrados para {fps_dir_name} ({len(cenas)} cena(s)): {[c['nome_cena'] for c in cenas]}")

    # 2. Executar SAHI e carregar em RAM para TODAS as cenas
    cenas_preparadas = []
    temp_sahi_base = os.path.abspath(os.path.join(args.output_temp_dir, f"{fps_dir_name}_{mes_str}"))

    for c in cenas:
        nome_cena = c["nome_cena"]
        video_path = c["video_path"]
        gt_file = c["gt_file"]

        cap = cv2.VideoCapture(video_path)
        video_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        video_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps_video = cap.get(cv2.CAP_PROP_FPS)
        if fps_video <= 0:
            fps_video = float(fps_num)
        cap.release()

        temp_sahi_out = os.path.join(temp_sahi_base, nome_cena)
        if os.path.exists(temp_sahi_out):
            shutil.rmtree(temp_sahi_out)
        os.makedirs(temp_sahi_out, exist_ok=True)

        print(f"  - Executando SAHI na cena '{nome_cena}' ({os.path.basename(video_path)})...")
        predict(
            model_type="yolov8",
            model_path=model_path,
            model_device=device_final,
            model_confidence_threshold=0.01,
            source=video_path,
            slice_height=args.slice_size,
            slice_width=args.slice_size,
            overlap_height_ratio=0.2,
            overlap_width_ratio=0.2,
            postprocess_type="NMS",
            postprocess_match_threshold=0.5,
            postprocess_class_agnostic=True,
            export_pickle=True,
            export_crop=False,
            project=temp_sahi_out,
            name="sahi_pickles",
        )

        pickle_dir = os.path.join(temp_sahi_out, "sahi_pickles", "pickles")
        pickle_files = glob.glob(os.path.join(pickle_dir, "*.pickle"))
        if not pickle_files:
            raise FileNotFoundError(f"Erro: Nenhum pickle gerado para a cena '{nome_cena}' em {pickle_dir}")

        frames_data_raw = []
        for pickle_path in pickle_files:
            frame_id = extrair_numero_frame(pickle_path)
            with open(pickle_path, "rb") as f:
                result = pickle.load(f)

            predictions = (
                result.object_prediction_list
                if hasattr(result, "object_prediction_list")
                else (result if isinstance(result, list) else [])
            )

            boxes, scores, labels = [], [], []
            for pred in predictions:
                if not pred or not hasattr(pred, "bbox"):
                    continue
                bbox = pred.bbox
                boxes.append([
                    np.clip(bbox.minx / float(video_w), 0.0, 1.0),
                    np.clip(bbox.miny / float(video_h), 0.0, 1.0),
                    np.clip(bbox.maxx / float(video_w), 0.0, 1.0),
                    np.clip(bbox.maxy / float(video_h), 0.0, 1.0),
                ])
                scores.append(pred.score.value)
                labels.append(pred.category.id)

            frames_data_raw.append({"frame_id": frame_id, "boxes": boxes, "scores": scores, "labels": labels})

        # Carregar GT e normalizar classes via labels.txt
        colunas_mot = ["frame_id", "track_id", "x", "y", "w", "h", "conf", "class_id", "vis"]
        df_gt = pd.read_csv(gt_file, header=None, names=colunas_mot)
        rotulos = carregar_rotulos_labels_txt(gt_file)
        yolo_name_to_id = {"bee": 0, "pollen": 1}
        mot_id_to_yolo_id = {}
        for idx, name in enumerate(rotulos):
            mot_id = idx + 1
            yolo_id = yolo_name_to_id.get(name, idx)
            mot_id_to_yolo_id[mot_id] = yolo_id

        if "class_id" in df_gt.columns:
            df_gt["class_id"] = df_gt["class_id"].map(lambda cid: mot_id_to_yolo_id.get(int(cid), int(cid) - 1))

        cenas_preparadas.append({
            "nome_cena": nome_cena,
            "video_path": video_path,
            "gt_file": gt_file,
            "df_gt": df_gt,
            "frames_data_raw": frames_data_raw,
            "video_w": video_w,
            "video_h": video_h,
            "fps_video": fps_video,
        })

    # 3. Preparar Diretório de Saída com Timestamp
    timestamp_str = datetime.now().strftime("%Y-%m-%d-H%H-M%M")
    output_dir = os.path.join("tracker_configs", mes_str, f"{fps_num}FPS", timestamp_str)
    os.makedirs(output_dir, exist_ok=True)

    yaml_spaces_path = os.path.join(os.path.dirname(__file__), "tracker_search_spaces.yaml")

    # Função de Avaliação em uma única cena
    def rodar_eval_cena(cena_data, tracker_name, **params):
        metodo_pos = params.get("metodo_pos", "NMS")
        iou_thresh_manual = params.get("iou_thresh_manual", 0.5)
        min_conf_pre_tracking = params.get("min_conf_pre_tracking", 0.2)
        limiar_movimento_estatico = params.get("limiar_movimento_estatico", 5.0)

        frames_data_raw = cena_data["frames_data_raw"]
        video_w = cena_data["video_w"]
        video_h = cena_data["video_h"]
        fps_video = cena_data["fps_video"]
        df_gt = cena_data["df_gt"]

        deteccoes_brutas = []
        for data in frames_data_raw:
            if not data["boxes"]:
                continue

            b_list = [data["boxes"]]
            s_list = [data["scores"]]
            l_list = [data["labels"]]

            if metodo_pos == "WBF":
                b_res, s_res, l_res = weighted_boxes_fusion(
                    b_list, s_list, l_list, iou_thr=iou_thresh_manual, skip_box_thr=0.0
                )
            elif metodo_pos == "NMM":
                b_res, s_res, l_res = non_maximum_weighted(
                    b_list, s_list, l_list, iou_thr=iou_thresh_manual, skip_box_thr=0.0
                )
            else:
                b_res, s_res, l_res = nms(
                    b_list, s_list, l_list, iou_thr=iou_thresh_manual
                )

            for b, s, l in zip(b_res, s_res, l_res):
                deteccoes_brutas.append({
                    "frame_id": data["frame_id"],
                    "track_id": -1,
                    "x": b[0] * video_w,
                    "y": b[1] * video_h,
                    "w": (b[2] - b[0]) * video_w,
                    "h": (b[3] - b[1]) * video_h,
                    "conf": s,
                    "class_id": int(l),
                })

        df_det = pd.DataFrame(deteccoes_brutas)
        empty_metrics = {"hota": 0.0, "deta": 0.0, "assa": 0.0, "loca": 0.0, "mota": 0.0, "idf1": 0.0}
        if df_det.empty:
            return empty_metrics

        usar_limpeza = getattr(args, "limpeza", False)
        config_limp = {
            "usar_filtro_confianca": usar_limpeza,
            "min_conf": min_conf_pre_tracking,
            "usar_filtro_tamanho": usar_limpeza,
            "min_area": 350,
            "max_area": 20000,
            "usar_filtro_proporcao": usar_limpeza,
            "max_aspect_ratio": 3.5,
            "usar_filtro_bordas": False,
            "largura_video": video_w,
            "altura_video": video_h,
        }
        df_limpo = executar_pipeline_limpeza_deteccoes(df_det, config_limp)

        if df_limpo.empty:
            return empty_metrics

        tracker = instanciar_tracker(tracker_name, fps_video, params)
        resultados_tracker = []
        frame_dummy = np.zeros((int(video_h), int(video_w), 3), dtype=np.uint8)

        for f_id in sorted(df_limpo["frame_id"].unique()):
            df_f = df_limpo[df_limpo["frame_id"] == f_id]
            if tracker_name == "norfair":
                from norfair import Detection
                norfair_dets = []
                for _, row in df_f.iterrows():
                    points = np.array([[row["x"], row["y"]], [row["x"] + row["w"], row["y"] + row["h"]]])
                    norfair_dets.append(
                        Detection(
                            points=points,
                            scores=np.array([row["conf"], row["conf"]]),
                            data={"cls": int(row["class_id"])}
                        )
                    )
                tracks = tracker.update(detections=norfair_dets)
                for t in tracks:
                    bbox = t.estimate
                    x1, y1 = bbox[0]
                    x2, y2 = bbox[1]
                    cls_id = t.last_detection.data["cls"] if t.last_detection else 0
                    resultados_tracker.append({
                        "frame_id": int(f_id),
                        "track_id": int(t.id),
                        "x": x1,
                        "y": y1,
                        "w": x2 - x1,
                        "h": y2 - y1,
                        "conf": 1.0,
                        "class_id": int(cls_id),
                        "vis": 1,
                    })
            else:  # Trackers BoxMOT (bytetrack, ocsort, botsort)
                dets = np.array([
                    [row["x"], row["y"], row["x"] + row["w"], row["y"] + row["h"], row["conf"], row["class_id"]]
                    for _, row in df_f.iterrows()
                ])
                tracks = tracker.update(dets, frame_dummy)
                for t in tracks:
                    resultados_tracker.append({
                        "frame_id": int(f_id),
                        "track_id": int(t[4]),
                        "x": t[0],
                        "y": t[1],
                        "w": t[2] - t[0],
                        "h": t[3] - t[1],
                        "conf": t[5],
                        "class_id": int(t[6]),
                        "vis": 1,
                    })

        df_tracked = pd.DataFrame(resultados_tracker)
        if df_tracked.empty:
            return empty_metrics

        df_mot_final = filtrar_alucinacoes_estaticas(
            df_tracked, limiar_movimento_px=limiar_movimento_estatico, min_frames=60
        )
        if df_mot_final.empty:
            return empty_metrics

        # 1. Cálculo HOTA (HOTA, DetA, AssA, LocA)
        res_hota = calcular_hota(df_gt, df_mot_final)

        # 2. Cálculo MOTA e IDF1 secundários para comparação histórica
        acc = mm.MOTAccumulator(auto_id=True)
        todos_frames = sorted(list(set(df_gt["frame_id"].unique()).union(set(df_mot_final["frame_id"].unique()))))
        for f_id in todos_frames:
            gt_f = df_gt[df_gt["frame_id"] == f_id]
            pred_f = df_mot_final[df_mot_final["frame_id"] == f_id]
            dist_matrix = mm.distances.iou_matrix(
                gt_f[["x", "y", "w", "h"]].values, pred_f[["x", "y", "w", "h"]].values, max_iou=0.5
            )
            acc.update(gt_f["track_id"].values, pred_f["track_id"].values, dist_matrix)

        mh = mm.metrics.create()
        resumo = mh.compute(acc, metrics=["mota", "idf1"])
        mota_val = resumo["mota"].values[0] if "mota" in resumo.columns and not resumo["mota"].isna().all() else 0.0
        idf1_val = resumo["idf1"].values[0] if "idf1" in resumo.columns and not resumo["idf1"].isna().all() else 0.0
        
        mota = 0.0 if (np.isinf(mota_val) or np.isnan(mota_val)) else float(mota_val * 100.0)
        idf1 = 0.0 if (np.isinf(idf1_val) or np.isnan(idf1_val)) else float(idf1_val * 100.0)


        return {
            "hota": res_hota["hota"],
            "deta": res_hota["deta"],
            "assa": res_hota["assa"],
            "loca": res_hota["loca"],
            "mota": float(round(mota, 2)),
            "idf1": float(round(idf1, 2)),
        }

    # Função de Avaliação Global (Média Penalizada pela Variância + Trava MOTA)
    def rodar_eval_pipeline(tracker_name, **params):
        metricas_cenas = {}
        scores_cenas = []

        for cena_data in cenas_preparadas:
            res_c = rodar_eval_cena(cena_data, tracker_name, **params)
            
            # Trava Punitiva do MOTA por Cena:
            # score = max(0.0, hota + mota) para penalizar fortemente falsos positivos/alucinações
            hota_c = res_c["hota"]
            mota_c = res_c["mota"]
            score_c = max(0.0, hota_c + mota_c)
            res_c["score"] = float(round(score_c, 2))
            
            metricas_cenas[cena_data["nome_cena"]] = res_c
            scores_cenas.append(score_c)

        if not metricas_cenas:
            return {
                "score_robust": 0.0, "mu_score": 0.0, "std_score": 0.0,
                "hota": 0.0, "deta": 0.0, "assa": 0.0, "loca": 0.0, "mota": 0.0, "idf1": 0.0,
                "por_cena": {}
            }

        # Cálculo da Média Penalizada pela Variância (Estabilidade Temporal): Score_Robust = μ_score - (1.0 * σ_score)
        mu_score = float(np.mean(scores_cenas))
        std_score = float(np.std(scores_cenas)) if len(scores_cenas) > 1 else 0.0
        score_robust = max(0.0, mu_score - (1.0 * std_score))

        list_m = list(metricas_cenas.values())
        hota_med = float(round(np.mean([m["hota"] for m in list_m]), 2))
        deta_med = float(round(np.mean([m["deta"] for m in list_m]), 2))
        assa_med = float(round(np.mean([m["assa"] for m in list_m]), 2))
        loca_med = float(round(np.mean([m["loca"] for m in list_m]), 2))
        mota_med = float(round(np.mean([m["mota"] for m in list_m]), 2))
        idf1_med = float(round(np.mean([m["idf1"] for m in list_m]), 2))

        return {
            "score_robust": float(round(score_robust, 2)),
            "mu_score": float(round(mu_score, 2)),
            "std_score": float(round(std_score, 2)),
            "hota": hota_med,
            "deta": deta_med,
            "assa": assa_med,
            "loca": loca_med,
            "mota": mota_med,
            "idf1": idf1_med,
            "por_cena": metricas_cenas,
        }

    # 4. Iterar sobre cada tracker configurado
    for tracker_name in trackers_para_rodar:
        print(f"\n" + "🚀" * 40)
        print(f"🎯 Otimizando Tracker '{tracker_name.upper()}' para {fps_dir_name} ({mes_str}) em {len(cenas_preparadas)} cena(s)")
        print("🚀" * 40)

        try:
            space, param_names = carregar_search_space_yaml(yaml_spaces_path, tracker_name)
        except Exception as e:
            print(f"⚠️ Erro ao carregar espaço de busca para {tracker_name}: {e}. Pulando...")
            continue

        historico_trials = []
        trial_counter = [0]

        @use_named_args(space)
        def evaluate_pipeline(**kwargs):
            trial_counter[0] += 1
            metrics = rodar_eval_pipeline(tracker_name, **kwargs)
            
            trial_log = {
                "trial": trial_counter[0],
                "score_robust": metrics["score_robust"],
                "mu_score": metrics["mu_score"],
                "std_score": metrics["std_score"],
                "hota_med": metrics["hota"],
                "mota_med": metrics["mota"],
                "idf1_med": metrics["idf1"],
            }
            for p_name in param_names:
                val = kwargs.get(p_name)
                if isinstance(val, (float, np.floating)):
                    val = float(round(val, 4))
                trial_log[p_name] = val
                
            historico_trials.append(trial_log)

            return -metrics["score_robust"]

        print(f"  - Executando Otimização Bayesiana com Score Robusto μ - σ ({args.n_calls} iterações, {args.n_random_starts} inícios aleatórios)...")
        res = gp_minimize(
            evaluate_pipeline,
            space,
            n_calls=args.n_calls,
            n_random_starts=args.n_random_starts,
            random_state=42,
        )

        best_params = {}
        for name, val in zip(param_names, res.x):
            if isinstance(val, (float, np.floating)):
                best_params[name] = float(round(val, 4))
            elif isinstance(val, (int, np.integer)):
                best_params[name] = int(val)
            else:
                best_params[name] = str(val)

        best_metrics = rodar_eval_pipeline(tracker_name, **best_params)

        print("\n" + "🌟" * 30)
        print(f"🏆 MELHOR CONFIGURAÇÃO MULTI-CENA PARA {fps_dir_name} ({mes_str}) usando {tracker_name.upper()}:")
        print(f"   Score Robusto (μ - σ): {best_metrics['score_robust']:.2f} (μ={best_metrics['mu_score']:.2f}, σ={best_metrics['std_score']:.2f})")
        print(f"   HOTA Médio: {best_metrics['hota']:.2f}% | MOTA Médio: {best_metrics['mota']:.2f}% | IDF1 Médio: {best_metrics['idf1']:.2f}%")
        print(f"   DetA Médio: {best_metrics['deta']:.2f}% | AssA Médio: {best_metrics['assa']:.2f}% | LocA Médio: {best_metrics['loca']:.2f}%")
        
        if "por_cena" in best_metrics and len(best_metrics["por_cena"]) > 1:
            print("   --- Métricas Individuais por Horário/Cena ---")
            for nome_c, m_c in best_metrics["por_cena"].items():
                print(f"     • {nome_c}: Score={m_c['score']:.2f} (HOTA={m_c['hota']:.2f}%, MOTA={m_c['mota']:.2f}%, IDF1={m_c['idf1']:.2f}%)")

        for k, v in best_params.items():
            print(f"   {k}: {v}")
        print("🌟" * 30 + "\n")

        # 5. Salvar em YAML e CSV de Convergência de Trials
        yaml_filename = f"{tracker_name}_{fps_num}FPS_{mes_str}.yaml"
        yaml_filepath = os.path.join(output_dir, yaml_filename)

        csv_filename = f"{tracker_name}_{fps_num}FPS_{mes_str}_trials.csv"
        csv_filepath = os.path.join(output_dir, csv_filename)

        output_content = {
            "tracker_name": tracker_name,
            "tracker_config": best_params,
            "score_robust": float(best_metrics["score_robust"]),
            "mu_score": float(best_metrics["mu_score"]),
            "std_score": float(best_metrics["std_score"]),
            "metrics": {
                "hota": float(best_metrics["hota"]),
                "deta": float(best_metrics["deta"]),
                "assa": float(best_metrics["assa"]),
                "loca": float(best_metrics["loca"]),
                "mota": float(best_metrics["mota"]),
                "idf1": float(best_metrics["idf1"]),
            },
            "metrics_por_cena": best_metrics.get("por_cena", {}),
            "meta": {
                "fps": fps_num,
                "mes": mes_str,
                "timestamp": timestamp_str,
                "num_cenas": len(cenas_preparadas),
                "cenas_validadas": [c["nome_cena"] for c in cenas_preparadas],
                "videos_validados": [os.path.basename(c["video_path"]) for c in cenas_preparadas],
                "model_path": os.path.basename(model_path),
            }
        }

        with open(yaml_filepath, "w", encoding="utf-8") as f:
            yaml.dump(output_content, f, default_flow_style=False, sort_keys=False)

        # Exportar CSV do histórico de otimização dos trials
        df_trials = pd.DataFrame(historico_trials)
        df_trials.to_csv(csv_filepath, index=False)

        print(f"✅ YAML salvo com sucesso em: {yaml_filepath}")
        print(f"📊 CSV de Trials salvo com sucesso em: {csv_filepath}")


    # Limpar pasta temporária de pickles de todas as cenas
    if os.path.exists(temp_sahi_base):
        shutil.rmtree(temp_sahi_base)


# =====================================================================
# CLI MAIN
# =====================================================================

def str2bool(v):
    if isinstance(v, bool):
        return v
    if str(v).lower() in ("yes", "true", "t", "y", "1"):
        return True
    elif str(v).lower() in ("no", "false", "f", "n", "0"):
        return False
    else:
        raise argparse.ArgumentTypeError("Valor booleano esperado (True/False).")


def main():
    parser = argparse.ArgumentParser(
        description="Script de Ajuste dos Parâmetros do MOTA via Otimização Bayesiana."
    )
    parser.add_argument(
        "--limpeza",
        "-limpeza",
        type=str2bool,
        nargs="?",
        const=True,
        default=False,
        help="Se True, ativa o pipeline de limpeza de detecções (confiança, área, proporção, bordas). Padrão: False.",
    )
    parser.add_argument(
        "--validation_dir",
        type=str,
        required=True,
        help="Diretório de validação (ex: mota_videos/marco/validation).",
    )

    parser.add_argument(
        "--model_path",
        type=str,
        required=True,
        help="Caminho para o arquivo .pt do modelo YOLO.",
    )
    parser.add_argument(
        "--n_calls",
        type=int,
        default=50,
        help="Quantidade total de iterações do gp_minimize por tracker (default: 50).",
    )
    parser.add_argument(
        "--n_random_starts",
        type=int,
        default=15,
        help="Quantidade de explorações aleatórias iniciais por tracker (default: 15).",
    )
    parser.add_argument(
        "--slice_size",
        type=int,
        default=416,
        help="Tamanho do slice do SAHI (default: 416).",
    )
    parser.add_argument(
        "--batch_size",
        type=int,
        default=32,
        help="Batch size da inferência do SAHI (default: 32).",
    )
    parser.add_argument(
        "--device",
        type=str,
        choices=["GPU", "CPU", "gpu", "cpu"],
        default="GPU",
        help="Dispositivo PyTorch para o SAHI/YOLO (GPU ou CPU. Padrao: GPU).",
    )
    parser.add_argument(
        "--trackers",
        type=str,
        nargs="+",
        default=["all"],
        help="Lista de trackers para otimizar (ex: --trackers bytetrack norfair ou --trackers all).",
    )
    parser.add_argument(
        "--output_temp_dir",
        type=str,
        default="./temp_sahi_tuning",
        help="Pasta temporária para salvar pickles do SAHI.",
    )

    args = parser.parse_args()

    # Resolver dispositivo final com isolamento antecipado de CUDA no SO
    device_final = resolver_dispositivo_final(args.device)

    if not os.path.exists(args.validation_dir):
        print(f"❌ Erro: Diretório de validação não encontrado: {args.validation_dir}")
        sys.exit(1)

    if not os.path.exists(args.model_path):
        print(f"❌ Erro: Modelo não encontrado: {args.model_path}")
        sys.exit(1)

    mes_str = extrair_mes(args.validation_dir)

    search_spaces_yaml = os.path.join(os.path.dirname(__file__), "tracker_search_spaces.yaml")
    if not os.path.exists(search_spaces_yaml):
        print(f"❌ Erro: Arquivo de configuração de espaços de busca não encontrado: {search_spaces_yaml}")
        sys.exit(1)

    with open(search_spaces_yaml, "r", encoding="utf-8") as f:
        available_trackers = list(yaml.safe_load(f).keys())

    if "all" in args.trackers:
        trackers_para_rodar = available_trackers
    else:
        trackers_para_rodar = args.trackers

    for t in trackers_para_rodar:
        if t not in available_trackers:
            print(f"❌ Erro: Tracker '{t}' não encontrado em {search_spaces_yaml}. Opções válidas: {available_trackers}")
            sys.exit(1)

    # Identificar diretórios de FPS (30FPS, 40FPS, 50FPS, 60FPS, 100FPS, 120FPS)
    subdirs = [
        os.path.join(args.validation_dir, d)
        for d in os.listdir(args.validation_dir)
        if os.path.isdir(os.path.join(args.validation_dir, d))
        and ("FPS" in d.upper() or re.search(r"\d+FPS", d, re.IGNORECASE))
    ]

    def extrair_fps_num(path):
        m = re.search(r"(\d+)", os.path.basename(path))
        return int(m.group(1)) if m else 0

    subdirs = sorted(subdirs, key=extrair_fps_num)

    if not subdirs:
        print(f"❌ NENHUM diretório no formato '*FPS' foi encontrado dentro de {args.validation_dir}")
        sys.exit(1)

    print(f"🚀 Iniciando ajuste de parâmetros para o mês '{mes_str}' com os trackers {trackers_para_rodar} nos seguintes diretórios:")
    for sd in subdirs:
        print(f"  - {os.path.basename(sd)}")

    for fps_dir in subdirs:
        otimizar_fps_directory(fps_dir, args.model_path, mes_str, args, device_final, trackers_para_rodar)

    # Remover diretório temporário raiz ao final do processo
    if os.path.exists(args.output_temp_dir):
        try:
            shutil.rmtree(args.output_temp_dir)
            print(f"🧹 Diretório temporário de pickles '{args.output_temp_dir}' excluído com sucesso.")
        except Exception as e:
            print(f"⚠️ Não foi possível excluir o diretório temporário '{args.output_temp_dir}': {e}")

    print("\n✅ Processo de ajuste finalizado com sucesso para todos os diretórios de FPS!")


if __name__ == "__main__":
    main()
