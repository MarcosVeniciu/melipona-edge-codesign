#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo para exportação de modelos YOLO treinados para TensorRT INT8 (PTQ)
e avaliação rigorosa de métricas (mAP50, mAP50-95, Precisão, Recall) em INT8.
"""

import os
import glob
import shutil
from typing import Dict, Any, Optional, Tuple
from ultralytics import YOLO


def exportar_tensorrt_int8(
    model_pt_path: str,
    data_yaml_path: str,
    imgsz: int = 720,
    batch: int = 1,
    destino_engine: Optional[str] = None
) -> str:
    """Exporta o modelo PyTorch para o formato TensorRT com quantização INT8.

    Args:
        model_pt_path: Caminho completo para o arquivo de pesos PyTorch (.pt).
        data_yaml_path: Caminho completo para o arquivo data.yaml do dataset (calibração).
        imgsz: Resolução da imagem de calibração/inferência (padrão: 720).
        batch: Tamanho de lote para o engine TensorRT (padrão: 1).
        destino_engine: Caminho opcional para mover o arquivo .engine final.

    Returns:
        Caminho absoluto do arquivo TensorRT .engine exportado.

    Raises:
        RuntimeError: Se a exportação falhar ou o engine não for gerado.
    """
    model_pt_path = os.path.abspath(model_pt_path)
    data_yaml_path = os.path.abspath(data_yaml_path)

    if not os.path.exists(model_pt_path):
        raise FileNotFoundError(f"Arquivo de pesos não encontrado: {model_pt_path}")
    if not os.path.exists(data_yaml_path):
        raise FileNotFoundError(f"Arquivo data.yaml não encontrado: {data_yaml_path}")

    model_dir = os.path.dirname(model_pt_path)
    print(f"\n[TensorRT INT8] Iniciando exportação de {os.path.basename(model_pt_path)}...")

    model = YOLO(model_pt_path)
    
    # Exportação com calibração INT8 e dynamic=True para compatibilidade com o validador
    exported_path = model.export(
        format="engine",
        int8=True,
        data=data_yaml_path,
        imgsz=imgsz,
        dynamic=True,
        batch=batch,
        simplify=True
    )

    # Identifica o caminho do arquivo gerado
    engine_file = None
    if exported_path and os.path.exists(exported_path):
        engine_file = exported_path
    else:
        # Fallback para busca padrão na pasta dos pesos
        default_engine = model_pt_path.replace(".pt", ".engine")
        if os.path.exists(default_engine):
            engine_file = default_engine

    if not engine_file or not os.path.exists(engine_file):
        raise RuntimeError(f"Falha na exportação TensorRT INT8: arquivo .engine não localizado em {model_dir}")

    # Se um destino específico foi fornecido, move o arquivo
    if destino_engine:
        destino_abs = os.path.abspath(destino_engine)
        os.makedirs(os.path.dirname(destino_abs), exist_ok=True)
        shutil.move(engine_file, destino_abs)
        engine_file = destino_abs

    print(f"[TensorRT INT8] Modelo INT8 gerado com sucesso: {engine_file}")

    # Limpa arquivos intermediários .onnx gerados na conversão
    onnx_files = glob.glob(os.path.join(model_dir, "*.onnx"))
    for f in onnx_files:
        try:
            os.remove(f)
        except Exception:
            pass

    return engine_file


def avaliar_modelo_int8(
    engine_path: str,
    data_yaml_path: str,
    imgsz: int = 720,
    split: str = "val"
) -> Dict[str, float]:
    """Avalia o modelo quantizado TensorRT INT8 no conjunto de validação.

    Args:
        engine_path: Caminho para o modelo .engine do TensorRT.
        data_yaml_path: Caminho para o arquivo data.yaml.
        imgsz: Resolução da imagem de validação (padrão: 720).
        split: Split do dataset a ser avaliado ('val' ou 'test').

    Returns:
        Dicionário com as métricas extraídas:
        - precision_int8
        - recall_int8
        - map50_int8
        - map50_95_int8
    """
    engine_path = os.path.abspath(engine_path)
    data_yaml_path = os.path.abspath(data_yaml_path)

    if not os.path.exists(engine_path):
        raise FileNotFoundError(f"Engine TensorRT não encontrado: {engine_path}")

    print(f"\n[TensorRT INT8] Validando modelo INT8: {os.path.basename(engine_path)} (imgsz={imgsz})...")

    model_engine = YOLO(engine_path, task="detect")
    metrics = model_engine.val(
        data=data_yaml_path,
        imgsz=imgsz,
        split=split,
        plots=False,
        batch=1
    )

    precision = float(metrics.box.mp) if hasattr(metrics.box, "mp") else 0.0
    recall = float(metrics.box.mr) if hasattr(metrics.box, "mr") else 0.0
    map50 = float(metrics.box.map50) if hasattr(metrics.box, "map50") else 0.0
    map50_95 = float(metrics.box.map) if hasattr(metrics.box, "map") else 0.0

    print(f"[TensorRT INT8] Resultados -> Precision: {precision:.4f} | Recall: {recall:.4f} | mAP50: {map50:.4f} | mAP50-95: {map50_95:.4f}")

    return {
        "precision_int8": precision,
        "recall_int8": recall,
        "map50_int8": map50,
        "map50_95_int8": map50_95
    }
