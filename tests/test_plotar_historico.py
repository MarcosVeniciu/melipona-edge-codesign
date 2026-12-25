import os
import pytest
import pandas as pd
from src.inferencia.plotar_historico import plotar_curvas_treino, _encontrar_coluna

# ==========================================
# HAPPY PATHS (AAA Pattern)
# ==========================================

def test_plotar_curvas_treino_yolo_format(tmp_path):
    """Cenário Feliz: Deve gerar curvas_treinamento.png com colunas do YOLO."""
    # Arrange
    csv_file = tmp_path / "results_yolo.csv"
    out_dir = tmp_path / "output_yolo"
    data = {
        "epoch": [1, 2, 3],
        "train/box_loss": [0.5, 0.4, 0.3],
        "val/box_loss": [0.6, 0.45, 0.35],
        "train/cls_loss": [1.0, 0.8, 0.6],
        "val/cls_loss": [1.1, 0.85, 0.65],
        "train/dfl_loss": [0.2, 0.18, 0.15],
        "val/dfl_loss": [0.22, 0.19, 0.16],
        "metrics/precision(B)": [0.7, 0.8, 0.9],
        "metrics/recall(B)": [0.65, 0.75, 0.85],
        "metrics/mAP50(B)": [0.7, 0.82, 0.91],
        "metrics/mAP50-95(B)": [0.4, 0.5, 0.6],
    }
    df = pd.DataFrame(data)
    df.to_csv(csv_file, index=False)

    # Act
    result_path = plotar_curvas_treino(str(csv_file), str(out_dir))

    # Assert
    assert result_path is not None
    assert os.path.exists(result_path)
    assert os.path.getsize(result_path) > 0


def test_plotar_curvas_treino_rtdetr_format(tmp_path):
    """Cenário Feliz: Deve gerar curvas_treinamento.png com colunas do RT-DETR (giou_loss e l1_loss)."""
    # Arrange
    csv_file = tmp_path / "results_rtdetr.csv"
    out_dir = tmp_path / "output_rtdetr"
    data = {
        "epoch": [1, 2, 3],
        "train/giou_loss": [0.9, 0.5, 0.4],
        "val/giou_loss": [0.6, 0.4, 0.42],
        "train/cls_loss": [1.8, 1.2, 0.9],
        "val/cls_loss": [1.1, 1.3, 0.5],
        "train/l1_loss": [0.3, 0.1, 0.12],
        "val/l1_loss": [0.12, 0.08, 0.09],
        "metrics/precision(B)": [0.03, 0.05, 0.7],
        "metrics/recall(B)": [0.76, 0.82, 0.91],
        "metrics/mAP50(B)": [0.09, 0.1, 0.8],
        "metrics/mAP50-95(B)": [0.04, 0.05, 0.47],
    }
    df = pd.DataFrame(data)
    df.to_csv(csv_file, index=False)

    # Act
    result_path = plotar_curvas_treino(str(csv_file), str(out_dir))

    # Assert
    assert result_path is not None
    assert os.path.exists(result_path)
    assert os.path.getsize(result_path) > 0


# ==========================================
# EDGE CASES & RESILIENCE
# ==========================================

def test_plotar_curvas_treino_missing_file(tmp_path):
    """Cenário Borda: Arquivo inexistente deve retornar None sem crash."""
    # Arrange
    non_existent = str(tmp_path / "missing.csv")
    out_dir = str(tmp_path / "output")

    # Act
    result = plotar_curvas_treino(non_existent, out_dir)

    # Assert
    assert result is None


def test_plotar_curvas_treino_missing_optional_columns(tmp_path):
    """Cenário Borda: CSV com apenas algumas colunas deve plotar sem estourar KeyError."""
    # Arrange
    csv_file = tmp_path / "results_partial.csv"
    out_dir = tmp_path / "output_partial"
    data = {
        "epoch": [1, 2],
        "train/cls_loss": [1.0, 0.5],
        "val/cls_loss": [1.1, 0.6],
    }
    df = pd.DataFrame(data)
    df.to_csv(csv_file, index=False)

    # Act
    result_path = plotar_curvas_treino(str(csv_file), str(out_dir))

    # Assert
    assert result_path is not None
    assert os.path.exists(result_path)
    assert os.path.getsize(result_path) > 0


def test_encontrar_coluna():
    """Teste de unidade para a função auxiliar _encontrar_coluna."""
    # Arrange
    df = pd.DataFrame({"colA": [1], "colB": [2]})

    # Act & Assert
    assert _encontrar_coluna(df, ["colX", "colA"]) == "colA"
    assert _encontrar_coluna(df, ["colX", "colY"]) is None
