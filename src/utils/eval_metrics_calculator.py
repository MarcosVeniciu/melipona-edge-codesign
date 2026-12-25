# -*- coding: utf-8 -*-
"""
Módulo Utilitário de Cálculo de Métricas de Detecção de Objetos (IoU, Precision, Recall, F1, AP50, AP50-95).

Este módulo disponibiliza funções puras em NumPy para calcular interseção sobre união (IoU),
matching de bounding boxes e métricas de desempenho de modelos de detecção sem dependência de GPU/PyTorch.
"""

from typing import List, Dict, Tuple, Any
import numpy as np


def compute_iou(box1: np.ndarray, box2: np.ndarray) -> float:
    """
    Calcula a Interseção sobre União (IoU) entre duas bounding boxes no formato [x1, y1, x2, y2].

    Args:
        box1: Array numpy contendo [x1, y1, x2, y2].
        box2: Array numpy contendo [x1, y1, x2, y2].

    Returns:
        float: Valor de IoU entre 0.0 e 1.0.
    """
    x1_inter = max(box1[0], box2[0])
    y1_inter = max(box1[1], box2[1])
    x2_inter = min(box1[2], box2[2])
    y2_inter = min(box1[3], box2[3])

    inter_width = max(0.0, x2_inter - x1_inter)
    inter_height = max(0.0, y2_inter - y1_inter)
    area_inter = inter_width * inter_height

    area_box1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area_box2 = (box2[2] - box2[0]) * (box2[3] - box2[1])

    area_union = area_box1 + area_box2 - area_inter
    if area_union <= 0:
        return 0.0

    return float(area_inter / area_union)


def compute_ap(recalls: np.ndarray, precisions: np.ndarray) -> float:
    """
    Calcula o Average Precision (AP) a partir das curvas de Recall e Precision
    usando interpolação de 101 pontos (ou integração por envelope contínuo).

    Args:
        recalls: Array ordenado de recalls.
        precisions: Array de precisões correspondentes.

    Returns:
        float: Valor do AP calculated (0.0 a 1.0).
    """
    # Adiciona 0 nas pontas para garantir limites [0, 1]
    mrec = np.concatenate(([0.0], recalls, [1.0]))
    mpre = np.concatenate(([0.0], precisions, [0.0]))

    # Computa o envelope de precisão (monotonicamente decrescente da direita para a esquerda)
    for i in range(len(mpre) - 2, -1, -1):
        mpre[i] = max(mpre[i], mpre[i + 1])

    # Encontra pontos onde o recall muda
    idx = np.where(mrec[1:] != mrec[:-1])[0]

    # Integração por área sob a curva
    ap = np.sum((mrec[idx + 1] - mrec[idx]) * mpre[idx + 1])
    return float(ap)


def evaluate_class_detections(
    predictions: List[Dict[str, Any]],
    ground_truths: List[Dict[str, Any]],
    iou_threshold: float = 0.5
) -> Tuple[float, float, float, float]:
    """
    Avalia as predições de uma única classe contra os Ground Truths para um limiar de IoU específico.

    Args:
        predictions: Lista de dicts [{'box': [x1,y1,x2,y2], 'conf': float, 'img_id': str}]
        ground_truths: Lista de dicts [{'box': [x1,y1,x2,y2], 'img_id': str}]
        iou_threshold: Limiar de IoU para considerar um True Positive (default: 0.5).

    Returns:
        Tuple[float, float, float, float]: (Precision, Recall, F1-Score, AP)
    """
    num_gts = len(ground_truths)
    if num_gts == 0:
        if len(predictions) == 0:
            return 1.0, 1.0, 1.0, 1.0
        return 0.0, 0.0, 0.0, 0.0

    if len(predictions) == 0:
        return 0.0, 0.0, 0.0, 0.0

    # Ordena predições por confiança decrescente
    preds_sorted = sorted(predictions, key=lambda x: x['conf'], reverse=True)

    # Organiza Ground Truths por imagem para busca rápida
    gt_by_img: Dict[str, List[Dict[str, Any]]] = {}
    for gt in ground_truths:
        img_id = gt['img_id']
        if img_id not in gt_by_img:
            gt_by_img[img_id] = []
        gt_by_img[img_id].append({'box': np.array(gt['box']), 'matched': False})

    tp = np.zeros(len(preds_sorted))
    fp = np.zeros(len(preds_sorted))

    for i, pred in enumerate(preds_sorted):
        img_id = pred['img_id']
        pred_box = np.array(pred['box'])

        if img_id not in gt_by_img or len(gt_by_img[img_id]) == 0:
            fp[i] = 1.0
            continue

        # Procura o melhor match de IoU entre os GTs não pareados da imagem
        best_iou = 0.0
        best_gt_idx = -1
        for gt_idx, gt in enumerate(gt_by_img[img_id]):
            iou = compute_iou(pred_box, gt['box'])
            if iou > best_iou:
                best_iou = iou
                best_gt_idx = gt_idx

        if best_iou >= iou_threshold and best_gt_idx >= 0 and not gt_by_img[img_id][best_gt_idx]['matched']:
            tp[i] = 1.0
            gt_by_img[img_id][best_gt_idx]['matched'] = True
        else:
            fp[i] = 1.0

    # Soma acumulada de TP e FP
    tp_cumsum = np.cumsum(tp)
    fp_cumsum = np.cumsum(fp)

    recalls = tp_cumsum / float(num_gts)
    precisions = tp_cumsum / np.maximum(tp_cumsum + fp_cumsum, np.finfo(float).eps)

    # Métricas globais finais para este limiar
    precision_final = float(precisions[-1]) if len(precisions) > 0 else 0.0
    recall_final = float(recalls[-1]) if len(recalls) > 0 else 0.0
    f1_final = (2 * precision_final * recall_final / (precision_final + recall_final + 1e-16)) if (precision_final + recall_final) > 0 else 0.0
    ap = compute_ap(recalls, precisions)

    return precision_final, recall_final, f1_final, ap


def compute_metrics_coco(
    all_predictions: List[Dict[str, Any]],
    all_ground_truths: List[Dict[str, Any]],
    class_map: Dict[int, str]
) -> Dict[str, Dict[str, float]]:
    """
    Calcula o conjunto completo de métricas (Precision, Recall, F1, AP50 e AP50-95) por classe e global.

    Args:
        all_predictions: Lista de dicts [{'box': [x1,y1,x2,y2], 'conf': float, 'class_id': int, 'img_id': str}]
        all_ground_truths: Lista de dicts [{'box': [x1,y1,x2,y2], 'class_id': int, 'img_id': str}]
        class_map: Mapeamento {class_id: nome_classe}

    Returns:
        Dict[str, Dict[str, float]]: Dicionário indexado pelo nome da classe (e "TODAS") com as métricas.
    """
    iou_thresholds = np.linspace(0.5, 0.95, 10)
    metrics_by_class: Dict[str, Dict[str, float]] = {}

    p_list_50, r_list_50, f1_list_50, ap50_list, ap50_95_list = [], [], [], [], []

    for cls_id, cls_name in class_map.items():
        preds_cls = [p for p in all_predictions if p.get('class_id') == cls_id]
        gts_cls = [g for g in all_ground_truths if g.get('class_id') == cls_id]

        p50, r50, f1_50, ap50 = evaluate_class_detections(preds_cls, gts_cls, iou_threshold=0.5)

        # Computa AP nos limiares de 0.5 a 0.95
        aps = [ap50]
        for iou_thresh in iou_thresholds[1:]:
            _, _, _, ap_thresh = evaluate_class_detections(preds_cls, gts_cls, iou_threshold=iou_thresh)
            aps.append(ap_thresh)

        ap50_95 = float(np.mean(aps))

        metrics_by_class[cls_name] = {
            "precision": round(p50, 4),
            "recall": round(r50, 4),
            "f1_score": round(f1_50, 4),
            "ap50": round(ap50, 4),
            "ap50_95": round(ap50_95, 4)
        }

        p_list_50.append(p50)
        r_list_50.append(r50)
        f1_list_50.append(f1_50)
        ap50_list.append(ap50)
        ap50_95_list.append(ap50_95)

    # Linha Agregada (TODAS)
    if len(class_map) > 0:
        p_glob = float(np.mean(p_list_50))
        r_glob = float(np.mean(r_list_50))
        f1_glob = (2 * p_glob * r_glob / (p_glob + r_glob + 1e-16)) if (p_glob + r_glob) > 0 else 0.0
        ap50_glob = float(np.mean(ap50_list))
        ap50_95_glob = float(np.mean(ap50_95_list))
    else:
        p_glob, r_glob, f1_glob, ap50_glob, ap50_95_glob = 0.0, 0.0, 0.0, 0.0, 0.0

    metrics_by_class["TODAS"] = {
        "precision": round(p_glob, 4),
        "recall": round(r_glob, 4),
        "f1_score": round(f1_glob, 4),
        "ap50": round(ap50_glob, 4),
        "ap50_95": round(ap50_95_glob, 4)
    }

    return metrics_by_class
