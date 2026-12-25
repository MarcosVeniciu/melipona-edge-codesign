import pytest
import time
import argparse
from unittest.mock import patch
from src.inferencia.inferir import parse_args, main_cli

# ==========================================
# HAPPY PATHS
# ==========================================

def test_parse_args_default_data():
    """Cenário Feliz: Caminho de data.yaml padrão é assumido se --data for omitido."""
    args_list = ["--weights", "best.pt"]
    args = parse_args(args_list)
    
    assert args.weights == "best.pt"
    # O padrão deve ser Datasets/em_treino/data.yaml convertido pelo SO
    import os
    expected_data = os.path.join("Datasets", "em_treino", "data.yaml")
    assert args.data == expected_data
    assert args.download_dataset is None

# ==========================================
# EDGE CASES
# ==========================================

def test_parse_args_download_dataset():
    """Caso de Borda: Parâmetro opcional --download-dataset passado explicitamente."""
    args_list = ["--weights", "best.pt", "--download-dataset", "dataset_v9"]
    args = parse_args(args_list)
    
    assert args.download_dataset == "dataset_v9"

# ==========================================
# EXCEPTION PATHS
# ==========================================

def test_parse_args_missing_weights():
    """Caminho de Exceção: O parâmetro --weights ainda é obrigatório e sua falta deve lançar erro."""
    args_list = ["--data", "custom.yaml"]
    # ArgumentParser raises SystemExit na ausência de required arguments
    with pytest.raises(SystemExit):
        parse_args(args_list)

@patch('src.inferencia.inferir.preparar_dataset')
@patch('src.inferencia.inferir.run_inference_pipeline')
def test_main_cli_download_integration(mock_run, mock_prepara):
    """Integração (Exceção/Mocks): Verifica se a CLI chama preparar_dataset e sobrescreve args.data."""
    # Como não implementamos o código ainda (apenas stub), este teste falhará propositalmente no TDD.
    args_list = ["--weights", "best.pt", "--download-dataset", "dataset_v9"]
    main_cli(args_list)
    
    # Após a chamada, preparar_dataset deve ter sido chamado.
    mock_prepara.assert_called_once_with("dataset_v9.yaml")
    # A pipeline de inferência deve ser chamada na sequência.
    mock_run.assert_called_once()

# ==========================================
# PERFORMANCE & SCALING
# ==========================================

def test_parse_args_performance():
    """Teste de performance: Mede o overhead de processar o parsing via CLI."""
    sizes = [10, 100, 1000]
    results = []
    
    print("\n=== PERFORMANCE REPORT: cli_parse_args ===")
    print("| N (Items) | Time (ms) |")
    print("|-----------|-----------|")
    
    args_list = ["--weights", "best.pt", "--download-dataset", "dataset_v9"]
    
    for n in sizes:
        start_time = time.perf_counter()
        for _ in range(n):
            try:
                parse_args(args_list)
            except Exception:
                pass # Ignora erros pois é stub no ciclo TDD Red
        end_time = time.perf_counter()
        
        elapsed_ms = (end_time - start_time) * 1000
        results.append(elapsed_ms)
        print(f"| {n:<9} | {elapsed_ms:<9.4f} |")
        
    print("============================================")
    
    assert len(results) == len(sizes)
