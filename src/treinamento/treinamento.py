"""
Script de treinamento em lote de modelos YOLO para detecção de abelhas Melipona.
Ele lê as configurações de datasets passadas por argumento, prepara os dados,
treina os modelos e realiza a inferência pós-treino.
"""

import os
import shutil
import yaml
import gc
import torch
import glob
import sys
import argparse
from dataclasses import dataclass
from typing import List
from ultralytics import YOLO, RTDETR
from ultralytics.utils.plotting import plot_results
from datetime import datetime

# Ajuste do caminho do projeto para o diretório raiz
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)

# Muda o diretório de trabalho para a raiz do projeto para garantir que caminhos relativos
# em outros módulos (como 'Datasets/criados') funcionem corretamente.
os.chdir(BASE_DIR)

from src.prepara_dataset.prepara_dataset import preparar_dataset

CRIADOS_DIR = os.path.join("Datasets", "criados")
TREINO_DIR = os.path.join("Datasets", "em_treino")
MODELOS_DIR = os.path.abspath("Modelos")

@dataclass
class TreinoConfig:
    """Contrato de dados que define a configuração de um treinamento."""
    yaml_original: str
    nome_yaml: str
    nome_modelo: str
    path_data_yaml: str
    tracker: str = "bytetrack.yaml"
    use_sahi: bool = False
    imgsz: int = 640

def carregar_lista_treinamentos(datasets_list: List[str]) -> List[TreinoConfig]:
    """
    Verifica os datasets informados e retorna a lista de configurações
    para aqueles que existem em Datasets/criados.
    """
    lista_treinos = []
    
    for dataset_nome in datasets_list:
        # Adiciona a extensão .yaml caso o usuário não tenha passado
        nome_yaml = f"{dataset_nome}.yaml" if not dataset_nome.endswith('.yaml') else dataset_nome
        caminho = os.path.join(CRIADOS_DIR, nome_yaml)
        
        if not os.path.exists(caminho):
            print(f"[AVISO] Dataset {nome_yaml} não encontrado em {CRIADOS_DIR}. Ignorando.")
            continue
            
        with open(caminho, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
            
        nome_modelo = os.path.splitext(nome_yaml)[0]
        
        config_treino = TreinoConfig(
            yaml_original=caminho,
            nome_yaml=nome_yaml,
            nome_modelo=nome_modelo,
            # Path onde o data.yaml deverá estar após a extração
            path_data_yaml=os.path.join(TREINO_DIR, "data.yaml"),
            tracker="bytetrack.yaml", # Default do YOLO
            use_sahi=config.get('sahi', False),
            imgsz=config.get('imgsz', 640)
        )
        lista_treinos.append(config_treino)
            
    return lista_treinos

def organizar_artefatos(diretorio_modelo: str):
    """Organiza os artefatos de treinamento e validação em subdiretórios específicos.

    Separa as saídas do YOLOv8 em pastas específicas para melhor organização:
    - args.yaml -> hyperparameters/
    - results.csv e results.png -> metrics/
    - curvas de precisão/recall, matrizes de confusão e predições de validação -> train_inference/
    """
    if not os.path.exists(diretorio_modelo):
        raise FileNotFoundError(f"O diretório {diretorio_modelo} não foi encontrado.")

    hyperparameters_dir = os.path.join(diretorio_modelo, "hyperparameters")
    metrics_dir = os.path.join(diretorio_modelo, "metrics")
    train_inference_dir = os.path.join(diretorio_modelo, "train_inference")

    # Mapeamento de destinos e padrões de arquivos específicos
    organizacao = {
        hyperparameters_dir: ["args.yaml"],
        metrics_dir: ["results.csv", "results.png"],
        train_inference_dir: [
            "*curve.png",
            "confusion_matrix*.png",
            "val_batch*.jpg",
            "val_batch*.png",
            "train_batch*.jpg",
            "labels.jpg"
        ]
    }

    for pasta_destino, padroes in organizacao.items():
        arquivos_para_mover = []
        for padrao in padroes:
            caminho_busca = os.path.join(diretorio_modelo, padrao)
            # Suporta curingas via glob
            encontrados = glob.glob(caminho_busca)
            arquivos_para_mover.extend(encontrados)

        if arquivos_para_mover:
            os.makedirs(pasta_destino, exist_ok=True)
            for arquivo in arquivos_para_mover:
                nome_arquivo = os.path.basename(arquivo)
                destino_final = os.path.join(pasta_destino, nome_arquivo)
                # Evita sobrescrever se o destino já existir
                shutil.move(arquivo, destino_final)

def preparar_data_yaml_val_key(path_data_yaml: str) -> None:
    """Adiciona a chave 'val' ao data.yaml caso não exista."""
    with open(path_data_yaml, 'r', encoding='utf-8') as f:
        conteudo = f.read()
    
    if "val:" not in conteudo and "val: " not in conteudo:
        with open(path_data_yaml, 'a', encoding='utf-8') as f:
            f.write("\nval: ../test/images\n")
        print("[Ajuste] Chave 'val:' adicionada ao data.yaml com sucesso.")


def obter_diretorio_experimento(
    dataset: str, 
    modelo_base: str, 
    tecnica: str = "treino_normal",
    hp_dict: dict = None,
    hp_path: str = None
) -> tuple[str, str, bool]:
    """Retorna o diretório estruturado para o treinamento (project, name, resume_flag).

    Se hp_dict for de um args.yaml de treinamento anterior, retorna as informações
    para retomar o treino. Caso contrário, gera uma nova pasta com timestamp para um novo treino.
    """
    # Normaliza aliases e extensões (.pt, .yaml, .yml)
    modelo_base_limpo = modelo_base
    if modelo_base_limpo.endswith((".pt", ".yaml", ".yml")):
        modelo_base_limpo = os.path.splitext(os.path.basename(modelo_base_limpo))[0]
    elif os.path.isabs(modelo_base_limpo) or os.sep in modelo_base_limpo:
        modelo_base_limpo = os.path.basename(modelo_base_limpo)

    if modelo_base_limpo.lower() in ("rtdertl", "rtdert-l", "rtdetrl", "rtdert"):
        modelo_base_limpo = "rtdetr-l"

    caminho_base = os.path.join(MODELOS_DIR, dataset, modelo_base_limpo, tecnica)
    
    if hp_dict and hp_path:
        nome_arquivo = os.path.basename(hp_path)
        eh_candidato_resume = (nome_arquivo == "args.yaml") or ("project" in hp_dict and "name" in hp_dict)
        
        if eh_candidato_resume:
            run_name = hp_dict.get("name")
            if not run_name:
                # Tenta inferir do caminho do arquivo
                partes = hp_path.split(os.sep)
                if len(partes) >= 3 and partes[-2] == "hyperparameters":
                    run_name = partes[-3]
            
            if run_name:
                diretorio_treino = os.path.join(caminho_base, run_name)
                peso_last = os.path.join(diretorio_treino, "weights", "last.pt")
                if os.path.exists(peso_last):
                    print(f"[RETOMADA] Detectado arquivo de parâmetros anterior. Retomando o treino '{run_name}'...")
                    return caminho_base, run_name, True
                elif nome_arquivo == "args.yaml":
                    raise FileNotFoundError(
                        f"Erro: O arquivo '{nome_arquivo}' indica a retomada de um treino anterior, "
                        f"mas o arquivo de pesos correspondente '{peso_last}' não foi encontrado."
                    )
                    
    # Novo treino
    timestamp = datetime.now().strftime("%Y-%m-%d-H%H-M%M")
    print(f"[NOVO TREINO] Iniciando novo treinamento. Pasta gerada: {timestamp}")
    return caminho_base, timestamp, False



def salvar_readme_treinamento(
    diretorio_treino: str,
    hyperparameters_path: str,
    dataset_nome: str,
    hyperparameters: dict
) -> None:
    """Gera um mini README.md no diretório do treino com informações do experimento, dataset e pesos de classe."""
    import re
    
    # Formatação do experimento
    caminho_experimento = "Não especificado"
    if hyperparameters_path:
        caminho_relativo = hyperparameters_path
        if os.path.isabs(caminho_relativo):
            try:
                caminho_relativo = os.path.relpath(caminho_relativo, BASE_DIR)
            except ValueError:
                pass
        
        partes = caminho_relativo.split(os.sep)
        if partes and partes[-1] in ("best_hyperparameters.yaml", "args.yaml"):
            partes = partes[:-1]
        caminho_experimento = "/".join(partes)
        if not caminho_experimento.startswith("melipona-tracking") and not os.path.isabs(caminho_experimento):
            caminho_experimento = f"melipona-tracking/{caminho_experimento}"

    # Formatação do dataset (Ex: dataset_v15_yolo26n -> dataset V15)
    dataset_label = dataset_nome
    if "dataset_v" in dataset_label.lower():
        match = re.search(r'dataset_v(\d+)', dataset_label, re.IGNORECASE)
        if match:
            dataset_label = f"dataset V{match.group(1)}"
        else:
            dataset_label = dataset_label.replace("_", " ")

    # Informações de cls e cls_pw
    cls_val = hyperparameters.get("cls") if hyperparameters else None
    cls_pw_val = hyperparameters.get("cls_pw") if hyperparameters else None

    if cls_val is not None or cls_pw_val is not None:
        cls_info = (
            f"Esse modelo foi treinado com o uso do cls e cls_pw que tem por objetivo tentar melhorar o desempenho do modelo com classes menos frequentes.\n"
            f"Ele usou os valores de cls e cls_pw:\n"
            f"cls: {cls_val if cls_val is not None else 1.0}\n"
            f"cls_pw: {cls_pw_val if cls_pw_val is not None else 1.0}"
        )
    else:
        cls_info = "Não foi utilizado ajuste específico de cls e cls_pw para ajuste da classe minoritária."

    conteudo = (
        f"{cls_info}\n\n"
        f"Em relação aos hiperparametros usado ele usou o do experimento: {caminho_experimento}\n"
        f"O dataset utilizado foi: {dataset_label}\n"
    )

    readme_path = os.path.join(diretorio_treino, "README.md")
    try:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(conteudo)
        print(f"[README] Mini README.md criado com sucesso em: {readme_path}")
    except Exception as e:
        print(f"[README] Erro ao criar README.md: {e}")


def executar_treinamento_yolo(
    treino: TreinoConfig,
    path_data_yaml: str,
    diretorio_treino: str,
    resume_flag: bool,
    modelo_base_nome: str,
    yolo_class=YOLO,
    hyperparameters: dict = None,
    hyperparameters_path: str = None,
    epochs: int = None,
    batch: int = None
) -> None:
    """Executa o treino do modelo (YOLO ou RT-DETR), gera gráficos, PDF de auditoria, cria README.md e limpa memória."""
    train_imgsz = treino.imgsz

    # Caminho do projeto e nome do experimento resolvidos
    project_dir = os.path.dirname(diretorio_treino)
    run_name = os.path.basename(diretorio_treino)

    # Identifica a classe do modelo (RTDETR para modelos RT-DETR, YOLO caso contrário)
    modelo_base_limpo = modelo_base_nome[:-3] if modelo_base_nome.endswith(".pt") else modelo_base_nome
    if modelo_base_limpo.lower() in ("rtdertl", "rtdert-l", "rtdetrl", "rtdert"):
        modelo_base_limpo = "rtdetr-l"
    eh_rtdetr = "rtdetr" in modelo_base_limpo.lower()

    if yolo_class is not None and yolo_class is not YOLO and yolo_class is not RTDETR:
        classe_modelo = yolo_class
    else:
        classe_modelo = RTDETR if eh_rtdetr else YOLO

    nome_classe = getattr(classe_modelo, "__name__", str(classe_modelo))
    if resume_flag:
        peso_last = os.path.join(diretorio_treino, "weights", "last.pt")
        print(f"[Iniciando] Retomando treino do modelo ({nome_classe}): {treino.nome_modelo} a partir de {peso_last}")
        model = classe_modelo(peso_last)
    else:
        eh_yaml = modelo_base_nome.endswith((".yaml", ".yml")) or os.path.isfile(modelo_base_nome)
        if eh_yaml and not modelo_base_nome.endswith(".pt"):
            print(f"[Iniciando] Carregando arquitetura customizada ({nome_classe}): {modelo_base_nome}")
            model = classe_modelo(modelo_base_nome)
            # Transferência de pesos compatíveis (warm-start)
            peso_base_warmstart = "rtdetr-l.pt" if eh_rtdetr else "yolo26n.pt"
            if os.path.exists(peso_base_warmstart):
                try:
                    from src.custom_model_search.model_utils import carregar_pesos_compativeis
                    carregar_pesos_compativeis(model, peso_base_warmstart)
                except Exception as e:
                    print(f"[Aviso] Falha ao carregar pesos compatíveis: {e}")
        else:
            peso_inicial = f"{modelo_base_limpo}.pt"
            print(f"[Iniciando] Carregando modelo base ({nome_classe}): {peso_inicial}")
            model = classe_modelo(peso_inicial)

    # Dicionário de argumentos de treinamento usando os padrões do Ultralytics
    train_args = {
        "data": path_data_yaml,
        "epochs": 100, 
        "batch": 16, # Padrão explícito do projeto
        "imgsz": train_imgsz, 
        "device": 0,            
        "project": project_dir, 
        "name": run_name,
        "resume": resume_flag,
        "amp": True,
        "plots": False,
        "patience": 20, # Early stop baseado em validação, 20% de 100
    }

    # Chaves que pertencem à infraestrutura ou metadados de outras execuções e não devem ser sobrescritas
    chaves_ignoradas = {"data", "project", "name", "save_dir", "cfg", "model", "mode", "task", "resume"}

    # Atualiza argumentos com hiperparâmetros informados
    if hyperparameters:
        for k, v in hyperparameters.items():
            if k not in chaves_ignoradas:
                train_args[k] = v

    # Sobrescrita explícita de épocas e batch (via CLI)
    if epochs is not None:
        train_args["epochs"] = epochs
    if batch is not None:
        train_args["batch"] = batch

    # Atualiza patience dinamicamente para 20% do total de épocas (com piso mínimo de 1)
    train_args["patience"] = max(1, int(train_args.get("epochs", 100) * 0.2))

    # Executa o treino
    model.train(**train_args)
    
    # Organiza os artefatos gerados nas pastas correspondentes
    print(f"\n[ORGANIZAÇÃO] Organizando artefatos gerados no diretório do modelo: {diretorio_treino}")
    try:
        organizar_artefatos(diretorio_treino)
        
        # Gera o results.png (curvas de Loss) a partir do results.csv
        csv_path = os.path.join(diretorio_treino, "metrics", "results.csv")
        if os.path.exists(csv_path):
            print("[GRÁFICOS] Gerando results.png com as curvas de loss...")
            plot_results(file=csv_path)
    except Exception as e:
        print(f"[ERRO] Erro ao organizar artefatos ou gerar curvas de loss: {e}")

    # Cria o mini README.md com informações sobre o treino/experimento
    salvar_readme_treinamento(
        diretorio_treino=diretorio_treino,
        hyperparameters_path=hyperparameters_path,
        dataset_nome=treino.nome_modelo,
        hyperparameters=hyperparameters
    )

    # Roda a auditoria completa pós-treino (gera gráficos, matrizes e o PDF final de métricas)
    weights_path = os.path.join(diretorio_treino, "weights", "best.pt")
    if os.path.exists(weights_path):
        print("\n[AUDITORIA] Executando pipeline de inferência para gerar relatório de métricas PDF...")
        try:
            from src.inferencia.inferir import run_inference_pipeline
            run_inference_pipeline(weights_path, path_data_yaml)
            
            # Copia o PDF gerado para a raiz do diretório do modelo
            inferencia_dirs = glob.glob(os.path.join(diretorio_treino, "teste_inferencia_*"))
            if inferencia_dirs:
                inferencia_dir = sorted(inferencia_dirs)[-1]
                pdf_origem = os.path.join(inferencia_dir, "relatorio_metricas.pdf")
                if os.path.exists(pdf_origem):
                    shutil.copy2(pdf_origem, os.path.join(diretorio_treino, "relatorio_metricas.pdf"))
                    print("[Sucesso] Relatório PDF de auditoria copiado para a raiz do modelo.")
        except Exception as e:
            print(f"[Aviso] Falha ao rodar pipeline de inferência/PDF: {e}")
    
    # --- ROTINA DE LIMPEZA DE MEMÓRIA ---
    print(f"[Limpeza] Liberando memória RAM e GPU pós-treino...")
    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
 

def executar_ciclo_completo_treino(
    treino: TreinoConfig,
    modelo_base_nome: str,
    dry_run: bool = False,
    preparar_dataset_fn=preparar_dataset,
    yolo_class=YOLO,
    hyperparameters: dict = None,
    hyperparameters_path: str = None,
    epochs: int = None,
    batch: int = None
) -> None:
    """Orquestra o ciclo completo de preparação, treinamento estruturado e avaliação de um modelo."""
    print(f"\n{'='*60}")
    print(f"[PREPARAÇÃO] Dataset: {treino.nome_yaml}")
    preparar_dataset_fn(treino.nome_yaml)
    
    path_data_yaml = treino.path_data_yaml
    if not os.path.exists(path_data_yaml):
        g = glob.glob(os.path.join(TREINO_DIR, "**", "data.yaml"), recursive=True)
        if g:
            path_data_yaml = g[0]
        else:
            print(f"[ERRO] data.yaml não encontrado em {TREINO_DIR} para {treino.nome_yaml}. Pulando...")
            return
            
    preparar_data_yaml_val_key(path_data_yaml)
    
    # Define caminhos estruturados com base no dataset e arquitetura
    project_dir, run_name, resume_flag = obter_diretorio_experimento(
        treino.nome_modelo, 
        modelo_base_nome, 
        "treino_normal",
        hp_dict=hyperparameters,
        hp_path=hyperparameters_path
    )
    diretorio_treino = os.path.join(project_dir, run_name)
    
    if dry_run:
        print(f"[DRY RUN] Treinamento pulado para {treino.nome_modelo}.")
    else:
        print(f"\n[TREINAMENTO] Iniciando treino estruturado em: {diretorio_treino}")
        executar_treinamento_yolo(
            treino=treino,
            path_data_yaml=path_data_yaml,
            diretorio_treino=diretorio_treino,
            resume_flag=resume_flag,
            modelo_base_nome=modelo_base_nome,
            yolo_class=yolo_class,
            hyperparameters=hyperparameters,
            hyperparameters_path=hyperparameters_path,
            epochs=epochs,
            batch=batch
        )

    print(f"[CONCLUSÃO] Pipeline para {treino.nome_modelo} finalizado.\n" + "-"*50)
    return diretorio_treino


def main():
    parser = argparse.ArgumentParser(description="Pipeline de Treinamento em lote.")
    parser.add_argument("--dry-run", action="store_true", help="Simula a execução sem treinar ou alterar arquivos.")
    parser.add_argument("-dataset", nargs="+", help="Lista de datasets a serem treinados. Ex: -dataset [dataset_v11, dataset_v12]")
    parser.add_argument("-model", type=str, help="Nome do modelo base a ser usado. Ex: -model yolo26n ou -model rtdetr-l")
    parser.add_argument("--hyperparameters", "-hp", type=str, help="Caminho para o arquivo YAML com hiperparâmetros de tuning.")
    parser.add_argument("--epochs", "-epochs", type=int, default=None, help="Número de épocas de treinamento (sobrescreve padrão/YAML).")
    parser.add_argument("--batch", "-batch", type=int, default=None, help="Tamanho do batch de treinamento (sobrescreve padrão/YAML).")
    args = parser.parse_args()
    dry_run = args.dry_run

    if not args.dataset:
        print("Erro: Você precisa informar um ou mais datasets para o treinamento.")
        print("Exemplo de uso: python src/treinamento/treinamento.py -dataset [dataset_v11, dataset_v12] -model yolo26n")
        return

    if not args.model:
        print("Erro: Você precisa informar o nome do modelo a ser usado.")
        print("Modelos suportados: família YOLO (ex: yolo11, yolo8, yolo5, yolo26n, etc) e família RT-DETR (ex: rtdetr-l, rtdetr-x, etc).")
        print("Exemplo de uso: python src/treinamento/treinamento.py -dataset dataset_v11 -model yolo26n")
        return

    if not args.hyperparameters:
        print("\n[ERRO] O argumento '-hp' / '--hyperparameters' é obrigatório!")
        print("Você deve especificar o caminho de um arquivo YAML de hiperparâmetros.")
        print("\nOs dois tipos de arquivos aceitos e seus comportamentos são:")
        print("  1. Para iniciar um NOVO treinamento:")
        print("     Passe o arquivo gerado pelo tuning contendo os melhores hiperparâmetros.")
        print("     Exemplo: -hp experimentos/dataset_v11/yolo26n/2026-07-15-H15-M01/best_hyperparameters.yaml")
        print("  2. Para RETOMAR um treinamento anterior (Resume):")
        print("     Passe o arquivo 'args.yaml' gerado no diretório do treino anterior.")
        print("     Exemplo: -hp Modelos/dataset_v11/yolo26l/treino_normal/2026-07-15-H21-M53/hyperparameters/args.yaml\n")
        return

    # Limpa os nomes de dataset caso o usuário tenha digitado algo como -dataset [dataset_v11, dataset_v12]
    cleaned_datasets = []
    for d in args.dataset:
        d = d.strip("[], ")
        if d:
            for sub_d in d.split(","):
                sub_d = sub_d.strip("[], ")
                if sub_d:
                    cleaned_datasets.append(sub_d)

    hyperparameters = None
    if args.hyperparameters:
        print(f"[Config] Carregando hiperparâmetros de: {args.hyperparameters}")
        with open(args.hyperparameters, 'r', encoding='utf-8') as f:
            hyperparameters = yaml.safe_load(f)

    # Cria a lista de datasets informados no argumento
    lista_treinos = carregar_lista_treinamentos(cleaned_datasets)
    
    if not lista_treinos:
        print("[AVISO] Nenhum dataset válido encontrado em Datasets/criados/ para treinamento.")
        return

    print(f"Encontrados {len(lista_treinos)} datasets para treinamento usando o modelo '{args.model}':")
    for t in lista_treinos:
        print(f" - {t.nome_modelo} (Config: {t.yaml_original})")

    for treino in lista_treinos:
        try:
            executar_ciclo_completo_treino(
                treino, 
                modelo_base_nome=args.model, 
                dry_run=dry_run, 
                hyperparameters=hyperparameters,
                hyperparameters_path=args.hyperparameters,
                epochs=args.epochs,
                batch=args.batch
            )
        except Exception as e:
            print(f"[ERRO BATCH] Falha catastrófica ao executar o pipeline para {treino.nome_modelo}: {e}")

    print("\n[Sucesso] Execução do lote concluída!")


if __name__ == "__main__":
    main()