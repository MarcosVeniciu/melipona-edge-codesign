"""
Módulo para preparação, download e extração de datasets de treino.
"""

import os
import shutil
import zipfile
import re
import yaml
import requests
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

def carregar_config_dataset(nome_yaml: str) -> dict:
    """Carrega as configurações de metadados do dataset a partir de um arquivo YAML.

    Parameters
    ----------
    nome_yaml : str
        Nome do arquivo YAML (ex: 'dataset_v1.yaml') contido no diretório Datasets/criados.

    Returns
    -------
    dict
        Dicionário contendo os dados de configuração do dataset.

    Raises
    ------
    FileNotFoundError
        Se o arquivo YAML especificado não for encontrado em Datasets/criados.

    Domain Context
    --------------
    Consome os metadados versionados que controlam a origem e as características
    específicas do dataset que será utilizado no ciclo de treinamento.
    """
    # Business rule: Os arquivos de configuração de datasets gerados ficam na pasta Datasets/criados
    caminho_base = os.path.join("Datasets", "criados")
    caminho_completo = os.path.join(caminho_base, nome_yaml)

    if not os.path.exists(caminho_completo):
        raise FileNotFoundError(f"Configuração do dataset não encontrada em: {caminho_completo}")

    with open(caminho_completo, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    return config

def baixar_de_google_drive(file_id: str, destino: str) -> None:
    """Baixa um arquivo do Google Drive usando seu ID, tratando a confirmação de arquivos grandes.

    Parameters
    ----------
    file_id : str
        ID do arquivo no Google Drive.
    destino : str
        Caminho de destino local onde o arquivo baixado será salvo.

    Returns
    -------
    None
    """
    try:
        import gdown
        print(f"Usando gdown para baixar o arquivo do Google Drive (ID: {file_id})...")
        url = f'https://drive.google.com/uc?id={file_id}'
        gdown.download(url, destino, quiet=False)
        print("Download concluído com sucesso via gdown.")
        return
    except ImportError:
        print("Biblioteca 'gdown' não encontrada. Tentando via requests (pode falhar para arquivos grandes).")
        print("DICA: Instale o gdown com 'pip install gdown' para downloads mais estáveis.")

    url_base = "https://docs.google.com/uc?export=download"
    session = requests.Session()

    # Primeira requisição para tentar o download ou obter o token de confirmação de vírus
    response = session.get(url_base, params={"id": file_id}, stream=True)
    
    token = None
    # Tratar a confirmação do Google Drive para arquivos grandes
    for key, value in response.cookies.items():
        if key.startswith("download_warning"):
            token = value
            break

    if not token:
        # Fallback: procurar o token no corpo do HTML (mudança recente do Google Drive)
        match = re.search(r'confirm=([a-zA-Z0-9_-]+)', response.text)
        if match:
            token = match.group(1)

    if token:
        # Se um token de confirmação foi encontrado, faz uma nova requisição passando o token
        response = session.get(url_base, params={"id": file_id, "confirm": token}, stream=True)

    if response.status_code != 200:
        raise RuntimeError(f"Falha ao baixar do Google Drive. Status Code: {response.status_code}")

    # Faz o download do arquivo em blocos (streaming) mostrando progresso básico
    print(f"Baixando arquivo do Google Drive (ID: {file_id}) para {destino}...")
    with open(destino, "wb") as f:
        for chunk in response.iter_content(chunk_size=1024 * 1024):  # 1MB chunks
            if chunk:
                f.write(chunk)
    print("Download concluído com sucesso.")

def preparar_dataset(nome_yaml: str) -> None:
    """Orquestra a preparação do dataset: limpa o diretório de treino, copia/baixa o zip e o extrai.

    Parameters
    ----------
    nome_yaml : str
        Nome do arquivo YAML de metadados do dataset.

    Returns
    -------
    None

    Domain Context
    --------------
    Garante que o diretório Datasets/em_treino contique apenas os dados correspondentes
    ao dataset selecionado, limpo de treinos anteriores e pronto para o YOLO.
    """
    # 1. Carrega a configuração
    config = carregar_config_dataset(nome_yaml)
    dataset_base = config.get("dataset_base")
    file_id = config.get("gdrive_file_id")
    origem = config.get("origem")

    if not dataset_base:
        raise ValueError("O campo 'dataset_base' não foi especificado no YAML.")

    diretorio_destino = os.path.join("Datasets", "em_treino")
    zip_nome = f"{dataset_base}.zip"
    caminho_zip_temp = os.path.join(diretorio_destino, zip_nome)

    # Business rule: Garantir que a pasta Datasets/em_treino esteja limpa e exista
    if os.path.exists(diretorio_destino):
        print(f"Limpando diretório de treino existente em: {diretorio_destino}")
        shutil.rmtree(diretorio_destino)
    os.makedirs(diretorio_destino, exist_ok=True)

    # 2. Localiza ou baixa o arquivo ZIP
    sucesso_local = False
    gdrive_mount = os.getenv("GOOGLE_DRIVE_MOUNT_PATH")

    # Business rule: Priorizar o cache do Google Drive localmente montado se configurado
    if gdrive_mount and os.path.exists(gdrive_mount):
        caminho_local_gdrive = os.path.join(gdrive_mount, zip_nome)
        if os.path.exists(caminho_local_gdrive):
            print(f"Encontrado dataset local no drive montado: {caminho_local_gdrive}")
            print(f"Copiando {zip_nome} para {caminho_zip_temp}...")
            shutil.copy(caminho_local_gdrive, caminho_zip_temp)
            sucesso_local = True
        else:
            print(f"Dataset {zip_nome} não encontrado em {gdrive_mount}. Buscando via download...")
    else:
        print("GOOGLE_DRIVE_MOUNT_PATH não configurado ou inacessível. Baixando via rede...")

    if not sucesso_local:
        if origem == "google_drive" and file_id:
            baixar_de_google_drive(file_id, caminho_zip_temp)
        else:
            raise ValueError(f"Origem desconhecida ou ID do Drive ausente no arquivo {nome_yaml}")

    # 3. Extrai o ZIP do dataset
    print(f"Extraindo {caminho_zip_temp} para {diretorio_destino}...")
    try:
        from tqdm import tqdm
    except ImportError:
        # Fallback caso tqdm não esteja instalado (YOLO costuma instalar)
        def tqdm(iterable, **kwargs): return iterable

    with zipfile.ZipFile(caminho_zip_temp, 'r') as zip_ref:
        membros = zip_ref.namelist()
        for membro in tqdm(membros, desc="Extraindo arquivos"):
            zip_ref.extract(membro, diretorio_destino)
    print("Extração concluída.")

    # 4. Remove o ZIP temporário para economizar espaço
    if os.path.exists(caminho_zip_temp):
        os.remove(caminho_zip_temp)
        print("Arquivo ZIP temporário removido.")

    # 5. Patch data.yaml (Fix paths for Roboflow datasets)
    data_yaml_path = os.path.join(diretorio_destino, "data.yaml")
    if os.path.exists(data_yaml_path):
        try:
            with open(data_yaml_path, 'r', encoding='utf-8') as f:
                content = f.read()
            # Substitui as referências relativas ('../') para caminhos locais relativos à própria pasta
            content = content.replace('../train/', 'train/')
            content = content.replace('../valid/', 'valid/')
            content = content.replace('../test/', 'test/')
            content = content.replace('../val/', 'val/')
            
            # Força o path base para o diretório atual para evitar confusões de resolução do YOLO
            if 'path:' not in content:
                content += f"\npath: {os.path.abspath(diretorio_destino)}\n"
                
            with open(data_yaml_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print("Caminhos do data.yaml corrigidos para o escopo local.")
        except Exception as e:
            print(f"Aviso: Não foi possível corrigir caminhos no data.yaml: {e}")

if __name__ == "__main__":
    # Teste de execução isolado
    import sys
    test_yaml = sys.argv[1] if len(sys.argv) > 1 else "dataset_v1.yaml"
    try:
        preparar_dataset(test_yaml)
    except Exception as e:
        print(f"Erro durante a preparação do dataset: {e}")
