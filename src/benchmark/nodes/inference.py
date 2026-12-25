# -*- coding: utf-8 -*-
"""
Nó 3: Inferência GPU/Hailo.

Consome fatias do Ring Buffer B em batches dinâmicos (micro-batching com
timeout) e executa inferência usando o InferenceBackend configurado.
Insere fatias com detecções na fila_3 (mp.Queue padrão).
"""

import logging
import multiprocessing as mp
import time
from typing import List

import numpy as np

from ..backends.base import InferenceBackend, Detection
from ..logging_config import configurar_logging_processo_filho
from ..shared_ring_buffer import SharedRingBuffer
from .frame_producer import SENTINEL

logger = logging.getLogger(__name__)

# Timeout para micro-batching: aguarda até este tempo para acumular
# mais fatias antes de disparar a inferência na GPU.
MICRO_BATCH_TIMEOUT_S = 0.005  # 5 milissegundos


def inference_process(
    ring_buffer_b_name: str,
    ring_buffer_b_num_slots: int,
    ring_buffer_b_item_shape: tuple,
    ring_buffer_b_item_dtype: np.dtype,
    ring_buffer_b_sem_livres: mp.Semaphore,
    ring_buffer_b_slots_em_uso: mp.Value,
    fila_idx_entrada: mp.Queue,
    fila_saida: mp.Queue,
    backend_factory,
    backend_kwargs: dict,
    max_batch_size: int,
    contador_fatias: mp.Value,
    batch_size_acumulador: mp.Value,
    batch_count_acumulador: mp.Value,
    flag_parar: mp.Event,
    gpu_result_queue: mp.Queue = None,
) -> None:
    """Processo que consome fatias do Ring Buffer B e produz detecções na fila_3."""
    configurar_logging_processo_filho("inferencia")
    fatias_processadas = 0
    backend = None
    ring_buffer_b = None

    min_infer_ms = float("inf")
    min_infer_batch = 0
    max_infer_ms = 0.0
    max_infer_batch = 0
    total_infer_ms = 0.0
    count_infer_batches = 0

    try:
        # Conectar ao Ring Buffer B
        ring_buffer_b = SharedRingBuffer.connect(
            name_prefix=ring_buffer_b_name,
            num_slots=ring_buffer_b_num_slots,
            item_shape=ring_buffer_b_item_shape,
            item_dtype=ring_buffer_b_item_dtype,
            sem_livres=ring_buffer_b_sem_livres,
            slots_em_uso=ring_buffer_b_slots_em_uso,
        )

        # Instanciar e configurar o backend dentro do processo filho
        backend = backend_factory(**backend_kwargs)
        actual_max_batch = backend.get_max_batch_size()
        if actual_max_batch > 0:
            max_batch_size = min(max_batch_size, actual_max_batch)
        logger.info(f"🧠 Nó de Inferência iniciado. Batch size selecionado: {max_batch_size}")

        while not flag_parar.is_set():
            # =============================================
            # FASE 1: Micro-batching — acumular mensagens
            # =============================================
            grouped_messages = []
            total_fatias_no_batch = 0

            # Esperar pela primeira mensagem (bloqueante)
            try:
                msg = fila_idx_entrada.get(timeout=1.0)
            except Exception:
                continue

            if msg is SENTINEL:
                logger.info(
                    f"🏁 Inferência recebeu sentinela. "
                    f"Fatias processadas: {fatias_processadas}"
                )
                break

            grouped_messages.append(msg)
            total_fatias_no_batch += len(msg["slot_ids"])

            # Acumular mais mensagens que já estejam prontas na fila (Dynamic Batching)
            while total_fatias_no_batch < max_batch_size:
                try:
                    msg = fila_idx_entrada.get_nowait()
                    if msg is SENTINEL:
                        # Recolocar sentinela e processar o batch atual
                        fila_idx_entrada.put(SENTINEL)
                        break
                    grouped_messages.append(msg)
                    total_fatias_no_batch += len(msg["slot_ids"])
                except Exception:
                    break  # Fila vazia, processar o que temos

            if not grouped_messages:
                continue

            # =============================================
            # FASE 2: Ler fatias do Ring Buffer B
            # =============================================
            # Desempacotar todas as fatias de todas as mensagens em um batch plano
            all_images = []
            all_meta = []  # (msg_index, slice_index_within_msg)

            for msg_idx, msg in enumerate(grouped_messages):
                slot_ids = msg["slot_ids"]
                slice_coords = msg["slice_coords"]
                for slice_idx, (slot_id, coords) in enumerate(
                    zip(slot_ids, slice_coords)
                ):
                    image = ring_buffer_b.read_slot(slot_id)
                    # Liberar slot do Ring Buffer B imediatamente
                    ring_buffer_b.release_slot()
                    all_images.append(image)
                    all_meta.append((msg_idx, slice_idx, coords))

            if not all_images:
                continue

            # =============================================
            # FASE 3: Executar inferência em batch
            # =============================================
            t_start = time.perf_counter()
            batch_detections = backend.predict_batch(all_images)
            if backend is not None:
                backend.synchronize()
            duracao_ms = (time.perf_counter() - t_start) * 1000.0

            # Registrar tamanho do batch e estatísticas de tempo
            batch_sz = len(all_images)
            with batch_size_acumulador.get_lock():
                batch_size_acumulador.value += batch_sz
            with batch_count_acumulador.get_lock():
                batch_count_acumulador.value += 1

            if duracao_ms < min_infer_ms:
                min_infer_ms = duracao_ms
                min_infer_batch = batch_sz
            if duracao_ms > max_infer_ms:
                max_infer_ms = duracao_ms
                max_infer_batch = batch_sz

            total_infer_ms += duracao_ms
            count_infer_batches += 1

            # =============================================
            # FASE 4: Enviar resultados para fila_3
            # =============================================
            # Reorganizar detecções por fatia e enviar para o reconstructor
            for (msg_idx, slice_idx, coords), dets in zip(
                all_meta, batch_detections
            ):
                msg = grouped_messages[msg_idx]

                slice_item = {
                    "frame_id": msg["frame_id"],
                    "slice_index": slice_idx,
                    "total_slices": msg["total_slices"],
                    "slice_coords": coords,
                    "detections": dets,
                    "video_width": msg["video_width"],
                    "video_height": msg["video_height"],
                    "timestamp_entrada": msg["timestamp_entrada"],
                }

                while not flag_parar.is_set():
                    try:
                        fila_saida.put(slice_item, timeout=0.5)
                        break
                    except mp.queues.Full:
                        continue

            fatias_processadas += batch_sz
            with contador_fatias.get_lock():
                contador_fatias.value = fatias_processadas

    except Exception as e:
        logger.error(f"❌ Erro na Inferência: {e}", exc_info=True)
    finally:
        # Enviar estatísticas GPU para a fila
        if gpu_result_queue is not None:
            gpu_name = backend.get_device_name() if backend is not None else "GPU"
            tempo_medio_ms = total_infer_ms / count_infer_batches if count_infer_batches > 0 else 0.0
            avg_batch = fatias_processadas / count_infer_batches if count_infer_batches > 0 else 0
            stats = {
                "gpu_modelo": gpu_name,
                "tempo_medio_ms": round(tempo_medio_ms, 2),
                "tempo_medio_batch": round(avg_batch, 1),
                "menor_tempo_ms": round(min_infer_ms, 2) if min_infer_ms != float("inf") else 0.0,
                "menor_tempo_batch": min_infer_batch if min_infer_ms != float("inf") else 0,
                "maior_tempo_ms": round(max_infer_ms, 2),
                "maior_tempo_batch": max_infer_batch,
                "total_batches": count_infer_batches,
            }
            try:
                gpu_result_queue.put(stats, timeout=2.0)
            except Exception:
                pass

        # Liberar recursos do backend
        if backend is not None:
            try:
                backend.release()
            except Exception:
                pass
        # Fechar conexão com Ring Buffer
        if ring_buffer_b is not None:
            ring_buffer_b.close()
        # Propagar sentinela
        try:
            fila_saida.put(SENTINEL, timeout=5.0)
        except Exception:
            pass
        logger.info(f"🏁 Inferência finalizada. Total de fatias: {fatias_processadas}")



def criar_pytorch_backend(model_path: str, device: str, gpu_memoria_mb: int = 0,
                           imgsz: int = 640, conf_threshold: float = 0.10,
                           slice_size: int = 416, run_preflight: bool = True,
                           batch_size: int = 0):
    """Factory function para criar e configurar um PyTorchBackend.

    Esta função é chamada DENTRO do processo de inferência para evitar
    problemas de serialização do modelo entre processos.

    Args:
        model_path: Caminho para os pesos .pt do modelo.
        device: Dispositivo PyTorch ('cuda:0', 'cpu', etc.).
        gpu_memoria_mb: Limite de memória GPU em MB (0 = sem limite).
        imgsz: Tamanho da imagem de entrada.
        conf_threshold: Limiar de confiança mínimo.
        slice_size: Tamanho da fatia para o pre-flight test.
        run_preflight: Se True, executa o pre-flight test de batch size.
        batch_size: Batch size fixo (usado se run_preflight for False).

    Returns:
        Instância configurada de PyTorchBackend.
    """
    from ..backends.pytorch_backend import PyTorchBackend

    backend = PyTorchBackend()
    backend.load_model(
        model_path=model_path,
        device=device,
        gpu_memoria_mb=gpu_memoria_mb,
        imgsz=imgsz,
        conf_threshold=conf_threshold,
    )

    if run_preflight and device.startswith("cuda"):
        backend.run_preflight_batch_test(slice_size=slice_size)
    else:
        backend._max_batch = batch_size if batch_size > 0 else 1

    backend.warmup(imgsz=imgsz)
    return backend



def criar_hailo_backend(model_path: str, device: str = "hailo",
                         imgsz: int = 640, **kwargs):
    """Factory function para criar e configurar um HailoBackend.

    Args:
        model_path: Caminho para o arquivo .hef do modelo.
        device: Deve ser 'hailo'.
        imgsz: Tamanho da imagem de entrada.

    Returns:
        Instância configurada de HailoBackend.
    """
    from ..backends.hailo_backend import HailoBackend

    backend = HailoBackend()
    backend.load_model(model_path=model_path, device=device, imgsz=imgsz)
    backend.warmup(imgsz=imgsz)
    return backend
