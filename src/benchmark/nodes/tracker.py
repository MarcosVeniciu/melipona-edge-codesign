# -*- coding: utf-8 -*-
"""
Nó 5: Tracker ByteTrack.

Consome detecções consolidadas por frame da fila_4, executa o ByteTrack
frame-a-frame, e descarta os resultados (o benchmark mede apenas throughput).
"""

import logging
import multiprocessing as mp
import time

import numpy as np

from ..logging_config import configurar_logging_processo_filho
from .frame_producer import SENTINEL

logger = logging.getLogger(__name__)


def tracker_process(
    fila_entrada: mp.Queue,
    tracker_config: dict,
    contador_frames: mp.Value,
    latencia_acumulador: mp.Value,
    latencia_count: mp.Value,
    flag_parar: mp.Event,
) -> None:
    """Processo que executa o ByteTrack sobre detecções frame-a-frame."""
    configurar_logging_processo_filho("tracker")
    frames_processados = 0
    tracker = None

    try:
        # Importação resiliente do ByteTrack (compatível com múltiplas versões)
        ByteTrack = _importar_bytetrack()

        # Inicializar o tracker
        byte_track_thresh = tracker_config.get("byte_track_thresh", 0.25)
        byte_match_thresh = tracker_config.get("byte_match_thresh", 0.70)
        track_buffer = tracker_config.get("track_buffer", 120)
        frame_rate = tracker_config.get("frame_rate", 30)
        video_w = tracker_config.get("video_width", 1280)
        video_h = tracker_config.get("video_height", 720)

        try:
            tracker = ByteTrack(
                track_thresh=byte_track_thresh,
                match_thresh=byte_match_thresh,
                track_buffer=track_buffer,
                frame_rate=frame_rate,
            )
        except Exception:
            tracker = ByteTrack()

        # Frame dummy para o tracker (exigido pela API do BoxMOT)
        frame_dummy = np.zeros((video_h, video_w, 3), dtype=np.uint8)

        logger.info(
            f"📍 Tracker ByteTrack iniciado "
            f"(thresh={byte_track_thresh}, match={byte_match_thresh}, "
            f"buffer={track_buffer})"
        )

        while not flag_parar.is_set():
            try:
                item = fila_entrada.get(timeout=1.0)
            except Exception:
                continue

            if item is SENTINEL:
                logger.info(
                    f"🏁 Tracker recebeu sentinela. "
                    f"Frames processados: {frames_processados}"
                )
                break

            frame_id = item["frame_id"]
            detections = item["detections"]  # np.ndarray (N, 6) ou vazio
            timestamp_entrada = item["timestamp_entrada"]

            # Executar tracker (descarta resultados)
            if detections.shape[0] > 0:
                _ = tracker.update(detections, frame_dummy)
            else:
                _ = tracker.update(np.empty((0, 6)), frame_dummy)

            # Calcular latência ponta-a-ponta
            latencia = time.perf_counter() - timestamp_entrada
            with latencia_acumulador.get_lock():
                latencia_acumulador.value += latencia
            with latencia_count.get_lock():
                latencia_count.value += 1

            frames_processados += 1
            with contador_frames.get_lock():
                contador_frames.value = frames_processados

    except Exception as e:
        logger.error(f"❌ Erro no Tracker: {e}", exc_info=True)
    finally:
        logger.info(
            f"🏁 Tracker finalizado. "
            f"Total de frames processados: {frames_processados}"
        )


def _importar_bytetrack():
    """Importa ByteTrack com fallback para múltiplas versões do BoxMOT."""
    tentativas = [
        ("boxmot.trackers.bbox.bytetrack", "ByteTrack"),
        ("boxmot", "ByteTrack"),
        ("boxmot.trackers.bytetrack.bytetrack", "BYTETracker"),
        ("boxmot.trackers.bytetrack.bytetrack", "ByteTrack"),
        ("boxmot.trackers.bystrack.bystrack", "BysTrack"),
        ("boxmot.trackers.bbox.bytetrack", "BYTETracker"),
    ]

    for modulo, classe in tentativas:
        try:
            mod = __import__(modulo, fromlist=[classe])
            cls = getattr(mod, classe)
            logger.info(f"✅ ByteTrack importado de {modulo}.{classe}")
            return cls
        except (ImportError, AttributeError):
            continue

    raise ImportError(
        "Não foi possível importar ByteTrack. "
        "Instale o boxmot: pip install boxmot"
    )
