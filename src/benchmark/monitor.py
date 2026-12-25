# -*- coding: utf-8 -*-
"""
Monitor de métricas do pipeline de benchmark.

Processo separado que periodicamente amostra métricas de todos os nós
do pipeline (throughput, tamanho das filas, uso de RAM/GPU/CPU,
ocupação dos Ring Buffers) e acumula dados para exportação como
timeseries CSV.
"""

import logging
import multiprocessing as mp
import os
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np

from .logging_config import configurar_logging_processo_filho

logger = logging.getLogger(__name__)


@dataclass
class MetricaSample:
    """Uma amostra instantânea de todas as métricas do pipeline."""

    timestamp: float  # Segundos desde o início do benchmark
    # Tamanho das filas (Ring Buffers A/B reportados como fila_1/fila_2 para compatibilidade)
    fila_1_size: int = 0  # Ring Buffer A: slots ocupados
    fila_2_size: int = 0  # Ring Buffer B: slots ocupados
    fila_3_size: int = 0
    fila_4_size: int = 0
    # Throughput acumulado por nó (frames ou fatias processados até agora)
    produtor_frames_total: int = 0
    slicer_frames_total: int = 0
    inferencia_fatias_total: int = 0
    reconstructor_frames_total: int = 0
    tracker_frames_total: int = 0
    # Throughput instantâneo (por segundo — calculado a partir do delta)
    produtor_fps: float = 0.0
    slicer_fps: float = 0.0
    inferencia_fatias_ps: float = 0.0
    reconstructor_fps: float = 0.0
    tracker_fps: float = 0.0
    # Recursos
    ram_mb: float = 0.0
    gpu_mem_mb: float = 0.0
    cpu_percent: float = 0.0
    cpu_per_core: str = ""  # JSON string com % por core
    # Batch size e latência
    batch_size_medio: float = 0.0
    latencia_media_ms: float = 0.0
    # Ring Buffer metrics (novas colunas)
    ring_a_occupancy: float = 0.0  # 0.0 a 1.0
    ring_b_occupancy: float = 0.0  # 0.0 a 1.0
    ring_a_total_slots: int = 0
    ring_b_total_slots: int = 0


def monitor_process(
    filas: Dict[str, mp.Queue],
    contadores: Dict[str, mp.Value],
    batch_size_acumulador: mp.Value,
    batch_count_acumulador: mp.Value,
    latencia_acumulador: mp.Value,
    latencia_count: mp.Value,
    intervalo_segundos: float,
    resultado_queue: mp.Queue,
    flag_parar: mp.Event,
    cpu_cores_alocados: int,
    ring_buffer_a=None,
    ring_buffer_b=None,
) -> None:
    """Processo monitor que amostra métricas periodicamente.

    Args:
        filas: Dict com as filas mp.Queue do pipeline: {'fila_3': Q, 'fila_4': Q}.
        contadores: Dict com contadores atômicos: {
            'produtor': Value, 'slicer': Value,
            'inferencia': Value, 'reconstructor': Value, 'tracker': Value
        }.
        batch_size_acumulador: Soma acumulada dos tamanhos de batch.
        batch_count_acumulador: Contador de batches processados.
        latencia_acumulador: Soma acumulada das latências ponta-a-ponta.
        latencia_count: Contador de amostras de latência.
        intervalo_segundos: Intervalo entre amostras (default: 1.0).
        resultado_queue: Queue para enviar os samples coletados de volta.
        flag_parar: Event para sinalizar parada do pipeline.
        cpu_cores_alocados: Número de cores alocados para o cenário.
        ring_buffer_a: SharedRingBuffer A (frames), para métricas de ocupação.
        ring_buffer_b: Ring Buffer B (fatias) opcional.
    """
    configurar_logging_processo_filho("monitor")
    samples: List[MetricaSample] = []
    prev_values: Dict[str, int] = {
        "produtor": 0, "slicer": 0, "inferencia": 0,
        "reconstructor": 0, "tracker": 0
    }
    prev_batch_total = 0
    prev_batch_count = 0
    prev_lat_total = 0.0
    prev_lat_count = 0

    inicio = time.perf_counter()

    # Tentar importar psutil para métricas de sistema
    try:
        import psutil
        process = psutil.Process(os.getpid())
        parent_process = psutil.Process(os.getppid())
        has_psutil = True
    except ImportError:
        has_psutil = False
        logger.warning("⚠️ psutil não disponível. Métricas de RAM/CPU limitadas.")

    # Tentar importar torch para métricas de GPU
    try:
        import torch
        has_torch = torch.cuda.is_available()
    except ImportError:
        has_torch = False

    logger.info(f"📊 Monitor iniciado (intervalo: {intervalo_segundos}s)")

    while not flag_parar.is_set():
        time.sleep(intervalo_segundos)

        agora = time.perf_counter() - inicio
        sample = MetricaSample(timestamp=round(agora, 2))

        # Ring Buffer A e B: ocupação (reportada como fila_1_size e fila_2_size
        # para compatibilidade retroativa com o CSV anterior)
        if ring_buffer_a is not None:
            sample.fila_1_size = ring_buffer_a.slots_ocupados()
            sample.ring_a_occupancy = round(ring_buffer_a.occupancy(), 4)
            sample.ring_a_total_slots = ring_buffer_a.num_slots
        if ring_buffer_b is not None:
            sample.fila_2_size = ring_buffer_b.slots_ocupados()
            sample.ring_b_occupancy = round(ring_buffer_b.occupancy(), 4)
            sample.ring_b_total_slots = ring_buffer_b.num_slots

        # Filas 3 e 4: tamanho via mp.Queue
        for nome, fila in filas.items():
            try:
                size = fila.qsize()
            except NotImplementedError:
                size = -1  # macOS não suporta qsize()
            setattr(sample, f"{nome}_size", size)

        # Contadores acumulados e throughput instantâneo
        for nome, counter in contadores.items():
            with counter.get_lock():
                valor_atual = counter.value
            setattr(sample, f"{nome}_{'frames' if nome != 'inferencia' else 'fatias'}_total", valor_atual)

            # Throughput instantâneo (delta / intervalo)
            delta = valor_atual - prev_values[nome]
            throughput = delta / intervalo_segundos if intervalo_segundos > 0 else 0.0
            attr_fps = f"{nome}_{'fps' if nome != 'inferencia' else 'fatias_ps'}"
            setattr(sample, attr_fps, round(throughput, 2))
            prev_values[nome] = valor_atual

        # Batch size médio (neste intervalo)
        with batch_size_acumulador.get_lock():
            bs_total = batch_size_acumulador.value
        with batch_count_acumulador.get_lock():
            bc_total = batch_count_acumulador.value
        delta_bs = bs_total - prev_batch_total
        delta_bc = bc_total - prev_batch_count
        sample.batch_size_medio = round(delta_bs / max(delta_bc, 1), 2)
        prev_batch_total = bs_total
        prev_batch_count = bc_total

        # Latência ponta-a-ponta média (neste intervalo)
        with latencia_acumulador.get_lock():
            lat_total = latencia_acumulador.value
        with latencia_count.get_lock():
            lc_total = latencia_count.value
        delta_lat = lat_total - prev_lat_total
        delta_lc = lc_total - prev_lat_count
        sample.latencia_media_ms = round((delta_lat / max(delta_lc, 1)) * 1000.0, 2)
        prev_lat_total = lat_total
        prev_lat_count = lc_total

        # Métricas de sistema
        if has_psutil:
            try:
                # RAM do processo pai + filhos
                ram_total = parent_process.memory_info().rss
                for child in parent_process.children(recursive=True):
                    try:
                        ram_total += child.memory_info().rss
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                sample.ram_mb = round(ram_total / (1024 * 1024), 2)

                # CPU
                cpu_percents = psutil.cpu_percent(percpu=True)
                if cpu_cores_alocados > 0 and cpu_cores_alocados <= len(cpu_percents):
                    cores_usados = cpu_percents[:cpu_cores_alocados]
                else:
                    cores_usados = cpu_percents
                sample.cpu_percent = round(sum(cores_usados) / len(cores_usados), 2)
                sample.cpu_per_core = str(cores_usados)
            except Exception as e:
                logger.debug(f"Erro ao coletar métricas de sistema: {e}")

        if has_torch:
            try:
                free_mem, total_mem = torch.cuda.mem_get_info()
                sample.gpu_mem_mb = round((total_mem - free_mem) / (1024 * 1024), 2)
            except Exception:
                pass

        samples.append(sample)

    # Enviar todos os samples coletados
    resultado_queue.put(samples)
    logger.info(f"📊 Monitor finalizado. {len(samples)} amostras coletadas.")
