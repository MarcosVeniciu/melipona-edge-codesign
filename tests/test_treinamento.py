import os
import shutil
import time
from unittest.mock import MagicMock, patch
import pytest
from src.treinamento.treinamento import (
    organizar_artefatos,
    obter_diretorio_experimento,
    executar_treinamento_yolo,
    TreinoConfig
)

def test_organizar_artefatos_happy_path(tmp_path):
    """
    Cenário Feliz: Todos os arquivos esperados existem e devem ser organizados
    corretamente nos subdiretórios apropriados.
    """
    # Arrange
    # Criando os arquivos simulados na pasta temporária
    args_file = tmp_path / "args.yaml"
    args_file.write_text("dummy args")
    
    results_csv = tmp_path / "results.csv"
    results_csv.write_text("epoch,loss\n1,0.5")
    
    results_png = tmp_path / "results.png"
    results_png.write_text("dummy png content")
    
    confusion_matrix = tmp_path / "confusion_matrix.png"
    confusion_matrix.write_text("dummy confusion matrix")
    
    val_batch = tmp_path / "val_batch0_labels.jpg"
    val_batch.write_text("dummy batch image")
    
    weights_dir = tmp_path / "weights"
    weights_dir.mkdir()
    best_weights = weights_dir / "best.pt"
    best_weights.write_text("dummy model weights")

    # Act
    organizar_artefatos(str(tmp_path))

    # Assert
    # Verificar hiperparâmetros
    assert (tmp_path / "hyperparameters" / "args.yaml").exists()
    assert not (tmp_path / "args.yaml").exists()

    # Verificar métricas
    assert (tmp_path / "metrics" / "results.csv").exists()
    assert (tmp_path / "metrics" / "results.png").exists()
    assert not (tmp_path / "results.csv").exists()
    assert not (tmp_path / "results.png").exists()

    # Verificar gráficos de validação / inferência
    assert (tmp_path / "train_inference" / "confusion_matrix.png").exists()
    assert (tmp_path / "train_inference" / "val_batch0_labels.jpg").exists()
    assert not (tmp_path / "confusion_matrix.png").exists()
    assert not (tmp_path / "val_batch0_labels.jpg").exists()

    # Verificar se pesos originais foram preservados
    assert (tmp_path / "weights" / "best.pt").exists()


def test_organizar_artefatos_edge_cases(tmp_path):
    """
    Caso de borda: Apenas parte dos arquivos existe. O script deve mover os existentes
    sem falhar ou travar devido aos ausentes.
    """
    # Arrange
    args_file = tmp_path / "args.yaml"
    args_file.write_text("dummy args")
    
    # results.csv e outros não existem

    # Act
    organizar_artefatos(str(tmp_path))

    # Assert
    assert (tmp_path / "hyperparameters" / "args.yaml").exists()
    assert not (tmp_path / "args.yaml").exists()
    assert not (tmp_path / "metrics").exists() or not os.listdir(tmp_path / "metrics")


def test_organizar_artefatos_exception_paths():
    """
    Caminho de Exceção: O diretório do modelo não existe.
    """
    # Act & Assert
    with pytest.raises(FileNotFoundError):
        organizar_artefatos("/caminho/inexistente/que/nao/deve/existir/nunca")


def test_organizar_artefatos_performance(tmp_path):
    """
    Teste de Performance & Escalabilidade:
    Medir o tempo de execução dinamicamente para diferentes volumes de arquivos simulados.
    """
    sizes = [10, 100, 1000]
    results = []

    print("\n=== PERFORMANCE REPORT: organizar_artefatos ===")
    print("| N (Arquivos) | Tempo (ms) |")
    print("|--------------|------------|")

    for n in sizes:
        # Criar diretório temporário específico para este N
        test_dir = tmp_path / f"perf_{n}"
        test_dir.mkdir()
        
        # Criar N arquivos de validação simulados
        for i in range(n):
            f = test_dir / f"val_batch{i}_pred.jpg"
            f.write_text("dummy content")
            
        start_time = time.perf_counter()
        organizar_artefatos(str(test_dir))
        end_time = time.perf_counter()
        
        execution_time_ms = (end_time - start_time) * 1000
        results.append((n, execution_time_ms))
        print(f"| {n:<12} | {execution_time_ms:<10.2f} |")
        
    print("================================================")
    
    # Assert básico de integridade
    assert len(results) == len(sizes)


def test_obter_diretorio_experimento_rtdetr_normalizacao():
    """
    Verifica se nomes de modelos com '.pt' são normalizados sem a extensão para os diretórios.
    """
    # Arrange
    dataset = "dataset_v17"
    modelo_base_com_ext = "rtdetr-l.pt"
    modelo_base_sem_ext = "rtdetr-l"

    # Act
    caminho_base_1, _, _ = obter_diretorio_experimento(dataset, modelo_base_com_ext)
    caminho_base_2, _, _ = obter_diretorio_experimento(dataset, modelo_base_sem_ext)

    # Assert
    assert caminho_base_1.endswith(os.path.join("dataset_v17", "rtdetr-l", "treino_normal"))
    assert caminho_base_1 == caminho_base_2


def test_obter_diretorio_experimento_evita_falso_positivo_resume(tmp_path):
    """
    Verifica se arquivos YAML externos (ex: args_rt_dert.yaml com project/name de outro ambiente)
    são tratados como novos treinamentos quando o last.pt local não existe.
    """
    # Arrange
    hp_dict = {
        "project": "/content/drive/MyDrive/modelo_rt_dert",
        "name": "rt_dert_28_02_20262"
    }
    hp_file = tmp_path / "args_rt_dert.yaml"
    hp_file.write_text("dummy: true")

    # Act
    caminho_base, run_name, resume_flag = obter_diretorio_experimento(
        dataset="dataset_v17",
        modelo_base="rtdetr-l",
        hp_dict=hp_dict,
        hp_path=str(hp_file)
    )

    # Assert
    assert resume_flag is False
    assert run_name != "rt_dert_28_02_20262"
    assert "dataset_v17" in caminho_base


def test_executar_treinamento_yolo_rtdetr_class_e_sanitizacao(tmp_path):
    """
    Verifica se executar_treinamento_yolo carrega a classe de modelo correta,
    sanitiza chaves proibidas de hiperparâmetros externos e aplica sobrescrita de epochs e batch.
    """
    # Arrange
    treino = TreinoConfig(
        yaml_original="dummy.yaml",
        nome_yaml="dataset_v17.yaml",
        nome_modelo="dataset_v17",
        path_data_yaml=str(tmp_path / "data.yaml"),
        imgsz=720
    )
    diretorio_treino = str(tmp_path / "run_test")
    os.makedirs(diretorio_treino, exist_ok=True)

    mock_model_instance = MagicMock()
    mock_class = MagicMock(return_value=mock_model_instance)
    mock_class.__name__ = "MockModel"

    hyperparameters = {
        "data": "/caminho/falso/data.yaml",
        "project": "/caminho/falso/project",
        "name": "run_antiga",
        "cfg": "/caminho/falso/cfg.yaml",
        "save_dir": "/caminho/falso/save_dir",
        "lr0": 0.001,
        "optimizer": "AdamW",
        "batch": 12,
        "epochs": 23
    }

    # Act
    with patch("src.treinamento.treinamento.organizar_artefatos"), \
         patch("src.treinamento.treinamento.salvar_readme_treinamento"):
        executar_treinamento_yolo(
            treino=treino,
            path_data_yaml=str(tmp_path / "data.yaml"),
            diretorio_treino=diretorio_treino,
            resume_flag=False,
            modelo_base_nome="rtdetr-l.pt",
            yolo_class=mock_class,
            hyperparameters=hyperparameters,
            epochs=1,
            batch=8
        )

    # Assert
    mock_class.assert_called_once_with("rtdetr-l.pt")
    assert mock_model_instance.train.called
    train_call_kwargs = mock_model_instance.train.call_args[1]

    # Verifica sanitização
    assert train_call_kwargs["data"] == str(tmp_path / "data.yaml")
    assert train_call_kwargs["project"] == str(tmp_path)
    assert train_call_kwargs["name"] == "run_test"
    assert "cfg" not in train_call_kwargs
    assert "save_dir" not in train_call_kwargs

    # Verifica parâmetros preservados do yaml
    assert train_call_kwargs["lr0"] == 0.001
    assert train_call_kwargs["optimizer"] == "AdamW"

    # Verifica sobrescrita de CLI
    assert train_call_kwargs["epochs"] == 1
    assert train_call_kwargs["batch"] == 8
    assert train_call_kwargs["patience"] == 1

