# -*- coding: utf-8 -*-
"""
Orquestrador de Pipeline de Benchmark.

Cria e coordena todos os processos, Ring Buffers, filas e contadores
para executar um cenário de benchmark completo. Responsável por:
- Calcular tamanho dos Ring Buffers a partir do limite de RAM
- Configurar afinidade de CPU
- Lançar os 5 nós + monitor
- Aguardar término e coletar resultados
"""

import logging
import multiprocessing as mp
import os
import time
from dataclasses import asdict
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
import yaml

from .monitor import MetricaSample, monitor_process
from .nodes.frame_producer import frame_producer_process
from .nodes.inference import criar_hailo_backend, criar_pytorch_backend, inference_process
from .nodes.reconstructor import reconstructor_process
from .nodes.slicer import slicer_process
from .nodes.tracker import tracker_process
from .shared_ring_buffer import SharedRingBuffer

logger = logging.getLogger(__name__)

# Proporção padrão de RAM para Ring Buffers (70%)
DEFAULT_RING_BUFFER_RAM_PCT = 0.70

# Proporção de distribuição dos Ring Buffers entre A e B
# A: frames completos (30% do total de Ring Buffers)
# B: fatias SAHI (70% do total de Ring Buffers)
PROPORCAO_RING_BUFFER_A = 0.30
PROPORCAO_RING_BUFFER_B = 0.70


def calcular_ring_buffers(
    ram_limite_mb: int,
    ring_buffer_ram_pct: float,
    video_width: int = 1280,
    video_height: int = 720,
    slice_size: int = 416,
    frame_nbytes: Optional[int] = None,
    margem_folga: float = 0.10,
    ring_buffer_compress: bool = True,
    max_jpeg_bytes: int = 350000,
) -> Dict[str, int]:
    """Calcula o número de slots dos Ring Buffers A e B.

    Args:
        ram_limite_mb: Limite total de RAM para o cenário em MB.
        ring_buffer_ram_pct: Fração da RAM destinada aos Ring Buffers (0.0 a 1.0).
        video_width: Largura do vídeo em pixels.
        video_height: Altura do vídeo em pixels.
        slice_size: Tamanho da fatia SAHI em pixels.
        frame_nbytes: Tamanho real em bytes de um frame extraído do vídeo.
        margem_folga: Margem de segurança percentual para o tamanho dos slots (default: 0.10).
        ring_buffer_compress: Se True, considera tamanho do JPEG no Ring Buffer A.
        max_jpeg_bytes: Tamanho máximo reservado por slot JPEG em bytes.

    Returns:
        Dict com slots e limites de memória para Ring Buffers e filas.
    """
    ram_bytes = ram_limite_mb * 1024 * 1024
    ram_ring_buffers = ram_bytes * ring_buffer_ram_pct
    ram_restante = ram_bytes * (1.0 - ring_buffer_ram_pct)

    # Ring Buffer A: frames completos ou JPEGs compactados
    ram_ring_a = ram_ring_buffers * PROPORCAO_RING_BUFFER_A
    if ring_buffer_compress:
        tamanho_frame_base = max_jpeg_bytes
    else:
        tamanho_frame_base = frame_nbytes if frame_nbytes is not None else (video_width * video_height * 3)

    tamanho_frame_com_folga = int(tamanho_frame_base * (1.0 + margem_folga))
    ring_a_slots = max(2, int(ram_ring_a / tamanho_frame_com_folga))

    # Ring Buffer B: fatias SAHI BGR + margem de folga
    ram_ring_b = ram_ring_buffers * PROPORCAO_RING_BUFFER_B
    tamanho_fatia_base = slice_size * slice_size * 3
    tamanho_fatia_com_folga = int(tamanho_fatia_base * (1.0 + margem_folga))
    ring_b_slots = max(2, int(ram_ring_b / tamanho_fatia_com_folga))

    # Filas 3 e 4 (mp.Queue) — dados leves, maxsize generoso
    fila_3_maxsize = max(1, min(int(ram_restante * 0.40 / 2048), 5000))
    fila_4_maxsize = max(1, min(int(ram_restante * 0.10 / 4096), 5000))

    return {
        "ring_a_slots": ring_a_slots,
        "ring_b_slots": ring_b_slots,
        "ring_a_mb": round(ring_a_slots * tamanho_frame_base / (1024 * 1024), 1),
        "ring_b_mb": round(ring_b_slots * tamanho_fatia_base / (1024 * 1024), 1),
        "fila_3_maxsize": fila_3_maxsize,
        "fila_4_maxsize": fila_4_maxsize,
    }


def carregar_tracker_config(tracker_yaml_path: str) -> dict:
    """Carrega os parâmetros do tracker a partir do arquivo YAML.

    Args:
        tracker_yaml_path: Caminho para o arquivo tracker_*FPS_*.yaml.

    Returns:
        Dict com parâmetros do tracker.
    """
    with open(tracker_yaml_path, "r", encoding="utf-8") as f:
        content = yaml.safe_load(f)

    tracker_config = content.get("tracker_config", content)
    return {
        "byte_track_thresh": float(tracker_config.get("byte_track_thresh", 0.25)),
        "byte_match_thresh": float(tracker_config.get("byte_match_thresh", 0.70)),
        "limiar_movimento_estatico": float(tracker_config.get("limiar_movimento_estatico", 5.0)),
        "metodo_pos": tracker_config.get("metodo_pos", "NMS"),
        "iou_thresh_manual": float(tracker_config.get("iou_thresh_manual", 0.5)),
        "min_conf_pre_tracking": float(tracker_config.get("min_conf_pre_tracking", 0.10)),
    }


def executar_cenario(cenario: dict) -> pd.DataFrame:
    """Executa um cenário de benchmark completo.

    Cria Ring Buffers, filas de índices, processos, configura limites de
    recursos, executa o pipeline e retorna o DataFrame de timeseries.

    Args:
        cenario: Dict com configuração do cenário.

    Returns:
        DataFrame de timeseries com uma linha por segundo de benchmark.
    """
    nome = cenario["nome"]
    frame_rate = cenario["frame_rate"]
    ram_limite_mb = cenario["ram_limite_mb"]
    gpu_memoria_mb = cenario.get("gpu_memoria_mb", 0)
    cpu_cores = cenario["cpu_cores"]
    duracao = cenario["duracao_stress_segundos"]
    video_loop = cenario.get("video_loop", True)
    video_path = cenario["video_path"]
    slice_size = cenario["sahi"]["slice_size"]
    overlap_ratio = cenario["sahi"]["overlap_ratio"]
    tracker_yaml = cenario["tracker_yaml"]
    model_path = cenario["model_path"]
    device = cenario.get("device", "cuda:0")
    ring_buffer_ram_pct = cenario.get("ring_buffer_ram_pct", DEFAULT_RING_BUFFER_RAM_PCT)
    ring_buffer_compress = cenario.get("ring_buffer_compress", True)
    compress_quality = cenario.get("compress_quality", 90)
    decoder_backend = cenario.get("decoder_backend", "auto")
    max_jpeg_bytes = cenario.get("max_jpeg_bytes", 350000)

    logger.info(f"\n{'='*70}")
    logger.info(f"🚀 CENÁRIO: {nome}")
    logger.info(f"   Frame Rate: {frame_rate} FPS")
    logger.info(f"   RAM Limite: {ram_limite_mb} MB")
    logger.info(f"   GPU Memória: {gpu_memoria_mb} MB")
    logger.info(f"   CPU Cores: {cpu_cores}")
    logger.info(f"   Duração: {duracao}s")
    logger.info(f"   Ring Buffer RAM: {ring_buffer_ram_pct:.0%}")
    logger.info(f"   Ring Buffer Compressão: {'Sim (JPEG)' if ring_buffer_compress else 'Não (Raw BGR)'}")
    logger.info(f"   Vídeo: {video_path}")
    logger.info(f"   Modelo: {model_path}")
    logger.info(f"   Device: {device}")
    logger.info(f"{'='*70}")

    # 1. Configurar afinidade de CPU
    try:
        cores_disponiveis = os.sched_getaffinity(0)
        cores_list = sorted(cores_disponiveis)
        cores_alocados = set(cores_list[:cpu_cores])
        os.sched_setaffinity(0, cores_alocados)
        logger.info(f"🔧 CPU afinidade configurada para cores: {cores_alocados}")
    except (AttributeError, OSError) as e:
        logger.warning(f"⚠️ Não foi possível configurar afinidade de CPU: {e}")
        cores_alocados = set()

    # 2. Obter dimensões e tamanho real do frame a partir do vídeo
    import cv2
    cap = cv2.VideoCapture(video_path)
    ret, sample_frame = cap.read()
    if ret and sample_frame is not None:
        video_h, video_w = sample_frame.shape[:2]
        frame_nbytes = sample_frame.nbytes
    else:
        video_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1280
        video_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 720
        frame_nbytes = video_w * video_h * 3
    cap.release()

    # 3. Calcular Ring Buffers e filas (com 10% de margem de folga)
    rb_config = calcular_ring_buffers(
        ram_limite_mb, ring_buffer_ram_pct, video_w, video_h, slice_size,
        frame_nbytes=frame_nbytes, margem_folga=0.10,
        ring_buffer_compress=ring_buffer_compress,
        max_jpeg_bytes=max_jpeg_bytes,
    )
    logger.info(
        f"💾 Ring Buffer A: {rb_config['ring_a_slots']} slots "
        f"({rb_config['ring_a_mb']} MB) — {'frames compactados JPEG' if ring_buffer_compress else f'frames {video_w}x{video_h}'}"
    )
    logger.info(
        f"💾 Ring Buffer B: {rb_config['ring_b_slots']} slots "
        f"({rb_config['ring_b_mb']} MB) — fatias {slice_size}x{slice_size}"
    )

    # 4. Criar Ring Buffers
    ring_buffer_a_shape = (max_jpeg_bytes,) if ring_buffer_compress else (video_h, video_w, 3)

    ring_buffer_a = SharedRingBuffer(
        name_prefix=f"rb_a_{nome}",
        num_slots=rb_config["ring_a_slots"],
        item_shape=ring_buffer_a_shape,
        item_dtype=np.uint8,
    )

    ring_buffer_b = SharedRingBuffer(
        name_prefix=f"rb_b_{nome}",
        num_slots=rb_config["ring_b_slots"],
        item_shape=(slice_size, slice_size, 3),
        item_dtype=np.uint8,
    )

    # 5. Criar filas de índices (leves) e filas padrão
    fila_idx_1 = mp.Queue()  # Produtor → Slicer (metadados leves)
    fila_idx_2 = mp.Queue()  # Slicer → Inferência (metadados agrupados)
    fila_3 = mp.Queue(maxsize=rb_config["fila_3_maxsize"])  # Inferência → Reconstructor
    fila_4 = mp.Queue(maxsize=rb_config["fila_4_maxsize"])  # Reconstructor → Tracker

    # 6. Criar contadores compartilhados
    contador_produtor = mp.Value("i", 0)
    contador_slicer = mp.Value("i", 0)
    contador_inferencia = mp.Value("i", 0)
    contador_reconstructor = mp.Value("i", 0)
    contador_tracker = mp.Value("i", 0)
    batch_size_acum = mp.Value("d", 0.0)
    batch_count_acum = mp.Value("i", 0)
    latencia_acum = mp.Value("d", 0.0)
    latencia_count = mp.Value("i", 0)

    # 7. Carregar configuração do tracker
    tracker_config = carregar_tracker_config(tracker_yaml)
    tracker_config["track_buffer"] = cenario.get("track_buffer", 120)
    tracker_config["frame_rate"] = frame_rate
    tracker_config["video_width"] = video_w
    tracker_config["video_height"] = video_h

    # 8. Configurar backend factory
    if device == "hailo":
        backend_factory = criar_hailo_backend
        backend_kwargs = {
            "model_path": model_path,
            "device": device,
            "imgsz": 640,
        }
        max_batch = 1
    else:
        batch_size = cenario.get("batch_size", 0)
        run_preflight = (batch_size == 0)
        backend_factory = criar_pytorch_backend
        backend_kwargs = {
            "model_path": model_path,
            "device": device,
            "gpu_memoria_mb": gpu_memoria_mb,
            "imgsz": 640,
            "conf_threshold": tracker_config.get("min_conf_pre_tracking", 0.10),
            "slice_size": slice_size,
            "run_preflight": run_preflight,
            "batch_size": batch_size,
        }
        max_batch = batch_size if batch_size > 0 else 8192  # Será refinado pelo pre-flight test dentro do processo


    # 9. Flag de parada
    flag_parar = mp.Event()

    # 10. Queue para resultados do monitor e GPU
    monitor_result_queue = mp.Queue()
    gpu_result_queue = mp.Queue()

    # 11. Criar processos
    procs = {}

    procs["produtor"] = mp.Process(
        target=frame_producer_process,
        args=(
            video_path,
            ring_buffer_a.name_prefix,
            ring_buffer_a.num_slots,
            ring_buffer_a.item_shape,
            ring_buffer_a._item_dtype,
            ring_buffer_a.sem_livres,
            ring_buffer_a.slots_em_uso,
            fila_idx_1,
            frame_rate, video_loop, duracao,
            contador_produtor, flag_parar,
            ring_buffer_compress, compress_quality, decoder_backend,
        ),
        name=f"bench-{nome}-produtor",
        daemon=True,
    )

    procs["slicer"] = mp.Process(
        target=slicer_process,
        args=(
            ring_buffer_a.name_prefix,
            ring_buffer_a.num_slots,
            ring_buffer_a.item_shape,
            ring_buffer_a._item_dtype,
            ring_buffer_a.sem_livres,
            ring_buffer_a.slots_em_uso,
            ring_buffer_b.name_prefix,
            ring_buffer_b.num_slots,
            ring_buffer_b.item_shape,
            ring_buffer_b._item_dtype,
            ring_buffer_b.sem_livres,
            ring_buffer_b.slots_em_uso,
            fila_idx_1, fila_idx_2,
            slice_size, overlap_ratio,
            contador_slicer, flag_parar,
            ring_buffer_compress, decoder_backend,
        ),
        name=f"bench-{nome}-slicer",
        daemon=True,
    )

    procs["inferencia"] = mp.Process(
        target=inference_process,
        args=(
            ring_buffer_b.name_prefix,
            ring_buffer_b.num_slots,
            ring_buffer_b.item_shape,
            ring_buffer_b._item_dtype,
            ring_buffer_b.sem_livres,
            ring_buffer_b.slots_em_uso,
            fila_idx_2, fila_3,
            backend_factory, backend_kwargs, max_batch,
            contador_inferencia, batch_size_acum, batch_count_acum,
            flag_parar,
            gpu_result_queue,
        ),
        name=f"bench-{nome}-inferencia",
        daemon=True,
    )


    procs["reconstructor"] = mp.Process(
        target=reconstructor_process,
        args=(fila_3, fila_4, tracker_config["iou_thresh_manual"],
              tracker_config["min_conf_pre_tracking"],
              contador_reconstructor, flag_parar),
        name=f"bench-{nome}-reconstructor",
        daemon=True,
    )

    procs["tracker"] = mp.Process(
        target=tracker_process,
        args=(fila_4, tracker_config, contador_tracker,
              latencia_acum, latencia_count, flag_parar),
        name=f"bench-{nome}-tracker",
        daemon=True,
    )

    procs["monitor"] = mp.Process(
        target=monitor_process,
        args=(
            {
                "fila_3": fila_3,
                "fila_4": fila_4,
            },
            {
                "produtor": contador_produtor,
                "slicer": contador_slicer,
                "inferencia": contador_inferencia,
                "reconstructor": contador_reconstructor,
                "tracker": contador_tracker,
            },
            batch_size_acum, batch_count_acum,
            latencia_acum, latencia_count,
            1.0,  # intervalo de amostragem
            monitor_result_queue,
            flag_parar,
            cpu_cores,
            ring_buffer_a,
            ring_buffer_b,
        ),
        name=f"bench-{nome}-monitor",
        daemon=True,
    )

    # 12. Iniciar todos os processos
    logger.info("🚀 Iniciando processos do pipeline...")
    inicio_benchmark = time.perf_counter()

    for nome_proc, proc in procs.items():
        proc.start()
        logger.info(f"   ✅ {nome_proc} (PID: {proc.pid})")

    # 13. Aguardar término
    timeout_total = duracao + 120  # margem extra para processamento residual

    for nome_proc in ["produtor", "slicer", "inferencia", "reconstructor", "tracker"]:
        proc = procs[nome_proc]
        proc.join(timeout=timeout_total)
        if proc.is_alive():
            logger.debug(f"Processo {nome_proc} ainda ativo após timeout. Forçando finalização de limpeza.")
            flag_parar.set()
            proc.join(timeout=10)
            if proc.is_alive():
                proc.terminate()

    # Parar o monitor
    flag_parar.set()
    procs["monitor"].join(timeout=10)

    tempo_total = time.perf_counter() - inicio_benchmark
    logger.info(f"\n⏱️ Benchmark concluído em {tempo_total:.1f}s")

    # 14. Coletar resultados do monitor e GPU
    samples: List[MetricaSample] = []
    try:
        samples = monitor_result_queue.get(timeout=5.0)
    except Exception:
        logger.warning("⚠️ Não foi possível coletar amostras do monitor.")

    gpu_stats = {}
    try:
        gpu_stats = gpu_result_queue.get(timeout=2.0)
    except Exception:
        logger.warning("⚠️ Não foi possível coletar estatísticas de inferência GPU.")

    # 15. Converter para DataFrame
    if samples:
        df = pd.DataFrame([asdict(s) for s in samples])
        df.insert(0, "cenario", nome)
    else:
        df = pd.DataFrame()

    if gpu_stats:
        df.attrs["gpu_stats"] = gpu_stats

    # 16. Restaurar afinidade de CPU
    try:
        os.sched_setaffinity(0, os.sched_getaffinity(0))
    except Exception:
        pass

    # 17. Limpar Ring Buffers
    ring_buffer_a.cleanup()
    ring_buffer_b.cleanup()

    # Log de resumo
    if not df.empty:
        prod_fps = df["produtor_fps"].dropna().mean() if "produtor_fps" in df.columns else (contador_produtor.value / tempo_total if tempo_total > 0 else 0)
        slic_fps = df["slicer_fps"].dropna().mean() if "slicer_fps" in df.columns else (contador_slicer.value / tempo_total if tempo_total > 0 else 0)
        inf_fps = df["inferencia_fatias_ps"].dropna().mean() if "inferencia_fatias_ps" in df.columns else (contador_inferencia.value / tempo_total if tempo_total > 0 else 0)
        rec_fps = df["reconstructor_fps"].dropna().mean() if "reconstructor_fps" in df.columns else (contador_reconstructor.value / tempo_total if tempo_total > 0 else 0)
        track_fps = df["tracker_fps"].dropna().mean() if "tracker_fps" in df.columns else (contador_tracker.value / tempo_total if tempo_total > 0 else 0)

        logger.info(f"\n📊 Resumo do cenário '{nome}':")
        logger.info(f"   Produtor:       {contador_produtor.value} frames enviados ({prod_fps:.2f} frames/s)")
        logger.info(f"   Slicer:         {contador_slicer.value} frames fatiados ({slic_fps:.2f} frames/s)")
        logger.info(f"   Inferência:     {contador_inferencia.value} fatias processadas ({inf_fps:.2f} fatias/s)")
        logger.info(f"   Reconstructor:  {contador_reconstructor.value} frames reconstruídos ({rec_fps:.2f} frames/s)")
        logger.info(f"   Tracker:        {contador_tracker.value} frames rastreados ({track_fps:.2f} frames/s)")
        if gpu_stats:
            logger.info(f"   Tempo médio inferência: {gpu_stats.get('tempo_medio_ms', 0.0):.2f}ms (batch: {gpu_stats.get('tempo_medio_batch', 0)})")
            logger.info(f"   Menor tempo inferência: {gpu_stats.get('menor_tempo_ms', 0.0):.2f}ms (batch: {gpu_stats.get('menor_tempo_batch', 0)})")
            logger.info(f"   Maior tempo inferência: {gpu_stats.get('maior_tempo_ms', 0.0):.2f}ms (batch: {gpu_stats.get('maior_tempo_batch', 0)})")
        if latencia_count.value > 0:
            lat_media = (latencia_acum.value / latencia_count.value) * 1000
            logger.info(f"   Latência média:  {lat_media:.1f}ms")

    return df


def gerar_resumo(dfs_cenarios: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Gera DataFrame de resumo consolidado a partir dos timeseries.

    Calcula estatísticas agregadas (média, máximo, mínimo, p95) para
    cada cenário.

    Args:
        dfs_cenarios: Dict de {nome_cenario: df_timeseries}.

    Returns:
        DataFrame com uma linha por cenário.
    """
    linhas = []

    for nome, df in dfs_cenarios.items():
        if df.empty:
            continue

        linha = {"cenario": nome}

        # Métricas numéricas para agregar
        metricas_agg = [
            "produtor_fps", "slicer_fps", "inferencia_fatias_ps",
            "reconstructor_fps", "tracker_fps",
            "fila_1_size", "fila_2_size", "fila_3_size", "fila_4_size",
            "ram_mb", "gpu_mem_mb", "cpu_percent",
            "batch_size_medio", "latencia_media_ms",
            "ring_a_occupancy", "ring_b_occupancy",
        ]

        for metrica in metricas_agg:
            if metrica in df.columns:
                col = df[metrica].dropna()
                if len(col) > 0:
                    linha[f"{metrica}_media"] = round(col.mean(), 2)
                    linha[f"{metrica}_max"] = round(col.max(), 2)
                    linha[f"{metrica}_min"] = round(col.min(), 2)
                    linha[f"{metrica}_p95"] = round(col.quantile(0.95), 2)

        # Totais finais
        for total_col in ["produtor_frames_total", "slicer_frames_total",
                          "inferencia_fatias_total", "reconstructor_frames_total",
                          "tracker_frames_total"]:
            if total_col in df.columns:
                linha[total_col] = int(df[total_col].iloc[-1]) if len(df) > 0 else 0

        linhas.append(linha)

    return pd.DataFrame(linhas)


def gerar_resumo_gpu(dfs_cenarios: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Gera DataFrame de resumo da GPU com tempos de inferência e tamanhos de batch.

    Args:
        dfs_cenarios: Dict de {nome_cenario: df_timeseries}.

    Returns:
        DataFrame formatado com o resumo da GPU por cenário.
    """
    linhas = []

    for nome, df in dfs_cenarios.items():
        stats = getattr(df, "attrs", {}).get("gpu_stats", {})
        if not stats:
            continue

        media_str = f"{stats.get('tempo_medio_ms', 0.0):.2f} (batch: {stats.get('tempo_medio_batch', 0)})"
        menor_str = f"{stats.get('menor_tempo_ms', 0.0):.2f} (batch: {stats.get('menor_tempo_batch', 0)})"
        maior_str = f"{stats.get('maior_tempo_ms', 0.0):.2f} (batch: {stats.get('maior_tempo_batch', 0)})"

        linhas.append({
            "cenario": nome,
            "gpu_modelo": stats.get("gpu_modelo", "N/A"),
            "Tempo medio inferencia (ms)": media_str,
            "Menor tempo inferencia (ms)": menor_str,
            "Maior tempo inferencia (ms)": maior_str,
        })

    return pd.DataFrame(linhas)

