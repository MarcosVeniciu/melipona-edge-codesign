import os
import sys
import pandas as pd


def exportar_csv_consolidado(linhas_resultados: list, output_csv_path: str):
    """
    Salva a lista de dicionários de resultados em CSV incluindo as colunas de hardware e batch.
    """
    if not linhas_resultados:
        print("❌ Nenhuma linha de resultado foi gerada! Abortando salvamento do CSV.")
        return

    df = pd.DataFrame(linhas_resultados)

    colunas_ordenadas = [
        "teste_nome", "model_name", "yaml_config_file", "batch_size", "imgsz", "imgsz_w", "imgsz_h",
        "mes", "fps", "video_name", "classe",
        "hota", "deta", "assa", "loca", "mota", "idf1", "motp", "fp", "fn", "idsw",
        "total_gt_ids", "total_pred_ids", "mt", "ml",
        "fps_gpu_ideal", "tempo_forward_gpu_sec",
        "tempo_tracking_sec", "fps_tracking",
        "tempo_online_npu_tracker_sec", "tempo_online_gpu_tracker_sec", "fps_online_tracking", "fps_pipelined_estimado",
        "tempo_total_segundos", "fps_end_to_end",
        "gpu_name", "gpu_vram_total_mb", "gpu_vram_peak_mb", "cpu_model", "cpu_cores", "ram_total_gb",
        "metodo_pos", "iou_thresh_manual", "min_conf_pre_tracking",
        "byte_track_thresh", "byte_match_thresh", "norfair_distance_threshold", "norfair_hit_counter_max",
        "tracker_name"
    ]

    # Incluir colunas faltantes de forma graciosa
    for col in colunas_ordenadas:
        if col not in df.columns:
            df[col] = None

    # Manter a ordem das colunas prioritárias e anexar quaisquer outras colunas extras
    cols_existentes = [c for c in colunas_ordenadas if c in df.columns]
    cols_extras = [c for c in df.columns if c not in colunas_ordenadas]
    df = df[cols_existentes + cols_extras]
    os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)
    df.to_csv(output_csv_path, index=False, encoding="utf-8-sig")
    print(f"📊 Relatório CSV exportado com sucesso em: {output_csv_path}")
