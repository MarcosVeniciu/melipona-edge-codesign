#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Utilitários de manipulação de modelos YOLO26 customizados, injeção de escalas,
cálculo de GFLOPs/parâmetros e carregamento de pesos pré-treinados.
"""

import os
import gc
import yaml
import torch
from typing import Tuple, Dict, Any
from ultralytics import YOLO


def gerar_yaml_trial(
    base_yaml_path: str,
    depth: float,
    width: float,
    max_channels: int,
    output_yaml_path: str
) -> str:
    """Gera um arquivo YAML de arquitetura customizada com as escalas do trial.

    Args:
        base_yaml_path: Caminho para o template base (yolo26_custom_p3.yaml).
        depth: Fator de profundidade (depth_multiple).
        width: Fator de largura (width_multiple).
        max_channels: Número máximo de canais.
        output_yaml_path: Caminho de saída para o YAML do trial.

    Returns:
        Caminho absoluto do YAML gerado.
    """
    with open(base_yaml_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # Injeta a tupla de escalas customizadas
    if "scales" not in config:
        config["scales"] = {}
    
    config["scales"]["custom"] = [float(depth), float(width), int(max_channels)]

    os.makedirs(os.path.dirname(os.path.abspath(output_yaml_path)), exist_ok=True)
    with open(output_yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, sort_keys=False, default_flow_style=None)

    return os.path.abspath(output_yaml_path)


def calcular_flops_e_params(
    model: YOLO,
    imgsz: int = 720
) -> Tuple[float, int]:
    """Calcula GFLOPs e contagem de parâmetros para o modelo na resolução informada.

    Args:
        model: Instância do modelo YOLO da Ultralytics.
        imgsz: Resolução da imagem de entrada (padrão: 720).

    Returns:
        Tupla (gflops, params).
    """
    try:
        info = model.info(detailed=False, imgsz=imgsz)
        # info retorna tupla (layers, params, gradients, gflops)
        if isinstance(info, (tuple, list)) and len(info) >= 4:
            params = int(info[1])
            gflops = float(info[3])
            return gflops, params
    except Exception as e:
        print(f"[Aviso] Falha ao extrair info direta do modelo: {e}")

    # Fallback calculando parâmetros diretamente do PyTorch
    params = sum(p.numel() for p in model.model.parameters())
    # Estimativa de baseline caso GFLOPs falhe
    gflops = 0.0
    return gflops, params


def carregar_pesos_compativeis(
    model: YOLO,
    pesos_base: str = "yolo26n.pt"
) -> bool:
    """Carrega cirurgicamente os pesos compatíveis do modelo base pré-treinado.

    Args:
        model: Instância do modelo YOLO instanciado a partir do YAML customizado.
        pesos_base: Caminho para os pesos pré-treinados de referência.

    Returns:
        True se os pesos foram carregados com sucesso, False caso contrário.
    """
    if not os.path.exists(pesos_base):
        print(f"[Aviso] Pesos base {pesos_base} não encontrados. Treinando from scratch.")
        return False

    try:
        print(f"[ModelUtils] Transferindo pesos compatíveis de {pesos_base}...")
        model.load(pesos_base)
        print("[ModelUtils] Pesos compatíveis transferidos com sucesso.")
        return True
    except Exception as e:
        print(f"[Aviso] Falha na transferência de pesos pré-treinados: {e}. Seguindo com inicialização padrão.")
        return False


def limpar_memoria_gpu() -> None:
    """Força coleta de lixo do Python e esvazia cache de memória CUDA."""
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
