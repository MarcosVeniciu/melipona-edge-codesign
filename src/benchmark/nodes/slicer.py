# -*- coding: utf-8 -*-
"""
Nó 2: Fatiamento SAHI Manual.

Implementação manual do fatiamento de imagens (sem dependência da lib sahi),
usando numpy/cv2 com tamanho de fatia e sobreposição configuráveis.
Consome metadados da fila de índices 1, lê frames do Ring Buffer A,
gera fatias e as grava no Ring Buffer B, enviando metadados agrupados
na fila de índices 2.
"""

import logging
import multiprocessing as mp
import time
from typing import List, Tuple

import numpy as np

from ..logging_config import configurar_logging_processo_filho
from ..shared_ring_buffer import SharedRingBuffer
from .frame_producer import SENTINEL

logger = logging.getLogger(__name__)


def calcular_coordenadas_fatias(
    largura_img: int,
    altura_img: int,
    slice_size: int,
    overlap_ratio: float,
) -> List[Tuple[int, int, int, int]]:
    """Calcula as coordenadas (x, y, w, h) de cada fatia.

    Args:
        largura_img: Largura da imagem original em pixels.
        altura_img: Altura da imagem original em pixels.
        slice_size: Tamanho da fatia em pixels (quadrada: slice_size x slice_size).
        overlap_ratio: Fração de sobreposição entre fatias adjacentes (0.0 a 1.0).

    Returns:
        Lista de tuplas (x_offset, y_offset, width, height) para cada fatia.
    """
    stride = int(slice_size * (1.0 - overlap_ratio))
    if stride <= 0:
        stride = 1

    fatias = []

    y = 0
    while y < altura_img:
        x = 0
        h = min(slice_size, altura_img - y)

        while x < largura_img:
            w = min(slice_size, largura_img - x)
            fatias.append((x, y, w, h))

            x += stride
            if x + slice_size > largura_img and x < largura_img:
                # Última coluna: alinhar ao final da imagem
                x = max(largura_img - slice_size, x)
                if x + slice_size >= largura_img:
                    fatias.append((largura_img - min(slice_size, largura_img), y,
                                   min(slice_size, largura_img), h))
                    break

        y += stride
        if y + slice_size > altura_img and y < altura_img:
            y = max(altura_img - slice_size, y)
            if y + slice_size >= altura_img:
                # Última linha: recalcular para todas as colunas
                x = 0
                h = min(slice_size, altura_img - y)
                while x < largura_img:
                    w = min(slice_size, largura_img - x)
                    fatias.append((x, y, w, h))
                    x += stride
                    if x + slice_size > largura_img and x < largura_img:
                        fatias.append((largura_img - min(slice_size, largura_img), y,
                                       min(slice_size, largura_img), h))
                        break
                break

    # Remover duplicatas mantendo a ordem
    vistos = set()
    fatias_unicas = []
    for f in fatias:
        if f not in vistos:
            vistos.add(f)
            fatias_unicas.append(f)

    return fatias_unicas


def fatiar_imagem(
    image: np.ndarray,
    slice_size: int,
    overlap_ratio: float,
) -> List[Tuple[np.ndarray, Tuple[int, int, int, int]]]:
    """Fatia uma imagem em pedaços com sobreposição.

    Args:
        image: Array numpy (H, W, 3) BGR da imagem original.
        slice_size: Tamanho da fatia em pixels.
        overlap_ratio: Fração de sobreposição entre fatias.

    Returns:
        Lista de tuplas (fatia_array, (x, y, w, h)) onde:
        - fatia_array é o recorte numpy com shape (slice_size, slice_size, 3)
        - (x, y, w, h) são as coordenadas da fatia na imagem original
    """
    h_img, w_img = image.shape[:2]
    coords = calcular_coordenadas_fatias(w_img, h_img, slice_size, overlap_ratio)

    fatias = []
    for (x, y, w, h) in coords:
        recorte = image[y:y + h, x:x + w].copy()
        # Pad para slice_size se necessário (bordas da imagem)
        if recorte.shape[0] < slice_size or recorte.shape[1] < slice_size:
            padded = np.zeros((slice_size, slice_size, 3), dtype=np.uint8)
            padded[:recorte.shape[0], :recorte.shape[1]] = recorte
            recorte = padded
        fatias.append((recorte, (x, y, w, h)))

    return fatias


def slicer_process(
    ring_buffer_a_name: str,
    ring_buffer_a_num_slots: int,
    ring_buffer_a_item_shape: tuple,
    ring_buffer_a_item_dtype: np.dtype,
    ring_buffer_a_sem_livres: mp.Semaphore,
    ring_buffer_a_slots_em_uso: mp.Value,
    ring_buffer_b_name: str,
    ring_buffer_b_num_slots: int,
    ring_buffer_b_item_shape: tuple,
    ring_buffer_b_item_dtype: np.dtype,
    ring_buffer_b_sem_livres: mp.Semaphore,
    ring_buffer_b_slots_em_uso: mp.Value,
    fila_idx_entrada: mp.Queue,
    fila_idx_saida: mp.Queue,
    slice_size: int,
    overlap_ratio: float,
    contador_frames: mp.Value,
    flag_parar: mp.Event,
    ring_buffer_compress: bool = True,
    decoder_backend: str = "auto",
) -> None:
    """Processo que consome frames do Ring Buffer A e produz fatias no Ring Buffer B.

    Lê metadados da fila de índices 1, acessa frames no Ring Buffer A,
    fatia, grava fatias no Ring Buffer B, e envia uma mensagem agrupada
    na fila de índices 2.

    Args:
        ring_buffer_a_*: Parâmetros de conexão ao Ring Buffer A (frames).
        ring_buffer_b_*: Parâmetros de conexão ao Ring Buffer B (fatias).
        fila_idx_entrada: Fila de índices de entrada (metadados do produtor).
        fila_idx_saida: Fila de índices de saída (metadados agrupados para inferência).
        slice_size: Tamanho da fatia SAHI em pixels.
        overlap_ratio: Sobreposição entre fatias (0.0 a 1.0).
        contador_frames: Contador compartilhado de frames processados.
        flag_parar: Event para sinalizar parada do pipeline.
        ring_buffer_compress: Se True, decodifica JPEG do Ring Buffer A.
        decoder_backend: Backend de decodificação ('auto', 'nvidia', 'raspberry', 'opencv').
    """
    configurar_logging_processo_filho("slicer")
    frames_processados = 0
    ring_buffer_a = None
    ring_buffer_b = None

    try:
        from ..decoders import obter_encoder_decoder
        encoder_decoder = obter_encoder_decoder(decoder_backend) if ring_buffer_compress else None

        # Conectar aos Ring Buffers
        ring_buffer_a = SharedRingBuffer.connect(
            name_prefix=ring_buffer_a_name,
            num_slots=ring_buffer_a_num_slots,
            item_shape=ring_buffer_a_item_shape,
            item_dtype=ring_buffer_a_item_dtype,
            sem_livres=ring_buffer_a_sem_livres,
            slots_em_uso=ring_buffer_a_slots_em_uso,
        )
        ring_buffer_b = SharedRingBuffer.connect(
            name_prefix=ring_buffer_b_name,
            num_slots=ring_buffer_b_num_slots,
            item_shape=ring_buffer_b_item_shape,
            item_dtype=ring_buffer_b_item_dtype,
            sem_livres=ring_buffer_b_sem_livres,
            slots_em_uso=ring_buffer_b_slots_em_uso,
        )

        while not flag_parar.is_set():
            # Consumir metadados da fila de índices 1
            try:
                meta_item = fila_idx_entrada.get(timeout=1.0)
            except Exception:
                continue

            # Verificar sentinela de fim
            if meta_item is SENTINEL:
                logger.info(f"🏁 Slicer recebeu sentinela. Frames fatiados: {frames_processados}")
                break

            frame_id = meta_item["frame_id"]
            slot_id_a = meta_item["slot_id"]
            video_w = meta_item["video_width"]
            video_h = meta_item["video_height"]
            timestamp_entrada = meta_item["timestamp_entrada"]
            jpeg_len = meta_item.get("jpeg_len", 0)

            # Ler data do Ring Buffer A
            raw_data = ring_buffer_a.read_slot(slot_id_a)

            # Liberar slot do Ring Buffer A (dado já foi lido)
            ring_buffer_a.release_slot()

            # Decodificar JPEG se necessário
            if ring_buffer_compress and encoder_decoder is not None and jpeg_len > 0:
                image = encoder_decoder.decode(raw_data[:jpeg_len])
            else:
                image = raw_data

            # Fatiar a imagem
            fatias = fatiar_imagem(image, slice_size, overlap_ratio)
            total_slices = len(fatias)

            # Gravar cada fatia no Ring Buffer B e coletar slot_ids
            slot_ids_b = []
            slice_coords_list = []
            aborted = False

            for slice_idx, (slice_img, slice_coords) in enumerate(fatias):
                # Adquirir slot no Ring Buffer B
                while not flag_parar.is_set():
                    try:
                        slot_b = ring_buffer_b.acquire_slot(timeout=0.5)
                        break
                    except TimeoutError:
                        continue
                else:
                    aborted = True
                    break

                if flag_parar.is_set():
                    ring_buffer_b.release_slot()
                    aborted = True
                    break

                ring_buffer_b.write_slot(slot_b, slice_img)
                slot_ids_b.append(slot_b)
                slice_coords_list.append(slice_coords)

            if aborted:
                break

            # Enviar UMA mensagem agrupada na fila de índices 2
            grouped_meta = {
                "frame_id": frame_id,
                "slot_ids": slot_ids_b,
                "total_slices": total_slices,
                "slice_coords": slice_coords_list,
                "video_width": video_w,
                "video_height": video_h,
                "timestamp_entrada": timestamp_entrada,
            }

            while not flag_parar.is_set():
                try:
                    fila_idx_saida.put(grouped_meta, timeout=0.5)
                    break
                except mp.queues.Full:
                    continue

            if flag_parar.is_set():
                break

            frames_processados += 1
            with contador_frames.get_lock():
                contador_frames.value = frames_processados

    except Exception as e:
        logger.error(f"❌ Erro no Slicer: {e}", exc_info=True)
    finally:
        # Propagar sentinela
        try:
            fila_idx_saida.put(SENTINEL, timeout=5.0)
        except Exception:
            pass
        # Fechar conexões com Ring Buffers
        if ring_buffer_a is not None:
            ring_buffer_a.close()
        if ring_buffer_b is not None:
            ring_buffer_b.close()
        logger.info(f"🏁 Slicer finalizado. Total de frames fatiados: {frames_processados}")
