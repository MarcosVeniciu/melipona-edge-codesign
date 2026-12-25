import pytest
import os
import sys
import tempfile
import cv2
import numpy as np
from unittest.mock import patch, MagicMock

from src.mota_eval.avaliar_mota_gpu import executar_teste_individual


def test_executar_teste_individual_com_contagem_e_roi():
    # Arrange
    with tempfile.TemporaryDirectory() as tmpdir:
        video_dir = os.path.join(tmpdir, "videos")
        os.makedirs(video_dir, exist_ok=True)
        video_path = os.path.join(video_dir, "teste_video.mp4")

        # Criar vídeo 1280x720 com 4 frames
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(video_path, fourcc, 30.0, (1280, 720))
        for _ in range(4):
            writer.write(np.zeros((720, 1280, 3), dtype=np.uint8))
        writer.release()

        tracker_yaml = os.path.join(tmpdir, "bytetrack_test.yaml")
        with open(tracker_yaml, "w") as f:
            f.write("tracker_name: bytetrack\n")

        output_dir = os.path.join(tmpdir, "output")
        telemetria = {
            "gpu_name": "Mock GPU",
            "gpu_vram_total_mb": 24000,
            "gpu_vram_peak_mb": 1200,
            "cpu_model": "Mock CPU",
            "cpu_cores": 16,
            "ram_total_gb": 64,
        }

        # Mock de inferência e tracking
        mock_deteccoes = {
            1: [], 2: [], 3: [], 4: []
        }
        mock_tracking = {
            1: [{"bbox": [50, 50, 70, 70], "track_id": 1, "conf": 0.9, "class_id": 0}],
            2: [{"bbox": [150, 150, 170, 170], "track_id": 1, "conf": 0.9, "class_id": 0}],
            3: [{"bbox": [250, 250, 270, 270], "track_id": 1, "conf": 0.9, "class_id": 0}],
            4: [{"bbox": [350, 350, 370, 370], "track_id": 1, "conf": 0.9, "class_id": 0}],  # centro (360, 360)
        }

        # Area original (baseada em 1280x720): (400, 300, 500, 400)
        # Com ROI (x0=100, y0=0), área ajustada fica: (300, 300, 400, 400) -> destino (360, 360) está DENTRO!
        # Origem (60, 60) está FORA -> Portanto: ENTRANDO!
        with patch("src.mota_eval.avaliar_mota_gpu.executar_inferencia_batch_gpu", return_value=(mock_deteccoes, 0.05)), \
             patch("src.mota_eval.avaliar_mota_gpu.executar_tracking_frame_a_frame", return_value=mock_tracking), \
             patch("src.mota_eval.avaliar_mota_gpu.avaliar_rastreamento_video", return_value={"TODAS": {"mota": 95.0}}):

            # Act
            linhas = executar_teste_individual(
                model_path="model.pt",
                tracker_config_path=tracker_yaml,
                test_dir=video_dir,
                output_dir_teste=output_dir,
                batch_size=32,
                tracker_fallback="bytetrack",
                save_video=True,
                device="cpu",
                telemetria=telemetria,
                area_entrada="400,300,500,400",
                roi="100,0",
                min_deslocamento=100.0,
            )

            # Assert
            assert len(linhas) > 0

            # Verifica se o relatório Markdown de contagem foi gerado
            md_path = os.path.join(output_dir, "contagem_fluxo_teste_video.md")
            assert os.path.exists(md_path)
            with open(md_path, "r", encoding="utf-8") as f:
                content = f.read()
                assert "Entrando na Colmeia" in content
                assert "| 🟢 **Entrando na Colmeia** | `1` | `100.0%` |" in content
                assert "#1" in content

            # Verifica se o vídeo anotado recortado foi salvo
            out_vid = os.path.join(output_dir, "tracked_teste_video.mp4")
            assert os.path.exists(out_vid)
            cap = cv2.VideoCapture(out_vid)
            assert cap.isOpened()
            assert int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) == 720
            assert int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) == 720
            cap.release()
