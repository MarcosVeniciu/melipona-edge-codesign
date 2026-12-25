#!/usr/bin/env python3
import os
import sys
import glob
import re
import time
from datetime import datetime

# Adiciona o diretório do projeto e do script ao sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src_mota.config import parse_args
from src_mota.telemetry import obter_telemetria_sistema
from src_mota.dataset import SlicedFrameDataset
from src_mota.inference import executar_inferencia_batch_gpu
from src_mota.tracking import aplicar_nms_frame, desenhar_e_salvar_video_anotado, executar_tracking_frame_a_frame
from src_mota.exporter import exportar_csv_consolidado
from src_mota.mot_evaluator import avaliar_rastreamento_video
from src_mota.bee_counter import BeeFlowCounter, parse_coordenadas, parse_ponto, ajustar_coordenadas_roi
from src.utils.path_utils import resolver_caminho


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


def carregar_bateria_yaml(yaml_path: str):
    import yaml
    yaml_path = resolver_caminho(yaml_path)
    if not os.path.exists(yaml_path):
        print(f"❌ Arquivo de bateria YAML não encontrado: {yaml_path}")
        sys.exit(1)
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def executar_teste_individual(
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

    # Garante que roi seja estritamente None caso omitido, vazio ou 'none'/'null'
    if roi is not None and isinstance(roi, str) and roi.strip().lower() in ("none", "null", ""):
        roi = None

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
    tracker_nome_final = config_params.get("_tracker_name", tracker_fallback)

    print("=" * 70)
    if nome_teste:
        print(f"🧪 Executando Teste: {nome_teste}")
    print(f"📦 Modelo: {model_path}")
    print(f"📋 YAML Tracker Config: {yaml_file_basename}")
    print(f"📁 Pasta de Saída: {output_dir_teste}")
    print(f"⚡ Batch Size: {batch_size}")
    print("=" * 70)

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

        deteccoes_por_frame, tempo_gpu_sec = executar_inferencia_batch_gpu(
            model_path=model_path,
            dataset=dataset,
            batch_size=batch_size,
            conf_thresh=config_params.get("min_conf_pre_tracking", 0.25),
            device_str=device,
        )

        total_slices = len(dataset)
        fps_gpu_ideal = round(total_slices / tempo_gpu_sec, 2) if tempo_gpu_sec > 0 else 0.0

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

        num_video_frames = getattr(dataset, "num_video_frames", len(deteccoes_por_frame))
        tempo_online_gpu_tracker_sec = tempo_gpu_sec + tempo_tracking_sec
        fps_tracking = round(num_video_frames / tempo_tracking_sec, 2) if tempo_tracking_sec > 0 else 0.0
        fps_online_tracking = round(num_video_frames / tempo_online_gpu_tracker_sec, 2) if tempo_online_gpu_tracker_sec > 0 else 0.0
        tempo_pipelined_estimado = max(tempo_gpu_sec, tempo_tracking_sec)
        fps_pipelined_estimado = round(num_video_frames / tempo_pipelined_estimado, 2) if tempo_pipelined_estimado > 0 else 0.0
        fps_end_to_end = round(num_video_frames / tempo_total_seg, 2) if tempo_total_seg > 0 else 0.0

        print(f"⏱️ Telemetria de Pipeline ({video_name}):")
        print(f"   • GPU Forward Pass: {tempo_gpu_sec:.3f}s ({fps_gpu_ideal:.2f} FPS)")
        print(f"   • Tracker ({tracker_nome_final}): {tempo_tracking_sec:.3f}s ({fps_tracking:.2f} FPS)")
        print(f"   • Fluxo Online Real (GPU + Tracker): {tempo_online_gpu_tracker_sec:.3f}s ({fps_online_tracking:.2f} FPS)")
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
            out_vid_name = f"tracked_{video_name}"
            out_vid_path = os.path.join(output_dir_teste, out_vid_name)
            gt_path_potencial = os.path.join(os.path.dirname(video_path), "gt", "gt.txt")
            gt_path = gt_path_potencial if os.path.exists(gt_path_potencial) else None

            roi_tuple = parse_ponto(roi) if roi else None
            area_efetiva = bee_stats["area_entrada_efetiva"] if bee_stats else (
                ajustar_coordenadas_roi(parse_coordenadas(area_entrada), roi_tuple) if area_entrada else None
            )
            placar_acumulado = bee_stats["placar_acumulado_por_frame"] if bee_stats else None

            desenhar_e_salvar_video_anotado(
                video_path_orig=video_path,
                output_video_path=out_vid_path,
                resultados_tracking_por_frame=resultados_tracker_dict,
                gt_path=gt_path,
                fps_video=fps_vid_val,
                prefix_pred="GPU",
                roi=roi_tuple,
                area_entrada=area_efetiva,
                placar_acumulado_por_frame=placar_acumulado,
            )

        gt_path_potencial = os.path.join(os.path.dirname(video_path), "gt", "gt.txt")
        gt_path = gt_path_potencial if os.path.exists(gt_path_potencial) else os.path.splitext(video_path)[0] + "_gt.txt"

        metricas_eval = avaliar_rastreamento_video(
            gt_path=gt_path,
            resultados_tracker_dict=resultados_tracker_dict,
            class_map={0: "bee", 1: "pollen"},
            roi=roi,
        )

        # Salvar Relatório de Contagem e Métricas MOT em Markdown
        if area_entrada and counter and bee_stats:
            base_vname = os.path.splitext(video_name)[0]
            md_path = os.path.join(output_dir_teste, f"contagem_fluxo_{base_vname}.md")
            stats_gt = counter.processar_ground_truth(gt_path) if os.path.exists(gt_path) else None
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

        slice_w = config_params.get("slice_width", config_params.get("imgsz_w", 1280))
        slice_h = config_params.get("slice_height", config_params.get("imgsz_h", 736))

        for nome_classe, metricas in metricas_eval.items():
            linha_res = {
                "teste_nome": nome_teste or "teste_individual",
                "model_name": os.path.basename(model_path),
                "yaml_config_file": yaml_file_basename,
                "batch_size": batch_size,
                "imgsz": f"{slice_w}x{slice_h}",
                "imgsz_w": slice_w,
                "imgsz_h": slice_h,
                "mes": mes_str,
                "fps": fps_str,
                "video_name": video_name,
                "classe": nome_classe,
                "fps_gpu_ideal": fps_gpu_ideal,
                "tempo_forward_gpu_sec": round(tempo_gpu_sec, 4),
                "tempo_tracking_sec": round(tempo_tracking_sec, 4),
                "fps_tracking": fps_tracking,
                "tempo_online_npu_tracker_sec": round(tempo_online_gpu_tracker_sec, 4),
                "tempo_online_gpu_tracker_sec": round(tempo_online_gpu_tracker_sec, 4),
                "fps_online_tracking": fps_online_tracking,
                "fps_pipelined_estimado": fps_pipelined_estimado,
                "fps_end_to_end": fps_end_to_end,
                "tempo_total_segundos": round(tempo_total_seg, 2),
                "gpu_name": telemetria["gpu_name"],
                "gpu_vram_total_mb": telemetria["gpu_vram_total_mb"],
                "gpu_vram_peak_mb": telemetria["gpu_vram_peak_mb"],
                "cpu_model": telemetria["cpu_model"],
                "cpu_cores": telemetria["cpu_cores"],
                "ram_total_gb": telemetria["ram_total_gb"],
                "tracker_name": tracker_nome_final,
            }
            linha_res.update(metricas)
            linhas_csv_teste.append(linha_res)

    output_csv = os.path.join(output_dir_teste, f"resultados_mota_gpu_{tracker_nome_final}_{fps_str}.csv")
    exportar_csv_consolidado(linhas_csv_teste, output_csv)
    return linhas_csv_teste


def main():
    args = parse_args()

    print("=" * 70)
    print("🚀 Iniciando Avaliação MOTA (GPU NVIDIA Mode)")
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

        print(f"📋 Carregada bateria de testes com {len(testes_list)} cenário(s) para execução.")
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
            s_limpeza = t_cfg.get("usar_limpeza", bateria_cfg.get("usar_limpeza", getattr(args, "limpeza", False)))
            t_area_entrada = t_cfg.get("area_entrada") or t_cfg.get("area-entrada", area_entrada_global)

            t_roi = t_cfg.get("roi") if "roi" in t_cfg else roi_global
            if t_roi is not None and isinstance(t_roi, str) and t_roi.strip().lower() in ("none", "null", ""):
                t_roi = None
            t_min_desloc = t_cfg.get("min_deslocamento", t_cfg.get("min-deslocamento", min_desloc_global))
            t_diretorio_exato = bool(t_cfg.get("diretorio_exato", diretorio_exato_global))

            t_metodo_estatico = t_cfg.get("metodo_estatico", bateria_cfg.get("metodo_estatico", getattr(args, "metodo_estatico", "euclidiano")))
            t_min_retidao = float(t_cfg.get("min_retidao", bateria_cfg.get("min_retidao", getattr(args, "min_retidao", 0.25))))
            t_min_raio_disp = float(t_cfg.get("min_raio_dispersao", bateria_cfg.get("min_raio_dispersao", getattr(args, "min_raio_dispersao", 15.0))))
            t_comp_metodos = bool(t_cfg.get("comparar_metodos", bateria_cfg.get("comparar_metodos", getattr(args, "comparar_metodos", False))))

            # Estrutura de diretório: com ou sem subpasta temporal de timestamp
            if t_diretorio_exato:
                pasta_teste_especifica = os.path.join(output_dir_base, nome_teste)
            else:
                pasta_teste_especifica = os.path.join(output_dir_base, timestamp_str, nome_teste)

            sahi_cfg = {
                "slice_height": t_cfg.get("slice_height", bateria_cfg.get("slice_height")),
                "slice_width": t_cfg.get("slice_width", bateria_cfg.get("slice_width")),
                "overlap_height_ratio": t_cfg.get("overlap_height_ratio", bateria_cfg.get("overlap_height_ratio")),
                "overlap_width_ratio": t_cfg.get("overlap_width_ratio", bateria_cfg.get("overlap_width_ratio")),
            }

            res_teste = executar_teste_individual(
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
            csv_consolidado_bateria = os.path.join(output_dir_base, "resultado_consolidado_bateria.csv")
        else:
            csv_consolidado_bateria = os.path.join(output_dir_base, timestamp_str, "resultado_consolidado_bateria.csv")
        exportar_csv_consolidado(todas_linhas_bateria, csv_consolidado_bateria)
        print("=" * 70)
        print(f"🎉 Bateria de Testes Finalizada! Resumo consolidado em: {csv_consolidado_bateria}")
        print("=" * 70)

    # MODO 2: EXECUÇÃO INDIVIDUAL VIA ARGUMENTOS CLI
    else:
        if getattr(args, "diretorio_exato", False):
            pasta_teste_ind = args.output_dir
            nome_teste_ind = f"exec_individual_{args.tracker}"
        else:
            nome_teste_ind = f"exec_individual_{args.tracker}"
            pasta_teste_ind = os.path.join(args.output_dir, timestamp_str, nome_teste_ind)

        executar_teste_individual(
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



if __name__ == "__main__":
    main()
