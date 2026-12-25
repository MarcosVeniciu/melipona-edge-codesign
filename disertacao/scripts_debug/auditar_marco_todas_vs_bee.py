#!/usr/bin/env python3
"""
Auditoria reproduzível: comparação TODAS vs. bee-only (e FPs de pollen)
nos ensaios de MOT de Março/2026 (120 FPS) e Dezembro/2025 (120 FPS).

Lê diretamente os CSVs primários de avaliação MOT (GPU FP32 e NPU INT8)
e gera um CSV consolidado lado a lado sem alterar os arquivos originais.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

MARCH_SOURCES = [
    (
        "RT-DETR-l (ROI-Base)",
        "GPU FP32",
        ROOT / "disertacao/testes_gpu/rtdetr_l/mota_eval/marco_120fps/resultados_mota_gpu_bytetrack_120FPS.csv",
    ),
    (
        "YOLO26-Custom (ROI-Adapt)",
        "GPU FP32",
        ROOT / "disertacao/testes_gpu/yolo26n_custom/mota_eval/marco_120fps/resultados_mota_gpu_bytetrack_120FPS.csv",
    ),
    (
        "YOLO26-Custom (ROI-Adapt)",
        "NPU INT8",
        ROOT / "disertacao/testes_raspberry/yolo26n_custom/mota_eval/marco_120fps/resultados_mota_hef_bytetrack_120FPS.csv",
    ),
    (
        "YOLO26n Standard (ROI-Adapt)",
        "GPU FP32",
        ROOT / "disertacao/testes_gpu/yolo26n_standard/mota_eval/marco_120fps/resultados_mota_gpu_bytetrack_120FPS.csv",
    ),
    (
        "YOLO26n Standard (ROI-Adapt)",
        "NPU INT8",
        ROOT / "disertacao/testes_raspberry/yolo26n_standard/mota_eval/marco_120fps/resultados_mota_hef_bytetrack_120FPS.csv",
    ),
]

OUTPUT_CSV = (
    ROOT
    / "disertacao/graficos_dissertacao/figuras_ingles/figuras5_6/resumo_marco_120fps_todas_vs_bee.csv"
)

FIELDNAMES = [
    "modelo",
    "plataforma",
    "horario",
    "mota_todas_pct",
    "mota_bee_pct",
    "delta_mota_bee_minus_todas_pp",
    "hota_todas_pct",
    "hota_bee_pct",
    "idf1_todas_pct",
    "idf1_bee_pct",
    "fp_todas",
    "fp_bee",
    "fp_pollen",
    "fn_todas",
    "fn_bee",
    "idsw",
    "gt_ids_bee",
    "gt_ids_pollen",
    "pred_ids_todas",
    "pred_ids_bee",
    "pred_ids_pollen",
    "fps_online",
]


def load_grouped_by_video(csv_path: Path) -> dict[str, dict[str, dict[str, str]]]:
    grouped: dict[str, dict[str, dict[str, str]]] = {}
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            horario = row["video_name"][:5].replace("h", ":")
            grouped.setdefault(horario, {})[row["classe"]] = row
    return grouped


def main() -> None:
    output_rows: list[dict[str, object]] = []

    for modelo, plataforma, csv_path in MARCH_SOURCES:
        grouped = load_grouped_by_video(csv_path)
        horarios = sorted(grouped.keys())

        model_window_rows: list[dict[str, object]] = []
        for horario in horarios:
            r_all = grouped[horario]["TODAS"]
            r_bee = grouped[horario]["bee"]
            r_pol = grouped[horario]["pollen"]

            mota_all = float(r_all["mota"])
            mota_bee = float(r_bee["mota"])
            hota_all = float(r_all["hota"])
            hota_bee = float(r_bee["hota"])
            idf1_all = float(r_all["idf1"])
            idf1_bee = float(r_bee["idf1"])

            fp_all = int(r_all["fp"])
            fp_bee = int(r_bee["fp"])
            fp_pol = int(r_pol["fp"])
            assert fp_all == fp_bee + fp_pol, f"FP mismatch em {modelo} {horario}"

            row_out = {
                "modelo": modelo,
                "plataforma": plataforma,
                "horario": horario,
                "mota_todas_pct": round(mota_all, 2),
                "mota_bee_pct": round(mota_bee, 2),
                "delta_mota_bee_minus_todas_pp": round(mota_bee - mota_all, 2),
                "hota_todas_pct": round(hota_all, 2),
                "hota_bee_pct": round(hota_bee, 2),
                "idf1_todas_pct": round(idf1_all, 2),
                "idf1_bee_pct": round(idf1_bee, 2),
                "fp_todas": fp_all,
                "fp_bee": fp_bee,
                "fp_pollen": fp_pol,
                "fn_todas": int(r_all["fn"]),
                "fn_bee": int(r_bee["fn"]),
                "idsw": int(r_all["idsw"]),
                "gt_ids_bee": int(r_bee["total_gt_ids"]),
                "gt_ids_pollen": int(r_pol["total_gt_ids"]),
                "pred_ids_todas": int(r_all["total_pred_ids"]),
                "pred_ids_bee": int(r_bee["total_pred_ids"]),
                "pred_ids_pollen": int(r_pol["total_pred_ids"]),
                "fps_online": round(float(r_all["fps_online_tracking"]), 2),
            }
            model_window_rows.append(row_out)
            output_rows.append(row_out)

        n = len(model_window_rows)
        mean_mota_all = sum(float(r["mota_todas_pct"]) for r in model_window_rows) / n
        mean_mota_bee = sum(float(r["mota_bee_pct"]) for r in model_window_rows) / n
        mean_hota_all = sum(float(r["hota_todas_pct"]) for r in model_window_rows) / n
        mean_hota_bee = sum(float(r["hota_bee_pct"]) for r in model_window_rows) / n
        mean_idf1_all = sum(float(r["idf1_todas_pct"]) for r in model_window_rows) / n
        mean_idf1_bee = sum(float(r["idf1_bee_pct"]) for r in model_window_rows) / n
        mean_fps = sum(float(r["fps_online"]) for r in model_window_rows) / n

        agg_row = {
            "modelo": modelo,
            "plataforma": plataforma,
            "horario": "AGREGADO (Mean/Sum)",
            "mota_todas_pct": round(mean_mota_all, 2),
            "mota_bee_pct": round(mean_mota_bee, 2),
            "delta_mota_bee_minus_todas_pp": round(mean_mota_bee - mean_mota_all, 2),
            "hota_todas_pct": round(mean_hota_all, 2),
            "hota_bee_pct": round(mean_hota_bee, 2),
            "idf1_todas_pct": round(mean_idf1_all, 2),
            "idf1_bee_pct": round(mean_idf1_bee, 2),
            "fp_todas": sum(int(r["fp_todas"]) for r in model_window_rows),
            "fp_bee": sum(int(r["fp_bee"]) for r in model_window_rows),
            "fp_pollen": sum(int(r["fp_pollen"]) for r in model_window_rows),
            "fn_todas": sum(int(r["fn_todas"]) for r in model_window_rows),
            "fn_bee": sum(int(r["fn_bee"]) for r in model_window_rows),
            "idsw": sum(int(r["idsw"]) for r in model_window_rows),
            "gt_ids_bee": sum(int(r["gt_ids_bee"]) for r in model_window_rows),
            "gt_ids_pollen": sum(int(r["gt_ids_pollen"]) for r in model_window_rows),
            "pred_ids_todas": sum(int(r["pred_ids_todas"]) for r in model_window_rows),
            "pred_ids_bee": sum(int(r["pred_ids_bee"]) for r in model_window_rows),
            "pred_ids_pollen": sum(int(r["pred_ids_pollen"]) for r in model_window_rows),
            "fps_online": round(mean_fps, 2),
        }
        output_rows.append(agg_row)

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(output_rows)

    print(f"CSV salvo em: {OUTPUT_CSV}\n")
    print(f"{'Modelo':<30} | {'Plat.':<8} | {'Horario':<19} | {'MOTA_all':>8} | {'MOTA_bee':>8} | {'Delta':>6} | {'FP_all':>6} | {'FP_bee':>6} | {'FP_pol':>6}")
    print("-" * 116)
    for r in output_rows:
        print(
            f"{str(r['modelo']):<30} | {str(r['plataforma']):<8} | {str(r['horario']):<19} | "
            f"{r['mota_todas_pct']:>8.2f} | {r['mota_bee_pct']:>8.2f} | {r['delta_mota_bee_minus_todas_pp']:>+6.2f} | "
            f"{r['fp_todas']:>6d} | {r['fp_bee']:>6d} | {r['fp_pollen']:>6d}"
        )


if __name__ == "__main__":
    main()
