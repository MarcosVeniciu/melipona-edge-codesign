#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Orquestrador de Busca de Escalas Discretas do YOLO26 P3-Only com Optuna.
Executa treinamento com warm-start de pesos, exportação TensorRT INT8,
cálculo de fitness com penalidade de GFLOPs, logging síncrono em CSV
e relatório completo de inferência (PDF) para os TOP-3 modelos.
"""

import os
import sys
import glob
import time
import shutil
import argparse
import datetime
import yaml
import torch
import optuna
from typing import Dict, Any, List, Optional, Tuple, Set
from ultralytics import YOLO

# Ajuste do caminho do projeto para o diretório raiz
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

os.chdir(BASE_DIR)

from src.prepara_dataset.prepara_dataset import preparar_dataset
from src.inferencia.inferir import run_inference_pipeline
from src.custom_model_search.model_utils import (
    gerar_yaml_trial,
    calcular_flops_e_params,
    carregar_pesos_compativeis,
    limpar_memoria_gpu
)
from src.custom_model_search.export_and_eval import (
    exportar_tensorrt_int8,
    avaliar_modelo_int8
)
from src.custom_model_search.csv_logger import TrialCSVLogger

# ==============================================================================
# CONFIGURAÇÕES PADRÃO DO ESPAÇO DE BUSCA DISCRETO (100 COMBINAÇÕES)
# ==============================================================================
# 5 depths x 5 widths x 4 max_channels = 100 combinações únicas
DEPTH_CHOICES: List[float] = [0.15, 0.20, 0.25, 0.33, 0.50]
WIDTH_CHOICES: List[float] = [0.10, 0.125, 0.15, 0.20, 0.25]
MAX_CHANNELS_CHOICES: List[int] = [256, 384, 512, 1024]

# Configuração do Trial 0 (Baseline de referência do YOLO26n)
TRIAL_0_BASELINE: Dict[str, Any] = {
    "depth": 0.50,
    "width": 0.25,
    "max_channels": 1024
}

GFLOPS_BASE_REF: float = 6.1  # GFLOPs de referência do YOLO26n padrão


def carregar_hiperparametros(caminho_yaml: str) -> Dict[str, Any]:
    """Carrega o arquivo de hiperparâmetros fixos de treino."""
    if not os.path.exists(caminho_yaml):
        raise FileNotFoundError(f"Arquivo de hiperparâmetros não encontrado em: {caminho_yaml}")
    with open(caminho_yaml, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return config or {}


class SingleRankingManager:
    """Gerencia os TOP-K modelos para um critério específico (INT8 ou FP32)."""

    def __init__(self, target_dir: str, k: int = 3, nome_criterio: str = "INT8"):
        self.target_dir = os.path.abspath(target_dir)
        self.k = k
        self.nome_criterio = nome_criterio
        self.top_records: List[Dict[str, Any]] = []
        os.makedirs(self.target_dir, exist_ok=True)

    def atualizar(
        self,
        trial_id: int,
        score: float,
        best_pt_path: str,
        best_engine_path: str,
        yaml_path: str,
        trial_data: Dict[str, Any]
    ) -> bool:
        """Avalia se o trial entra no Top-K deste critério e gerencia os arquivos salvos."""
        is_top = False
        if len(self.top_records) < self.k:
            is_top = True
        elif score > min(r["score"] for r in self.top_records):
            is_top = True

        if is_top:
            pasta_trial = os.path.join(self.target_dir, f"trial_{trial_id:03d}")
            os.makedirs(pasta_trial, exist_ok=True)

            # Copia os pesos principais e configs
            dst_pt = os.path.join(pasta_trial, "best.pt")
            dst_engine = os.path.join(pasta_trial, "best_int8.engine")
            dst_yaml = os.path.join(pasta_trial, "model_config.yaml")

            if os.path.exists(best_pt_path):
                shutil.copy2(best_pt_path, dst_pt)
            if os.path.exists(best_engine_path):
                shutil.copy2(best_engine_path, dst_engine)
            if os.path.exists(yaml_path):
                shutil.copy2(yaml_path, dst_yaml)

            record = {
                "trial_id": trial_id,
                "score": score,
                "folder": pasta_trial,
                "best_pt": dst_pt,
                "best_engine": dst_engine,
                "yaml": dst_yaml,
                "data": trial_data
            }
            self.top_records.append(record)

            # Ordena decrescente por score
            self.top_records.sort(key=lambda x: x["score"], reverse=True)

            # Remove modelos excedentes que saíram do Top-K deste ranking
            while len(self.top_records) > self.k:
                removido = self.top_records.pop()
                if os.path.exists(removido["folder"]):
                    try:
                        shutil.rmtree(removido["folder"])
                        print(f"[{self.nome_criterio}] Removido modelo descartado do Top-{self.k}: {removido['folder']}")
                    except Exception as e:
                        print(f"[{self.nome_criterio}] Erro ao limpar pasta: {e}")

            return True
        return False


class DualRankingManager:
    """Gerencia a persistência independente dos TOP-K modelos em dois critérios distintos:

    1. ranking_int8: Critério Realista de Deploy em Borda (TensorRT INT8)
       - Focado na fidelidade real de execução e resiliência à quantização PTQ.
       - Base de referência empírica: 0.9393 mAP50 e 0.5772 mAP50-95.
       
    2. ranking_fp32: Critério Rígido / Arquitetural (PyTorch FP32)
       - Focado na capacidade pura de aprendizado e representação do grafo em 720p.
       - Base de referência: 0.9771 mAP50 e 0.5949 mAP50-95.
    """

    def __init__(self, top_dir: str, k: int = 3):
        self.top_dir = os.path.abspath(top_dir)
        self.k = k
        self.int8_manager = SingleRankingManager(
            os.path.join(self.top_dir, "ranking_int8"), k=k, nome_criterio="Ranking INT8 (Borda)"
        )
        self.fp32_manager = SingleRankingManager(
            os.path.join(self.top_dir, "ranking_fp32"), k=k, nome_criterio="Ranking FP32 (Rígido)"
        )

    def atualizar_duplo(
        self,
        trial_id: int,
        fitness_fp32: float,
        fitness_int8: float,
        best_pt_path: str,
        best_engine_path: str,
        yaml_path: str,
        trial_data: Dict[str, Any]
    ) -> Tuple[bool, bool]:
        """Atualiza simultaneamente os rankings INT8 e FP32."""
        entrou_int8 = self.int8_manager.atualizar(
            trial_id, fitness_int8, best_pt_path, best_engine_path, yaml_path, trial_data
        )
        entrou_fp32 = self.fp32_manager.atualizar(
            trial_id, fitness_fp32, best_pt_path, best_engine_path, yaml_path, trial_data
        )
        return entrou_int8, entrou_fp32



def executar_busca_escalas(
    dataset_name: str = "dataset_v17.yaml",
    caminho_hyperparams: str = "experimentos/dataset_v17/yolo26n/2026-08-26-H20-M23/best_hyperparameters.yaml",
    n_trials: int = 100,
    n_jobs: int = 1,
    epochs: int = 50,
    patience: int = 10,
    batch: int = 32,
    imgsz: int = 720,
    lambda_flops: float = 0.005,
    min_map50: float = 0.950,
    top_k: int = 3,
    device: str = "0",
    usar_warmstart: bool = True
) -> str:
    """Executa a busca arquitetural completa com Optuna.

    Returns:
        Caminho da pasta do experimento gerado.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d-H%H-M%M")
    pasta_experimento = os.path.join("experimentos", "custom_p3_optuna", timestamp)
    pasta_top_models = os.path.join(pasta_experimento, "top_models")
    pasta_trials_temp = os.path.join(pasta_experimento, "trials_temp")
    caminho_csv = os.path.join(pasta_experimento, "trials_summary.csv")
    caminho_db = os.path.join(pasta_experimento, "optuna_study.db")

    os.makedirs(pasta_experimento, exist_ok=True)
    os.makedirs(pasta_trials_temp, exist_ok=True)

    print("=" * 80)
    print(f"🚀 INICIANDO OTIMIZAÇÃO DE ESCALAS YOLO26 P3-ONLY (OPTUNA)")
    print(f"📁 Pasta do Experimento: {pasta_experimento}")
    print(f"🎯 Total de Trials: {n_trials} | Concorrência (n_jobs): {n_jobs}")
    print(f"🖼️  Resolução: {imgsz}x{imgsz} | Épocas por Trial: {epochs} | Batch: {batch}")
    print(f"⚖️  Penalidade de GFLOPs (lambda): {lambda_flops}")
    print("=" * 80)

    # 1. Prepara dataset
    print(f"\n[Dataset] Preparando {dataset_name}...")
    preparar_dataset(dataset_name)
    data_yaml_path = os.path.abspath("Datasets/em_treino/data.yaml")
    if not os.path.exists(data_yaml_path):
        raise FileNotFoundError(f"Arquivo data.yaml não gerado em: {data_yaml_path}")

    # 2. Carrega hiperparâmetros fixos
    hiperparams_fixos = carregar_hiperparametros(caminho_hyperparams)
    print(f"[Hiperparâmetros] Carregados {len(hiperparams_fixos)} parâmetros de: {caminho_hyperparams}")

    # Salva cópia das configurações de busca no experimento
    config_busca = {
        "dataset": dataset_name,
        "caminho_hyperparams_origem": caminho_hyperparams,
        "n_trials": n_trials,
        "n_jobs": n_jobs,
        "epochs": epochs,
        "patience": patience,
        "batch": batch,
        "imgsz": imgsz,
        "lambda_flops": lambda_flops,
        "min_map50": min_map50,
        "top_k": top_k,
        "device": device,
        "usar_warmstart": usar_warmstart,
        "depth_choices": DEPTH_CHOICES,
        "width_choices": WIDTH_CHOICES,
        "max_channels_choices": MAX_CHANNELS_CHOICES,
        "hyperparameters": hiperparams_fixos
    }
    with open(os.path.join(pasta_experimento, "search_config.yaml"), "w", encoding="utf-8") as f:
        yaml.dump(config_busca, f, sort_keys=False)

    # 3. Inicializa Gerenciadores
    csv_logger = TrialCSVLogger(caminho_csv)
    top_manager = DualRankingManager(pasta_top_models, k=top_k)
    template_yaml_path = os.path.abspath("src/custom_model_search/yolo26_custom_p3.yaml")

    # 4. Configura banco Optuna e Estudo
    storage_url = f"sqlite:///{os.path.abspath(caminho_db)}"
    study = optuna.create_study(
        study_name="yolo26_p3_scale_search",
        storage=storage_url,
        direction="maximize",
        load_if_exists=True,
        sampler=optuna.samplers.TPESampler(seed=42)
    )

    # Enfileira o Trial 0 fixo na baseline YOLO26n
    study.enqueue_trial(TRIAL_0_BASELINE)

    # 5. Função Objetivo do Optuna
    def objective(trial: optuna.Trial) -> float:
        trial_id = trial.number
        inicio_tempo = time.time()
        print(f"\n{'='*30} TRIAL {trial_id:03d} / {n_trials:03d} {'='*30}")

        # Amostragem das variáveis discretas
        depth = trial.suggest_categorical("depth", DEPTH_CHOICES)
        width = trial.suggest_categorical("width", WIDTH_CHOICES)
        max_channels = trial.suggest_categorical("max_channels", MAX_CHANNELS_CHOICES)

        print(f"[Trial {trial_id:03d}] Escalas selecionadas -> depth: {depth}, width: {width}, max_channels: {max_channels}")

        pasta_trial_temp = os.path.join(pasta_trials_temp, f"trial_{trial_id:03d}")
        os.makedirs(pasta_trial_temp, exist_ok=True)
        yaml_trial_path = os.path.join(pasta_trial_temp, f"yolo26_p3_trial_{trial_id:03d}.yaml")

        # Gera YAML com as escalas do trial
        gerar_yaml_trial(template_yaml_path, depth, width, max_channels, yaml_trial_path)

        trial_status = "SUCCESS"
        error_msg = ""
        precision_pt = 0.0
        recall_pt = 0.0
        map50_pt = 0.0
        map50_95_pt = 0.0
        precision_int8 = 0.0
        recall_int8 = 0.0
        map50_int8 = 0.0
        map50_95_int8 = 0.0
        gflops = 0.0
        params = 0
        fitness_fp32 = 0.0
        fitness_int8 = 0.0
        fitness_score = 0.0

        try:
            # Instancia o modelo customizado
            model = YOLO(yaml_trial_path)

            # Warm-start com pesos do YOLO26n
            if usar_warmstart:
                carregar_pesos_compativeis(model, "yolo26n.pt")

            # Calcula GFLOPs e parâmetros
            gflops, params = calcular_flops_e_params(model, imgsz=imgsz)
            print(f"[Trial {trial_id:03d}] Arquitetura compilada: {params:,} parâmetros | {gflops:.2f} GFLOPs")

            # Configura argumentos de treinamento mesclando hiperparâmetros fixos
            pasta_trial_abs = os.path.abspath(pasta_trial_temp)
            train_args = {
                "data": data_yaml_path,
                "epochs": epochs,
                "patience": patience,
                "batch": batch,
                "imgsz": imgsz,
                "device": device,
                "project": pasta_trial_abs,
                "name": "train",
                "exist_ok": True,
                "amp": True,
                "workers": max(2, 8 // max(1, n_jobs)),
                "verbose": False,
                "plots": False
            }

            # Injeta hiperparâmetros fixos
            for k, v in hiperparams_fixos.items():
                if k not in ["data", "model", "epochs", "batch", "imgsz", "device", "project", "name"]:
                    train_args[k] = v

            # Executa Treinamento
            print(f"[Trial {trial_id:03d}] Treinando por {epochs} épocas...")
            results = model.train(**train_args)

            # Localiza o melhor checkpoint PyTorch de forma robusta
            best_pt_path = None
            save_dir_trainer = getattr(model.trainer, "save_dir", None)
            if save_dir_trainer and os.path.exists(os.path.join(str(save_dir_trainer), "weights", "best.pt")):
                best_pt_path = os.path.join(str(save_dir_trainer), "weights", "best.pt")
            elif os.path.exists(os.path.join(pasta_trial_abs, "train", "weights", "best.pt")):
                best_pt_path = os.path.join(pasta_trial_abs, "train", "weights", "best.pt")
            else:
                # Busca recursiva na pasta do trial e em runs/detect
                candidatos = (
                    glob.glob(os.path.join(pasta_trial_abs, "**", "best.pt"), recursive=True) +
                    glob.glob(os.path.join("runs", "detect", "**", f"trial_{trial_id:03d}", "**", "best.pt"), recursive=True)
                )
                if candidatos and os.path.exists(candidatos[0]):
                    best_pt_path = os.path.abspath(candidatos[0])

            if not best_pt_path or not os.path.exists(best_pt_path):
                raise FileNotFoundError(f"Checkpoint best.pt não encontrado após o treino do trial {trial_id:03d}.")

            print(f"[Trial {trial_id:03d}] Checkpoint localizados em: {best_pt_path}")

            # Extrai métricas do modelo treinado (PyTorch FP32/FP16)
            if hasattr(results, "results_dict") and results.results_dict:
                rd = results.results_dict
                precision_pt = float(rd.get("metrics/precision(B)", 0.0))
                recall_pt = float(rd.get("metrics/recall(B)", 0.0))
                map50_pt = float(rd.get("metrics/mAP50(B)", 0.0))
                map50_95_pt = float(rd.get("metrics/mAP50-95(B)", 0.0))
            else:
                # Validação direta caso results_dict não esteja disponível
                val_res = model.val(data=data_yaml_path, imgsz=imgsz, split="val", plots=False)
                precision_pt = float(val_res.box.mp)
                recall_pt = float(val_res.box.mr)
                map50_pt = float(val_res.box.map50)
                map50_95_pt = float(val_res.box.map)

            print(f"[Trial {trial_id:03d}] PyTorch FP32 -> mAP50: {map50_pt:.4f} | mAP50-95: {map50_95_pt:.4f}")

            # Exporta para TensorRT INT8 com calibração PTQ
            dst_engine = os.path.join(pasta_trial_temp, "best_int8.engine")
            engine_path = exportar_tensorrt_int8(
                model_pt_path=best_pt_path,
                data_yaml_path=data_yaml_path,
                imgsz=imgsz,
                batch=1,
                destino_engine=dst_engine
            )

            # Valida modelo quantizado em INT8
            metrics_int8_dict = avaliar_modelo_int8(
                engine_path=engine_path,
                data_yaml_path=data_yaml_path,
                imgsz=imgsz,
                split="val"
            )

            precision_int8 = metrics_int8_dict["precision_int8"]
            recall_int8 = metrics_int8_dict["recall_int8"]
            map50_int8 = metrics_int8_dict["map50_int8"]
            map50_95_int8 = metrics_int8_dict["map50_95_int8"]

            # =========================================================================
            # CÁLCULO DOS DOIS CRITÉRIOS DE FITNESS
            # =========================================================================
            # CRITÉRIO 1: Fitness FP32 (Rígido / Capacidade Arquitetural Pura em 720p)
            # Mede a capacidade pura do grafo de aprender e generalizar sem ruído de quantização.
            # Referência de corte: Modelo completo YOLO26n FP32 (0.9771 mAP50 e 0.5949 mAP50-95).
            score_base_fp32 = (0.7 * map50_pt + 0.3 * map50_95_pt) - (lambda_flops * gflops)
            fitness_fp32 = max(0.0, score_base_fp32)

            # CRITÉRIO 2: Fitness INT8 (Realista / Deploy em Borda Hailo-8 / TensorRT)
            # Mede a fidelidade e resiliência à quantização PTQ com calibração em 720p.
            # Referência de corte: Modelo completo YOLO26n INT8 (0.9393 mAP50 e 0.5772 mAP50-95).
            # Salvaguarda: Se mAP50_INT8 < min_map50 em treinos >= 10 épocas, zera o fitness.
            score_base_int8 = (0.7 * map50_int8 + 0.3 * map50_95_int8) - (lambda_flops * gflops)
            if epochs >= 10 and map50_int8 < min_map50:
                fitness_int8 = 0.0
                print(f"[Trial {trial_id:03d} - AVISO] mAP50 INT8 ({map50_int8:.4f}) abaixo do piso ({min_map50:.4f}). Fitness INT8 zerado.")
            else:
                fitness_int8 = max(0.0, score_base_int8)

            fitness_score = fitness_int8  # Score principal para guiar a busca bayesiana

            print(f"[Trial {trial_id:03d}] 🏆 Fitness -> INT8 (Borda): {fitness_int8:.5f} | FP32 (Rígido): {fitness_fp32:.5f} | GFLOPs: {gflops:.2f}")

            trial_data = {
                "trial_id": trial_id,
                "depth": depth,
                "width": width,
                "max_channels": max_channels,
                "params": params,
                "gflops": gflops,
                "precision_pt": precision_pt,
                "recall_pt": recall_pt,
                "map50_pt": map50_pt,
                "map50_95_pt": map50_95_pt,
                "precision_int8": precision_int8,
                "recall_int8": recall_int8,
                "map50_int8": map50_int8,
                "map50_95_int8": map50_95_int8,
                "fitness_fp32": fitness_fp32,
                "fitness_int8": fitness_int8,
                "fitness_score": fitness_score,
                "train_time_sec": round(time.time() - inicio_tempo, 2),
                "status": trial_status,
                "error_msg": error_msg
            }

            # Atualiza o DualRankingManager (persiste Top-K em ranking_int8/ e ranking_fp32/)
            entrou_int8, entrou_fp32 = top_manager.atualizar_duplo(
                trial_id=trial_id,
                fitness_fp32=fitness_fp32,
                fitness_int8=fitness_int8,
                best_pt_path=best_pt_path,
                best_engine_path=engine_path,
                yaml_path=yaml_trial_path,
                trial_data=trial_data
            )
            if entrou_int8:
                print(f"[Trial {trial_id:03d}] ⭐ NOVO TOP-{top_k} MODELO NO RANKING INT8 (BORDA)!")
            if entrou_fp32:
                print(f"[Trial {trial_id:03d}] 🌟 NOVO TOP-{top_k} MODELO NO RANKING FP32 (RÍGIDO)!")

        except Exception as e:
            trial_status = "FAILED"
            error_msg = str(e)
            fitness_fp32 = -1.0
            fitness_int8 = -1.0
            fitness_score = -1.0
            print(f"[Trial {trial_id:03d} - ERRO] {e}")
            import traceback
            traceback.print_exc()

        finally:
            tempo_total = round(time.time() - inicio_tempo, 2)
            # Registra no CSV síncrono com ambos os scores
            csv_logger.registrar_trial({
                "trial_id": trial_id,
                "depth": depth,
                "width": width,
                "max_channels": max_channels,
                "params": params,
                "gflops": gflops,
                "precision_pt": precision_pt,
                "recall_pt": recall_pt,
                "map50_pt": map50_pt,
                "map50_95_pt": map50_95_pt,
                "precision_int8": precision_int8,
                "recall_int8": recall_int8,
                "map50_int8": map50_int8,
                "map50_95_int8": map50_95_int8,
                "fitness_fp32": fitness_fp32,
                "fitness_int8": fitness_int8,
                "fitness_score": fitness_score,
                "train_time_sec": tempo_total,
                "status": trial_status,
                "error_msg": error_msg
            })

            # Limpeza do diretório temporário do trial para economizar disco
            if os.path.exists(pasta_trial_temp):
                try:
                    shutil.rmtree(pasta_trial_temp)
                except Exception:
                    pass

            limpar_memoria_gpu()

        return fitness_score

    # 6. Execução da Otimização Optuna
    try:
        study.optimize(objective, n_trials=n_trials, n_jobs=n_jobs)
    except KeyboardInterrupt:
        print("\n[Aviso] Otimização interrompida manualmente pelo usuário. Processando modelos salvos...")

    # 7. Pós-Processamento: Salva Melhores Escalas
    print("\n" + "=" * 80)
    print("🏁 OTIMIZAÇÃO CONCLUÍDA!")
    print("=" * 80)

    try:
        best_trial = study.best_trial
        print(f"\n🌟 MELHOR TRIAL GERAL: #{best_trial.number}")
        print(f"   Fitness: {best_trial.value:.5f}")
        print(f"   Parâmetros: {best_trial.params}")

        with open(os.path.join(pasta_experimento, "best_scales.yaml"), "w", encoding="utf-8") as f:
            yaml.dump({
                "best_trial_id": best_trial.number,
                "fitness_score": best_trial.value,
                "scales": best_trial.params
            }, f, sort_keys=False)
    except Exception as e:
        print(f"[Aviso] Falha ao extrair best_trial do study: {e}")

    # 8. Execução da Auditoria de Inferência (PDF) para os Modelos Salvos em Ambos os Rankings
    print("\n" + "=" * 80)
    print(f"📊 GERANDO RELATÓRIOS COMPLETOS DE INFERÊNCIA PARA OS MODELOS DOS DOIS RANKINGS")
    print("=" * 80)

    modelos_auditados = set()

    for categoria, manager in [("INT8 (Borda)", top_manager.int8_manager), ("FP32 (Rígido)", top_manager.fp32_manager)]:
        print(f"\n--- Processando {categoria} (Top-{top_k}) ---")
        for rank, rec in enumerate(manager.top_records, start=1):
            pt_path = rec["best_pt"]
            if os.path.exists(pt_path) and pt_path not in modelos_auditados:
                modelos_auditados.add(pt_path)
                print(f"[Inferência {categoria} Top-{rank}] Executando auditoria para: {pt_path}")
                try:
                    run_inference_pipeline(
                        weights_path=pt_path,
                        data_yaml_path=data_yaml_path,
                        conf_threshold=0.001,
                        device=int(device) if device.isdigit() else device
                    )
                    print(f"[Inferência {categoria} Top-{rank}] Relatório PDF gerado com sucesso.")
                except Exception as e:
                    print(f"[Aviso {categoria} Top-{rank}] Falha ao executar inferência: {e}")

    print("\n" + "=" * 80)
    print(f"✅ PROCESSO FINALIZADO!")
    print(f"📁 Todos os resultados e Top-{top_k} modelos estão salvos em:")
    print(f"   {pasta_experimento}")
    print(f"📄 Resumo dos Trials salvo em: {caminho_csv}")
    print("=" * 80 + "\n")

    return pasta_experimento



def main():
    parser = argparse.ArgumentParser(description="Busca de Escalas YOLO26 P3-Only com Optuna e TensorRT INT8")
    parser.add_argument("--dataset", type=str, default="dataset_v17.yaml", help="Nome do dataset (ex: dataset_v17.yaml)")
    parser.add_argument("--hyperparams", type=str, default="experimentos/dataset_v17/yolo26n/2026-08-26-H20-M23/best_hyperparameters.yaml", help="Caminho do arquivo de hiperparâmetros fixos")
    parser.add_argument("--n-trials", type=int, default=100, help="Número de trials a executar (default: 100)")
    parser.add_argument("--n-jobs", type=int, default=1, help="Número de workers concorrentes do Optuna (default: 1)")
    parser.add_argument("--epochs", type=int, default=50, help="Número de épocas por trial (default: 50)")
    parser.add_argument("--patience", type=int, default=10, help="Patience para early stopping (default: 10)")
    parser.add_argument("--batch", type=int, default=32, help="Tamanho do batch de treino (default: 32)")
    parser.add_argument("--imgsz", type=int, default=720, help="Resolução da imagem (default: 720)")
    parser.add_argument("--lambda-flops", type=float, default=0.005, help="Fator de penalidade de GFLOPs no fitness (default: 0.005)")
    parser.add_argument("--min-map50", type=float, default=0.950, help="Piso mínimo rígido de mAP50 INT8 para aceitação (default: 0.950)")
    parser.add_argument("--top-k", type=int, default=3, help="Quantidade de melhores modelos para preservar e gerar PDF (default: 3)")
    parser.add_argument("--device", type=str, default="0", help="ID da GPU ou 'cpu' (default: '0')")
    parser.add_argument("--no-warmstart", action="store_true", help="Desativa o carregamento de pesos pré-treinados yolo26n.pt")

    args = parser.parse_args()

    executar_busca_escalas(
        dataset_name=args.dataset,
        caminho_hyperparams=args.hyperparams,
        n_trials=args.n_trials,
        n_jobs=args.n_jobs,
        epochs=args.epochs,
        patience=args.patience,
        batch=args.batch,
        imgsz=args.imgsz,
        lambda_flops=args.lambda_flops,
        min_map50=args.min_map50,
        top_k=args.top_k,
        device=args.device,
        usar_warmstart=not args.no_warmstart
    )


if __name__ == "__main__":
    main()
