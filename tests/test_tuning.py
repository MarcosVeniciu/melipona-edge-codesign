import datetime
import pytest
import os
import time
import tempfile
from unittest.mock import patch, MagicMock

from src.tuning_model.executar_tuning import (
    executar_tuning, 
    exportar_experimento, 
    selecionar_espaco_e_pontos,
    DATASET_ALVO, 
    MODELO_BASE, 
    ESPACO_DE_BUSCA,
    ESPACO_DE_BUSCA_YOLO,
    ESPACO_DE_BUSCA_RTDETR,
    PONTOS_INICIAIS_YOLO,
    PONTOS_INICIAIS_RTDETR,
    CAMINHO_TUNING_SAIDA_DEFAULT
)


class TestTuning:
    
    @patch("src.tuning_model.executar_tuning.preparar_dataset")
    @patch("src.tuning_model.executar_tuning.YOLO")
    @patch("src.tuning_model.executar_tuning.exportar_experimento")
    def test_executar_tuning_happy_path(
        self, mock_exportar, mock_yolo, mock_preparar
    ):
        # Arrange
        mock_model_instance = MagicMock()
        mock_model_instance.task = "detect"
        mock_yolo.return_value = mock_model_instance
        
        os.makedirs(os.path.dirname(CAMINHO_TUNING_SAIDA_DEFAULT), exist_ok=True)
        with open(CAMINHO_TUNING_SAIDA_DEFAULT, "w") as f:
            f.write("lr0: 0.001\n")

        try:
            # Act
            executar_tuning(preparar_dataset_fn=mock_preparar, yolo_class=mock_yolo)
            
            # Assert
            mock_preparar.assert_called_once_with(DATASET_ALVO)
            mock_yolo.assert_called_once_with(MODELO_BASE)
            mock_model_instance.tune.assert_called_once()
            
            tune_kwargs = mock_model_instance.tune.call_args[1]
            assert tune_kwargs.get("epochs") == 50
            assert tune_kwargs.get("patience") == 10
            assert tune_kwargs.get("space") == ESPACO_DE_BUSCA
            
            mock_exportar.assert_called_once()
        finally:
            if os.path.exists(CAMINHO_TUNING_SAIDA_DEFAULT):
                os.remove(CAMINHO_TUNING_SAIDA_DEFAULT)

    @patch("src.tuning_model.executar_tuning.preparar_dataset")
    @patch("src.tuning_model.executar_tuning.RTDETR")
    @patch("src.tuning_model.executar_tuning.exportar_experimento")
    def test_executar_tuning_rtdetr_happy_path(
        self, mock_exportar, mock_rtdetr, mock_preparar
    ):
        # Arrange
        mock_model_instance = MagicMock()
        mock_model_instance.task = "detect"
        mock_rtdetr.return_value = mock_model_instance

        os.makedirs(os.path.dirname(CAMINHO_TUNING_SAIDA_DEFAULT), exist_ok=True)
        with open(CAMINHO_TUNING_SAIDA_DEFAULT, "w") as f:
            f.write("lr0: 0.0001\n")

        try:
            # Act
            executar_tuning(
                modelo_base="rtdetr-l.pt",
                preparar_dataset_fn=mock_preparar
            )

            # Assert
            mock_preparar.assert_called_once_with(DATASET_ALVO)
            mock_rtdetr.assert_called_once_with("rtdetr-l.pt")
            mock_model_instance.tune.assert_called_once()
            tune_kwargs = mock_model_instance.tune.call_args[1]
            assert tune_kwargs.get("space") == ESPACO_DE_BUSCA_RTDETR
            assert tune_kwargs.get("lrf") == 0.01
            assert tune_kwargs.get("momentum") == 0.9
            mock_exportar.assert_called_once()
        finally:
            if os.path.exists(CAMINHO_TUNING_SAIDA_DEFAULT):
                os.remove(CAMINHO_TUNING_SAIDA_DEFAULT)

    def test_selecionar_espaco_e_pontos(self):
        # Arrange & Act
        space_yolo, points_yolo = selecionar_espaco_e_pontos("yolo26n.pt")
        space_rtdetr, points_rtdetr = selecionar_espaco_e_pontos("rtdetr-l.pt")
        space_rtdetr_clean, points_rtdetr_clean = selecionar_espaco_e_pontos("rtdetr-l")

        # Assert
        assert space_yolo == ESPACO_DE_BUSCA_YOLO
        assert points_yolo == PONTOS_INICIAIS_YOLO
        assert space_rtdetr == ESPACO_DE_BUSCA_RTDETR
        assert points_rtdetr == PONTOS_INICIAIS_RTDETR
        assert space_rtdetr_clean == ESPACO_DE_BUSCA_RTDETR

    @patch("src.tuning_model.executar_tuning.preparar_dataset")
    @patch("src.tuning_model.executar_tuning.RTDETR")
    @patch("src.tuning_model.executar_tuning.exportar_experimento")
    def test_executar_tuning_rtdetr_sem_extensao(
        self, mock_exportar, mock_rtdetr, mock_preparar
    ):
        # Arrange
        mock_model_instance = MagicMock()
        mock_model_instance.task = "detect"
        mock_rtdetr.return_value = mock_model_instance

        os.makedirs(os.path.dirname(CAMINHO_TUNING_SAIDA_DEFAULT), exist_ok=True)
        with open(CAMINHO_TUNING_SAIDA_DEFAULT, "w") as f:
            f.write("lr0: 0.0001\n")

        try:
            # Act
            executar_tuning(
                modelo_base="rtdetr-l",
                preparar_dataset_fn=mock_preparar
            )

            # Assert
            mock_rtdetr.assert_called_once_with("rtdetr-l.pt")
        finally:
            if os.path.exists(CAMINHO_TUNING_SAIDA_DEFAULT):
                os.remove(CAMINHO_TUNING_SAIDA_DEFAULT)

    @patch("src.tuning_model.executar_tuning.preparar_dataset")
    @patch("src.tuning_model.executar_tuning.YOLO")
    @patch("src.tuning_model.executar_tuning.exportar_experimento")
    def test_executar_tuning_custom_hyperparameters(
        self, mock_exportar, mock_yolo, mock_preparar
    ):
        # Arrange
        mock_model_instance = MagicMock()
        mock_model_instance.task = "detect"
        mock_yolo.return_value = mock_model_instance

        os.makedirs(os.path.dirname(CAMINHO_TUNING_SAIDA_DEFAULT), exist_ok=True)
        with open(CAMINHO_TUNING_SAIDA_DEFAULT, "w") as f:
            f.write("lr0: 0.001\n")

        try:
            # Act
            executar_tuning(
                preparar_dataset_fn=mock_preparar,
                yolo_class=mock_yolo,
                epochs=20,
                batch=16,
                imgsz=640,
                iterations=15
            )

            # Assert
            tune_kwargs = mock_model_instance.tune.call_args[1]
            assert tune_kwargs.get("epochs") == 20
            assert tune_kwargs.get("batch") == 16
            assert tune_kwargs.get("imgsz") == 640
            assert tune_kwargs.get("iterations") == 15
            assert tune_kwargs.get("patience") == 4
        finally:
            if os.path.exists(CAMINHO_TUNING_SAIDA_DEFAULT):
                os.remove(CAMINHO_TUNING_SAIDA_DEFAULT)

    @patch("src.tuning_model.executar_tuning.gerar_relatorio_tuning_pdf")
    def test_exportar_experimento_happy_path(
        self, mock_gerar_pdf
    ):
        # Arrange
        best_config = {"lr0": 0.001, "weight_decay": 0.0005}
        data_fixa = datetime.datetime(2026, 7, 14, 16, 50)
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            best_trial_path = os.path.join(tmp_dir, "trial_123")
            os.makedirs(best_trial_path, exist_ok=True)
            with open(os.path.join(best_trial_path, "progress.csv"), "w") as f:
                f.write("epoch,loss\n1,0.5\n")

            # Act
            pasta_res = exportar_experimento(
                best_config=best_config,
                best_trial_path=best_trial_path,
                dataset="dataset_v15.yaml",
                modelo="yolo26n.pt",
                data_execucao=data_fixa
            )
            
            # Assert
            esperado_subpath = os.path.join("dataset_v15", "yolo26n", "2026-07-14-H16-M50")
            assert esperado_subpath in pasta_res
            mock_gerar_pdf.assert_called_once()

    @patch("src.tuning_model.executar_tuning.gerar_relatorio_tuning_pdf")
    def test_exportar_experimento_rtdetr(
        self, mock_gerar_pdf
    ):
        # Arrange
        best_config = {"lr0": 0.0001, "weight_decay": 0.0001}
        data_fixa = datetime.datetime(2026, 9, 19, 14, 30)

        with tempfile.TemporaryDirectory() as tmp_dir:
            best_trial_path = os.path.join(tmp_dir, "trial_rtdetr")
            os.makedirs(best_trial_path, exist_ok=True)
            with open(os.path.join(best_trial_path, "progress.csv"), "w") as f:
                f.write("epoch,loss\n1,0.2\n")

            # Act
            pasta_res = exportar_experimento(
                best_config=best_config,
                best_trial_path=best_trial_path,
                dataset="dataset_v17.yaml",
                modelo="rtdetr-l.pt",
                data_execucao=data_fixa
            )

            # Assert
            esperado_subpath = os.path.join("dataset_v17", "rtdetr-l", "2026-09-19-H14-M30")
            assert esperado_subpath in pasta_res
            mock_gerar_pdf.assert_called_once()

    @patch("src.tuning_model.executar_tuning.exportar_experimento")
    @patch("src.tuning_model.executar_tuning.YOLO")
    @patch("src.tuning_model.executar_tuning.preparar_dataset")
    def test_executar_tuning_scaling_performance(
        self, mock_preparar, mock_yolo, mock_exportar
    ):
        """
        Performance Profiling: Mede o tempo de mock dispatching com variação de parâmetros.
        """
        # Arrange
        mock_model_instance = MagicMock()
        mock_model_instance.task = "detect"
        mock_yolo.return_value = mock_model_instance

        os.makedirs(os.path.dirname(CAMINHO_TUNING_SAIDA_DEFAULT), exist_ok=True)
        with open(CAMINHO_TUNING_SAIDA_DEFAULT, "w") as f:
            f.write("lr0: 0.001\n")

        try:
            print("\n=== PERFORMANCE REPORT: test_executar_tuning_scaling ===")
            print("| N (Mocks) | Time (ms) |")
            print("|-----------|-----------|")
            
            for n in [1]:
                start_time = time.perf_counter()
                # Act
                for _ in range(n):
                    executar_tuning(preparar_dataset_fn=mock_preparar, yolo_class=mock_yolo)
                end_time = time.perf_counter()
                
                elapsed_ms = (end_time - start_time) * 1000
                print(f"| {n:<9} | {elapsed_ms:<9.2f} |")
                
            print("==========================================================")
            
            # Assert
            assert mock_model_instance.tune.call_count == 1
        finally:
            if os.path.exists(CAMINHO_TUNING_SAIDA_DEFAULT):
                os.remove(CAMINHO_TUNING_SAIDA_DEFAULT)

    @patch("src.tuning_model.executar_tuning.preparar_dataset")
    @patch("src.tuning_model.executar_tuning.YOLO")
    @patch("src.tuning_model.executar_tuning.exportar_experimento")
    @patch("src.custom_model_search.model_utils.carregar_pesos_compativeis")
    def test_executar_tuning_yaml_custom_model(
        self, mock_carregar_pesos, mock_exportar, mock_yolo, mock_preparar
    ):
        # Arrange
        mock_model_instance = MagicMock()
        mock_model_instance.task = "detect"
        mock_yolo.return_value = mock_model_instance
        
        os.makedirs(os.path.dirname(CAMINHO_TUNING_SAIDA_DEFAULT), exist_ok=True)
        with open(CAMINHO_TUNING_SAIDA_DEFAULT, "w") as f:
            f.write("lr0: 0.001\n")

        try:
            # Act
            executar_tuning(
                modelo_base="yolo26n_custon_28082026.yaml",
                preparar_dataset_fn=mock_preparar,
                yolo_class=mock_yolo
            )

            # Assert
            mock_preparar.assert_called_once_with(DATASET_ALVO)
            mock_yolo.assert_called_once_with("yolo26n_custon_28082026.yaml")
            mock_carregar_pesos.assert_called_once_with(mock_model_instance, "yolo26n.pt")
            mock_model_instance.tune.assert_called_once()
            tune_kwargs = mock_model_instance.tune.call_args[1]
            assert tune_kwargs.get("pretrained") == "yolo26n.pt"
            mock_exportar.assert_called_once()
        finally:
            if os.path.exists(CAMINHO_TUNING_SAIDA_DEFAULT):
                os.remove(CAMINHO_TUNING_SAIDA_DEFAULT)
