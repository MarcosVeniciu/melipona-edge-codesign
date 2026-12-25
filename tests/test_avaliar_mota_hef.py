# -*- coding: utf-8 -*-
"""
Testes Unitários para Avaliação MOTA de Modelos .hef na Raspberry Pi (Hailo NPU).

Testes no padrão AAA (Arrange-Act-Assert) cobrindo:
1. Lógica de lote fixo e PADDING de lotes residuais no HailoBatchRunner.
2. Mapeamento de fatias SAHI e NMS por frame.
3. Execução completa em modo Mock do script avaliar_mota_hef.py.
"""

import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch
import numpy as np
import yaml

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.mota_eval.avaliar_mota_hef import (
    HailoBatchRunner,
    executar_inferencia_batch_hef,
    extrair_mes,
    carregar_yaml_config
)


class TestHailoBatchRunnerPadding(unittest.TestCase):
    """Testes para validação do HailoBatchRunner e padding estático."""

    def test_hailo_batch_runner_fallback_mock(self):
        # Arrange
        runner = HailoBatchRunner("modelo_ficticio.hef", imgsz=640, batch_size=4)
        imgs = [np.zeros((640, 640, 3), dtype=np.uint8) for _ in range(2)]

        # Act
        results, tempo = runner.infer_batch(imgs)

        # Assert
        self.assertFalse(runner.is_hailo)
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0], [])
        self.assertEqual(results[1], [])

    def test_hailo_batch_runner_com_padding_mock_sdk(self):
        # Arrange
        with patch("src.inferencia.hailo_inference_pipeline.HAILO_AVAILABLE", True), \
             patch("src.inferencia.hailo_inference_pipeline.HEF") as mock_hef_class, \
             patch("src.inferencia.hailo_inference_pipeline.VDevice") as mock_vdevice_class, \
             patch("src.inferencia.hailo_inference_pipeline.InputVStreamParams") as mock_inp_params, \
             patch("src.inferencia.hailo_inference_pipeline.OutputVStreamParams") as mock_out_params:

            mock_hef_instance = MagicMock()
            mock_hef_class.return_value = mock_hef_instance
            mock_input_info = MagicMock()
            mock_input_info.name = "input_layer"
            mock_hef_instance.get_input_vstream_infos.return_value = [mock_input_info]

            runner = HailoBatchRunner("modelo_real.hef", imgsz=640, batch_size=4)
            self.assertTrue(runner.is_hailo)

            mock_infer_pipeline = MagicMock()
            # Retorna resultado falso para um batch de 4 (2 reais + 2 pads)
            det_real_1 = [[[0.1, 0.1, 0.5, 0.5, 0.9]]] # cls 0: [ymin, xmin, ymax, xmax, conf]
            det_real_2 = [[], [[0.2, 0.2, 0.6, 0.6, 0.85]]] # cls 1
            det_pad_1 = []
            det_pad_2 = []

            fake_output_tensor = [det_real_1, det_real_2, det_pad_1, det_pad_2]
            mock_infer_pipeline.infer.return_value = {"output_layer": fake_output_tensor}

            imgs_reais = [
                np.zeros((100, 100, 3), dtype=np.uint8),
                np.zeros((200, 200, 3), dtype=np.uint8)
            ]

            # Act
            batch_dets, tempo = runner.infer_batch(imgs_reais, infer_pipeline=mock_infer_pipeline)


            # Assert
            # Deve retornar exatamente 2 listas de detecção (truncando os 2 pads)
            self.assertEqual(len(batch_dets), 2)
            self.assertEqual(len(batch_dets[0]), 1)
            self.assertEqual(batch_dets[0][0]["class_id"], 0)
            self.assertEqual(batch_dets[0][0]["box"], [10.0, 10.0, 50.0, 50.0]) # Escala 0.1..0.5 em 100x100


class TestHelpersMotaHef(unittest.TestCase):
    """Testes para funções utilitárias do script de avaliação MOTA HEF."""

    def test_extrair_mes(self):
        # Arrange
        path1 = "/caminho/mota_videos/marco/test/30FPS"
        path2 = "/caminho/outubro/cenas"

        # Act & Assert
        self.assertEqual(extrair_mes(path1), "marco")
        self.assertEqual(extrair_mes(path2), "outubro")

    def test_carregar_yaml_config(self):
        # Arrange
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".yaml") as tmp:
            yaml.dump({
                "tracker_name": "bytetrack",
                "tracker_config": {
                    "slice_height": 640,
                    "slice_width": 640,
                    "min_conf_pre_tracking": 0.3
                }
            }, tmp)
            tmp_path = tmp.name

        try:
            # Act
            cfg, base_name = carregar_yaml_config(tmp_path)

            # Assert
            self.assertEqual(cfg["_tracker_name"], "bytetrack")
            self.assertEqual(cfg["min_conf_pre_tracking"], 0.3)
            self.assertEqual(base_name, os.path.basename(tmp_path))
        finally:
            os.remove(tmp_path)

    def test_executar_inferencia_batch_hef_kwargs(self):
        # Arrange
        mock_runner = MagicMock(spec=HailoBatchRunner)
        mock_runner.is_hailo = False
        mock_runner.batch_size = 1
        mock_runner.imgsz_w = 640
        mock_runner.imgsz_h = 640
        mock_runner.infer_batch.return_value = ([[]], 0.005)

        mock_ds = MagicMock()
        mock_ds.__len__.return_value = 1
        mock_ds.__getitem__.return_value = {
            "image_np": np.zeros((640, 640, 3), dtype=np.uint8),
            "frame_id": 1,
            "x_offset": 0,
            "y_offset": 0,
        }

        # Act 1: call with runner=mock_runner
        dets1, tempo1 = executar_inferencia_batch_hef(runner=mock_runner, dataset=mock_ds, batch_size=1)

        # Act 2: call with model_path_or_runner=mock_runner
        dets2, tempo2 = executar_inferencia_batch_hef(model_path_or_runner=mock_runner, dataset=mock_ds, batch_size=1)

        # Assert
        self.assertIn(1, dets1)
        self.assertIn(1, dets2)

    def test_filtrar_e_recortar_gt_roi_truncamento(self):
        # Arrange
        import pandas as pd
        from src.mota_eval.src_mota.mot_evaluator import filtrar_e_recortar_gt_roi

        # ROI 720x720 centrado em (200, 0), cobrindo x em [200, 920], y em [0, 720]
        # Caixa 1: Totalmente dentro (x=300, w=50, y=100, h=50) -> 100% visível -> Mantida em x=100
        # Caixa 2: Quase toda fora / Borda direita (x=915, w=50, y=100, h=50) -> Apenas 5px dentro (10% visível, 90% truncada) -> DESCARTADA
        # Caixa 3: Parcialmente dentro (x=885, w=50, y=100, h=50) -> 35px dentro (70% visível, 30% truncada) -> MANTIDA e cortada em x=685, w=35
        # Caixa 4: Totalmente fora (x=1000, w=50, y=100, h=50) -> DESCARTADA
        df_gt = pd.DataFrame([
            {"frame_id": 1, "track_id": 1, "x": 300.0, "y": 100.0, "w": 50.0, "h": 50.0},
            {"frame_id": 1, "track_id": 2, "x": 915.0, "y": 100.0, "w": 50.0, "h": 50.0},
            {"frame_id": 1, "track_id": 3, "x": 885.0, "y": 100.0, "w": 50.0, "h": 50.0},
            {"frame_id": 1, "track_id": 4, "x": 1000.0, "y": 100.0, "w": 50.0, "h": 50.0},
        ])

        # Act
        df_filtrado = filtrar_e_recortar_gt_roi(df_gt, roi="200,0", roi_w=720, roi_h=720, max_truncation=0.80)

        # Assert
        self.assertEqual(len(df_filtrado), 2)
        track_ids = df_filtrado["track_id"].tolist()
        self.assertIn(1, track_ids)
        self.assertIn(3, track_ids)
        self.assertNotIn(2, track_ids)  # Caixa com 90% de truncamento foi descartada!
        self.assertNotIn(4, track_ids)  # Caixa fora do ROI foi descartada!

        # Checa recorte e clipping da Caixa 3
        c3 = df_filtrado[df_filtrado["track_id"] == 3].iloc[0]
        self.assertEqual(c3["x"], 685.0)
        self.assertEqual(c3["w"], 35.0)
        self.assertEqual(c3["x"] + c3["w"], 720.0)  # Perfeitamente alinhada com a borda!


if __name__ == "__main__":
    unittest.main()
