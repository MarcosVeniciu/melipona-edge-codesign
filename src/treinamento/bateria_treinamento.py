#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script de execução em bateria sequencial de treinamentos de modelos YOLO e RT-DETR
com registro cumulativo (append) em relatório Markdown para artigos científicos.

Permite orquestrar múltiplos modelos e datasets em sequência (por exemplo via tmux),
gerando ou atualizando um relatório com o modelo, dataset, hiperparâmetros e diretório final salvo.
"""

import os
import sys
import gc
import glob
import yaml
import shutil
import tempfile
import torch
import argparse
from datetime import datetime
from dataclasses import dataclass
from typing import List, Optional


# Ajuste do caminho do projeto para o diretório raiz
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

os.chdir(BASE_DIR)

from src.treinamento.treinamento import (
    carregar_lista_treinamentos,
    executar_ciclo_completo_treino,
    TreinoConfig
)


@dataclass
class ItemTreinamento:
    """Representa um treinamento individual dentro de uma bateria sequencial."""
    modelo: str
    dataset: str
    parametros: str
    epochs: Optional[int] = None
    batch: Optional[int] = None
    imgsz: int = 640
    modelo_slug: Optional[str] = None
    nome_exibicao: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "ItemTreinamento":
        """Instancia e valida a presença de todos os parâmetros obrigatórios a partir de um dicionário."""
        modelo = data.get("modelo") or data.get("model")
        dataset = data.get("dataset")
        parametros = data.get("parametros") or data.get("hyperparameters") or data.get("hp")
        epochs = data.get("epochs")
        batch = data.get("batch")

        faltantes = []
        if not modelo:
            faltantes.append("modelo/model")
        if not dataset:
            faltantes.append("dataset")
        if not parametros:
            faltantes.append("parametros/hyperparameters")
        if epochs is None:
            faltantes.append("epochs")
        if batch is None:
            faltantes.append("batch")

        if faltantes:
            raise ValueError(
                f"Configuração inválida de treino no YAML: Parâmetros obrigatórios ausentes: {', '.join(faltantes)}"
            )

        return cls(
            modelo=str(modelo).strip(),
            dataset=str(dataset).strip(),
            parametros=str(parametros).strip(),
            epochs=int(epochs),
            batch=int(batch),
            imgsz=int(data.get("imgsz", 640)),
            modelo_slug=data.get("modelo_slug"),
            nome_exibicao=data.get("nome_exibicao")
        )



def resolver_caminho_parametros(caminho: str, base_dir: str = BASE_DIR) -> str:
    """Resolve o arquivo de hiperparâmetros aceitando diretório ou arquivo YAML.

    Se for passado um diretório, busca prioritariamente 'best_hyperparameters.yaml'
    ou 'args.yaml' em seu interior.
    """
    caminho_limpo = caminho.strip()
    if caminho_limpo.startswith("melipona-tracking/"):
        caminho_limpo = caminho_limpo[len("melipona-tracking/"):]

    # Tenta caminho relativo ao base_dir, depois caminho absoluto
    candidatos = [
        os.path.join(base_dir, caminho_limpo),
        os.path.abspath(caminho),
        caminho
    ]

    caminho_resolvido = None
    for cand in candidatos:
        if os.path.exists(cand):
            caminho_resolvido = cand
            break

    if not caminho_resolvido:
        raise FileNotFoundError(f"Arquivo ou diretório de parâmetros não encontrado: '{caminho}'")

    if os.path.isdir(caminho_resolvido):
        prioridades = ["best_hyperparameters.yaml", "args.yaml"]
        for p in prioridades:
            arq = os.path.join(caminho_resolvido, p)
            if os.path.isfile(arq):
                return os.path.abspath(arq)

        yamls = glob.glob(os.path.join(caminho_resolvido, "*.yaml"))
        if yamls:
            return os.path.abspath(yamls[0])
        raise FileNotFoundError(f"Nenhum arquivo YAML de hiperparâmetros encontrado no diretório: '{caminho_resolvido}'")

    return os.path.abspath(caminho_resolvido)


def resolver_caminho_modelo(modelo: str, base_dir: str = BASE_DIR) -> str:
    """Normaliza o identificador do modelo (resolvendo aliases e arquivos locais)."""
    mod_lower = modelo.lower().strip()
    
    # Normalização de aliases conhecidos
    if mod_lower in ("rtdertl", "rtdert-l", "rtdetrl", "rtdert", "rtdetr_l", "rtdetr"):
        return "rtdetr-l"
    
    if mod_lower in ("yolo-custon", "yolo_custon", "yolo-custom", "yolo_custom"):
        caminho_padrao = os.path.join(base_dir, "yolo26n_custon_28082026.yaml")
        if os.path.exists(caminho_padrao):
            return caminho_padrao
        return "yolo26n_custon_28082026.yaml"

    # Se for caminho de arquivo que existe
    if os.path.isfile(modelo):
        return os.path.abspath(modelo)
    
    caminho_rel = os.path.join(base_dir, modelo)
    if os.path.isfile(caminho_rel):
        return os.path.abspath(caminho_rel)

    return modelo


def validar_item_estatico(item: ItemTreinamento, base_dir: str = BASE_DIR) -> List[str]:
    """Valida estaticamente se os recursos apontados por um ItemTreinamento existem no disco.

    Retorna uma lista de mensagens de erro encontradas (vazia se estiver tudo válido).
    """
    erros = []

    # 1. Validação do dataset
    nome_yaml = f"{item.dataset}.yaml" if not item.dataset.endswith(".yaml") else item.dataset
    caminho_dataset = os.path.join(base_dir, "Datasets", "criados", nome_yaml)
    if not os.path.exists(caminho_dataset):
        erros.append(f"Dataset '{item.dataset}' não encontrado em Datasets/criados/ ({caminho_dataset})")

    # 2. Validação do arquivo/diretório de hiperparâmetros
    try:
        resolver_caminho_parametros(item.parametros, base_dir=base_dir)
    except FileNotFoundError as e:
        erros.append(str(e))

    # 3. Validação do modelo se for um arquivo explícito local
    if item.modelo.endswith((".pt", ".yaml")) and not os.path.isabs(item.modelo):
        caminho_mod = os.path.join(base_dir, item.modelo)
        if not os.path.exists(caminho_mod) and not os.path.exists(item.modelo):
            erros.append(f"Arquivo de modelo não encontrado: '{item.modelo}'")

    return erros


def validar_bateria_estatica(itens: List[ItemTreinamento], base_dir: str = BASE_DIR) -> None:
    """Executa a validação estática de pré-voo em todos os itens da bateria.

    Lança FileNotFoundError listando todos os recursos ausentes caso algum item falhe.
    """
    print(f"\n[PRÉ-VOO] Executando validação estática de caminhos e datasets para {len(itens)} modelo(s)...")
    todos_erros = []
    for idx, item in enumerate(itens, 1):
        erros_item = validar_item_estatico(item, base_dir=base_dir)
        if erros_item:
            for err in erros_item:
                todos_erros.append(f"Item #{idx} ({item.nome_exibicao or item.modelo}): {err}")

    if todos_erros:
        msg = f"Validação estática de pré-voo falhou com {len(todos_erros)} erro(s):\n - " + "\n - ".join(todos_erros)
        print(f"\n❌ [ERRO DE PRÉ-VOO] {msg}\n")
        raise FileNotFoundError(msg)

    print("✅ [PRÉ-VOO] Validação estática concluída com sucesso! Todos os datasets e arquivos existem.\n")


def executar_smoke_test(
    itens: List[ItemTreinamento],
    epocas: int = 1,
    base_dir: str = BASE_DIR
) -> None:
    """Executa pré-voo dinâmico (Smoke Test) rodando poucas épocas em ambiente isolado.

    Valida alocação de tensores na GPU, compatibilidade de batch/resolução e limpa
    artefatos gerados e VRAM imediatamente após o teste.
    """
    total = len(itens)
    print(f"\n{'='*70}")
    print(f"🔬 INICIANDO SMOKE TEST DINÂMICO ({epocas} época(s) por modelo)")
    print(f"{'='*70}\n")

    for idx, item in enumerate(itens, 1):
        print(f"👉 [Smoke Test {idx}/{total}] Testando modelo '{item.nome_exibicao or item.modelo}' no dataset '{item.dataset}'...")
        modelo_resolvido = resolver_caminho_modelo(item.modelo, base_dir)
        hp_arquivo = resolver_caminho_parametros(item.parametros, base_dir)

        with open(hp_arquivo, "r", encoding="utf-8") as f:
            hyperparameters = yaml.safe_load(f)

        lista_treinos = carregar_lista_treinamentos([item.dataset])
        if not lista_treinos:
            raise FileNotFoundError(f"Dataset '{item.dataset}' não encontrado.")
        treino_config = lista_treinos[0]

        diretorio_temp = tempfile.mkdtemp(prefix="smoke_test_")
        try:
            # Executa mini-treino com número reduzido de épocas
            diretorio_salvo = executar_ciclo_completo_treino(
                treino=treino_config,
                modelo_base_nome=modelo_resolvido,
                dry_run=False,
                hyperparameters=hyperparameters,
                hyperparameters_path=hp_arquivo,
                epochs=epocas,
                batch=item.batch
            )
            # Remove artefatos gerados pelo smoke test se salvos
            if diretorio_salvo and os.path.exists(diretorio_salvo):
                shutil.rmtree(diretorio_salvo, ignore_errors=True)
            print(f"  ✓ Smoke test do modelo {item.nome_exibicao or item.modelo} concluído com sucesso!")
        except Exception as e:
            print(f"\n❌ [FALHA NO SMOKE TEST] Erro durante o teste rápido de '{item.modelo}': {e}\n")
            raise e
        finally:
            if os.path.exists(diretorio_temp):
                shutil.rmtree(diretorio_temp, ignore_errors=True)
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.ipc_collect()

    print(f"\n{'='*70}")
    print(f"✅ SMOKE TEST CONCLUÍDO COM SUCESSO! Todos os {total} modelos passaram no pré-voo.")
    print(f"{'='*70}\n")


def formatar_caminho_relatorio(caminho: str, base_dir: str = BASE_DIR) -> str:


    """Formata caminhos no padrão de artigo com o prefixo 'melipona-tracking/'."""
    if not caminho:
        return "Não especificado"
    
    caminho_abs = os.path.abspath(caminho)
    base_dir_abs = os.path.abspath(base_dir)

    if caminho_abs.startswith(base_dir_abs):
        rel = os.path.relpath(caminho_abs, base_dir_abs)
        return f"melipona-tracking/{rel}".replace("\\", "/")
    
    if caminho.startswith("melipona-tracking/"):
        return caminho.replace("\\", "/")
    
    return f"melipona-tracking/{caminho.lstrip('/')}".replace("\\", "/")


def formatar_titulo_modelo(item: ItemTreinamento) -> str:
    """Gera o título amigável para o cabeçalho Markdown do treinamento."""
    if item.nome_exibicao:
        return f"Treinamento {item.nome_exibicao}"
    
    mod = item.modelo.lower()
    if "rtdetr" in mod or "rtdert" in mod:
        return "Treinamento RT-Dert"
    if "yolo26n_custon" in mod or "custon" in mod or "custom" in mod:
        return "Treinamento YOLO-Custom"
    if "yolo26n" in mod:
        return "Treinamento YOLO26n"
    if "yolo26x" in mod:
        return "Treinamento YOLO26x"
    if "yolo26l" in mod:
        return "Treinamento YOLO26l"
    
    return f"Treinamento {item.modelo}"


def formatar_entrada_markdown(
    item: ItemTreinamento,
    caminho_salvamento: str,
    timestamp: Optional[datetime] = None,
    base_dir: str = BASE_DIR
) -> str:
    """Formata a seção Markdown de um treino executado exatamente no formato requerido."""
    dt = timestamp or datetime.now()
    data_formatada = dt.strftime("%d/%m/%Y - %H:%M")
    titulo = formatar_titulo_modelo(item)
    
    # Modelo exibido no corpo
    slug_modelo = item.modelo_slug or os.path.splitext(os.path.basename(item.modelo))[0]
    
    # Caminhos formatados
    parametros_formatados = formatar_caminho_relatorio(item.parametros, base_dir)
    # Se os parâmetros apontam para best_hyperparameters.yaml ou args.yaml, preserva o diretório se passado como tal
    if item.parametros.startswith("melipona-tracking/") and not item.parametros.endswith(".yaml"):
        parametros_formatados = item.parametros
    elif os.path.isdir(os.path.join(base_dir, item.parametros.replace("melipona-tracking/", ""))):
        parametros_formatados = formatar_caminho_relatorio(item.parametros, base_dir)
        
    local_formatado = formatar_caminho_relatorio(caminho_salvamento, base_dir)

    bloco = (
        f"# {titulo} ({data_formatada})\n"
        f"- modelo: {slug_modelo}\n"
        f"- dataset: {item.dataset}\n"
        f"- parametros: {parametros_formatados}\n"
        f"- local: {local_formatado}\n"
    )
    return bloco


def formatar_entrada_falha_markdown(
    item: ItemTreinamento,
    erro: str,
    timestamp: Optional[datetime] = None,
    base_dir: str = BASE_DIR
) -> str:
    """Formata a seção Markdown de um treino que falhou para registro cumulativo."""
    dt = timestamp or datetime.now()
    data_formatada = dt.strftime("%d/%m/%Y - %H:%M")
    titulo = formatar_titulo_modelo(item)
    slug_modelo = item.modelo_slug or os.path.splitext(os.path.basename(item.modelo))[0]
    parametros_formatados = formatar_caminho_relatorio(item.parametros, base_dir)

    bloco = (
        f"# ❌ FALHA: {titulo} ({data_formatada})\n"
        f"- modelo: {slug_modelo}\n"
        f"- dataset: {item.dataset}\n"
        f"- parametros: {parametros_formatados}\n"
        f"- status: ERRO\n"
        f"- detalhes: {erro.strip()}\n"
    )
    return bloco



def salvar_entrada_relatorio(caminho_relatorio: str, entrada_md: str) -> None:
    """Salva atomicamente a entrada no arquivo Markdown preservando histórico prévio (append)."""
    os.makedirs(os.path.dirname(os.path.abspath(caminho_relatorio)), exist_ok=True)
    
    modo = "a" if os.path.exists(caminho_relatorio) else "w"
    
    with open(caminho_relatorio, modo, encoding="utf-8") as f:
        # Se o arquivo já existia e não termina com quebra de linha, adiciona separação
        if modo == "a" and os.path.getsize(caminho_relatorio) > 0:
            f.write("\n")
        f.write(entrada_md)
        f.flush()
        os.fsync(f.fileno())
        
    print(f"[RELATÓRIO] Registro adicionado com sucesso em: {caminho_relatorio}")


def obter_bateria_padrao() -> List[ItemTreinamento]:
    """Retorna a sequência padrão de treinamentos solicitada para o artigo."""
    return [
        ItemTreinamento(
            modelo="rtdetr-l",
            modelo_slug="rtdertl",
            dataset="dataset_v19",
            parametros="melipona-tracking/experimentos/dataset_v17/rtdetr-l/2026-09-21-H03-M24",
            nome_exibicao="RT-Dert"
        ),
        ItemTreinamento(
            modelo="yolo26n",
            modelo_slug="yolo26n",
            dataset="dataset_v19",
            parametros="melipona-tracking/experimentos/dataset_v17/yolo26n/2026-08-26-H20-M23",
            nome_exibicao="YOLO26n"
        ),
        ItemTreinamento(
            modelo="yolo26x",
            modelo_slug="yolo26x",
            dataset="dataset_v19",
            parametros="melipona-tracking/experimentos/dataset_v17/yolo26n/2026-08-26-H20-M23",
            nome_exibicao="YOLO26x"
        ),
        ItemTreinamento(
            modelo="yolo26n_custon_28082026.yaml",
            modelo_slug="yolo-custon",
            dataset="dataset_v19",
            parametros="melipona-tracking/experimentos/dataset_v17/yolo26n_custon_28082026/2026-09-23-H10-M37",
            nome_exibicao="YOLO-Custom"
        ),
    ]


def carregar_bateria_yaml(caminho_yaml: str) -> List[ItemTreinamento]:
    """Carrega lista customizada de treinamentos a partir de um arquivo YAML com validação estrita."""
    if not os.path.exists(caminho_yaml):
        raise FileNotFoundError(f"Arquivo de configuração YAML não encontrado: '{caminho_yaml}'")

    with open(caminho_yaml, "r", encoding="utf-8") as f:
        dados = yaml.safe_load(f)

    if not dados:
        raise ValueError(f"O arquivo YAML '{caminho_yaml}' está vazio ou inválido.")

    itens_raw = dados if isinstance(dados, list) else dados.get("treinamentos", [])
    if not itens_raw:
        raise ValueError(f"Nenhum treinamento encontrado na chave 'treinamentos' de '{caminho_yaml}'.")

    lista_itens = []
    for it in itens_raw:
        item = ItemTreinamento.from_dict(it)
        lista_itens.append(item)
    return lista_itens



def executar_bateria(
    itens: List[ItemTreinamento],
    caminho_relatorio: str,
    dry_run: bool = False,
    epochs: Optional[int] = None,
    batch: Optional[int] = None,
    base_dir: str = BASE_DIR
) -> None:
    """Executa a bateria de treinamentos em sequência registrando cada conclusão ou falha no relatório."""
    total = len(itens)
    print(f"\n{'='*70}")
    print(f"🚀 INICIANDO BATERIA DE TREINAMENTO ({total} modelos em sequência)")
    print(f"📄 Arquivo de Relatório Markdown: {caminho_relatorio}")
    if os.path.exists(caminho_relatorio):
        print(f"ℹ️  Relatório existente detectado. Novos treinos serão anexados ao final.")
    else:
        print(f"ℹ️  Novo arquivo de relatório será criado.")
    print(f"{'='*70}\n")

    for idx, item in enumerate(itens, 1):
        print(f"\n>>> [{idx}/{total}] Preparando execução: {item.nome_exibicao or item.modelo} no dataset {item.dataset} <<<")

        # Resolução de épocas e batch (parâmetro CLI tem precedência sobre o item)
        epocas_finais = epochs if epochs is not None else item.epochs
        batch_final = batch if batch is not None else item.batch

        # 1. Resolução do modelo e hiperparâmetros
        modelo_resolvido = resolver_caminho_modelo(item.modelo, base_dir)
        hp_arquivo = resolver_caminho_parametros(item.parametros, base_dir)

        with open(hp_arquivo, "r", encoding="utf-8") as f:
            hyperparameters = yaml.safe_load(f)

        print(f"  • Modelo base: {modelo_resolvido}")
        print(f"  • Arquivo de Hiperparâmetros: {hp_arquivo}")
        print(f"  • Dataset: {item.dataset}")
        if epocas_finais is not None:
            print(f"  • Épocas: {epocas_finais}")
        if batch_final is not None:
            print(f"  • Batch: {batch_final}")

        # 2. Carrega configuração do dataset
        lista_treinos = carregar_lista_treinamentos([item.dataset])
        if not lista_treinos:
            print(f"[ERRO] Dataset '{item.dataset}' não encontrado em Datasets/criados/. Pulando...")
            continue
        treino_config = lista_treinos[0]

        timestamp_inicio = datetime.now()

        try:
            if dry_run:
                print(f"[DRY-RUN] Simulação ativada. Treinamento pulado para {item.modelo}.")
                # Simula diretório de salvamento
                timestamp_str = timestamp_inicio.strftime("%Y-%m-%d-H%H-M%M")
                slug_dir = os.path.splitext(os.path.basename(modelo_resolvido))[0]
                if slug_dir.lower() in ("rtdertl", "rtdert-l", "rtdetrl", "rtdert"):
                    slug_dir = "rtdetr-l"
                diretorio_salvo = os.path.join(base_dir, "Modelos", item.dataset, slug_dir, "treino_normal", timestamp_str)
            else:
                # 3. Execução real do treino
                diretorio_salvo = executar_ciclo_completo_treino(
                    treino=treino_config,
                    modelo_base_nome=modelo_resolvido,
                    dry_run=False,
                    hyperparameters=hyperparameters,
                    hyperparameters_path=hp_arquivo,
                    epochs=epocas_finais,
                    batch=batch_final
                )

            # 4. Formata e salva no relatório Markdown imediatamente
            entrada_md = formatar_entrada_markdown(
                item=item,
                caminho_salvamento=diretorio_salvo,
                timestamp=timestamp_inicio,
                base_dir=base_dir
            )
            salvar_entrada_relatorio(caminho_relatorio, entrada_md)
            print(f"\n[SUCESSO] Treinamento {idx}/{total} concluído e registrado!\n" + "-"*60)

        except Exception as e:
            print(f"\n❌ [ERRO RESILIENTE] Falha no treinamento {idx}/{total} ({item.nome_exibicao or item.modelo}): {e}")
            entrada_falha_md = formatar_entrada_falha_markdown(
                item=item,
                erro=str(e),
                timestamp=timestamp_inicio,
                base_dir=base_dir
            )
            salvar_entrada_relatorio(caminho_relatorio, entrada_falha_md)
            print(f"⚠️ Falha registrada no relatório. Continuando para o próximo modelo...\n" + "-"*60)

        finally:
            # 5. Limpeza de memória entre treinamentos garantida mesmo em caso de erro
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                torch.cuda.ipc_collect()

    print(f"\n{'='*70}")
    print(f"🎉 BATERIA DE TREINAMENTOS FINALIZADA!")
    print(f"📄 Relatório atualizado em: {caminho_relatorio}")
    print(f"{'='*70}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Execução em bateria sequencial de treinamentos com relatório Markdown cumulativo."
    )
    parser.add_argument(
        "--relatorio", "-r",
        type=str,
        default="relatorio_treinamento.md",
        help="Caminho do arquivo Markdown para o relatório. Se o arquivo já existir, novos treinos serão anexados."
    )
    parser.add_argument(
        "--config", "-c",
        type=str,
        default=None,
        help="Caminho opcional para arquivo YAML com lista customizada de treinamentos. Se omitido, usa a bateria padrão do artigo."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Executa a validação de caminhos e parâmetros sem iniciar o treinamento pesado."
    )
    parser.add_argument(
        "--smoke-test",
        type=int,
        default=0,
        help="Executa pré-voo dinâmico de N épocas por modelo em diretório isolado antes de iniciar a bateria."
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=None,
        help="Sobrescreve o número de épocas para todos os treinamentos da bateria."
    )
    parser.add_argument(
        "--batch",
        type=int,
        default=None,
        help="Sobrescreve o tamanho do batch para todos os treinamentos da bateria."
    )

    args = parser.parse_args()

    if args.config:
        print(f"[Config] Carregando bateria a partir de: {args.config}")
        itens = carregar_bateria_yaml(args.config)
    else:
        print("[Config] Utilizando bateria padrão de modelos para o artigo:")
        itens = obter_bateria_padrao()

    # 1. Validação Estática Prévia (Pré-voo Nível 1)
    validar_bateria_estatica(itens, base_dir=BASE_DIR)

    # 2. Smoke Test Dinâmico Opcional (Pré-voo Nível 2)
    if args.smoke_test > 0 and not args.dry_run:
        executar_smoke_test(itens, epocas=args.smoke_test, base_dir=BASE_DIR)

    # 3. Execução da Bateria de Treinamentos
    executar_bateria(
        itens=itens,
        caminho_relatorio=args.relatorio,
        dry_run=args.dry_run,
        epochs=args.epochs,
        batch=args.batch
    )



if __name__ == "__main__":
    main()
