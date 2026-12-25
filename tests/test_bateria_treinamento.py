import os
import pytest
from datetime import datetime
from unittest.mock import patch, MagicMock
from src.treinamento.bateria_treinamento import (
    ItemTreinamento,
    resolver_caminho_parametros,
    resolver_caminho_modelo,
    formatar_entrada_markdown,
    salvar_entrada_relatorio,
    obter_bateria_padrao,
    carregar_bateria_yaml,
    executar_bateria
)


def test_resolver_caminho_parametros_diretorio_com_best_hyperparameters(tmp_path):
    """
    Verifica se resolver_caminho_parametros encontra best_hyperparameters.yaml
    dentro de um diretório de experimento.
    """
    # Arrange
    exp_dir = tmp_path / "experimento_1"
    exp_dir.mkdir()
    best_hp = exp_dir / "best_hyperparameters.yaml"
    best_hp.write_text("lr0: 0.01")

    # Act
    resolvido = resolver_caminho_parametros(str(exp_dir), base_dir=str(tmp_path))

    # Assert
    assert resolvido == str(best_hp)


def test_resolver_caminho_parametros_arquivo_direto(tmp_path):
    """
    Verifica se resolver_caminho_parametros aceita o caminho direto de um YAML.
    """
    # Arrange
    hp_file = tmp_path / "custom_hp.yaml"
    hp_file.write_text("batch: 16")

    # Act
    resolvido = resolver_caminho_parametros(str(hp_file), base_dir=str(tmp_path))

    # Assert
    assert resolvido == str(hp_file)


def test_resolver_caminho_parametros_inexistente(tmp_path):
    """
    Verifica se resolver_caminho_parametros lança FileNotFoundError para caminhos inválidos.
    """
    # Arrange
    invalido = tmp_path / "caminho_inexistente"

    # Act & Assert
    with pytest.raises(FileNotFoundError):
        resolver_caminho_parametros(str(invalido), base_dir=str(tmp_path))


def test_resolver_caminho_modelo_aliases(tmp_path):
    """
    Verifica a normalização correta de aliases como rtdertl e yolo-custon.
    """
    # Arrange & Act
    mod_rtdetr = resolver_caminho_modelo("rtdertl", base_dir=str(tmp_path))
    mod_yolo_custom = resolver_caminho_modelo("yolo-custon", base_dir=str(tmp_path))
    mod_yolo26n = resolver_caminho_modelo("yolo26n", base_dir=str(tmp_path))

    # Assert
    assert mod_rtdetr == "rtdetr-l"
    assert "yolo26n_custon_28082026.yaml" in mod_yolo_custom
    assert mod_yolo26n == "yolo26n"


def test_formatar_entrada_markdown_estrutura_exata(tmp_path):
    """
    Verifica se o formato do markdown gerado corresponde exatamente ao padrão solicitado:
    # Treinamento RT-Dert (25/09/2026 - 02:32)
    - modelo: rtdertl
    - dataset: dataset_v19
    - parametros: melipona-tracking/experimentos/dataset_v17/rtdetr-l/2026-09-21-H03-M24
    - local: melipona-tracking/Modelos/dataset_v17/rtdetr-l/treino_normal/2026-09-18-H03-M31
    """
    # Arrange
    item = ItemTreinamento(
        modelo="rtdetr-l",
        modelo_slug="rtdertl",
        dataset="dataset_v19",
        parametros="melipona-tracking/experimentos/dataset_v17/rtdetr-l/2026-09-21-H03-M24",
        nome_exibicao="RT-Dert"
    )
    dt_fixo = datetime(2026, 9, 25, 2, 32)
    caminho_salvo = str(tmp_path / "Modelos" / "dataset_v17" / "rtdetr-l" / "treino_normal" / "2026-09-18-H03-M31")

    # Act
    md = formatar_entrada_markdown(
        item=item,
        caminho_salvamento=caminho_salvo,
        timestamp=dt_fixo,
        base_dir=str(tmp_path)
    )

    # Assert
    linhas = md.strip().split("\n")
    assert linhas[0] == "# Treinamento RT-Dert (25/09/2026 - 02:32)"
    assert linhas[1] == "- modelo: rtdertl"
    assert linhas[2] == "- dataset: dataset_v19"
    assert linhas[3] == "- parametros: melipona-tracking/experimentos/dataset_v17/rtdetr-l/2026-09-21-H03-M24"
    assert "Modelos/dataset_v17/rtdetr-l/treino_normal/2026-09-18-H03-M31" in linhas[4]


def test_salvar_entrada_relatorio_append_mode(tmp_path):
    """
    Verifica se a flag/função de relatório anexa (append) novos treinamentos
    ao invés de sobrescrever um relatório existente.
    """
    # Arrange
    relatorio_file = tmp_path / "relatorio.md"
    conteudo_inicial = "# Treino Anterior\n- modelo: yolo26n\n"
    relatorio_file.write_text(conteudo_inicial, encoding="utf-8")

    novo_treino = "# Treinamento RT-Dert (25/09/2026 - 02:32)\n- modelo: rtdertl\n"

    # Act
    salvar_entrada_relatorio(str(relatorio_file), novo_treino)

    # Assert
    conteudo_final = relatorio_file.read_text(encoding="utf-8")
    assert "# Treino Anterior" in conteudo_final
    assert "# Treinamento RT-Dert (25/09/2026 - 02:32)" in conteudo_final


def test_obter_bateria_padrao():
    """
    Verifica se a bateria padrão contém os 4 modelos e configurações solicitadas.
    """
    # Act
    itens = obter_bateria_padrao()

    # Assert
    assert len(itens) == 4
    modelos = [it.modelo for it in itens]
    assert "rtdetr-l" in modelos
    assert "yolo26n" in modelos
    assert "yolo26x" in modelos
    assert "yolo26n_custon_28082026.yaml" in modelos
    for it in itens:
        assert it.dataset == "dataset_v19"


def test_executar_bateria_dry_run(tmp_path):
    """
    Verifica a execução de bateria em modo dry-run registrando todos os modelos simulados.
    """
    # Arrange
    relatorio_file = tmp_path / "relatorio_teste.md"
    itens = [
        ItemTreinamento(
            modelo="yolo26n",
            dataset="dataset_v19",
            parametros="experimentos/fake",
            modelo_slug="yolo26n"
        )
    ]

    # Cria o args.yaml simulado
    fake_args = tmp_path / "args.yaml"
    fake_args.write_text("batch: 16\nlr0: 0.01", encoding="utf-8")

    # Act
    with patch("src.treinamento.bateria_treinamento.resolver_caminho_parametros", return_value=str(fake_args)), \
         patch("src.treinamento.bateria_treinamento.carregar_lista_treinamentos", return_value=[MagicMock()]):
        
        executar_bateria(
            itens=itens,
            caminho_relatorio=str(relatorio_file),
            dry_run=True,
            base_dir=str(tmp_path)
        )

    # Assert
    assert relatorio_file.exists()
    conteudo = relatorio_file.read_text(encoding="utf-8")
    assert "Treinamento YOLO26n" in conteudo
    assert "- dataset: dataset_v19" in conteudo


def test_item_treinamento_from_dict_valido():
    # Arrange
    dados = {
        "modelo": "yolo26n",
        "dataset": "dataset_v19",
        "parametros": "experimentos/hp.yaml",
        "epochs": 50,
        "batch": 16,
        "imgsz": 640,
        "nome_exibicao": "YOLO26n Test"
    }

    # Act
    item = ItemTreinamento.from_dict(dados)

    # Assert
    assert item.modelo == "yolo26n"
    assert item.dataset == "dataset_v19"
    assert item.parametros == "experimentos/hp.yaml"
    assert item.epochs == 50
    assert item.batch == 16
    assert item.imgsz == 640
    assert item.nome_exibicao == "YOLO26n Test"


def test_item_treinamento_from_dict_aliases():
    # Arrange
    dados = {
        "model": "rtdetr-l",
        "dataset": "dataset_v19",
        "hyperparameters": "experimentos/hp_rt.yaml",
        "epochs": 100,
        "batch": 8
    }

    # Act
    item = ItemTreinamento.from_dict(dados)

    # Assert
    assert item.modelo == "rtdetr-l"
    assert item.parametros == "experimentos/hp_rt.yaml"
    assert item.epochs == 100
    assert item.batch == 8
    assert item.imgsz == 640


def test_item_treinamento_from_dict_campos_obrigatorios_ausentes():
    # Arrange
    dados_sem_epochs = {
        "modelo": "yolo26n",
        "dataset": "dataset_v19",
        "parametros": "experimentos/hp.yaml",
        "batch": 16
    }

    # Act & Assert
    with pytest.raises(ValueError) as excinfo:
        ItemTreinamento.from_dict(dados_sem_epochs)
    assert "epochs" in str(excinfo.value)


def test_carregar_bateria_yaml_valido(tmp_path):
    # Arrange
    arquivo_yaml = tmp_path / "fila_treinos.yaml"
    conteudo = """
treinamentos:
  - modelo: yolo26n
    dataset: dataset_v19
    parametros: experimentos/hp1.yaml
    epochs: 30
    batch: 16
  - model: rtdetr-l
    dataset: dataset_v19
    hyperparameters: experimentos/hp2.yaml
    epochs: 40
    batch: 8
"""
    arquivo_yaml.write_text(conteudo, encoding="utf-8")

    # Act
    itens = carregar_bateria_yaml(str(arquivo_yaml))

    # Assert
    assert len(itens) == 2
    assert itens[0].modelo == "yolo26n"
    assert itens[0].epochs == 30
    assert itens[1].modelo == "rtdetr-l"
    assert itens[1].batch == 8


def test_carregar_bateria_yaml_rejeita_item_incompleto(tmp_path):
    # Arrange
    arquivo_yaml = tmp_path / "fila_invalida.yaml"
    conteudo = """
treinamentos:
  - modelo: yolo26n
    dataset: dataset_v19
    # faltando parametros, epochs, batch
"""
    arquivo_yaml.write_text(conteudo, encoding="utf-8")

    # Act & Assert
    with pytest.raises(ValueError) as excinfo:
        carregar_bateria_yaml(str(arquivo_yaml))
    assert "Parâmetros obrigatórios ausentes" in str(excinfo.value)


def test_validar_bateria_estatica_sucesso(tmp_path):
    # Arrange: Criar estrutura necessária para simular recursos válidos
    datasets_dir = tmp_path / "Datasets" / "criados"
    datasets_dir.mkdir(parents=True)
    (datasets_dir / "dataset_v19.yaml").write_text("names: [bee]", encoding="utf-8")

    hp_file = tmp_path / "args.yaml"
    hp_file.write_text("batch: 16", encoding="utf-8")

    from src.treinamento.bateria_treinamento import validar_bateria_estatica

    itens = [
        ItemTreinamento(
            modelo="yolo26n",
            dataset="dataset_v19",
            parametros=str(hp_file),
            epochs=10,
            batch=16
        )
    ]

    # Act & Assert (não deve levantar exceção)
    validar_bateria_estatica(itens, base_dir=str(tmp_path))


def test_validar_bateria_estatica_dataset_inexistente(tmp_path):
    # Arrange
    hp_file = tmp_path / "args.yaml"
    hp_file.write_text("batch: 16", encoding="utf-8")

    from src.treinamento.bateria_treinamento import validar_bateria_estatica

    itens = [
        ItemTreinamento(
            modelo="yolo26n",
            dataset="dataset_inexistente",
            parametros=str(hp_file),
            epochs=10,
            batch=16
        )
    ]

    # Act & Assert
    with pytest.raises(FileNotFoundError) as excinfo:
        validar_bateria_estatica(itens, base_dir=str(tmp_path))
    assert "dataset_inexistente" in str(excinfo.value)


def test_validar_bateria_estatica_parametros_inexistentes(tmp_path):
    # Arrange
    datasets_dir = tmp_path / "Datasets" / "criados"
    datasets_dir.mkdir(parents=True)
    (datasets_dir / "dataset_v19.yaml").write_text("names: [bee]", encoding="utf-8")

    from src.treinamento.bateria_treinamento import validar_bateria_estatica

    itens = [
        ItemTreinamento(
            modelo="yolo26n",
            dataset="dataset_v19",
            parametros=str(tmp_path / "hp_inexistente.yaml"),
            epochs=10,
            batch=16
        )
    ]

    # Act & Assert
    with pytest.raises(FileNotFoundError) as excinfo:
        validar_bateria_estatica(itens, base_dir=str(tmp_path))
    assert "hp_inexistente.yaml" in str(excinfo.value)


def test_executar_smoke_test_sucesso(tmp_path):
    # Arrange
    from src.treinamento.bateria_treinamento import executar_smoke_test

    hp_file = tmp_path / "args.yaml"
    hp_file.write_text("batch: 16\nlr0: 0.01", encoding="utf-8")

    itens = [
        ItemTreinamento(
            modelo="yolo26n",
            dataset="dataset_v19",
            parametros=str(hp_file),
            epochs=50,
            batch=16
        )
    ]

    mock_treino = MagicMock(return_value="/tmp/runs/fake_smoke")

    with patch("src.treinamento.bateria_treinamento.carregar_lista_treinamentos", return_value=[MagicMock()]), \
         patch("src.treinamento.bateria_treinamento.executar_ciclo_completo_treino", mock_treino):

        # Act
        executar_smoke_test(itens, epocas=1, base_dir=str(tmp_path))

        # Assert: deve ter sido chamado com epochs=1 para o teste rápido
        assert mock_treino.call_count == 1
        chamada_kwargs = mock_treino.call_args.kwargs
        assert chamada_kwargs["epochs"] == 1


def test_executar_smoke_test_falha_propaga_excecao(tmp_path):
    # Arrange
    from src.treinamento.bateria_treinamento import executar_smoke_test

    hp_file = tmp_path / "args.yaml"
    hp_file.write_text("batch: 16", encoding="utf-8")

    itens = [
        ItemTreinamento(
            modelo="yolo26x",
            dataset="dataset_v19",
            parametros=str(hp_file),
            epochs=50,
            batch=64
        )
    ]

    with patch("src.treinamento.bateria_treinamento.carregar_lista_treinamentos", return_value=[MagicMock()]), \
         patch("src.treinamento.bateria_treinamento.executar_ciclo_completo_treino", side_effect=RuntimeError("CUDA out of memory")):

        # Act & Assert
        with pytest.raises(RuntimeError) as excinfo:
            executar_smoke_test(itens, epocas=1, base_dir=str(tmp_path))
        assert "CUDA out of memory" in str(excinfo.value)


def test_formatar_entrada_falha_markdown(tmp_path):
    # Arrange
    from src.treinamento.bateria_treinamento import formatar_entrada_falha_markdown

    item = ItemTreinamento(
        modelo="yolo26x",
        dataset="dataset_v19",
        parametros="experimentos/hp.yaml",
        nome_exibicao="YOLO26x"
    )
    dt_fixo = datetime(2026, 10, 8, 22, 15)

    # Act
    md = formatar_entrada_falha_markdown(
        item=item,
        erro="RuntimeError: CUDA out of memory",
        timestamp=dt_fixo,
        base_dir=str(tmp_path)
    )

    # Assert
    assert "# ❌ FALHA: Treinamento YOLO26x (08/10/2026 - 22:15)" in md
    assert "- modelo: yolo26x" in md
    assert "- dataset: dataset_v19" in md
    assert "- status: ERRO" in md
    assert "CUDA out of memory" in md


def test_executar_bateria_resiliente_continua_apos_falha(tmp_path):
    # Arrange
    relatorio_file = tmp_path / "relatorio_resiliente.md"
    itens = [
        ItemTreinamento(
            modelo="yolo26n",
            dataset="dataset_v19",
            parametros="experimentos/hp1.yaml",
            nome_exibicao="Modelo 1 Sucesso",
            epochs=10,
            batch=16
        ),
        ItemTreinamento(
            modelo="yolo26x",
            dataset="dataset_v19",
            parametros="experimentos/hp2.yaml",
            nome_exibicao="Modelo 2 Falha",
            epochs=10,
            batch=64
        ),
        ItemTreinamento(
            modelo="rtdetr-l",
            dataset="dataset_v19",
            parametros="experimentos/hp3.yaml",
            nome_exibicao="Modelo 3 Sucesso",
            epochs=10,
            batch=8
        )
    ]

    fake_args = tmp_path / "args.yaml"
    fake_args.write_text("batch: 16", encoding="utf-8")

    # Mock que falha no 2º item
    efeito_treino = [
        str(tmp_path / "Modelos/m1"),
        RuntimeError("CUDA out of memory no modelo 2"),
        str(tmp_path / "Modelos/m3")
    ]

    with patch("src.treinamento.bateria_treinamento.resolver_caminho_parametros", return_value=str(fake_args)), \
         patch("src.treinamento.bateria_treinamento.carregar_lista_treinamentos", return_value=[MagicMock()]), \
         patch("src.treinamento.bateria_treinamento.executar_ciclo_completo_treino", side_effect=efeito_treino):

        # Act
        executar_bateria(
            itens=itens,
            caminho_relatorio=str(relatorio_file),
            dry_run=False,
            base_dir=str(tmp_path)
        )

    # Assert
    assert relatorio_file.exists()
    conteudo = relatorio_file.read_text(encoding="utf-8")
    assert "Treinamento Modelo 1 Sucesso" in conteudo
    assert "❌ FALHA: Treinamento Modelo 2 Falha" in conteudo
    assert "CUDA out of memory no modelo 2" in conteudo
    assert "Treinamento Modelo 3 Sucesso" in conteudo




