# -*- coding: utf-8 -*-
"""
Testes Unitários para Suporte a Modelos .hef, GOPs e Diretório Exato na Auditoria.
Padrão estrito AAA (Arrange-Act-Assert).
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch
import tempfile
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.utils.model_complexity import extrair_gops_modelo
from src.mota_eval.src_mota.inference_hef import HailoBatchRunner, _gerar_ancoras_hailo_mota


class TestModelComplexityGOPs(unittest.TestCase):
    """Testes para extração de GOPs/GFLOPs para modelos .pt e .hef."""

    def test_gops_manual_cli_override(self):
        # Arrange
        model_path = "Modelos/qualquer_modelo.hef"
        gops_manual = 2.87

        # Act
        gops, params, origem = extrair_gops_modelo(
            model_path=model_path,
            slice_w=720,
            slice_h=720,
            gops_manual=gops_manual,
        )

        # Assert
        self.assertEqual(gops, 2.87)
        self.assertIn("CLI", origem)

    def test_gops_pt_model_via_ultralytics(self):
        # Arrange
        model_path = "Modelos/experimento/weights/best.pt"
        mock_yolo_instance = MagicMock()
        # info retorna (layers, params, gradients, gflops)
        mock_yolo_instance.info.return_value = (78, 132156, 0, 2.867)

        # Act
        with patch("ultralytics.YOLO", return_value=mock_yolo_instance):
            gops, params, origem = extrair_gops_modelo(
                model_path=model_path,
                slice_w=720,
                slice_h=720,
            )

        # Assert
        self.assertAlmostEqual(gops, 2.867, places=3)
        self.assertEqual(params, 132156)
        self.assertIn("Ultralytics", origem)

    def test_gops_hef_fallback_perfil_custom_p3(self):
        # Arrange
        model_path = "disertacao/modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef"

        # Act
        gops, params, origem = extrair_gops_modelo(
            model_path=model_path,
            slice_w=720,
            slice_h=720,
        )

        # Assert
        self.assertEqual(gops, 2.87)
        self.assertEqual(params, 132156)
        self.assertIn("P3-Only", origem)

    def test_gops_hef_fallback_perfil_standard_yolo26n(self):
        # Arrange
        model_path = "disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef"

        # Act
        gops, params, origem = extrair_gops_modelo(
            model_path=model_path,
            slice_w=720,
            slice_h=720,
        )

        # Assert
        self.assertEqual(gops, 7.31)
        self.assertEqual(params, 2504580)
        self.assertIn("Standard", origem)


class TestHailoBatchRunnerInference(unittest.TestCase):
    """Testes para o HailoBatchRunner e geração de âncoras para modelos multi-scale e P3-only."""

    def test_gerar_ancoras_multi_scale(self):
        # Arrange & Act
        anchors, strides = _gerar_ancoras_hailo_mota(640, 640, strides=[8, 16, 32])

        # Assert: (80x80) + (40x40) + (20x20) = 6400 + 1600 + 400 = 8400
        self.assertEqual(len(anchors), 8400)
        self.assertEqual(len(strides), 8400)

    def test_gerar_ancoras_p3_only(self):
        # Arrange & Act
        anchors, strides = _gerar_ancoras_hailo_mota(736, 736, strides=[8])

        # Assert: 92 x 92 = 8464
        self.assertEqual(len(anchors), 8464)
        self.assertEqual(len(strides), 8464)
        self.assertTrue(np.all(strides == 8))

    def test_hailo_batch_runner_fallback_modo_sem_sdk(self):
        # Arrange
        runner = HailoBatchRunner("modelo_teste.hef", imgsz=640, batch_size=2)
        images = [np.zeros((640, 640, 3), dtype=np.uint8) for _ in range(2)]

        # Act
        results, tempo = runner.infer_batch(images)

        # Assert
        self.assertEqual(len(results), 2)
        self.assertEqual(tempo, 0.0)


class TestAuditoriaCliArgs(unittest.TestCase):
    """Testes para validação dos novos argumentos da CLI em auditoria_deteccao.py."""

    def test_parse_args_com_diretorio_exato_e_gops(self):
        # Arrange
        from src.auditorias.auditoria_deteccao import parse_args
        test_args = [
            "auditoria_deteccao.py",
            "--model-path", "modelos/teste.hef",
            "--video-dir", "videos/teste",
            "--tracker-config", "configs/bytetrack.yaml",
            "--output-dir", "meus_resultados/auditoria_direta",
            "--diretorio-exato",
            "--gops", "3.0",
        ]

        # Act
        with patch.object(sys, "argv", test_args):
            parsed = parse_args()

        # Assert
        self.assertTrue(parsed.diretorio_exato)
        self.assertEqual(parsed.gops, 3.0)
        self.assertEqual(parsed.output_dir, "meus_resultados/auditoria_direta")
        self.assertTrue(parsed.model_path.endswith(".hef"))


if __name__ == "__main__":
    unittest.main()
