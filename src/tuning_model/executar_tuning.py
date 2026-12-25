import os
import shutil
import datetime
from pathlib import Path
from typing import Any, Optional, Callable, Type
from ultralytics import YOLO, RTDETR
from src.prepara_dataset.prepara_dataset import preparar_dataset

# Configurações do Modelo e Dataset
DATASET_ALVO: str = "dataset_v17.yaml"
MODELO_BASE: str = "rtdetr-l.pt"

# Diretórios e Caminhos Padrão (Eliminação de Magic Strings)
PASTA_EXPERIMENTOS_DESTINO: str = "experimentos"
CAMINHO_DATA_YAML: str = os.path.abspath("Datasets/em_treino/data.yaml")
CAMINHO_TUNING_SAIDA_DEFAULT: str = "runs/detect/tune/best_hyperparameters.yaml"

from ray import tune

# Espaço de Busca e Pontos Iniciais para YOLO
ESPACO_DE_BUSCA_YOLO: dict = {
    "lr0": tune.loguniform(1e-5, 1e-2),
    "weight_decay": tune.uniform(1e-4, 1e-2),
    "degrees": tune.uniform(0.0, 45.0),
    "translate": tune.uniform(0.0, 0.15),
    "scale": tune.uniform(0.1, 0.6),
    "shear": tune.uniform(0.0, 5.0),
    "perspective": tune.uniform(0.0, 0.001),
    "mosaic": tune.uniform(0.0, 0.4),
    "erasing": tune.uniform(0.0, 0.5),
    "hsv_h": tune.uniform(0.0, 0.02),
    "hsv_s": tune.uniform(0.0, 0.3),
    "hsv_v": tune.uniform(0.0, 0.3),
    "fliplr": tune.uniform(0.0, 0.5)
}

PONTOS_INICIAIS_YOLO: list = [
    # Melhor resultado do Dataset V15 (2026-07-17-H16-M55)
    {
        "lr0": 0.0004618206162162753,
        "weight_decay": 0.0028812516459050695,
        "degrees": 42.27745237038851,
        "translate": 0.05351299900403839,
        "scale": 0.23567451588694796,
        "shear": 4.143687545759647,
        "perspective": 0.000388677289689482,
        "mosaic": 0.13013213230530574,
        "erasing": 0.4474136752138244,
        "hsv_h": 0.018437484700462338,
        "hsv_s": 0.02654775061557585,
        "hsv_v": 0.058794858725743554,
        "fliplr": 0.29894998940554257,
    },
    # Melhor resultado do Dataset V15 - Rodada 2 (2026-07-17-H20-M37)
    {
        "lr0": 0.0004618206162162753,
        "weight_decay": 0.0028812516459050695,
        "degrees": 42.27745237038851,
        "translate": 0.05351299900403839,
        "scale": 0.23567451588694796,
        "shear": 4.143687545759647,
        "perspective": 0.000388677289689482,
        "mosaic": 0.13013213230530574,
        "erasing": 0.4474136752138244,
        "hsv_h": 0.018437484700462338,
        "hsv_s": 0.02654775061557585,
        "hsv_v": 0.058794858725743554,
        "fliplr": 0.29894998940554257,
    },
    # Melhor resultado do Dataset V11 (2026-07-15-H15-M01)
    {
        "lr0": 0.0011094187260314908,
        "weight_decay": 0.005156398295517901,
        "degrees": 8.395652649871613,
        "translate": 0.0010428195796786054,
        "scale": 0.5090073829612466,
        "shear": 4.303652916281717,
        "perspective": 0.00042710778862625634,
        "mosaic": 0.09117406501677668,
        "erasing": 0.4462794992449889,
        "hsv_h": 0.01614880310328125,
        "hsv_s": 0.26882738997704797,
        "hsv_v": 0.09540104249155916,
        "fliplr": 0.26967112095782536,
    }
]

# Espaço de Busca e Pontos Iniciais para RT-DETR
ESPACO_DE_BUSCA_RTDETR: dict = {
    "lr0": tune.loguniform(1e-5, 1e-3),
    "weight_decay": tune.uniform(1e-5, 1e-2),
    "degrees": tune.uniform(0.0, 45.0),
    "translate": tune.uniform(0.0, 0.2),
    "scale": tune.uniform(0.1, 0.7),
    "shear": tune.uniform(0.0, 5.0),
    "perspective": tune.uniform(0.0, 0.001),
    "mosaic": tune.uniform(0.0, 0.6),
    "erasing": tune.uniform(0.0, 0.5),
    "hsv_h": tune.uniform(0.0, 0.03),
    "hsv_s": tune.uniform(0.0, 0.8),
    "hsv_v": tune.uniform(0.0, 0.5),
    "fliplr": tune.uniform(0.0, 0.5)
}

PONTOS_INICIAIS_RTDETR: list = [
    # 1. Baseline Prioritário do RT-DETR-L (args_rt_dert.yaml)
    {
        "lr0": 0.0001,
        "weight_decay": 0.0001,
        "hsv_h": 0.015,
        "hsv_s": 0.7,
        "hsv_v": 0.4,
        "degrees": 0.0,
        "translate": 0.1,
        "scale": 0.5,
        "shear": 0.0,
        "perspective": 0.0,
        "fliplr": 0.5,
        "mosaic": 0.5,
        "erasing": 0.4,
    }
]

# Aliases retrocompatíveis (apontam para YOLO por padrão)
ESPACO_DE_BUSCA: dict = ESPACO_DE_BUSCA_YOLO
PONTOS_INICIAIS: list = PONTOS_INICIAIS_YOLO


def selecionar_espaco_e_pontos(modelo_base: str):
    """Seleciona o espaço de busca e os pontos iniciais apropriados com base no modelo.

    Args:
        modelo_base: Identificador ou caminho do modelo base (ex: 'yolo26n.pt', 'rtdetr-l.pt').

    Returns:
        Tupla (espaco_busca, pontos_iniciais).
    """
    eh_rtdetr = "rtdetr" in modelo_base.lower()
    if eh_rtdetr:
        return ESPACO_DE_BUSCA_RTDETR, PONTOS_INICIAIS_RTDETR
    return ESPACO_DE_BUSCA_YOLO, PONTOS_INICIAIS_YOLO



def gerar_nome_arquivo_exportacao(dataset: str, modelo: str, data_str: str) -> str:
    """Gera o nome formatado para o arquivo de exportação de hiperparâmetros.

    Adere ao Single Responsibility Principle (SRP) ao isolar a lógica de
    construção de nomes de arquivos de saída do processo de I/O em disco.

    Args:
        dataset: Nome do dataset alvo (ex: 'dataset_v10.yaml').
        modelo: Nome do modelo base (ex: 'yolov8n.pt').
        data_str: String da data formatada (ex: '20260714').

    Returns:
        String formatada no padrão `{nome_dataset}_{nome_modelo}_{data_str}.yaml`.
    """
    nome_dataset = dataset.replace(".yaml", "")
    nome_modelo = os.path.splitext(os.path.basename(modelo))[0]
    return f"{nome_dataset}_{nome_modelo}_{data_str}.yaml"


def converter_para_python_puro(dado):
    """Converte recursivamente tipos NumPy para tipos nativos do Python para uma serialização YAML limpa."""
    import numpy as np
    if isinstance(dado, dict):
        return {k: converter_para_python_puro(v) for k, v in dado.items()}
    elif isinstance(dado, list):
        return [converter_para_python_puro(v) for v in dado]
    elif isinstance(dado, tuple):
        return tuple(converter_para_python_puro(v) for v in dado)
    elif isinstance(dado, (np.generic, np.ndarray)):
        return dado.item() if hasattr(dado, "item") else dado.tolist()
    return dado


from src.tuning_model.relatorio_tuning import gerar_relatorio_tuning_pdf

def exportar_experimento(
    best_config: dict,
    best_trial_path: str,
    dataset: str,
    modelo: str,
    data_execucao: datetime.datetime = None,
    best_trial_id: str = None,
    tune_results: Any = None,
    metrica_tuning: str = "metrics/mAP50-95(B)"
) -> str:
    """Organiza os arquivos gerados pelo tuning YOLO no diretório 'experimentos/'.

    Cria a estrutura:
    experimentos/{dataset}/{modelo}/{data}/

    E copia para lá:
    - best_hyperparameters.yaml (Hiperparâmetros otimizados)
    - args.yaml (Parâmetros de treino do melhor trial)
    - progress.csv (Métricas época a época do melhor trial)
    - relatorio_metricas.pdf (Relatório de inferência do melhor modelo)
    - relatorio_tuning.pdf (Relatório completo do processo de tuning)
    """
    if data_execucao is None:
        data_execucao = datetime.datetime.now()

    nome_dataset = dataset.replace(".yaml", "")
    nome_modelo = os.path.splitext(os.path.basename(modelo))[0]
    
    pasta_data = data_execucao.strftime("%Y-%m-%d-H%H-M%M")
    
    pasta_experimento = os.path.join(
        PASTA_EXPERIMENTOS_DESTINO, nome_dataset, nome_modelo, pasta_data
    )
    os.makedirs(pasta_experimento, exist_ok=True)

    # Sanitariza o dicionário de hiperparâmetros convertendo tipos numpy para nativos do Python
    best_config = converter_para_python_puro(best_config)

    # Adiciona os parâmetros fixos que foram definidos fora do espaço de busca
    best_config["close_mosaic"] = 10
    best_config["flipud"] = 0.0
    best_config["mixup"] = 0.0
    best_config["copy_paste"] = 0.0
    best_config["batch"] = 16
    best_config["optimizer"] = "AdamW"

    eh_rtdetr_exp = "rtdetr" in modelo.lower()
    if eh_rtdetr_exp:
        best_config["lrf"] = 0.01
        best_config["momentum"] = 0.9
        best_config["warmup_epochs"] = 3.0
        best_config["warmup_momentum"] = 0.8
        best_config["warmup_bias_lr"] = 0.1

    # --- O ATAQUE AO DESBALANCEAMENTO DO PÓLEN ---
    best_config["cls_pw"] = 1.0  # Aplica o peso de frequência inversa total (Salva a classe minoritária)
    best_config["cls"] = 1.5     # Aumenta a severidade geral de errar a classe (padrão é 0.5)

    # 1. Salva best_hyperparameters.yaml
    caminho_yaml_destino = os.path.join(pasta_experimento, "best_hyperparameters.yaml")
    import yaml
    with open(caminho_yaml_destino, "w") as f:
        yaml.dump(best_config, f, default_flow_style=False)
    print(f"Melhores hiperparâmetros salvos em: {caminho_yaml_destino}")

    # 2. Copia progress.csv do diretório do trial do Ray Tune
    if best_trial_path:
        prog_origem = os.path.join(best_trial_path, "progress.csv")
        if os.path.exists(prog_origem):
            shutil.copy2(prog_origem, os.path.join(pasta_experimento, "progress.csv"))
            print("Arquivo progress.csv copiado com sucesso.")

    # 3. Localiza e copia args.yaml e roda a inferência se os pesos existirem
    if best_trial_id:
        import glob
        caminhos_tmp = glob.glob(f"/tmp/ray/*/artifacts/*/*/working_dirs/{best_trial_id}/runs/detect/*")
        if caminhos_tmp and os.path.exists(caminhos_tmp[0]):
            caminho_base = caminhos_tmp[0]
            # Copiar args.yaml
            args_origem = os.path.join(caminho_base, "args.yaml")
            if os.path.exists(args_origem):
                shutil.copy2(args_origem, os.path.join(pasta_experimento, "args.yaml"))
                print("Arquivo args.yaml copiado com sucesso.")
            
            # Localiza pesos para rodar inferência e gerar o relatório PDF
            weights_path = os.path.join(caminho_base, "weights", "best.pt")
            if os.path.exists(weights_path):
                print(f"Pesos do melhor trial encontrados em: {weights_path}")
                print("Executando pipeline de inferência para gerar o relatório PDF do melhor modelo...")
                try:
                    from src.inferencia.inferir import run_inference_pipeline
                    eh_rtdetr_exp = "rtdetr" in modelo.lower()
                    classe_inferencia = RTDETR if eh_rtdetr_exp else YOLO
                    run_inference_pipeline(weights_path, CAMINHO_DATA_YAML, model_class=classe_inferencia)
                    
                    # Procura pasta de teste gerada ao lado dos pesos
                    inferencia_dirs = glob.glob(os.path.join(caminho_base, "teste_inferencia_*"))
                    if inferencia_dirs:
                        inferencia_dir = sorted(inferencia_dirs)[-1]
                        pdf_path = os.path.join(inferencia_dir, "relatorio_metricas.pdf")
                        if os.path.exists(pdf_path):
                            shutil.copy2(pdf_path, os.path.join(pasta_experimento, "relatorio_metricas.pdf"))
                            print("Relatório PDF copiado com sucesso para a pasta do experimento.")
                except Exception as e:
                    print(f"[Aviso] Não foi possível gerar ou copiar o relatório PDF de inferência: {e}")
        else:
            print("[Aviso] Pasta temporária do trial no Ray não encontrada. Pulando cópia de args.yaml e geração de PDF.")

    # 4. Gera o relatório PDF do processo de tuning
    try:
        gerar_relatorio_tuning_pdf(
            tune_results=tune_results,
            dataset_alvo=dataset,
            modelo_base=modelo,
            metrica_alvo=metrica_tuning,
            pasta_experimento=pasta_experimento,
            best_config=best_config,
            best_trial_id=best_trial_id
        )
    except Exception as e:
        print(f"[Aviso] Não foi possível gerar o relatório PDF do tuning: {e}")

    print(f"Resultados do experimento salvos em: {pasta_experimento}")
    return pasta_experimento


def executar_tuning(
    dataset_alvo: str = DATASET_ALVO,
    modelo_base: str = MODELO_BASE,
    preparar_dataset_fn: Callable[[str], Any] = preparar_dataset,
    yolo_class: Optional[Type[Any]] = None,
    epochs: int = 50,
    batch: int = 16,
    imgsz: int = 720,
    iterations: int = 100,
    peso_warmstart_custom: Optional[str] = None,
    gpu_per_trial: float = 1.0
) -> None:
    """Orquestra o processo de tuning de hiperparâmetros de modelos YOLO e RT-DETR.

    Executa o preparo do dataset, identifica dinamicamente a classe adequada
    (RTDETR ou YOLO), invoca o método de tuning com Ray Tune / algoritmo genético
    focado em augmentation dinâmico (HSV, Mosaic, MixUp) e regularização, e exporta o resultado.

    Args:
        dataset_alvo: Caminho ou identificador do YAML do dataset de treino.
        modelo_base: Caminho da arquitetura (.yaml) ou pesos (.pt).
        preparar_dataset_fn: Função injetável para extração/validação do dataset.
        yolo_class: Classe do modelo (YOLO ou RTDETR). Se None, autodetecta.
        epochs: Número de épocas por trial (padrão: 50).
        batch: Tamanho do batch por trial (padrão: 16).
        imgsz: Resolução da imagem (padrão: 720).
        iterations: Número total de trials (padrão: 100).
        peso_warmstart_custom: Caminho opcional para pesos pré-treinados no caso de .yaml.
        gpu_per_trial: Fração de GPU por trial (padrão: 1.0; use 0.25 para 4 trials simultâneos).

    Returns:
        None

    Domain Context:
        Ref: Obsidian note [[meliponatracking_2026-07-14_yolo-tuning-scope]]
        Resolve a ocorrência de memorização de dados relatada nos treinamentos.
    """
    print(f"Iniciando preparação do dataset: {dataset_alvo}")
    preparar_dataset_fn(dataset_alvo)

    caminho_modelo = Path(modelo_base)
    eh_yaml = caminho_modelo.suffix.lower() in [".yaml", ".yml"]
    eh_rtdetr = "rtdetr" in caminho_modelo.stem.lower()

    # Resolução da classe: respeita injeção direta se fornecida
    if yolo_class is not None:
        classe_modelo = yolo_class
    else:
        classe_modelo = RTDETR if eh_rtdetr else YOLO

    nome_classe = getattr(classe_modelo, "__name__", str(classe_modelo))

    if eh_yaml:
        print(f"Carregando arquitetura customizada ({nome_classe}): {modelo_base}")
        model = classe_modelo(str(caminho_modelo))

        # Determinação dos pesos para warm-start
        if peso_warmstart_custom:
            peso_base_warmstart = peso_warmstart_custom
        else:
            peso_base_warmstart = "rtdetr-l.pt" if eh_rtdetr else "yolo26n.pt"

        if os.path.exists(peso_base_warmstart):
            print(f"Transferindo pesos compatíveis de {peso_base_warmstart} para {modelo_base}...")
            try:
                from src.custom_model_search.model_utils import carregar_pesos_compativeis
                carregar_pesos_compativeis(model, peso_base_warmstart)
            except Exception as e:
                print(f"[Aviso] Falha ao carregar pesos compatíveis: {e}")
        else:
            print(f"[Aviso] Modelo base {peso_base_warmstart} não encontrado. Inicializando com pesos aleatórios.")
    else:
        # Garante extensão .pt se não especificada
        peso_modelo = str(caminho_modelo.with_suffix(".pt"))
        print(f"Carregando modelo base ({nome_classe}): {peso_modelo}")
        model = classe_modelo(peso_modelo)
    
    from ultralytics.cfg import TASK2METRIC
    task_name = getattr(model, "task", "detect") or "detect"
    metrica_tuning = TASK2METRIC.get(task_name, "metrics/mAP50-95(B)")

    # Seleciona espaço de busca e pontos iniciais específicos para a arquitetura do modelo
    espaco_busca, pontos_iniciais = selecionar_espaco_e_pontos(modelo_base)
    nome_arquitetura = "RT-DETR" if eh_rtdetr else "YOLO"
    print(f"Configuração ativa para {nome_arquitetura}: {len(espaco_busca)} hiperparâmetros no espaço, {len(pontos_iniciais)} ponto(s) inicial(is).")

    print(f"Iniciando rotina de tuning com augmentation dinâmico (métrica: {metrica_tuning})...")
    try:
        from ray.tune.search.optuna import OptunaSearch
        search_alg = OptunaSearch(
            metric=metrica_tuning,
            mode="max",
            points_to_evaluate=pontos_iniciais
        )
        print("Algoritmo de busca ativo: OptunaSearch (TPE Bayesiano robusto).")
    except ImportError:
        from ray.tune.search.bayesopt import BayesOptSearch
        search_alg = BayesOptSearch(
            metric=metrica_tuning,
            mode="max",
            points_to_evaluate=pontos_iniciais,
            random_search_steps=1
        )
        print("Algoritmo de busca ativo: BayesOptSearch (Fallback com random_search_steps=1).")

    EPOCAS = epochs
    patience_val = max(1, int(EPOCAS * 0.2))

    tune_kwargs = {
        "data": CAMINHO_DATA_YAML,
        "epochs": EPOCAS,
        "batch": batch,
        "imgsz": imgsz, # imgsz=640 (ou [736, 1280])
        "patience": patience_val, # 20% do total de epocas
        "iterations": iterations,
        "space": espaco_busca,
        "plots": False,
        "save": True,
        "val": True,
        "optimizer": "AdamW",
        "use_ray": True, # Para remover casos onde esta muito ruim
        "gpu_per_trial": gpu_per_trial, # Fração da GPU por trial (ex: 0.25 permite 4 trials em paralelo na RTX 5090)
        "search_alg": search_alg, # Utiliza busca Bayesiana inicializada com pontos_iniciais
        # Garantindo parâmetros fixos desativados:
        "close_mosaic": 10, # Desativa o mosaic nas ultimas 10 epocas 
        "flipud": 0.0,
        "mixup": 0.0,
        "copy_paste": 0.0,
        # --- O ATAQUE AO DESBALANCEAMENTO DO PÓLEN ---
        "cls_pw": 1.0,  # Aplica o peso de frequência inversa total (Salva a classe minoritária)
        "cls": 1.5,     # Aumenta a severidade geral de errar a classe (padrão é 0.5)
    }

    if eh_rtdetr:
        tune_kwargs.update({
            "lrf": 0.01,
            "momentum": 0.9,
            "warmup_epochs": 3.0,
            "warmup_momentum": 0.8,
            "warmup_bias_lr": 0.1,
        })
    elif eh_yaml:
        peso_base_warmstart = peso_warmstart_custom or "yolo26n.pt"
        if os.path.exists(peso_base_warmstart):
            tune_kwargs["pretrained"] = peso_base_warmstart

    tune_results = model.tune(**tune_kwargs)
    
    # Se usar Ray Tune, extrai os melhores hiperparâmetros do ResultGrid retornado
    try:
        from ray.tune.result_grid import ResultGrid
        is_ray = isinstance(tune_results, ResultGrid)
    except ImportError:
        is_ray = False

    if is_ray:
        print("Extraindo melhores hiperparâmetros do Ray Tune...")
        best_result = tune_results.get_best_result(metric=metrica_tuning, mode="max")
        best_config = {k: v for k, v in best_result.config.items() if k in espaco_busca}
        
        # Exporta experimento a partir dos resultados do Ray
        exportar_experimento(
            best_config=best_config,
            best_trial_path=best_result.path,
            dataset=dataset_alvo,
            modelo=modelo_base,
            best_trial_id=os.path.basename(str(best_result.path)),
            tune_results=tune_results,
            metrica_tuning=metrica_tuning
        )
    else:
        # Modo fallback caso execute o tuning sem Ray (genetic algorithm)
        import yaml
        if os.path.exists(CAMINHO_TUNING_SAIDA_DEFAULT):
            with open(CAMINHO_TUNING_SAIDA_DEFAULT, "r") as f:
                best_config = yaml.safe_load(f)
            exportar_experimento(
                best_config=best_config,
                best_trial_path=os.path.dirname(CAMINHO_TUNING_SAIDA_DEFAULT),
                dataset=dataset_alvo,
                modelo=modelo_base,
                tune_results=tune_results,
                metrica_tuning=metrica_tuning
            )
        else:
            print("[Erro] Arquivo de hiperparâmetros não encontrado no modo sem Ray.")
    
    print("Apagando a pasta de resultados temporários do Ray Tune...")
    shutil.rmtree("runs", ignore_errors=True)
    print("Limpeza concluída.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Tuning de hiperparâmetros para modelos YOLO e RT-DETR com Ray Tune.")
    parser.add_argument("-dataset", "-d", type=str, default=DATASET_ALVO, help=f"Nome do arquivo YAML do dataset alvo (padrão: {DATASET_ALVO})")
    parser.add_argument("-model", "-m", type=str, default=MODELO_BASE, help=f"Modelo base a ser utilizado. Ex: yolo26n, rtdetr-l, rtdetr-x.pt (padrão: {MODELO_BASE})")
    parser.add_argument("--epochs", "-e", type=int, default=50, help="Número de épocas por trial (padrão: 50)")
    parser.add_argument("--batch", "-b", type=int, default=16, help="Batch size por trial (padrão: 16)")
    parser.add_argument("--imgsz", type=int, default=720, help="Resolução da imagem (padrão: 720)")
    parser.add_argument("--iterations", "-i", type=int, default=100, help="Número total de trials a executar (padrão: 100)")
    parser.add_argument("--warmstart", "-w", type=str, default=None, help="Caminho opcional para pesos pré-treinados de warm-start quando usar modelo .yaml (padrão: yolo26n.pt ou rtdetr-l.pt)")
    parser.add_argument("--gpu-per-trial", "-g", type=float, default=1.0, help="Fração de GPU alocada por trial (padrão: 1.0. Use 0.25 para 4 em paralelo, 0.5 para 2 em paralelo)")
    args = parser.parse_args()

    executar_tuning(
        dataset_alvo=args.dataset,
        modelo_base=args.model,
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        iterations=args.iterations,
        peso_warmstart_custom=args.warmstart,
        gpu_per_trial=args.gpu_per_trial
    )

