# -*- coding: utf-8 -*-
"""
Módulo de Inferência em Lote para Acelerador Hailo-8/8L NPU (.hef).
Fornece suporte a:
- Modelos compilados em formato .hef (Hailo Executable Format)
- Fatiamento SAHI com decodificação de tensores brutos (Multi-scale e P3-only)
- Suporte a modelos com NMS integrado no chip
- Padding estático transparente para lotes residuais
- Medição estrita de tempo de hardware NPU
"""

import os
import sys
import time
import queue
import threading
from typing import List, Dict, Tuple, Any, Optional
import numpy as np
import cv2
from tqdm import tqdm

# Suporte ao SDK Nativo Hailo
try:
    from hailo_platform import (
        HEF,
        VDevice,
        HailoStreamInterface,
        InferVStreams,
        ConfigureParams,
        InputVStreamParams,
        OutputVStreamParams,
        FormatType,
    )
    HAILO_AVAILABLE = True
except ImportError:
    HAILO_AVAILABLE = False
    HEF = VDevice = HailoStreamInterface = InferVStreams = ConfigureParams = InputVStreamParams = OutputVStreamParams = FormatType = None


def _gerar_ancoras_hailo_mota(imgsz_w: int = 640, imgsz_h: int = 640, strides: list = None) -> Tuple[np.ndarray, np.ndarray]:
    """Gera matrizes de âncoras e strides para decodificação de redes YOLOv8/v11/v26."""
    if strides is None:
        strides = [8, 16, 32]
    anchors = []
    stride_tensor = []
    for s in strides:
        grid_h = imgsz_h // s
        grid_w = imgsz_w // s
        for y in range(grid_h):
            for x in range(grid_w):
                anchors.append([x + 0.5, y + 0.5])
                stride_tensor.append(s)
    return np.array(anchors, dtype=np.float32), np.array(stride_tensor, dtype=np.float32)


# Importa o gerenciador modular unificado da NPU Hailo
from src.inferencia.hailo_inference_pipeline import (
    HailoBatchRunner,
    HailoUnifiedPipeline,
    gerar_ancoras_hailo
)


def executar_inferencia_batch_hef(
    model_path_or_runner=None,
    dataset=None,
    batch_size: int = 1,
    conf_thresh: float = 0.01,
    imgsz: int = None,
    runner=None,
    **kwargs
) -> Tuple[Dict[int, List[Dict[str, Any]]], float]:
    """
    Percorre o SlicedFrameDataset em lotes de fatias usando fila de pré-busca em background (Double Buffering),
    executa a inferência no Hailo NPU e reconstrói as coordenadas globais.

    Retorna:
        - deteccoes_por_frame: dict {frame_id: [{"bbox": [x1, y1, x2, y2], "conf": float, "class_id": int}]}
        - tempo_forward_npu_sec: float (tempo total medido na NPU em segundos)
    """
    target_runner = runner if runner is not None else model_path_or_runner
    if target_runner is None:
        raise ValueError("model_path_or_runner ou runner deve ser fornecido.")

    if isinstance(target_runner, HailoBatchRunner):
        runner = target_runner
    else:
        # Tenta obter dimensões a partir do dataset se disponível
        slice_h = getattr(dataset, "slice_height", 720)
        slice_w = getattr(dataset, "slice_width", 720)
        runner = HailoBatchRunner(
            model_path=str(target_runner),
            imgsz=imgsz or max(slice_w, slice_h),
            imgsz_w=slice_w,
            imgsz_h=slice_h,
            batch_size=batch_size,
        )

    deteccoes_por_frame = {}
    tempo_forward_npu_sec = 0.0

    if runner.is_hailo:
        activate_ctx = runner.network_group.activate()
        infer_ctx = InferVStreams(runner.network_group, runner.input_vstreams_params, runner.output_vstreams_params)
        activate_ctx.__enter__()
        infer_pipeline = infer_ctx.__enter__()
    else:
        infer_pipeline = None

    try:
        total_slices = len(dataset)

        def prefetch_worker(q_out, ds, b_size, n_total, target_w, target_h):
            curr_idx = 0
            while curr_idx < n_total:
                b_items = []
                end_i = min(curr_idx + b_size, n_total)
                for i in range(curr_idx, end_i):
                    item = ds[i]
                    if "image_np" in item:
                        img = item["image_np"]
                    else:
                        img_raw = item["image"]
                        if hasattr(img_raw, "permute") and hasattr(img_raw, "cpu"):
                            if img_raw.ndim == 3 and img_raw.shape[0] == 3:
                                img = (img_raw.permute(1, 2, 0).cpu().numpy() * 255.0).clip(0, 255).astype(np.uint8)
                            else:
                                img = img_raw.cpu().numpy().astype(np.uint8)
                        elif isinstance(img_raw, np.ndarray):
                            img = img_raw
                        else:
                            img = np.array(img_raw)

                    # Redimensionamento prévio em background (fora do caminho crítico da NPU)
                    h, w = img.shape[:2]
                    if w != target_w or h != target_h:
                        img = cv2.resize(img, (target_w, target_h))

                    item["image_ready"] = img
                    b_items.append(item)

                q_out.put((b_items, end_i))
                curr_idx = end_i
            q_out.put(None)

        prefetch_queue = queue.Queue(maxsize=2)
        worker_thread = threading.Thread(
            target=prefetch_worker,
            args=(prefetch_queue, dataset, runner.batch_size, total_slices, runner.imgsz_w, runner.imgsz_h),
            daemon=True,
        )
        worker_thread.start()

        pbar = tqdm(total=total_slices, desc=f"⚡ Inferência NPU (Batch {runner.batch_size})", unit="fatia", leave=False)

        while True:
            batch_data = prefetch_queue.get()
            if batch_data is None:
                break

            batch_items, end_idx = batch_data
            images = [item["image_ready"] for item in batch_items]

            frame_ids = [int(item["frame_id"]) for item in batch_items]
            x_offsets = [float(item["x_offset"]) for item in batch_items]
            y_offsets = [float(item["y_offset"]) for item in batch_items]

            batch_dets, tempo_npu_step = runner.infer_batch(
                images, infer_pipeline=infer_pipeline, conf_thres=conf_thresh
            )
            tempo_forward_npu_sec += tempo_npu_step

            for i, dets in enumerate(batch_dets):
                fid = frame_ids[i]
                x_off = x_offsets[i]
                y_off = y_offsets[i]

                if fid not in deteccoes_por_frame:
                    deteccoes_por_frame[fid] = []

                for d in dets:
                    if d["conf"] >= conf_thresh:
                        box_loc = d["box"]
                        x1_glob = box_loc[0] + x_off
                        y1_glob = box_loc[1] + y_off
                        x2_glob = box_loc[2] + x_off
                        y2_glob = box_loc[3] + y_off

                        deteccoes_por_frame[fid].append({
                            "bbox": [x1_glob, y1_glob, x2_glob, y2_glob],
                            "conf": float(d["conf"]),
                            "class_id": int(d["class_id"]),
                        })

            pbar.update(len(batch_items))

        pbar.close()

    finally:
        if runner.is_hailo and infer_pipeline is not None:
            infer_ctx.__exit__(None, None, None)
            activate_ctx.__exit__(None, None, None)

    return deteccoes_por_frame, tempo_forward_npu_sec
