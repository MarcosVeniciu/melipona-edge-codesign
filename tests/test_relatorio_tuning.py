import os
import tempfile
import pandas as pd
import pytest

from src.tuning_model.relatorio_tuning import (
    gerar_relatorio_tuning_pdf,
    _extrair_dataframe_tuning,
    _gerar_grafico_metricas_trials,
    _gerar_grafico_parametros_metrica,
    _gerar_grafico_duracao_trials,
    _gerar_grafico_curva_treino_melhor_case
)


@pytest.fixture
def dummy_tuning_data():
    return pd.DataFrame([
        {"config/lr0": 0.001, "config/weight_decay": 0.0005, "config/degrees": 5.0, "metrics/mAP50-95(B)": 0.45, "time_total_s": 120.0},
        {"config/lr0": 0.002, "config/weight_decay": 0.001, "config/degrees": 10.0, "metrics/mAP50-95(B)": 0.52, "time_total_s": 130.0},
        {"config/lr0": 0.005, "config/weight_decay": 0.002, "config/degrees": 15.0, "metrics/mAP50-95(B)": 0.49, "time_total_s": 115.0},
    ])


def test_extrair_dataframe_tuning(dummy_tuning_data):
    df_result = _extrair_dataframe_tuning(dummy_tuning_data, "metrics/mAP50-95(B)")
    assert not df_result.empty
    assert "lr0" in df_result.columns
    assert "mAP50-95(B)" in df_result.columns


def test_gerar_graficos(dummy_tuning_data):
    with tempfile.TemporaryDirectory() as tmp_dir:
        g1 = os.path.join(tmp_dir, "g1.png")
        g2 = os.path.join(tmp_dir, "g2.png")
        g3 = os.path.join(tmp_dir, "g3.png")

        df_result = _extrair_dataframe_tuning(dummy_tuning_data, "metrics/mAP50-95(B)")
        assert _gerar_grafico_metricas_trials(df_result, "metrics/mAP50-95(B)", g1)
        assert _gerar_grafico_parametros_metrica(df_result, "metrics/mAP50-95(B)", g2)
        assert _gerar_grafico_duracao_trials(df_result, g3)

        assert os.path.exists(g1)
        assert os.path.exists(g2)
        assert os.path.exists(g3)


def test_gerar_grafico_curva_treino():
    with tempfile.TemporaryDirectory() as tmp_dir:
        progress_csv = os.path.join(tmp_dir, "progress.csv")
        chart_png = os.path.join(tmp_dir, "curva.png")

        df_prog = pd.DataFrame({
            "epoch": [1, 2, 3],
            "train/box_loss": [0.5, 0.4, 0.3],
            "metrics/mAP50-95(B)": [0.3, 0.4, 0.5]
        })
        df_prog.to_csv(progress_csv, index=False)

        assert _gerar_grafico_curva_treino_melhor_case(progress_csv, chart_png)
        assert os.path.exists(chart_png)


def test_gerar_relatorio_tuning_pdf_completo(dummy_tuning_data):
    with tempfile.TemporaryDirectory() as tmp_dir:
        # Cria um progress.csv fake
        progress_csv = os.path.join(tmp_dir, "progress.csv")
        pd.DataFrame({
            "epoch": [1, 2],
            "box_loss": [0.5, 0.3],
            "metrics/mAP50-95(B)": [0.4, 0.5]
        }).to_csv(progress_csv, index=False)

        best_config = {"lr0": 0.002, "weight_decay": 0.001, "degrees": 10.0}
        pdf_path = gerar_relatorio_tuning_pdf(
            tune_results=dummy_tuning_data,
            dataset_alvo="dataset_v15.yaml",
            modelo_base="yolo26n.pt",
            metrica_alvo="metrics/mAP50-95(B)",
            pasta_experimento=tmp_dir,
            best_config=best_config,
            best_trial_id="tune_trial_1234"
        )

        assert os.path.exists(pdf_path)
        assert os.path.getsize(pdf_path) > 0
        assert pdf_path.endswith("relatorio_tuning.pdf")
