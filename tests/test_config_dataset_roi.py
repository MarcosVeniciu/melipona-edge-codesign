import pytest
import os
import sys
import numpy as np
import cv2
import tempfile

from src.mota_eval.src_mota.config import parse_args
from src.mota_eval.src_mota.dataset import SlicedFrameDataset
from src.mota_eval.src_mota.bee_counter import parse_coordenadas, parse_ponto, ajustar_coordenadas_roi


def test_config_parse_args_com_novas_flags(monkeypatch):
    # Arrange
    test_args = [
        "prog",
        "--model-path", "modelo.pt",
        "--tracker-config", "tracker.yaml",
        "--test-dir", "test_video.mp4",
        "--area-entrada", "100,200,300,400",
        "--roi", "280,0",
        "--min-deslocamento", "120.5"
    ]
    monkeypatch.setattr(sys, "argv", test_args)

    # Act
    args = parse_args()

    # Assert
    assert args.area_entrada == "100,200,300,400"
    assert args.roi == "280,0"
    assert args.min_deslocamento == 120.5


def test_config_parse_args_default_min_deslocamento(monkeypatch):
    # Arrange
    test_args = [
        "prog",
        "--model-path", "modelo.pt",
        "--tracker-config", "tracker.yaml",
        "--test-dir", "test_video.mp4",
    ]
    monkeypatch.setattr(sys, "argv", test_args)

    # Act
    args = parse_args()

    # Assert
    assert args.min_deslocamento == 30.0


def test_sliced_frame_dataset_com_roi():
    # Arrange: Criar um vídeo sintético de 1280x720 com 5 frames
    with tempfile.TemporaryDirectory() as tmpdir:
        video_path = os.path.join(tmpdir, "video_1280x720.mp4")
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(video_path, fourcc, 30.0, (1280, 720))
        for _ in range(5):
            img = np.zeros((720, 1280, 3), dtype=np.uint8)
            # Desenha uma marca específica na região do ROI (x=300..400, y=100..200)
            img[100:200, 300:400] = 255
            writer.write(img)
        writer.release()

        # Act: Instanciar dataset COM recorte ROI (x0=280, y0=0) -> saída deve ser 720x720
        dataset_roi = SlicedFrameDataset(
            video_path=video_path,
            slice_height=640,
            slice_width=640,
            overlap_height_ratio=0.2,
            overlap_width_ratio=0.2,
            roi="280,0",
        )

        # Assert
        assert dataset_roi.video_w == 720
        assert dataset_roi.video_h == 720
        assert dataset_roi.roi == (280, 0)

        # Verifica se o fatiamento gerou fatias e se o primeiro item é retornável
        assert len(dataset_roi) > 0
        item = dataset_roi[0]
        slice_tensor = item["image"]
        assert slice_tensor.shape[0] == 3  # canais RGB
        assert item["frame_id"] == 1


def test_desenhar_e_salvar_video_anotado_com_roi_e_fluxo():
    from src.mota_eval.src_mota.tracking import desenhar_e_salvar_video_anotado

    with tempfile.TemporaryDirectory() as tmpdir:
        input_vid = os.path.join(tmpdir, "in_1280x720.mp4")
        out_vid = os.path.join(tmpdir, "out_720x720.mp4")

        # Gerar vídeo 1280x720 com 3 frames
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(input_vid, fourcc, 30.0, (1280, 720))
        for _ in range(3):
            writer.write(np.zeros((720, 1280, 3), dtype=np.uint8))
        writer.release()

        tracks_dict = {
            1: [{"bbox": [50, 50, 80, 80], "track_id": 1, "class_id": 0, "conf": 0.9}],
            2: [{"bbox": [100, 100, 130, 130], "track_id": 1, "class_id": 0, "conf": 0.9}],
            3: [{"bbox": [150, 150, 180, 180], "track_id": 1, "class_id": 0, "conf": 0.9}],
        }
        placar_dict = {
            1: {"entrando": 0, "saindo": 0, "incerto": 0},
            2: {"entrando": 1, "saindo": 0, "incerto": 0},
            3: {"entrando": 1, "saindo": 1, "incerto": 0},
        }

        # Act
        desenhar_e_salvar_video_anotado(
            video_path_orig=input_vid,
            output_video_path=out_vid,
            resultados_tracking_por_frame=tracks_dict,
            fps_video=30.0,
            roi=(100, 0),
            area_entrada=(150, 150, 300, 300),
            placar_acumulado_por_frame=placar_dict,
        )

        # Assert
        assert os.path.exists(out_vid)
        cap = cv2.VideoCapture(out_vid)
        assert cap.isOpened()
        assert int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) == 720
        assert int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) == 720
        cap.release()


def test_desenhar_video_anotado_trajetoria_e_rastro_perdido():
    # Arrange
    from src.mota_eval.src_mota.tracking import desenhar_e_salvar_video_anotado

    with tempfile.TemporaryDirectory() as tmpdir:
        input_vid = os.path.join(tmpdir, "in_trajetoria.mp4")
        out_vid = os.path.join(tmpdir, "out_trajetoria.mp4")

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(input_vid, fourcc, 30.0, (1280, 720))
        for _ in range(5):
            writer.write(np.zeros((720, 1280, 3), dtype=np.uint8))
        writer.release()

        # Track 1 está ativo nos frames 1 e 2, mas desaparece (perdido) nos frames 3, 4, 5
        tracks_dict = {
            1: [{"bbox": [50, 50, 80, 80], "track_id": 1, "class_id": 0, "conf": 0.9}],
            2: [{"bbox": [100, 100, 130, 130], "track_id": 1, "class_id": 0, "conf": 0.9}],
            3: [], # Track 1 perdido neste frame
            4: [], # Track 1 persiste marcador de perdido
            5: [], # Track 1 persiste marcador de perdido
        }

        # Act
        desenhar_e_salvar_video_anotado(
            video_path_orig=input_vid,
            output_video_path=out_vid,
            resultados_tracking_por_frame=tracks_dict,
            fps_video=30.0,
            roi=(100, 0),
        )

        # Assert
        assert os.path.exists(out_vid)
        cap = cv2.VideoCapture(out_vid)
        assert cap.isOpened()
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        assert total_frames == 5
        cap.release()

