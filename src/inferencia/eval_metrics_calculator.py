# -*- coding: utf-8 -*-
"""
Módulo de compatibilidade (Alias para src.utils.eval_metrics_calculator).

Re-exporta todas as funções de cálculo de métricas a partir do módulo centralizado `src.utils`.
"""

from src.utils.eval_metrics_calculator import (
    compute_iou,
    compute_ap,
    evaluate_class_detections,
    compute_metrics_coco
)

__all__ = [
    "compute_iou",
    "compute_ap",
    "evaluate_class_detections",
    "compute_metrics_coco"
]
