# -*- coding: utf-8 -*-
"""
Nó 4: Reconstrução de Detecções + Limpeza.

Consome fatias com detecções da fila_3, agrupa por frame_id, remapeia
as coordenadas das bounding boxes das fatias para o frame original,
aplica NMS/WBF para eliminar duplicatas, e aplica filtros de limpeza.
Produz detecções consolidadas por frame na fila_4.
"""

import logging
import multiprocessing as mp
import time
from collections import defaultdict
from typing import Dict, List, Tuple

import numpy as np

from ..backends.base import Detection
from ..logging_config import configurar_logging_processo_filho
from .frame_producer import SENTINEL


logger = logging.getLogger(__name__)


def remapear_deteccoes(
    detections: List[Detection],
    slice_coords: Tuple[int, int, int, int],
) -> List[Detection]:
    """Remapeia coordenadas de detecções da fatia para o frame original.

    Args:
        detections: Lista de detecções com coordenadas relativas à fatia.
        slice_coords: (x_offset, y_offset, width, height) da fatia no frame.

    Returns:
        Lista de detecções com coordenadas no espaço do frame original.
    """
    x_offset, y_offset, _, _ = slice_coords
    remapeadas = []
    for det in detections:
        remapeadas.append(Detection(
            x1=det.x1 + x_offset,
            y1=det.y1 + y_offset,
            x2=det.x2 + x_offset,
            y2=det.y2 + y_offset,
            confidence=det.confidence,
            class_id=det.class_id,
        ))
    return remapeadas


def aplicar_nms_por_classe(
    detections: List[Detection],
    iou_threshold: float = 0.5,
) -> List[Detection]:
    """Aplica Non-Maximum Suppression por classe nas detecções consolidadas.

    Implementação manual usando numpy (sem dependência de torchvision)
    para compatibilidade com a Raspberry Pi.

    Args:
        detections: Lista de detecções remapeadas para o frame original.
        iou_threshold: Limiar de IoU para supressão (default: 0.5).

    Returns:
        Lista de detecções após NMS.
    """
    if not detections:
        return []

    # Agrupar por classe
    por_classe: Dict[int, List[Detection]] = defaultdict(list)
    for det in detections:
        por_classe[det.class_id].append(det)

    resultado = []
    for cls_id, dets in por_classe.items():
        if not dets:
            continue

        boxes = np.array([[d.x1, d.y1, d.x2, d.y2] for d in dets])
        scores = np.array([d.confidence for d in dets])

        # NMS greedy
        ordem = np.argsort(-scores)
        keep = []

        while len(ordem) > 0:
            i = ordem[0]
            keep.append(i)

            if len(ordem) == 1:
                break

            # Calcular IoU do melhor com os restantes
            xx1 = np.maximum(boxes[i, 0], boxes[ordem[1:], 0])
            yy1 = np.maximum(boxes[i, 1], boxes[ordem[1:], 1])
            xx2 = np.minimum(boxes[i, 2], boxes[ordem[1:], 2])
            yy2 = np.minimum(boxes[i, 3], boxes[ordem[1:], 3])

            w = np.maximum(0.0, xx2 - xx1)
            h = np.maximum(0.0, yy2 - yy1)
            inter = w * h

            area_i = (boxes[i, 2] - boxes[i, 0]) * (boxes[i, 3] - boxes[i, 1])
            areas_j = (boxes[ordem[1:], 2] - boxes[ordem[1:], 0]) * \
                       (boxes[ordem[1:], 3] - boxes[ordem[1:], 1])
            union = area_i + areas_j - inter
            iou = np.where(union > 0, inter / union, 0.0)

            # Manter apenas os que têm IoU abaixo do limiar
            mask = iou <= iou_threshold
            ordem = ordem[1:][mask]

        resultado.extend([dets[k] for k in keep])

    return resultado


def filtrar_deteccoes(
    detections: List[Detection],
    min_conf: float = 0.10,
    min_area: float = 350.0,
    max_area: float = 20000.0,
    max_aspect_ratio: float = 3.5,
) -> List[Detection]:
    """Aplica filtros de limpeza nas detecções consolidadas.

    Reproduz a lógica de executar_pipeline_limpeza_deteccoes do
    avaliar_mota_teste.py.

    Args:
        detections: Lista de detecções pós-NMS.
        min_conf: Confiança mínima.
        min_area: Área mínima da bounding box em pixels².
        max_area: Área máxima da bounding box em pixels².
        max_aspect_ratio: Razão de aspecto máxima.

    Returns:
        Lista de detecções filtradas.
    """
    resultado = []
    for det in detections:
        # Filtro de confiança
        if det.confidence < min_conf:
            continue

        w = det.x2 - det.x1
        h = det.y2 - det.y1
        area = w * h

        # Filtro de tamanho
        if area < min_area or area > max_area:
            continue

        # Filtro de proporção
        lado_menor = min(w, h)
        if lado_menor <= 0:
            continue
        proporcao = max(w, h) / lado_menor
        if proporcao > max_aspect_ratio:
            continue

        resultado.append(det)

    return resultado


def reconstructor_process(
    fila_entrada: mp.Queue,
    fila_saida: mp.Queue,
    iou_threshold: float,
    min_conf: float,
    contador_frames: mp.Value,
    flag_parar: mp.Event,
) -> None:
    """Processo que reconstrói detecções por frame a partir das fatias.

    Agrupa fatias por frame_id, remapeia coordenadas, aplica NMS e
    filtros de limpeza, e envia detecções consolidadas por frame.

    Args:
        fila_entrada: Queue de entrada com fatias + detecções (fila_3).
        fila_saida: Queue de saída com detecções por frame (fila_4).
        iou_threshold: Limiar de IoU para NMS na reconstrução.
        min_conf: Confiança mínima para filtro de limpeza.
        contador_frames: Contador compartilhado de frames reconstruídos.
        flag_parar: Event para sinalizar parada do pipeline.
    """
    configurar_logging_processo_filho("reconstructor")
    frames_reconstruidos = 0
    # Buffer para acumular fatias de cada frame
    buffer_frames: Dict[int, dict] = {}

    try:
        while not flag_parar.is_set():
            try:
                item = fila_entrada.get(timeout=1.0)
            except Exception:
                continue

            if item is SENTINEL:
                logger.info(
                    f"🏁 Reconstructor recebeu sentinela. "
                    f"Frames reconstruídos: {frames_reconstruidos}"
                )
                break

            frame_id = item["frame_id"]
            slice_index = item["slice_index"]
            total_slices = item["total_slices"]
            slice_coords = item["slice_coords"]
            detections = item.get("detections", [])
            video_w = item["video_width"]
            video_h = item["video_height"]
            timestamp_entrada = item["timestamp_entrada"]

            # Inicializar buffer para este frame se necessário
            if frame_id not in buffer_frames:
                buffer_frames[frame_id] = {
                    "total_slices": total_slices,
                    "received": 0,
                    "all_detections": [],
                    "video_width": video_w,
                    "video_height": video_h,
                    "timestamp_entrada": timestamp_entrada,
                }

            # Remapear detecções desta fatia para coordenadas do frame
            dets_remapeadas = remapear_deteccoes(detections, slice_coords)
            buffer_frames[frame_id]["all_detections"].extend(dets_remapeadas)
            buffer_frames[frame_id]["received"] += 1

            # Verificar se todas as fatias do frame foram recebidas
            if buffer_frames[frame_id]["received"] >= buffer_frames[frame_id]["total_slices"]:
                frame_data = buffer_frames.pop(frame_id)
                all_dets = frame_data["all_detections"]

                # Aplicar NMS para eliminar duplicatas de overlap
                dets_nms = aplicar_nms_por_classe(all_dets, iou_threshold)

                # Aplicar filtros de limpeza
                dets_limpos = filtrar_deteccoes(dets_nms, min_conf=min_conf)

                # Converter para formato do tracker: [x1, y1, x2, y2, conf, class_id]
                deteccoes_frame = []
                for det in dets_limpos:
                    deteccoes_frame.append([
                        det.x1, det.y1, det.x2, det.y2,
                        det.confidence, det.class_id
                    ])

                frame_output = {
                    "frame_id": frame_id,
                    "detections": np.array(deteccoes_frame) if deteccoes_frame else np.empty((0, 6)),
                    "video_width": frame_data["video_width"],
                    "video_height": frame_data["video_height"],
                    "timestamp_entrada": frame_data["timestamp_entrada"],
                }

                while not flag_parar.is_set():
                    try:
                        fila_saida.put(frame_output, timeout=0.5)
                        break
                    except mp.queues.Full:
                        continue

                frames_reconstruidos += 1
                with contador_frames.get_lock():
                    contador_frames.value = frames_reconstruidos

    except Exception as e:
        logger.error(f"❌ Erro no Reconstructor: {e}", exc_info=True)
    finally:
        # Propagar sentinela
        try:
            fila_saida.put(SENTINEL, timeout=5.0)
        except Exception:
            pass
        logger.info(
            f"🏁 Reconstructor finalizado. "
            f"Frames reconstruídos: {frames_reconstruidos}"
        )
