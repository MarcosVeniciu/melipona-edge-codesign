# -*- coding: utf-8 -*-
"""
Módulo de Avaliação de Métricas de Rastreamento Multi-Objeto (MOTA, HOTA, IDF1, FP, FN, IDSW, etc.).
Suporta cálculo global (TODAS as classes) e separado por classe individual.
"""

import os
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

# --- PATCH DE COMPATIBILIDADE NUMPY 2.0+ PARA MOTMETRICS ---
if not hasattr(np, "asfarray"):
    np.asfarray = lambda a, dtype=float: np.asarray(a, dtype=dtype)

import motmetrics as mm


def calcular_hota(df_gt: pd.DataFrame, df_pred: pd.DataFrame, alpha_thresholds=None) -> dict:
    """
    Calcula a métrica HOTA (Higher Order Tracking Accuracy) e suas componentes
    (DetA: Detection Accuracy, AssA: Association Accuracy, LocA: Localization Accuracy)
    com base na formulação de Luiten et al. (IJCV 2021).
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


def carregar_gt_dataframe(gt_path: str) -> pd.DataFrame:
    """
    Carrega o arquivo Ground Truth (padrão MOT ou MOT estendido com class_id).
    Alinha dinamicamente os rótulos 1-based do arquivo labels.txt do MOT
    com as classes 0-based do modelo YOLO (0: "bee", 1: "pollen").
    """
    if not os.path.exists(gt_path):
        return pd.DataFrame(columns=["frame_id", "track_id", "x", "y", "w", "h", "conf", "class_id", "vis"])

    col_names = ["frame_id", "track_id", "x", "y", "w", "h", "conf", "class_id", "vis"]
    try:
        df_gt = pd.read_csv(gt_path, header=None)
        for i in range(len(df_gt.columns), 9):
            if i == 6:
                df_gt[i] = 1.0  # conf
            elif i == 7:
                df_gt[i] = 1    # class_id default MOT 1-based
            elif i == 8:
                df_gt[i] = 1.0  # vis
        df_gt.columns = col_names[:len(df_gt.columns)]
    except Exception:
        return pd.DataFrame(columns=col_names)

    # Carregar labels.txt do GT para alinhamento dinâmico
    rotulos = carregar_rotulos_labels_txt(gt_path)
    
    # Mapeamento: MOT class_id (1-based, ordem do labels.txt) -> YOLO class_id (0-based)
    yolo_name_to_id = {"bee": 0, "pollen": 1}
    mot_id_to_yolo_id = {}
    for idx, name in enumerate(rotulos):
        mot_id = idx + 1  # MOT 1-based
        yolo_id = yolo_name_to_id.get(name, idx)
        mot_id_to_yolo_id[mot_id] = yolo_id

    if "class_id" in df_gt.columns:
        df_gt["class_id"] = df_gt["class_id"].map(lambda cid: mot_id_to_yolo_id.get(int(cid), int(cid) - 1))

    return df_gt


def converter_predicoes_dict_para_df(resultados_tracker_dict: dict) -> pd.DataFrame:
    """
    Converte o dicionário de rastreamento por frame {frame_id: [{'bbox': [x1,y1,x2,y2], 'track_id': int, 'class_id': int, 'conf': float}]}
    em DataFrame no padrão MOT.
    """
    linhas = []
    for f_id in sorted(resultados_tracker_dict.keys()):
        for t in resultados_tracker_dict[f_id]:
            x1, y1, x2, y2 = t["bbox"]
            linhas.append({
                "frame_id": int(f_id),
                "track_id": int(t["track_id"]),
                "x": float(x1),
                "y": float(y1),
                "w": float(x2 - x1),
                "h": float(y2 - y1),
                "conf": float(t.get("conf", 1.0)),
                "class_id": int(t.get("class_id", 0)),
                "vis": 1.0,
            })

    if not linhas:
        return pd.DataFrame(columns=["frame_id", "track_id", "x", "y", "w", "h", "conf", "class_id", "vis"])

    return pd.DataFrame(linhas)


def calcular_metricas_completas(df_gt: pd.DataFrame, df_pred: pd.DataFrame) -> dict:
    """
    Executa o cálculo integrado de HOTA e MOTMetrics.
    """
    res_hota = calcular_hota(df_gt, df_pred)

    empty_metrics = {
        "hota": 0.0, "deta": 0.0, "assa": 0.0, "loca": 0.0,
        "mota": 0.0, "idf1": 0.0, "motp": 0.0,
        "fp": 0, "fn": 0, "idsw": 0,
        "total_gt_ids": 0, "total_pred_ids": 0,
        "mt": 0, "ml": 0
    }

    if df_gt.empty and df_pred.empty:
        return empty_metrics

    # Cálculo via motmetrics
    acc = mm.MOTAccumulator(auto_id=True)
    todos_frames = sorted(list(set(df_gt["frame_id"].unique()).union(set(df_pred["frame_id"].unique())))) if not df_gt.empty or not df_pred.empty else []

    for f_id in todos_frames:
        gt_f = df_gt[df_gt["frame_id"] == f_id] if not df_gt.empty else pd.DataFrame()
        pred_f = df_pred[df_pred["frame_id"] == f_id] if not df_pred.empty else pd.DataFrame()

        gt_boxes = gt_f[["x", "y", "w", "h"]].values if not gt_f.empty else np.empty((0, 4))
        pred_boxes = pred_f[["x", "y", "w", "h"]].values if not pred_f.empty else np.empty((0, 4))

        gt_ids = gt_f["track_id"].values if not gt_f.empty else np.array([])
        pred_ids = pred_f["track_id"].values if not pred_f.empty else np.array([])

        dist_matrix = mm.distances.iou_matrix(gt_boxes, pred_boxes, max_iou=0.5)
        acc.update(gt_ids, pred_ids, dist_matrix)

    mh = mm.metrics.create()
    resumo = mh.compute(
        acc,
        metrics=[
            "mota", "idf1", "motp", "num_false_positives", "num_misses",
            "num_switches", "num_unique_objects", "mostly_tracked", "mostly_lost"
        ]
    )

    def safe_val(col, scale=1.0, is_int=False):
        if col not in resumo.columns or resumo[col].isna().all():
            return 0 if is_int else 0.0
        val = resumo[col].values[0]
        if np.isinf(val) or np.isnan(val):
            return 0 if is_int else 0.0
        val = val * scale
        return int(val) if is_int else float(round(val, 2))


    total_pred_ids = int(df_pred["track_id"].nunique()) if not df_pred.empty else 0

    return {
        "hota": res_hota["hota"],
        "deta": res_hota["deta"],
        "assa": res_hota["assa"],
        "loca": res_hota["loca"],
        "mota": safe_val("mota", scale=100.0),
        "idf1": safe_val("idf1", scale=100.0),
        "motp": safe_val("motp", scale=100.0),
        "fp": safe_val("num_false_positives", is_int=True),
        "fn": safe_val("num_misses", is_int=True),
        "idsw": safe_val("num_switches", is_int=True),
        "total_gt_ids": safe_val("num_unique_objects", is_int=True),
        "total_pred_ids": total_pred_ids,
        "mt": safe_val("mostly_tracked", is_int=True),
        "ml": safe_val("mostly_lost", is_int=True),
    }


def filtrar_e_recortar_gt_roi(
    df_gt: pd.DataFrame,
    roi=None,
    roi_w: int = 720,
    roi_h: int = 720,
    max_truncation: float = 0.80,
) -> pd.DataFrame:
    """
    Translada as coordenadas do Ground Truth para o sistema de coordenadas do ROI,
    calcula a fração de área visível preservada e descarta anotações severamente truncadas
    pela borda do enquadramento (perda de área >= max_truncation, padrão 80%).

    Para as anotações preservadas (< max_truncation de perda), realiza o clipping exato das
    coordenadas para os limites do enquadramento [0, roi_w] e [0, roi_h], garantindo cálculo
    justo e preciso de IoU e métricas MOTA/HOTA.
    """
    if df_gt.empty or roi is None:
        return df_gt.copy()

    if isinstance(roi, str):
        partes = [int(p.strip()) for p in roi.split(",") if p.strip()]
        x0, y0 = partes[0], partes[1]
    elif isinstance(roi, (list, tuple)):
        x0, y0 = int(roi[0]), int(roi[1])
    else:
        return df_gt.copy()

    df = df_gt.copy()

    # Coordenadas originais no vídeo completo (ex: 1280x720)
    orig_x1 = df["x"].astype(float)
    orig_y1 = df["y"].astype(float)
    orig_x2 = orig_x1 + df["w"].astype(float)
    orig_y2 = orig_y1 + df["h"].astype(float)
    orig_area = (df["w"].astype(float) * df["h"].astype(float)).clip(lower=1e-5)

    # Limites da janela ROI no espaço original
    roi_x1 = float(x0)
    roi_y1 = float(y0)
    roi_x2 = float(x0 + roi_w)
    roi_y2 = float(y0 + roi_h)

    # Interseção visível da caixa dentro da janela ROI
    vis_x1 = np.maximum(orig_x1, roi_x1)
    vis_y1 = np.maximum(orig_y1, roi_y1)
    vis_x2 = np.minimum(orig_x2, roi_x2)
    vis_y2 = np.minimum(orig_y2, roi_y2)

    vis_w = np.maximum(0.0, vis_x2 - vis_x1)
    vis_h = np.maximum(0.0, vis_y2 - vis_y1)
    vis_area = vis_w * vis_h

    # Fração de área visível preservada e fração de área truncada pela borda
    frac_visivel = vis_area / orig_area
    frac_truncamento = 1.0 - frac_visivel

    # Descarta caixas com truncamento >= max_truncation (ex: >= 80% da área cortada)
    mask_valido = (frac_truncamento < max_truncation) & (vis_area > 0.0)
    df = df[mask_valido].copy()

    if df.empty:
        return df

    # Recalcula e translada para o espaço recortado [0, roi_w] x [0, roi_h]
    # As coordenadas mantidas são cortadas (clipped) na borda exata da imagem
    df["x"] = vis_x1[mask_valido] - roi_x1
    df["y"] = vis_y1[mask_valido] - roi_y1
    df["w"] = vis_w[mask_valido]
    df["h"] = vis_h[mask_valido]

    return df


def avaliar_rastreamento_video(
    gt_path: str,
    resultados_tracker_dict: dict,
    class_map: dict = None,
    roi=None,
    max_truncation: float = 0.80,
) -> dict:
    """
    Avalia os resultados do rastreador contra o Ground Truth, retornando métricas
    para a classe agregada ("TODAS") e para cada classe individual especificada em class_map.
    Se roi=(x0, y0) for fornecido, translada as coordenadas e descarta anotações
    truncadas em mais de max_truncation (padrão: 80%).

    Returns:
        dict: { "TODAS": {metricas...}, "bee": {metricas...}, "pollen": {metricas...} }
    """
    df_gt = carregar_gt_dataframe(gt_path)

    # Filtragem por truncamento de borda e translação de coordenadas ROI
    if roi is not None and not df_gt.empty:
        df_gt = filtrar_e_recortar_gt_roi(
            df_gt=df_gt,
            roi=roi,
            roi_w=720,
            roi_h=720,
            max_truncation=max_truncation,
        )

    df_pred = converter_predicoes_dict_para_df(resultados_tracker_dict)

    if class_map is None:
        class_map = {0: "bee", 1: "pollen"}

    resultados_por_classe = {}

    # 1. Avaliação Agregada Global ("TODAS")
    resultados_por_classe["TODAS"] = calcular_metricas_completas(df_gt, df_pred)

    # 2. Avaliação por Classe Individual
    for cls_id, cls_name in class_map.items():
        df_gt_cls = df_gt[df_gt["class_id"] == cls_id] if "class_id" in df_gt.columns else df_gt
        df_pred_cls = df_pred[df_pred["class_id"] == cls_id] if "class_id" in df_pred.columns else df_pred

        resultados_por_classe[cls_name] = calcular_metricas_completas(df_gt_cls, df_pred_cls)

    return resultados_por_classe

