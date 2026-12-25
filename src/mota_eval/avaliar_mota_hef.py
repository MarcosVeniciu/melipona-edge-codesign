#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🍓 Script de Avaliação MOTA e Throughput de Inferência com Acelerador Hailo-8L NPU (.hef) na Raspberry Pi 5.

Funcionalidades:
- Leitura de vídeos (.mp4) ou diretórios de testes por taxa de FPS.
- Fatiamento SAHI via SlicedFrameDataset.
- Execução de inferência em Batch no Hailo-8L NPU com PADDING estático de lotes residuais.
- Recomposição de coordenadas globais e NMS por frame.
- Associação por Tracker (ByteTrack / Norfair / etc.) e salvamento de IDs únicos.
- Cálculo de métricas MOTA / MOT e estatísticas de tempo (FPS Ideal NPU vs FPS End-to-End).
- Renderização opcional de vídeo anotado (.mp4) via `--save-video`.
- Exportação de relatórios em CSV estruturados por <output_dir>/<tracker>/<FPS>/<timestamp>/.
"""

import os
import sys
import glob
import re
import time
from datetime import datetime
from typing import List, Dict, Tuple, Any
import numpy as np
import pandas as pd
import cv2

# Adiciona diretórios do projeto ao sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from src.mota_eval.src_mota.config import parse_args
from src.mota_eval.src_mota.telemetry import obter_telemetria_sistema
from src.mota_eval.src_mota.dataset import SlicedFrameDataset
from src.mota_eval.src_mota.tracking import aplicar_nms_frame, desenhar_e_salvar_video_anotado, executar_tracking_frame_a_frame
from src.mota_eval.src_mota.exporter import exportar_csv_consolidado
from src.mota_eval.src_mota.mot_evaluator import avaliar_rastreamento_video
from src.mota_eval.src_mota.bee_counter import BeeFlowCounter, parse_coordenadas, parse_ponto, ajustar_coordenadas_roi
from src.utils.eval_metrics_calculator import compute_metrics_coco
from src.utils.path_utils import resolver_caminho

# Suporte ao SDK Nativo Hailo
try:
    from hailo_platform import (HEF, VDevice, HailoStreamInterface, InferVStreams, 
                                ConfigureParams, InputVStreamParams, OutputVStreamParams, FormatType)
    HAILO_AVAILABLE = True
except ImportError:
    HAILO_AVAILABLE = False
    HEF = VDevice = HailoStreamInterface = InferVStreams = ConfigureParams = InputVStreamParams = OutputVStreamParams = FormatType = None


def _gerar_ancoras_hailo_mota(imgsz_w: int = 640, imgsz_h: int = 640, strides: list = None) -> Tuple[np.ndarray, np.ndarray]:
    """Gera matrizes de âncoras e strides para decodificação de redes YOLOv8/v11."""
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



def extrair_mes(test_dir: str) -> str:
    m = re.search(r"(janeiro|fevereiro|marco|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)", test_dir, re.IGNORECASE)
    return m.group(1).lower() if m else "desconhecido"


def carregar_yaml_config(tracker_config_path: str, tracker_name: str = None):
    import yaml
    tracker_config_path = resolver_caminho(tracker_config_path)
    if not os.path.exists(tracker_config_path):
        print(f"❌ Arquivo YAML não encontrado: {tracker_config_path}")
        sys.exit(1)

    with open(tracker_config_path, "r", encoding="utf-8") as f:
        content = yaml.safe_load(f)

    resolved_tracker = content.get("tracker_name", tracker_name or "bytetrack")
    config = content.get("tracker_config", content)
    config["_tracker_name"] = resolved_tracker
    return config, os.path.basename(tracker_config_path)


from src.mota_eval.src_mota.inference_hef import (
    HailoBatchRunner,
    executar_inferencia_batch_hef,
)


def carregar_bateria_yaml(yaml_path: str):
    import yaml
    yaml_path = resolver_caminho(yaml_path)
    if not os.path.exists(yaml_path):
        print(f"❌ Arquivo de bateria YAML não encontrado: {yaml_path}")
        sys.exit(1)
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def executar_teste_individual_hef(
    model_path: str,
    tracker_config_path: str,
    test_dir: str,
    output_dir_teste: str,
    batch_size: int,
    tracker_fallback: str,
    save_video: bool,
    device: str,
    telemetria: dict,
    nome_teste: str = None,
    usar_limpeza: bool = False,
    sahi_config: dict = None,
    area_entrada: str = None,
    roi: str = None,
    min_deslocamento: float = 30.0,
    metodo_estatico: str = "euclidiano",
    min_retidao: float = 0.25,
    min_raio_dispersao: float = 15.0,
    comparar_metodos: bool = False,
):

    model_path = resolver_caminho(model_path)
    tracker_config_path = resolver_caminho(tracker_config_path)
    test_dir = resolver_caminho(test_dir)

    if not os.path.exists(test_dir):
        print(f"❌ Erro: Diretório/arquivo de teste não encontrado: {test_dir}")
        return []

    config_params, yaml_file_basename = carregar_yaml_config(tracker_config_path, tracker_name=tracker_fallback)

    if sahi_config:
        for k, v in sahi_config.items():
            if v is not None:
                config_params[k] = v

    mes_str = extrair_mes(test_dir)
    match_fps = re.search(r"(\d+FPS)", tracker_config_path, re.IGNORECASE) or re.search(r"(\d+FPS)", test_dir, re.IGNORECASE)
    fps_str = match_fps.group(1).upper() if match_fps else "FPS_Desconhecido"

    video_files = []
    if os.path.isfile(test_dir) and test_dir.endswith(".mp4"):
        video_files = [test_dir]
    elif os.path.isdir(test_dir):
        subdiretorios_cenas = [
            os.path.join(test_dir, d)
            for d in os.listdir(test_dir)
            if os.path.isdir(os.path.join(test_dir, d))
        ]
        for sdir in subdiretorios_cenas:
            video_files.extend(glob.glob(os.path.join(sdir, "*.mp4")))

        if not video_files:
            video_files = glob.glob(os.path.join(test_dir, "*.mp4"))

    if not video_files:
        print(f"❌ Nenhum vídeo .mp4 encontrado no diretório: {test_dir}")
        return []

    os.makedirs(output_dir_teste, exist_ok=True)
    if tracker_config_path and os.path.exists(tracker_config_path):
        import shutil
        shutil.copy2(tracker_config_path, os.path.join(output_dir_teste, os.path.basename(tracker_config_path)))

    tracker_nome_final = config_params.get("_tracker_name", tracker_fallback)

    print("=" * 70)
    if nome_teste:
        print(f"🧪 Executando Teste HEF: {nome_teste}")
    print(f"📦 Modelo HEF: {model_path}")
    print(f"📋 YAML Tracker Config: {yaml_file_basename}")
    print(f"📁 Pasta de Saída: {output_dir_teste}")
    print(f"⚡ Batch Size: {batch_size}")
    print("=" * 70)

    slice_w = config_params.get("slice_width", config_params.get("imgsz_w", 1280))
    slice_h = config_params.get("slice_height", config_params.get("imgsz_h", 736))
    runner = HailoBatchRunner(model_path, imgsz_w=slice_w, imgsz_h=slice_h, batch_size=batch_size)
    linhas_csv_teste = []

    for video_path in video_files:
        video_name = os.path.basename(video_path)
        print(f"\n▶️ Processando Vídeo: {video_name}")
        t_start_video = time.perf_counter()

        dataset = SlicedFrameDataset(
            video_path=video_path,
            slice_height=config_params.get("slice_height", 640),
            slice_width=config_params.get("slice_width", 640),
            overlap_height_ratio=config_params.get("overlap_height_ratio", 0.2),
            overlap_width_ratio=config_params.get("overlap_width_ratio", 0.2),
            roi=roi,
        )

        deteccoes_por_frame, tempo_npu_sec = executar_inferencia_batch_hef(
            model_path_or_runner=runner,
            dataset=dataset,
            batch_size=batch_size,
            conf_thresh=config_params.get("min_conf_pre_tracking", 0.25),
        )

        total_slices = len(dataset)
        fps_gpu_ideal = round(total_slices / tempo_npu_sec, 2) if tempo_npu_sec > 0 else 0.0

        video_w = dataset.video_w if hasattr(dataset, "video_w") else 1280
        video_h = dataset.video_h if hasattr(dataset, "video_h") else 720
        fps_vid_val = dataset.fps if hasattr(dataset, "fps") else 30.0

        usar_limp_flag = usar_limpeza or config_params.get("usar_limpeza", False)
        t_track_start = time.perf_counter()
        resultados_tracker_dict = executar_tracking_frame_a_frame(
            deteccoes_por_frame=deteccoes_por_frame,
            tracker_name=tracker_nome_final,
            tracker_config=config_params,
            video_w=video_w,
            video_h=video_h,
            fps_video=fps_vid_val,
            usar_limpeza=usar_limp_flag,
        )
        t_track_end = time.perf_counter()
        tempo_tracking_sec = t_track_end - t_track_start
        t_end_video = t_track_end
        tempo_total_seg = t_end_video - t_start_video

        num_total_frames = len(deteccoes_por_frame)
        tempo_online_npu_tracker_sec = tempo_npu_sec + tempo_tracking_sec
        fps_tracking = round(num_total_frames / tempo_tracking_sec, 2) if tempo_tracking_sec > 0 else 0.0
        fps_online_tracking = round(num_total_frames / tempo_online_npu_tracker_sec, 2) if tempo_online_npu_tracker_sec > 0 else 0.0
        tempo_pipelined_estimado = max(tempo_npu_sec, tempo_tracking_sec)
        fps_pipelined_estimado = round(num_total_frames / tempo_pipelined_estimado, 2) if tempo_pipelined_estimado > 0 else 0.0
        fps_end_to_end = round(num_total_frames / tempo_total_seg, 2) if tempo_total_seg > 0 else 0.0

        print(f"⏱️ Telemetria de Pipeline ({video_name}):")
        print(f"   • NPU Hailo-8L: {tempo_npu_sec:.3f}s ({fps_gpu_ideal:.2f} FPS)")
        print(f"   • Tracker ({tracker_nome_final}): {tempo_tracking_sec:.3f}s ({fps_tracking:.2f} FPS)")
        print(f"   • Fluxo Online Real (NPU + Tracker): {tempo_online_npu_tracker_sec:.3f}s ({fps_online_tracking:.2f} FPS)")
        print(f"   • Fluxo Online Pipelined (Estimado): {tempo_pipelined_estimado:.3f}s ({fps_pipelined_estimado:.2f} FPS)")
        print(f"   • Benchmark Offline com I/O Disco MP4: {tempo_total_seg:.2f}s ({fps_end_to_end:.2f} FPS)")

        # Contagem de Fluxo de Abelhas (Entrada / Saída / Incerto)
        bee_stats = None
        counter = None
        comparativo_metodos_dict = None
        if area_entrada:
            counter = BeeFlowCounter(
                area_entrada=area_entrada,
                fps=fps_vid_val,
                roi=roi,
                min_deslocamento=min_deslocamento,
                metodo_estatico=metodo_estatico,
                min_retidao=min_retidao,
                min_raio_dispersao=min_raio_dispersao,
            )
            bee_stats = counter.processar(resultados_tracker_dict)
            if comparar_metodos:
                gt_path_temp = os.path.join(os.path.dirname(video_path), "gt", "gt.txt")
                gt_p = gt_path_temp if os.path.exists(gt_path_temp) else None
                comparativo_metodos_dict = counter.comparar_metodos(resultados_tracker_dict, gt_p)

        if save_video:
            out_video_path = os.path.join(output_dir_teste, f"annotated_{video_name}")
            gt_file = os.path.splitext(video_path)[0] + "_gt.txt"
            if not os.path.exists(gt_file):
                gt_file = os.path.join(os.path.dirname(video_path), "gt", "gt.txt")
            if not os.path.exists(gt_file):
                gt_file = None

            roi_tuple = parse_ponto(roi) if roi else None
            area_efetiva = bee_stats["area_entrada_efetiva"] if bee_stats else (
                ajustar_coordenadas_roi(parse_coordenadas(area_entrada), roi_tuple) if area_entrada else None
            )
            placar_acumulado = bee_stats["placar_acumulado_por_frame"] if bee_stats else None

            desenhar_e_salvar_video_anotado(
                video_path_orig=video_path,
                output_video_path=out_video_path,
                resultados_tracking_por_frame=resultados_tracker_dict,
                gt_path=gt_file,
                fps_video=fps_vid_val,
                prefix_pred="NPU",
                roi=roi_tuple,
                area_entrada=area_efetiva,
                placar_acumulado_por_frame=placar_acumulado,
            )

        gt_file = os.path.splitext(video_path)[0] + "_gt.txt"
        if not os.path.exists(gt_file):
            gt_file = os.path.join(os.path.dirname(video_path), "gt", "gt.txt")

        metricas_eval = avaliar_rastreamento_video(
            gt_path=gt_file,
            resultados_tracker_dict=resultados_tracker_dict,
            class_map={0: "bee", 1: "pollen"},
            roi=roi,
            max_truncation=float(config_params.get("max_truncation", 0.80)),
        )

        # Salvar Relatório de Contagem e Métricas MOT em Markdown
        if area_entrada and counter and bee_stats:
            base_vname = os.path.splitext(video_name)[0]
            md_path = os.path.join(output_dir_teste, f"contagem_fluxo_{base_vname}.md")
            stats_gt = counter.processar_ground_truth(gt_file) if gt_file and os.path.exists(gt_file) else None
            counter.salvar_relatorio_markdown(
                md_path,
                video_name,
                bee_stats,
                metricas_eval=metricas_eval,
                stats_gt=stats_gt,
                comparativo_metodos=comparativo_metodos_dict,
            )
            print(f"🐝 Relatório de Fluxo e Métricas MOT salvo em: {md_path}")
            print(f"   🟢 Entraram: {bee_stats['total_entrando']} | 🔵 Saíram: {bee_stats['total_saindo']} | 🟡 Incertos: {bee_stats['total_incerto']}")
            if stats_gt:
                print(f"   🎯 Ground Truth Real: 🟢 Entraram: {stats_gt['total_entrando']} | 🔵 Saíram: {stats_gt['total_saindo']} | 🟡 Incertos: {stats_gt['total_incerto']}")

        for nome_classe, metricas in metricas_eval.items():
            linha_res = {
                "teste_nome": nome_teste or "teste_individual",
                "model_name": os.path.basename(model_path),
                "yaml_config_file": yaml_file_basename,
                "batch_size": batch_size,
                "imgsz": f"{runner.imgsz_w}x{runner.imgsz_h}",
                "imgsz_w": runner.imgsz_w,
                "imgsz_h": runner.imgsz_h,
                "mes": mes_str,
                "fps": fps_str,
                "video_name": video_name,
                "classe": nome_classe,
                "fps_gpu_ideal": fps_gpu_ideal,
                "tempo_forward_gpu_sec": round(tempo_npu_sec, 4),
                "tempo_tracking_sec": round(tempo_tracking_sec, 4),
                "fps_tracking": fps_tracking,
                "tempo_online_npu_tracker_sec": round(tempo_online_npu_tracker_sec, 4),
                "fps_online_tracking": fps_online_tracking,
                "fps_pipelined_estimado": fps_pipelined_estimado,
                "fps_end_to_end": fps_end_to_end,
                "tempo_total_segundos": round(tempo_total_seg, 2),
                "tracker_name": tracker_nome_final,
                "cpu_model": telemetria.get("cpu_model", "Raspberry Pi 5"),
                "ram_total_gb": telemetria.get("ram_total_gb", 0),
            }
            linha_res.update(metricas)
            linhas_csv_teste.append(linha_res)

    out_csv = os.path.join(output_dir_teste, f"resultados_mota_hef_{tracker_nome_final}_{fps_str}.csv")
    exportar_csv_consolidado(linhas_csv_teste, out_csv)
    return linhas_csv_teste


def main():
    args = parse_args()

    print("=" * 70)
    print("🍓 Iniciando Avaliação MOTA (Hailo-8L NPU Mode na Raspberry Pi 5)")
    print("=" * 70)

    telemetria = obter_telemetria_sistema(args.device)
    print("💻 Hardware Detectado:")
    for k, v in telemetria.items():
        print(f"   • {k}: {v}")
    print("=" * 70)

    timestamp_str = datetime.now().strftime("%Y-%m-%d-H%HH%M")

    # MODO 1: BATERIA GRANULAR VIA YAML
    if args.bateria_yaml:
        bateria_cfg = carregar_bateria_yaml(args.bateria_yaml)
        output_dir_base = bateria_cfg.get("output_dir", args.output_dir)
        device_global = bateria_cfg.get("device", args.device)
        save_video_global = bateria_cfg.get("save_video", args.save_video)
        testes_list = bateria_cfg.get("testes", [])

        if not testes_list:
            print("❌ Nenhum teste configurado na lista 'testes' do YAML de bateria.")
            sys.exit(1)

        print(f"📋 Carregada bateria de testes com {len(testes_list)} cenário(s) para execução em NPU.")
        todas_linhas_bateria = []

        area_entrada_global = bateria_cfg.get("area_entrada", getattr(args, "area_entrada", None))
        roi_global = bateria_cfg.get("roi", getattr(args, "roi", None))
        min_desloc_global = bateria_cfg.get("min_deslocamento", getattr(args, "min_deslocamento", 30.0))

        diretorio_exato_global = bool(bateria_cfg.get("diretorio_exato", getattr(args, "diretorio_exato", False)))

        for idx, t_cfg in enumerate(testes_list, start=1):
            nome_teste = t_cfg.get("nome", f"teste_{idx}")
            m_path = t_cfg.get("model_path") or t_cfg.get("model-path")
            t_cfg_path = t_cfg.get("tracker_config") or t_cfg.get("tracker-config")
            t_dir = t_cfg.get("test_dir") or t_cfg.get("test-dir")
            b_size = t_cfg.get("batch", bateria_cfg.get("batch_size", args.batch))
            s_video = t_cfg.get("save_video", save_video_global)

            t_area_entrada = t_cfg.get("area_entrada") or t_cfg.get("area-entrada", area_entrada_global)
            t_roi = t_cfg.get("roi", roi_global)
            t_min_desloc = t_cfg.get("min_deslocamento", t_cfg.get("min-deslocamento", min_desloc_global))
            t_diretorio_exato = bool(t_cfg.get("diretorio_exato", diretorio_exato_global))

            t_metodo_estatico = t_cfg.get("metodo_estatico", bateria_cfg.get("metodo_estatico", getattr(args, "metodo_estatico", "euclidiano")))
            t_min_retidao = float(t_cfg.get("min_retidao", bateria_cfg.get("min_retidao", getattr(args, "min_retidao", 0.25))))
            t_min_raio_disp = float(t_cfg.get("min_raio_dispersao", bateria_cfg.get("min_raio_dispersao", getattr(args, "min_raio_dispersao", 15.0))))
            t_comp_metodos = bool(t_cfg.get("comparar_metodos", bateria_cfg.get("comparar_metodos", getattr(args, "comparar_metodos", False))))

            if t_diretorio_exato:
                pasta_teste_especifica = os.path.join(output_dir_base, nome_teste)
            else:
                pasta_teste_especifica = os.path.join(output_dir_base, timestamp_str, nome_teste)

            s_limpeza = t_cfg.get("usar_limpeza", bateria_cfg.get("usar_limpeza", getattr(args, "limpeza", False)))

            sahi_cfg = {
                "slice_height": t_cfg.get("slice_height", bateria_cfg.get("slice_height")),
                "slice_width": t_cfg.get("slice_width", bateria_cfg.get("slice_width")),
                "overlap_height_ratio": t_cfg.get("overlap_height_ratio", bateria_cfg.get("overlap_height_ratio")),
                "overlap_width_ratio": t_cfg.get("overlap_width_ratio", bateria_cfg.get("overlap_width_ratio")),
            }

            res_teste = executar_teste_individual_hef(
                model_path=m_path,
                tracker_config_path=t_cfg_path,
                test_dir=t_dir,
                output_dir_teste=pasta_teste_especifica,
                batch_size=b_size,
                tracker_fallback=args.tracker,
                save_video=s_video,
                device=device_global,
                telemetria=telemetria,
                nome_teste=nome_teste,
                usar_limpeza=s_limpeza,
                sahi_config=sahi_cfg,
                area_entrada=t_area_entrada,
                roi=t_roi,
                min_deslocamento=t_min_desloc,
                metodo_estatico=t_metodo_estatico,
                min_retidao=t_min_retidao,
                min_raio_dispersao=t_min_raio_disp,
                comparar_metodos=t_comp_metodos,
            )
            todas_linhas_bateria.extend(res_teste)

        if diretorio_exato_global:
            csv_consolidado_bateria = os.path.join(output_dir_base, "resultado_consolidado_bateria_hef.csv")
        else:
            csv_consolidado_bateria = os.path.join(output_dir_base, timestamp_str, "resultado_consolidado_bateria_hef.csv")
        exportar_csv_consolidado(todas_linhas_bateria, csv_consolidado_bateria)
        print("=" * 70)
        print(f"🎉 Bateria de Testes HEF Finalizada! Resumo consolidado em: {csv_consolidado_bateria}")
        print("=" * 70)

    # MODO 2: EXECUÇÃO INDIVIDUAL VIA ARGUMENTOS CLI
    else:
        if getattr(args, "diretorio_exato", False):
            pasta_teste_ind = args.output_dir
            nome_teste_ind = f"exec_individual_{args.tracker}"
        else:
            nome_teste_ind = f"exec_individual_{args.tracker}"
            pasta_teste_ind = os.path.join(args.output_dir, timestamp_str, nome_teste_ind)

        executar_teste_individual_hef(
            model_path=args.model_path,
            tracker_config_path=args.tracker_config,
            test_dir=args.test_dir,
            output_dir_teste=pasta_teste_ind,
            batch_size=args.batch,
            tracker_fallback=args.tracker,
            save_video=args.save_video,
            device=args.device,
            telemetria=telemetria,
            nome_teste=nome_teste_ind,
            usar_limpeza=getattr(args, "limpeza", False),
            area_entrada=getattr(args, "area_entrada", None),
            roi=getattr(args, "roi", None),
            min_deslocamento=getattr(args, "min_deslocamento", 30.0),
            metodo_estatico=getattr(args, "metodo_estatico", "euclidiano"),
            min_retidao=getattr(args, "min_retidao", 0.25),
            min_raio_dispersao=getattr(args, "min_raio_dispersao", 15.0),
            comparar_metodos=getattr(args, "comparar_metodos", False),
        )


    print("=" * 70)
    print("🎉 Avaliação MOTA HEF concluída com sucesso!")


if __name__ == "__main__":
    main()
