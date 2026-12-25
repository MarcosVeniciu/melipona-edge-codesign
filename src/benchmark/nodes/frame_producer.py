# -*- coding: utf-8 -*-
"""
Nó 1: Produtor de Frames (simula câmera).

Extrai todos os frames do vídeo uma vez, e depois os insere no Ring Buffer A
respeitando o frame rate configurado para simular o fluxo real de uma câmera.
Envia metadados leves (slot_id, frame_id) na fila de índices.
Suporta loop de vídeo para stress tests prolongados.
"""

import logging
import multiprocessing as mp
import time
from typing import Optional

import cv2
import numpy as np

from ..logging_config import configurar_logging_processo_filho
from ..shared_ring_buffer import SharedRingBuffer

logger = logging.getLogger(__name__)

# Sentinela para sinalizar fim do pipeline
SENTINEL = None


def frame_producer_process(
    video_path: str,
    ring_buffer_a_name: str,
    ring_buffer_a_num_slots: int,
    ring_buffer_a_item_shape: tuple,
    ring_buffer_a_item_dtype: np.dtype,
    ring_buffer_a_sem_livres: mp.Semaphore,
    ring_buffer_a_slots_em_uso: mp.Value,
    fila_idx_saida: mp.Queue,
    frame_rate: int,
    video_loop: bool,
    duracao_segundos: float,
    contador_frames: mp.Value,
    flag_parar: mp.Event,
    ring_buffer_compress: bool = True,
    compress_quality: int = 90,
    decoder_backend: str = "auto",
) -> None:
    """Processo que simula uma câmera inserindo frames no Ring Buffer A.

    Extrai todos os frames do vídeo para memória uma vez, depois grava
    cada frame no Ring Buffer A e envia metadados leves na fila de índices.

    Args:
        video_path: Caminho para o arquivo de vídeo (.mp4).
        ring_buffer_a_name: Nome do Ring Buffer A para conexão.
        ring_buffer_a_num_slots: Número de slots do Ring Buffer A.
        ring_buffer_a_item_shape: Shape dos itens do Ring Buffer A.
        ring_buffer_a_item_dtype: Dtype dos itens do Ring Buffer A.
        ring_buffer_a_sem_livres: Semáforo de slots livres do Ring Buffer A.
        ring_buffer_a_slots_em_uso: Contador de slots em uso do Ring Buffer A.
        fila_idx_saida: Queue para enviar metadados leves (fila de índices 1).
        frame_rate: Taxa de frames por segundo a simular.
        video_loop: Se True, repete o vídeo até atingir duracao_segundos.
        duracao_segundos: Duração máxima do benchmark em segundos.
        contador_frames: Contador compartilhado de frames enviados.
        flag_parar: Event para sinalizar parada do pipeline.
        ring_buffer_compress: Se True, codifica em JPEG antes de gravar.
        compress_quality: Qualidade da compressão JPEG (1 a 100).
        decoder_backend: Backend de codificação ('auto', 'nvidia', 'raspberry', 'opencv').
    """
    configurar_logging_processo_filho("produtor")
    ring_buffer_a = None
    try:
        from ..decoders import obter_encoder_decoder
        encoder_decoder = obter_encoder_decoder(decoder_backend, video_path) if ring_buffer_compress else None

        # Conectar ao Ring Buffer A
        ring_buffer_a = SharedRingBuffer.connect(
            name_prefix=ring_buffer_a_name,
            num_slots=ring_buffer_a_num_slots,
            item_shape=ring_buffer_a_item_shape,
            item_dtype=ring_buffer_a_item_dtype,
            sem_livres=ring_buffer_a_sem_livres,
            slots_em_uso=ring_buffer_a_slots_em_uso,
        )

        # Extrair todos os frames do vídeo de uma vez
        logger.info(f"🎥 Extraindo frames de: {video_path}")
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise FileNotFoundError(f"Não foi possível abrir o vídeo: {video_path}")

        frames = []
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frames.append(frame)
        cap.release()

        total_frames_video = len(frames)
        if total_frames_video == 0:
            raise ValueError(f"Vídeo sem frames: {video_path}")

        video_h, video_w = frames[0].shape[:2]
        logger.info(
            f"✅ {total_frames_video} frames extraídos "
            f"({video_w}x{video_h}) — loop={'sim' if video_loop else 'não'}"
        )

        # Intervalo entre frames para simular o frame rate
        intervalo = 1.0 / frame_rate
        frame_id = 0
        inicio_benchmark = time.perf_counter()

        while not flag_parar.is_set():
            # Verificar duração máxima
            tempo_decorrido = time.perf_counter() - inicio_benchmark
            if tempo_decorrido >= duracao_segundos:
                logger.info(
                    f"⏱️ Duração máxima atingida ({duracao_segundos}s). "
                    f"Total de frames enviados: {frame_id}"
                )
                break

            # Selecionar frame (com loop se necessário)
            idx_no_video = frame_id % total_frames_video
            if idx_no_video == 0 and frame_id > 0 and not video_loop:
                logger.info(
                    f"🏁 Vídeo concluído sem loop. "
                    f"Total de frames enviados: {frame_id}"
                )
                break

            frame = frames[idx_no_video]

            # Adquirir slot no Ring Buffer A (bloqueia se cheio — backpressure)
            inicio_put = time.perf_counter()
            try:
                slot_id = ring_buffer_a.acquire_slot(timeout=0.5)
            except TimeoutError:
                if flag_parar.is_set():
                    break
                continue

            if flag_parar.is_set():
                ring_buffer_a.release_slot()
                break

            # Gravar frame no Ring Buffer A (compactado em JPEG ou bruto)
            jpeg_len = 0
            if ring_buffer_compress and encoder_decoder is not None:
                enc_bytes = encoder_decoder.encode(frame, quality=compress_quality)
                jpeg_len = len(enc_bytes)
                slot_data = np.zeros(ring_buffer_a_item_shape[0], dtype=np.uint8)
                if jpeg_len > ring_buffer_a_item_shape[0]:
                    logger.warning(
                        f"⚠️ JPEG ({jpeg_len}B) excede slot de Ring Buffer A "
                        f"({ring_buffer_a_item_shape[0]}B). Truncando."
                    )
                    jpeg_len = ring_buffer_a_item_shape[0]
                slot_data[:jpeg_len] = enc_bytes[:jpeg_len]
                ring_buffer_a.write_slot(slot_id, slot_data)
            else:
                ring_buffer_a.write_slot(slot_id, frame)

            # Enviar metadados leves na fila de índices
            meta_item = {
                "frame_id": frame_id,
                "slot_id": slot_id,
                "video_width": video_w,
                "video_height": video_h,
                "timestamp_entrada": time.perf_counter(),
                "jpeg_len": jpeg_len,
            }

            while not flag_parar.is_set():
                try:
                    fila_idx_saida.put(meta_item, timeout=0.5)
                    break
                except mp.queues.Full:
                    continue

            if flag_parar.is_set():
                break

            frame_id += 1
            with contador_frames.get_lock():
                contador_frames.value = frame_id

            # Controlar o timing para simular o frame rate
            tempo_gasto = time.perf_counter() - inicio_put
            tempo_dormir = intervalo - tempo_gasto
            if tempo_dormir > 0:
                time.sleep(tempo_dormir)

    except Exception as e:
        logger.error(f"❌ Erro no FrameProducer: {e}", exc_info=True)
    finally:
        # Enviar sentinela para sinalizar fim
        try:
            fila_idx_saida.put(SENTINEL, timeout=5.0)
        except Exception:
            pass
        # Fechar conexão com o Ring Buffer
        if ring_buffer_a is not None:
            ring_buffer_a.close()
        logger.info("🏁 FrameProducer finalizado.")
