#!/usr/bin/env python3
"""
==============================================================================
BENCHMARK DE ESTRESSE E TELEMETRIA TÉRMICO-ENERGÉTICA NA NPU HAILO-8L
==============================================================================
Avalia o comportamento de estresse da NPU em diferentes tamanhos de lote
(1, 8, 16, 42, 60), medindo Throughput (FPS), Latência, Temperatura da NPU,
Temperatura da CPU (SoC), Potência (Watts) e Eficiência (Frames/Joule).
==============================================================================
"""

import os
import sys
import time
import argparse
import glob
from typing import List, Dict, Any, Optional, Tuple

import cv2
import numpy as np
import yaml

# Adiciona o diretório raiz ao path
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from src.inferencia.hailo_inference_pipeline import (
    HailoUnifiedPipeline, FrameMemoryQueue, HardwareTelemetry
)


def parse_args():
    parser = argparse.ArgumentParser(description="Benchmark de Estresse e Telemetria Hailo-8L")
    parser.add_argument("--model-path", type=str, default="disertacao/modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef",
                        help="Caminho do arquivo .hef do modelo")
    parser.add_argument("--batches", type=int, nargs="+", default=[1, 8, 16, 42, 60],
                        help="Lista de lotes para testar (ex: 1 8 16 42 60)")
    parser.add_argument("--frames-per-batch", type=int, default=300,
                        help="Número total de frames a processar em cada teste de lote (usado se duração não especificada)")
    parser.add_argument("--duracao-minutos", type=float, default=None,
                        help="Duração em minutos de cada ensaio de lote em loop contínuo (regime permanente)")
    parser.add_argument("--temperatura-seguranca", type=float, default=80.0,
                        help="Temperatura máxima de segurança em °C para corte imediato de emergência")
    parser.add_argument("--images-dir", type=str, default="Datasets/em_treino/valid/images",
                        help="Diretório de imagens reais para popular a fila na RAM (se ausente, usa sintéticas)")
    parser.add_argument("--output-dir", type=str, default="disertacao/testes_raspberry/stress_npu",
                        help="Diretório de saída para os relatórios CSV")
    parser.add_argument("--bateria-yaml", type=str, default=None,
                        help="Arquivo YAML contendo uma bateria de testes de estresse")
    return parser.parse_args()


def executar_teste_lote(
    pipeline: HailoUnifiedPipeline,
    queue: FrameMemoryQueue,
    batch_size: int,
    total_frames_target: int,
    output_dir: str,
    model_name: str,
    duracao_segundos: Optional[float] = None,
    temperatura_max_seguranca_c: float = 80.0
) -> Dict[str, Any]:
    """
    Executa o teste de estresse para um lote específico com telemetria ativa.
    Suporta loop contínuo por tempo (regime permanente) e corte térmico de segurança (Fail-Safe).
    """
    batches_data = list(queue.get_batches(batch_size))
    if not batches_data:
        raise ValueError("A fila de frames na memória está vazia!")

    # Warmup
    first_batch, _ = batches_data[0]
    _ = pipeline.infer_batch(first_batch)

    # Inicia Telemetria
    telemetry = HardwareTelemetry(sample_interval=0.1)
    telemetry.start()

    num_cached_batches = len(batches_data)
    iterations_target = max(1, total_frames_target // batch_size) if not duracao_segundos else 0

    corte_seguranca_acionado = False
    temp_corte = 0.0
    it = 0

    t0 = time.perf_counter()
    while True:
        b_idx = it % num_cached_batches
        b_array, _ = batches_data[b_idx]
        _ = pipeline.infer_batch(b_array)
        it += 1

        now = time.perf_counter()

        # Checagem de segurança térmica a cada 10 iterações (evita overhead de leitura de barramento)
        if it % 10 == 0:
            npu_t, soc_t = telemetry.get_latest_temperature()
            max_t = max(npu_t, soc_t)
            if max_t >= temperatura_max_seguranca_c:
                corte_seguranca_acionado = True
                temp_corte = max_t
                print(f"\n🚨 [CORTE DE SEGURANÇA TÉRMICA] NPU/SoC atingiu {temp_corte:.1f}°C (Limite: {temperatura_max_seguranca_c:.1f}°C)!")
                print(f"   Interrompendo ensaio imediatamente para proteger o silício Hailo-8L e Raspberry Pi 5.")
                break

        # Critério de parada: Duração temporal em segundos OU contagem de frames
        if duracao_segundos is not None and duracao_segundos > 0:
            if (now - t0) >= duracao_segundos:
                break
        else:
            if it >= iterations_target:
                break

    t1 = time.perf_counter()

    elapsed = t1 - t0
    stats = telemetry.stop()

    frames_processed = it * batch_size
    fps = frames_processed / elapsed if elapsed > 0 else 0.0
    lat_frame_ms = (elapsed / frames_processed) * 1000.0 if frames_processed > 0 else 0.0
    lat_batch_ms = (elapsed / it) * 1000.0 if it > 0 else 0.0

    avg_watts = stats.get("potencia_media_w", 0.0)
    total_joules = stats.get("energia_total_joules", 0.0)
    frames_per_joule = (frames_processed / total_joules) if total_joules > 0 else 0.0
    fps_per_watt = (fps / avg_watts) if avg_watts > 0 else 0.0

    # Salva série temporal do lote
    csv_timeseries = os.path.join(output_dir, f"telemetria_temporal_{model_name}_batch_{batch_size}.csv")
    telemetry.save_csv(csv_timeseries)

    return {
        "modelo": model_name,
        "batch_size": batch_size,
        "frames_processados": frames_processed,
        "tempo_total_s": round(elapsed, 3),
        "fps": round(fps, 2),
        "latencia_frame_ms": round(lat_frame_ms, 2),
        "latencia_batch_ms": round(lat_batch_ms, 2),
        "npu_temp_inicial_c": round(stats.get("npu_temp_inicial_c", 0.0), 1),
        "npu_temp_min_c": round(stats.get("npu_temp_min_c", 0.0), 1),
        "npu_temp_max_c": round(stats.get("npu_temp_max_c", 0.0), 1),
        "npu_temp_media_c": round(stats.get("npu_temp_media_c", 0.0), 1),
        "npu_delta_temp_c": round(stats.get("npu_delta_temp_c", 0.0), 1),
        "soc_temp_inicial_c": round(stats.get("soc_temp_inicial_c", 0.0), 1),
        "soc_temp_min_c": round(stats.get("soc_temp_min_c", 0.0), 1),
        "soc_temp_max_c": round(stats.get("soc_temp_max_c", 0.0), 1),
        "soc_temp_media_c": round(stats.get("soc_temp_media_c", 0.0), 1),
        "soc_delta_temp_c": round(stats.get("soc_delta_temp_c", 0.0), 1),
        "potencia_media_w": round(avg_watts, 2),
        "potencia_pico_w": round(stats.get("potencia_pico_w", 0.0), 2),
        "energia_total_j": round(total_joules, 2),
        "frames_por_joule": round(frames_per_joule, 2),
        "fps_por_watt": round(fps_per_watt, 2),
        "corte_seguranca": corte_seguranca_acionado,
        "temp_corte_c": round(temp_corte, 1)
    }



def ler_temperatura_sistema() -> Tuple[float, float]:
    """Retorna (temp_npu, temp_soc) em graus Celsius."""
    temp_npu = 0.0
    temp_soc = 0.0
    try:
        from hailo_platform import Device
        dev_ids = Device.scan()
        if dev_ids:
            with Device(dev_ids[0]) as dev:
                temp_info = dev.control.get_chip_temperature()
                temp_npu = max(float(temp_info.ts0_temperature), float(temp_info.ts1_temperature))
    except Exception:
        pass

    try:
        import subprocess
        out = subprocess.check_output(["vcgencmd", "measure_temp"], timeout=1).decode()
        temp_soc = float(out.replace("temp=", "").replace("'C", "").strip())
    except Exception:
        try:
            with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
                temp_soc = float(f.read().strip()) / 1000.0
        except Exception:
            temp_soc = 0.0

    return temp_npu, temp_soc


def aguardar_resfriamento_npu(protocolo: Optional[Dict[str, Any]]):
    """
    Aguarda a NPU e SoC resfriarem até atingir a temperatura base alvo ou até o tempo limite.
    Permite repouso fidedigno para que cada ensaio parta do mesmo estado térmico estacionário.
    """
    if not protocolo or not protocolo.get("habilitado", False):
        return

    tempo_espera_min = float(protocolo.get("tempo_espera_minutos", 60))
    temp_alvo = float(protocolo.get("temperatura_base_alvo_c", 45.0))
    intervalo_check = int(protocolo.get("intervalo_checagem_segundos", 30))

    print("\n" + "=" * 80)
    print("❄️  PROTOCOLO CIENTÍFICO DE RESFRIAMENTO ATIVO (COOLDOWN)")
    print(f"    Meta Térmica: NPU <= {temp_alvo:.1f}°C")
    print(f"    Tempo Máximo de Repouso: {tempo_espera_min:.0f} minutos ({tempo_espera_min * 60:.0f} s)")
    print(f"    Intervalo de Amostragem Térmica: {intervalo_check} s")
    print("=" * 80)

    tempo_max_s = tempo_espera_min * 60.0
    t_start = time.time()

    while True:
        elapsed_s = time.time() - t_start
        minutos_passados = elapsed_s / 60.0
        npu_t, soc_t = ler_temperatura_sistema()
        ref_temp = npu_t if npu_t > 0.0 else soc_t

        print(
            f"   ⏳ [Repouso] {minutos_passados:5.1f}/{tempo_espera_min:5.1f} min | "
            f"NPU: {npu_t:4.1f}°C | SoC: {soc_t:4.1f}°C | Meta: <= {temp_alvo:4.1f}°C"
        )

        if ref_temp > 0.0 and ref_temp <= temp_alvo and elapsed_s >= 60.0:
            print(f"   ✅ Temperatura base atingida ({ref_temp:.1f}°C <= {temp_alvo:.1f}°C)! Estabilização concluída.")
            break

        if elapsed_s >= tempo_max_s:
            print(f"   ⏱️ Tempo limite de repouso ({tempo_espera_min:.0f} min) esgotado. Retomando ensaio.")
            break

        tempo_restante = tempo_max_s - elapsed_s
        sono = min(intervalo_check, max(1.0, tempo_restante))
        time.sleep(sono)
    print("=" * 80 + "\n")


def executar_benchmark_modelo(
    model_path: str,
    batches: List[int],
    frames_per_batch: int,
    images_dir: str,
    output_dir: str,
    protocolo_resfriamento: Optional[Dict[str, Any]] = None,
    duracao_minutos: Optional[float] = None,
    temperatura_seguranca_c: float = 80.0
):
    model_name = os.path.splitext(os.path.basename(model_path))[0]
    os.makedirs(output_dir, exist_ok=True)

    duracao_segundos = (duracao_minutos * 60.0) if duracao_minutos else None

    print("\n" + "=" * 80)
    print(f"🔥 INICIANDO BENCHMARK DE ESTRESSE NPU: {model_name}")
    print(f"📦 Arquivo: {model_path}")
    print(f"⚡ Lotes Avaliados: {batches}")
    if duracao_minutos:
        print(f"⏱️ Duração por Lote: {duracao_minutos:.1f} minutos ({duracao_segundos:.0f} s) em loop contínuo")
    else:
        print(f"🎯 Frames por Lote: {frames_per_batch}")
    print(f"🛡️ Temperatura de Segurança: {temperatura_seguranca_c:.1f}°C (Corte de Proteção de Hardware)")
    if protocolo_resfriamento and protocolo_resfriamento.get("habilitado", False):
        print(f"❄️ Protocolo de Resfriamento Ativo: até {protocolo_resfriamento.get('tempo_espera_minutos', 60)} min repouso / Meta {protocolo_resfriamento.get('temperatura_base_alvo_c', 45.0)}°C")
    print("=" * 80)

    # 1. Carrega fila na memória RAM (pre-resizing e formato contíguo uint8)
    print("\n-> [Passo 1/3] Construindo Fila de Frames em Memória RAM (RGB uint8 contíguo)...")
    queue = FrameMemoryQueue(target_w=736, target_h=736)
    img_files = []
    if os.path.isdir(images_dir):
        img_files = glob.glob(os.path.join(images_dir, "*.jpg")) + glob.glob(os.path.join(images_dir, "*.png"))

    if img_files:
        print(f"   Carregando até 120 imagens reais de {images_dir}...")
        queue.load_from_paths(img_files, max_images=120)
    else:
        print("   Aviso: Imagens não encontradas. Gerando 120 frames sintéticos contíguos na RAM...")
        for _ in range(120):
            dummy = np.random.randint(0, 255, (736, 736, 3), dtype=np.uint8)
            queue.add_image(dummy)

    print(f"   ✅ Fila montada com sucesso: {len(queue)} frames na RAM.")

    # 2. Inicializa Pipeline Unificado Hailo
    print("\n-> [Passo 2/3] Configurando NPU Hailo-8L e VStreams PCIe Gen 3.0...")
    resultados: List[Dict[str, Any]] = []

    with HailoUnifiedPipeline(model_path) as pipeline:
        if not pipeline.is_hailo:
            print("❌ Erro: NPU Hailo não disponível ou falha na inicialização do HEF.")
            return

        print("\n-> [Passo 3/3] Executando Matriz de Estresse por Lote...")
        for idx, b in enumerate(batches):
            if idx > 0 and protocolo_resfriamento and protocolo_resfriamento.get("habilitado", False):
                aguardar_resfriamento_npu(protocolo_resfriamento)

            alvo_txt = f"{duracao_minutos} min loop" if duracao_minutos else f"{frames_per_batch} frames"
            print(f"   ▶️ Testando Lote {b:2d} ({alvo_txt})...", end="", flush=True)
            res = executar_teste_lote(
                pipeline=pipeline,
                queue=queue,
                batch_size=b,
                total_frames_target=frames_per_batch,
                output_dir=output_dir,
                model_name=model_name,
                duracao_segundos=duracao_segundos,
                temperatura_max_seguranca_c=temperatura_seguranca_c
            )
            resultados.append(res)
            status_txt = "🚨 CORTE" if res["corte_seguranca"] else "Concluído"
            print(f" {status_txt}! FPS: {res['fps']:6.2f} | NPU: {res['npu_temp_max_c']}°C | Potência: {res['potencia_media_w']}W")

            # Se houve corte térmico, força resfriamento imediato antes de prosseguir
            if res["corte_seguranca"] and protocolo_resfriamento and protocolo_resfriamento.get("habilitado", False):
                print(f"   ⚠️ Corte térmico acionado. Aguardando resfriamento preventivo antes do próximo lote...")
                aguardar_resfriamento_npu(protocolo_resfriamento)

    # 3. Exibe Tabela de Resultados
    print("\n" + "=" * 105)
    print(f"📊 RESULTADOS CONSOLIDADOS DO ESTRESSE: {model_name}")
    print("=" * 105)
    header = f"{'Batch':<6} | {'FPS':<8} | {'Lat/Frame':<10} | {'Temp NPU':<10} | {'Temp SoC':<10} | {'Potência':<10} | {'Frames/J':<9} | {'FPS/W':<7} | {'Status'}"
    print(header)
    print("-" * 105)
    for r in resultados:
        status_info = f"🚨 CORTE ({r['temp_corte_c']}°C)" if r["corte_seguranca"] else "✅ OK"
        line = (
            f"{r['batch_size']:<6} | "
            f"{r['fps']:<8.2f} | "
            f"{r['latencia_frame_ms']:<7.2f} ms | "
            f"{r['npu_temp_max_c']:<7.1f} °C | "
            f"{r['soc_temp_max_c']:<7.1f} °C | "
            f"{r['potencia_media_w']:<7.2f} W | "
            f"{r['frames_por_joule']:<9.2f} | "
            f"{r['fps_por_watt']:<7.2f} | "
            f"{status_info}"
        )
        print(line)
    print("=" * 105)

    # 4. Salva CSV Consolidado
    csv_summary = os.path.join(output_dir, f"metricas_stress_{model_name}.csv")
    import csv
    with open(csv_summary, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(resultados[0].keys()))
        writer.writeheader()
        writer.writerows(resultados)
    print(f"💾 Relatório consolidado salvo em: {csv_summary}\n")


def main():
    args = parse_args()
    if args.bateria_yaml:
        with open(args.bateria_yaml, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        output_base = cfg.get("output_dir", args.output_dir)
        batches = cfg.get("batches", args.batches)
        frames_target = cfg.get("frames_per_batch", args.frames_per_batch)
        duracao_minutos = cfg.get("duracao_teste_minutos", args.duracao_minutos)
        temperatura_seguranca_c = float(cfg.get("temperatura_seguranca_c", args.temperatura_seguranca))
        images_dir = cfg.get("images_dir", args.images_dir)
        protocolo_resfriamento = cfg.get("protocolo_resfriamento", None)

        for item in cfg.get("modelos", []):
            m_path = item["model_path"]
            m_batches = item.get("batches", batches)
            executar_benchmark_modelo(
                model_path=m_path,
                batches=m_batches,
                frames_per_batch=frames_target,
                images_dir=images_dir,
                output_dir=output_base,
                protocolo_resfriamento=protocolo_resfriamento,
                duracao_minutos=duracao_minutos,
                temperatura_seguranca_c=temperatura_seguranca_c
            )
    else:
        executar_benchmark_modelo(
            model_path=args.model_path,
            batches=args.batches,
            frames_per_batch=args.frames_per_batch,
            images_dir=args.images_dir,
            output_dir=args.output_dir,
            duracao_minutos=args.duracao_minutos,
            temperatura_seguranca_c=args.temperatura_seguranca
        )


if __name__ == "__main__":
    main()
