#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para exportar modelos YOLO treinados para o formato TensorRT (.engine).
Suporta exportação em FP32, FP16 e Int8 (utilizando calibração com dataset).
"""

import os
import sys
import shutil
import argparse
from ultralytics import YOLO

# Ajuste do caminho do projeto para o diretório raiz
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)

# Muda o diretório de trabalho para a raiz do projeto para garantir
# que caminhos relativos de datasets e configurações funcionem
os.chdir(BASE_DIR)

from src.prepara_dataset.prepara_dataset import preparar_dataset

def main():
    parser = argparse.ArgumentParser(description="Exporta um modelo YOLO para formatos TensorRT (FP32, FP16, Int8)")
    parser.add_argument("-model", "--model", type=str, required=True, help="Caminho para o modelo original (.pt)")
    parser.add_argument("-dataset", "--dataset", type=str, required=True, help="Nome do dataset (ex: dataset_v15)")
    parser.add_argument("-batch", "--batch", type=int, default=128, help="Batch size máximo para a engine TensorRT (default: 128)")
    
    args = parser.parse_args()
    
    model_path = os.path.abspath(args.model)
    if not os.path.exists(model_path):
        print(f"Erro: O modelo especificado não foi encontrado em: {model_path}")
        sys.exit(1)
        
    dataset_name = args.dataset
    if not dataset_name.endswith('.yaml'):
        dataset_name += '.yaml'
        
    print(f"--- Preparando dataset '{dataset_name}' ---")
    preparar_dataset(dataset_name)
    
    data_yaml_path = os.path.join("Datasets", "em_treino", "data.yaml")
    if not os.path.exists(data_yaml_path):
        print(f"Erro: O arquivo de configuração do dataset não foi gerado em: {data_yaml_path}")
        sys.exit(1)
        
    print(f"\n--- Carregando modelo YOLO de {model_path} ---")
    model = YOLO(model_path)
    
    model_dir = os.path.dirname(model_path)
    engine_dir = os.path.join(model_dir, "engine_models")
    os.makedirs(engine_dir, exist_ok=True)
    
    # Nota sobre INT4:
    # A exportação nativa do Ultralytics YOLO atualmente não possui suporte para INT4 para TensorRT de forma direta (apenas FP32, FP16 e INT8).
    
    # 1. Exportando em FP32
    print("\n--- Exportando para TensorRT FP32 ---")
    try:
        # Nota: dynamic=True é suportado por TensorRT nas versões recentes da Ultralytics
        exported_fp32 = model.export(format="engine", dynamic=True, batch=args.batch)
        if exported_fp32 and os.path.exists(exported_fp32):
            dest_fp32 = os.path.join(engine_dir, "best_fp32.engine")
            shutil.move(exported_fp32, dest_fp32)
            print(f"Sucesso: TensorRT FP32 salvo em {dest_fp32}")
        else:
            default_path = model_path.replace(".pt", ".engine")
            if os.path.exists(default_path):
                dest_fp32 = os.path.join(engine_dir, "best_fp32.engine")
                shutil.move(default_path, dest_fp32)
                print(f"Sucesso: TensorRT FP32 salvo em {dest_fp32}")
            else:
                print("Erro: Não foi possível localizar o modelo FP32 exportado.")
    except Exception as e:
        print(f"Falha na exportação TensorRT FP32: {e}")
        
    # 2. Exportando em FP16
    print("\n--- Exportando para TensorRT FP16 ---")
    try:
        exported_fp16 = model.export(format="engine", half=True, dynamic=True, batch=args.batch)
        if exported_fp16 and os.path.exists(exported_fp16):
            dest_fp16 = os.path.join(engine_dir, "best_fp16.engine")
            shutil.move(exported_fp16, dest_fp16)
            print(f"Sucesso: TensorRT FP16 salvo em {dest_fp16}")
        else:
            default_path = model_path.replace(".pt", ".engine")
            if os.path.exists(default_path):
                dest_fp16 = os.path.join(engine_dir, "best_fp16.engine")
                shutil.move(default_path, dest_fp16)
                print(f"Sucesso: TensorRT FP16 salvo em {dest_fp16}")
            else:
                print("Erro: Não foi possível localizar o modelo FP16 exportado.")
    except Exception as e:
        print(f"Falha na exportação TensorRT FP16: {e}")

    # 3. Exportando em Int8
    print("\n--- Exportando para TensorRT Int8 ---")
    try:
        # Passa o data.yaml para calibração de quantização Int8 no TensorRT
        exported_int8 = model.export(format="engine", int8=True, data=data_yaml_path, dynamic=True, batch=args.batch)
        if exported_int8 and os.path.exists(exported_int8):
            dest_int8 = os.path.join(engine_dir, "best_int8.engine")
            shutil.move(exported_int8, dest_int8)
            print(f"Sucesso: TensorRT Int8 salvo em {dest_int8}")
        else:
            default_path = model_path.replace(".pt", ".engine")
            if os.path.exists(default_path):
                dest_int8 = os.path.join(engine_dir, "best_int8.engine")
                shutil.move(default_path, dest_int8)
                print(f"Sucesso: TensorRT Int8 salvo em {dest_int8}")
            else:
                print("Erro: Não foi possível localizar o modelo Int8 exportado.")
    except Exception as e:
        print(f"Falha na exportação TensorRT Int8: {e}")

    # Limpeza de arquivos intermediários ONNX
    print("\n--- Limpando arquivos intermediários ONNX ---")
    import glob
    onnx_files = glob.glob(os.path.join(model_dir, "*.onnx"))
    for f in onnx_files:
        try:
            os.remove(f)
            print(f"Removido arquivo intermediário: {os.path.basename(f)}")
        except Exception as e:
            print(f"Aviso: Não foi possível remover {f}: {e}")

    print(f"\nProcesso finalizado. Modelos exportados em: {engine_dir}")

if __name__ == "__main__":
    main()
