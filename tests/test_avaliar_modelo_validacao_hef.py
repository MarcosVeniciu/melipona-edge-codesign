# -*- coding: utf-8 -*-
"""
Testes Unitários para a Avaliação de Modelos .hef em Raspberry Pi (Hailo NPU).

Este arquivo contém testes usando o padrão AAA (Arrange-Act-Assert) e Mocks
para validar a integridade dos cálculos matemáticos de métricas, parsing do dataset
e simulação de inferência Hailo sem dependência de hardware real.
"""

import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch
import numpy as np
import pandas as pd
import yaml

# Ajuste do caminho do sistema
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.utils.eval_metrics_calculator import (
    compute_iou,
    compute_ap,
    evaluate_class_detections,
    compute_metrics_coco
)
from src.inferencia.avaliar_modelo_validacao_hef import (
    carregar_config_dataset,
    carregar_ground_truth_yolo,
    extrair_nome_modelo_hef,
    HailoRunner,
    avaliar_modelo_validacao_hef
)


class TestEvalMetricsCalculator(unittest.TestCase):
    """Testes unitários para o módulo utilitário de cálculo de métricas."""

    def test_compute_iou_perfeito(self):
        # Arrange
        box1 = np.array([10.0, 10.0, 50.0, 50.0])
        box2 = np.array([10.0, 10.0, 50.0, 50.0])

        # Act
        iou = compute_iou(box1, box2)

        # Assert
        self.assertAlmostEqual(iou, 1.0, places=4)

    def test_compute_iou_sem_sobreposicao(self):
        # Arrange
        box1 = np.array([0.0, 0.0, 10.0, 10.0])
        box2 = np.array([20.0, 20.0, 30.0, 30.0])

        # Act
        iou = compute_iou(box1, box2)

        # Assert
        self.assertEqual(iou, 0.0)

    def test_compute_iou_parcial(self):
        # Arrange
        box1 = np.array([0.0, 0.0, 20.0, 20.0])  # Área 400
        box2 = np.array([10.0, 0.0, 30.0, 20.0]) # Área 400, Interseção 200 (10x20)

        # Act
        iou = compute_iou(box1, box2)

        # Assert
        # União = 400 + 400 - 200 = 600. IoU = 200 / 600 = 0.3333...
        self.assertAlmostEqual(iou, 1.0 / 3.0, places=4)

    def test_evaluate_class_detections_true_positive(self):
        # Arrange
        predictions = [{
            "img_id": "img1",
            "conf": 0.9,
            "box": [10.0, 10.0, 50.0, 50.0]
        }]
        ground_truths = [{
            "img_id": "img1",
            "box": [10.0, 10.0, 50.0, 50.0]
        }]

        # Act
        precision, recall, f1, ap = evaluate_class_detections(predictions, ground_truths, iou_threshold=0.5)

        # Assert
        self.assertEqual(precision, 1.0)
        self.assertEqual(recall, 1.0)
        self.assertEqual(f1, 1.0)
        self.assertEqual(ap, 1.0)

    def test_compute_metrics_coco_multiclasse(self):
        # Arrange
        predictions = [
            {"img_id": "img1", "class_id": 0, "conf": 0.95, "box": [10, 10, 50, 50]},
            {"img_id": "img1", "class_id": 1, "conf": 0.85, "box": [100, 100, 150, 150]}
        ]
        ground_truths = [
            {"img_id": "img1", "class_id": 0, "box": [10, 10, 50, 50]},
            {"img_id": "img1", "class_id": 1, "box": [100, 100, 150, 150]}
        ]
        class_map = {0: "bee", 1: "pollen"}

        # Act
        metrics = compute_metrics_coco(predictions, ground_truths, class_map)

        # Assert
        self.assertIn("bee", metrics)
        self.assertIn("pollen", metrics)
        self.assertIn("TODAS", metrics)
        self.assertEqual(metrics["bee"]["ap50"], 1.0)
        self.assertEqual(metrics["pollen"]["ap50"], 1.0)
        self.assertEqual(metrics["TODAS"]["ap50"], 1.0)


class TestAvaliadorModeloHef(unittest.TestCase):
    """Testes unitários para o fluxo do script de avaliação HEF com Mocks."""

    def test_carregar_ground_truth_yolo(self):
        # Arrange
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as tmp:
            tmp.write("0 0.5 0.5 0.2 0.2\n") # x_center=0.5, y_center=0.5, w=0.2, h=0.2 em 100x100 -> [40, 40, 60, 60]
            tmp_path = tmp.name

        try:
            # Act
            gts = carregar_ground_truth_yolo(tmp_path, img_width=100, img_height=100)

            # Assert
            self.assertEqual(len(gts), 1)
            self.assertEqual(gts[0]["class_id"], 0)
            self.assertEqual(gts[0]["box"], [40.0, 40.0, 60.0, 60.0])
        finally:
            os.remove(tmp_path)

    def test_extrair_nome_modelo_hef(self):
        # Arrange
        caminho = "/caminho/para/Modelos/yolo26n/modelo.hef"

        # Act
        nome = extrair_nome_modelo_hef(caminho)

        # Assert
        self.assertEqual(nome, "yolo26n")

    def test_hailo_runner_fallback_mock(self):
        # Arrange & Act
        runner = HailoRunner("modelo_ficticio.hef", imgsz=640)

        # Assert
        self.assertFalse(runner.is_hailo)
        dummy_img = np.zeros((640, 640, 3), dtype=np.uint8)
        preds = runner.infer(dummy_img)
        self.assertEqual(preds, [])

    @patch("src.inferencia.avaliar_modelo_validacao_hef.cv2.imread")
    def test_avaliar_modelo_validacao_hef_mock_execucao(self, mock_imread):
        # Arrange
        mock_img = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_imread.return_value = mock_img

        with tempfile.TemporaryDirectory() as tmp_dir:
            # Prepara estrutura temporária do dataset
            val_dir = os.path.join(tmp_dir, "images", "val")
            label_dir = os.path.join(tmp_dir, "labels")
            os.makedirs(val_dir, exist_ok=True)
            os.makedirs(label_dir, exist_ok=True)

            # Cria imagem e label falsos
            with open(os.path.join(val_dir, "img1.jpg"), "wb") as f:
                f.write(b"fake_image")

            with open(os.path.join(label_dir, "img1.txt"), "w") as f:
                f.write("0 0.5 0.5 0.2 0.2\n")

            data_yaml_path = os.path.join(tmp_dir, "data.yaml")
            with open(data_yaml_path, "w") as f:
                yaml.dump({"val": val_dir, "names": ["bee"]}, f)

            output_csv_path = os.path.join(tmp_dir, "output.csv")
            model_hef_path = os.path.join(tmp_dir, "yolo26n.hef")
            open(model_hef_path, "w").close()

            # Act
            df_result = avaliar_modelo_validacao_hef(
                weights_path=model_hef_path,
                data_yaml=data_yaml_path,
                output_csv=output_csv_path,
                device="hailo_mock",
                conf_thres=0.25,
                imgsz=640
            )

            # Assert
            self.assertTrue(os.path.exists(output_csv_path))
            self.assertIsInstance(df_result, pd.DataFrame)
            self.assertIn("precision", df_result.columns)
            self.assertIn("ap50", df_result.columns)
            self.assertIn("fps", df_result.columns)


if __name__ == "__main__":
    unittest.main()
