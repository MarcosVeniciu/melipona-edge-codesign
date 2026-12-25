# -*- coding: utf-8 -*-
"""
Script de Avaliação de Modelos .hef (Hailo NPU) no Dataset de Validação (Raspberry Pi 5).

Métricas extraídas:
- Precision, Recall, F1-Score, AP50 (mAP@0.5), AP50-95 (mAP@0.5:0.95)
- Desempenho de hardware: Tempo total de avaliação, tempo médio de inferência (ms) e FPS.

Os resultados são salvos e anexados em formato CSV e README.md.
"""

import os
import sys
import argparse
import time
from datetime import datetime
from typing import List, Dict, Any, Tuple
import yaml
import cv2
import numpy as np
import pandas as pd

# Ajuste de caminho para importar utilitários do projeto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.utils.eval_metrics_calculator import compute_metrics_coco
from src.utils.path_utils import resolver_caminho

DEFAULT_DATASET_CONFIG = os.path.join(BASE_DIR, "Datasets", "em_treino", "data.yaml")
DEFAULT_OUTPUT_BASE = os.path.join(BASE_DIR, "resultados_avaliacao", "validacao_hef")

# Suporte ao SDK Nativo Hailo
try:
    from hailo_platform import (HEF, VDevice, HailoStreamInterface, InferVStreams, 
                                ConfigureParams, InputVStreamParams, OutputVStreamParams, FormatType)
    HAILO_AVAILABLE = True
except ImportError:
    HAILO_AVAILABLE = False


def _gerar_ancoras_hailo(imgsz_w: int = 640, imgsz_h: int = 640, strides: List[int] = None) -> Tuple[np.ndarray, np.ndarray]:
    """Gera matrizes de âncoras e strides para decodificação de redes YOLOv8/v11 sem NPU post-process embutido."""
    if strides is None:
        strides = [8, 16, 32]
    anchors = []
    stride_tensor = []
    for s in strides:
        grid_h = imgsz_h // s
        grid_w = imgsz_w // s
        for y in range(grid_h):
            for x in range(grid_w):
                anchors.append([x + 0.5, y + 0.5])
                stride_tensor.append(s)
    return np.array(anchors, dtype=np.float32), np.array(stride_tensor, dtype=np.float32)



def carregar_config_dataset(data_yaml: str) -> Tuple[str, Dict[int, str]]:
    """Lê o arquivo data.yaml e retorna a pasta de imagens de validação e o mapeamento de classes."""
    data_yaml = resolver_caminho(data_yaml)
    if not os.path.exists(data_yaml):
        raise FileNotFoundError(f"❌ Arquivo data.yaml não encontrado em: {data_yaml}")

    with open(data_yaml, "r", encoding="utf-8") as f:
        data_cfg = yaml.safe_load(f)

    val_path = data_cfg.get("val")
    if not val_path:
        raise ValueError("❌ O arquivo data.yaml não especifica o campo 'val'.")

    # Resolve caminho relativo ao data.yaml se necessário
    if not os.path.isabs(val_path):
        val_dir = os.path.abspath(os.path.join(os.path.dirname(data_yaml), val_path))
    else:
        val_dir = val_path

    names = data_cfg.get("names", {})
    if isinstance(names, list):
        class_map = {idx: name for idx, name in enumerate(names)}
    elif isinstance(names, dict):
        class_map = {int(k): str(v) for k, v in names.items()}
    else:
        class_map = {0: "object"}

    return val_dir, class_map


def carregar_ground_truth_yolo(label_path: str, img_width: int, img_height: int) -> List[Dict[str, Any]]:
    """Carrega anotações Ground Truth em formato YOLO (.txt) e converte para caixas absolutas [x1, y1, x2, y2]."""
    gts = []
    if not os.path.exists(label_path):
        return gts

    with open(label_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 5:
                continue
            cls_id = int(parts[0])
            x_c, y_c, w, h = float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])

            # Converte de coordenadas normalizadas [0, 1] para pixels absolutos
            x1 = float((x_c - w / 2) * img_width)
            y1 = float((y_c - h / 2) * img_height)
            x2 = float((x_c + w / 2) * img_width)
            y2 = float((y_c + h / 2) * img_height)

            gts.append({
                "class_id": cls_id,
                "box": [x1, y1, x2, y2]
            })

    return gts


def extrair_nome_modelo_hef(model_path: str) -> str:
    """Retorna uma identificação amigável do modelo .hef."""
    abs_path = os.path.abspath(model_path)
    partes = abs_path.split(os.sep)
    if "weights" in partes:
        idx = partes.index("weights")
        if idx > 0:
            nome_run = partes[idx - 1]
            nome_pai = partes[idx - 2] if idx >= 2 else ""
            return f"{nome_pai}/{nome_run}" if nome_pai else nome_run
    
    dir_name = os.path.basename(os.path.dirname(abs_path))
    if dir_name:
        return dir_name
    return os.path.splitext(os.path.basename(abs_path))[0]


from src.inferencia.hailo_inference_pipeline import (
    HailoUnifiedPipeline, FrameMemoryQueue, HardwareTelemetry, gerar_ancoras_hailo
)


class HailoRunner:
    """Gerenciador de Inferência Hailo NPU usando o pipeline unificado e modular de alto desempenho."""

    def __init__(self, model_path: str, imgsz: int = 640, imgsz_w: int = None, imgsz_h: int = None):
        self.model_path = model_path
        w = imgsz_w or imgsz
        h = imgsz_h or imgsz
        if isinstance(imgsz, (list, tuple)) and len(imgsz) >= 2:
            w, h = imgsz[0], imgsz[1]

        self.pipeline = HailoUnifiedPipeline(model_path, imgsz_w=int(w), imgsz_h=int(h))
        self.is_hailo = self.pipeline.is_hailo
        self.imgsz_w = self.pipeline.imgsz_w
        self.imgsz_h = self.pipeline.imgsz_h
        self.network_group = self.pipeline.network_group
        self.network_group_params = self.pipeline.network_group_params
        self.input_vstreams_params = self.pipeline.input_vstreams_params
        self.output_vstreams_params = self.pipeline.output_vstreams_params
        self.input_name = self.pipeline.input_name
        self.anchors = self.pipeline.anchors
        self.strides = self.pipeline.strides

    def infer(self, image_bgr: np.ndarray, infer_pipeline=None, conf_thres: float = 0.25, nms_thres: float = 0.45) -> List[Dict[str, Any]]:
        """Executa a inferência na imagem e retorna predições em [{box: [x1,y1,x2,y2], conf: float, class_id: int}]."""
        if self.is_hailo:
            if infer_pipeline is not None:
                self.pipeline.infer_pipeline = infer_pipeline
            return self.pipeline.infer_single(image_bgr, conf_thresh=conf_thres, nms_thresh=nms_thres)
        return []

    def infer_tensor_preformatado(
        self,
        tensor_rgb: np.ndarray,
        w_orig: int,
        h_orig: int,
        infer_pipeline=None,
        conf_thres: float = 0.25,
        nms_thres: float = 0.45
    ) -> List[Dict[str, Any]]:
        """
        Ingestão direta de tensor contíguo uint8 RGB sem overhead de I/O ou resize durante a inferência.
        Escala as caixas detectadas de volta para as dimensões originais (w_orig, h_orig).
        """
        if not self.is_hailo:
            return []

        pipeline_to_use = infer_pipeline if infer_pipeline is not None else self.pipeline.infer_pipeline
        if pipeline_to_use is None:
            return []

        # View com dimensão de batch (1, H, W, 3) sem cópia de memória
        input_tensor = tensor_rgb[np.newaxis, ...] if tensor_rgb.ndim == 3 else tensor_rgb
        dets_batch = self.pipeline.infer_batch(
            input_tensor,
            conf_thresh=conf_thres,
            nms_thresh=nms_thres,
            infer_pipeline=pipeline_to_use
        )

        if not dets_batch or not dets_batch[0]:
            return []

        dets = dets_batch[0]
        if w_orig != self.imgsz_w or h_orig != self.imgsz_h:
            sx = w_orig / float(self.imgsz_w)
            sy = h_orig / float(self.imgsz_h)
            for d in dets:
                box = d["box"]
                d["box"] = [
                    float(box[0] * sx),
                    float(box[1] * sy),
                    float(box[2] * sx),
                    float(box[3] * sy),
                ]
        return dets


def avaliar_modelo_validacao_hef(
    weights_path: str,
    data_yaml: str = DEFAULT_DATASET_CONFIG,
    output_csv: str = None,
    device: str = "hailo",
    conf_thres: float = 0.25,
    imgsz: int = 640,
    imgsz_w: int = None,
    imgsz_h: int = None
) -> pd.DataFrame:
    """Executa a avaliação completa do modelo .hef no dataset de validação e gera relatórios."""
    timestamp_dt = datetime.now()
    timestamp_folder = timestamp_dt.strftime("%Y-%m-%d_%Hh%M")
    timestamp_str = timestamp_dt.strftime("%Y-%m-%d %H:%M:%S")

    w_res = imgsz_w if imgsz_w is not None else imgsz
    h_res = imgsz_h if imgsz_h is not None else imgsz

    if output_csv is None:
        out_dir = os.path.join(DEFAULT_OUTPUT_BASE, timestamp_folder)
        os.makedirs(out_dir, exist_ok=True)
        output_csv = os.path.join(out_dir, "metricas_modelos_validacao_hef.csv")
    else:
        out_dir = os.path.dirname(os.path.abspath(output_csv))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)

    weights_path = resolver_caminho(weights_path)
    data_yaml = resolver_caminho(data_yaml)

    val_dir, class_map = carregar_config_dataset(data_yaml)
    print(f"\n🚀 Iniciando avaliação do modelo HEF (Hailo): {weights_path}")
    print(f"📦 Dataset de validação: {val_dir}")
    print(f"⚙️ Dispositivo: {device} | Resolução: {w_res}x{h_res} | Conf Threshold: {conf_thres}")

    runner = HailoRunner(weights_path, imgsz_w=w_res, imgsz_h=h_res)

    # Coleta lista de imagens de validação
    valid_extensions = (".jpg", ".jpeg", ".png", ".bmp")
    img_files = [f for f in os.listdir(val_dir) if f.lower().endswith(valid_extensions)] if os.path.exists(val_dir) else []
    print(f"📸 Total de imagens de validação encontradas: {len(img_files)}")

    # OTIMIZAÇÃO 2 & 3: Pré-carregamento contíguo em RAM (Elimina gargalo de MicroSD e cv2.resize no loop)
    print(f"\n-> [1/2] Pré-carregando e redimensionando {len(img_files)} imagens de validação na memória RAM...")
    dados_validacao = []
    label_dir = os.path.join(os.path.dirname(val_dir), "labels")
    if not os.path.exists(label_dir):
        label_dir = val_dir

    for img_name in img_files:
        img_path = os.path.join(val_dir, img_name)
        img_id = os.path.splitext(img_name)[0]
        image = cv2.imread(img_path)
        if image is None:
            continue
        h_orig, w_orig = image.shape[:2]

        label_path = os.path.join(label_dir, f"{img_id}.txt")
        gts = carregar_ground_truth_yolo(label_path, w_orig, h_orig)

        # Redimensionamento prévio para a resolução nativa da NPU (736x736)
        if w_orig != runner.imgsz_w or h_orig != runner.imgsz_h:
            img_resized = cv2.resize(image, (runner.imgsz_w, runner.imgsz_h))
        else:
            img_resized = image

        # Buffer contíguo uint8 RGB pronto para DMA PCIe
        rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
        tensor_contiguo = np.ascontiguousarray(rgb, dtype=np.uint8)

        dados_validacao.append({
            "img_id": img_id,
            "tensor": tensor_contiguo,
            "w_orig": w_orig,
            "h_orig": h_orig,
            "gts": gts
        })

    print(f"   ✅ {len(dados_validacao)} imagens pré-alocadas na RAM. Loop de inferência 100% livre de I/O de disco!\n")

    all_predictions = []
    all_ground_truths = []
    inference_times = []

    # Prepara pipeline Hailo se aplicável
    if runner.is_hailo:
        activate_ctx = runner.network_group.activate()
        infer_ctx = InferVStreams(runner.network_group, runner.input_vstreams_params, runner.output_vstreams_params)
        activate_ctx.__enter__()
        infer_pipeline = infer_ctx.__enter__()
        runner.pipeline.infer_pipeline = infer_pipeline
    else:

        infer_pipeline = None

    start_total = time.time()
    try:
        print(f"-> [2/2] Executando inferência direta na NPU Hailo-8L via PCIe Gen 3.0...")
        for item in dados_validacao:
            img_id = item["img_id"]
            w_orig = item["w_orig"]
            h_orig = item["h_orig"]

            for g in item["gts"]:
                all_ground_truths.append({
                    "img_id": img_id,
                    "class_id": g["class_id"],
                    "box": g["box"]
                })

            # Medição estrita de inferência e NMS (sem overhead de disco/resize)
            t0 = time.perf_counter()
            preds = runner.infer_tensor_preformatado(
                item["tensor"],
                w_orig=w_orig,
                h_orig=h_orig,
                infer_pipeline=infer_pipeline,
                conf_thres=conf_thres
            )
            t_inf = (time.perf_counter() - t0) * 1000.0
            inference_times.append(t_inf)

            for p in preds:
                all_predictions.append({
                    "img_id": img_id,
                    "class_id": p["class_id"],
                    "conf": p["conf"],
                    "box": p["box"]
                })
    finally:
        if runner.is_hailo and infer_pipeline is not None:
            infer_ctx.__exit__(None, None, None)
            activate_ctx.__exit__(None, None, None)

    total_eval_time = time.time() - start_total
    avg_inf_time = float(np.mean(inference_times)) if len(inference_times) > 0 else 0.0
    fps = 1000.0 / avg_inf_time if avg_inf_time > 0 else 0.0

    # Computa Métricas COCO (Precision, Recall, F1, AP50, AP50-95)
    metrics_map = compute_metrics_coco(all_predictions, all_ground_truths, class_map)
    nome_modelo_id = extrair_nome_modelo_hef(weights_path)

    resolucao_str = f"{runner.imgsz_w}x{runner.imgsz_h}"

    rows = []
    # Linha Global TODAS
    linha_global = {
        "data_execucao": timestamp_str,
        "modelo": nome_modelo_id,
        "weights_path": weights_path,
        "classe": "TODAS",
        "precision": metrics_map["TODAS"]["precision"],
        "recall": metrics_map["TODAS"]["recall"],
        "f1_score": metrics_map["TODAS"]["f1_score"],
        "ap50": metrics_map["TODAS"]["ap50"],
        "ap50_95": metrics_map["TODAS"]["ap50_95"],
        "batch_size": 1,
        "imgsz": resolucao_str,
        "imgsz_w": runner.imgsz_w,
        "imgsz_h": runner.imgsz_h,
        "device": device,
        "tempo_medio_inf_ms": round(avg_inf_time, 2),
        "fps": round(fps, 2)
    }
    rows.append(linha_global)

    # Linhas Individuais por Classe
    for cls_name in class_map.values():
        if cls_name in metrics_map:
            m = metrics_map[cls_name]
            rows.append({
                "data_execucao": timestamp_str,
                "modelo": nome_modelo_id,
                "weights_path": weights_path,
                "classe": cls_name,
                "precision": m["precision"],
                "recall": m["recall"],
                "f1_score": m["f1_score"],
                "ap50": m["ap50"],
                "ap50_95": m["ap50_95"],
                "batch_size": 1,
                "imgsz": resolucao_str,
                "imgsz_w": runner.imgsz_w,
                "imgsz_h": runner.imgsz_h,
                "device": device,
                "tempo_medio_inf_ms": round(avg_inf_time, 2),
                "fps": round(fps, 2)
            })

    df_novo = pd.DataFrame(rows)

    if os.path.exists(output_csv):
        df_existente = pd.read_csv(output_csv, encoding="utf-8-sig")
        df_final = pd.concat([df_existente, df_novo], ignore_index=True)
    else:
        df_final = df_novo

    df_final.to_csv(output_csv, index=False, encoding="utf-8-sig")

    print("\n" + "=" * 70)
    print(f"📊 AVALIAÇÃO DO MODELO HEF FINALIZADA COM SUCESSO!")
    print(f"💾 Resultados salvos em: {output_csv}")
    print(f"⚡ Latência média: {avg_inf_time:.2f} ms | FPS estimador: {fps:.2f}")
    print("=" * 70)
    print(df_novo[["modelo", "classe", "precision", "recall", "f1_score", "ap50", "ap50_95", "fps"]].to_string(index=False))
    print("=" * 70 + "\n")

    return df_novo


def carregar_bateria_yaml(yaml_path: str) -> dict:
    if not os.path.exists(yaml_path):
        raise FileNotFoundError(f"❌ Arquivo de bateria YAML não encontrado: {yaml_path}")
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def executar_bateria_validacao_hef(yaml_path: str, diretorio_exato_cli: bool = False):
    """Executa uma bateria de testes definida em um arquivo YAML para modelos Hailo HEF."""
    bateria_cfg = carregar_bateria_yaml(yaml_path)
    output_dir_base = bateria_cfg.get("output_dir", DEFAULT_OUTPUT_BASE)
    device_global = str(bateria_cfg.get("device", "hailo"))
    conf_thres_global = float(bateria_cfg.get("conf_thres", 0.25))
    imgsz_global = int(bateria_cfg.get("imgsz", 640))
    imgsz_w_global = int(bateria_cfg.get("imgsz_w", bateria_cfg.get("width", imgsz_global)))
    imgsz_h_global = int(bateria_cfg.get("imgsz_h", bateria_cfg.get("height", imgsz_global)))
    data_global = bateria_cfg.get("data", DEFAULT_DATASET_CONFIG)
    diretorio_exato_global = bool(bateria_cfg.get("diretorio_exato", diretorio_exato_cli))

    dl_global = bateria_cfg.get("download_dataset") or bateria_cfg.get("download-dataset")
    if dl_global:
        from src.prepara_dataset.prepara_dataset import preparar_dataset
        nome_yaml = dl_global if dl_global.endswith(".yaml") else f"{dl_global}.yaml"
        print(f"📥 Baixando e preparando dataset global para a bateria: {nome_yaml}...")
        preparar_dataset(nome_yaml)
        data_global = DEFAULT_DATASET_CONFIG

    testes_list = bateria_cfg.get("testes", [])
    if not testes_list:
        print("❌ Nenhum teste configurado na lista 'testes' do YAML de bateria.")
        sys.exit(1)

    timestamp_dt = datetime.now()
    timestamp_folder = timestamp_dt.strftime("%Y-%m-%d_%Hh%M")

    print("=" * 70)
    print(f"🚀 Iniciando Bateria de Avaliação HEF (Hailo) via YAML: {yaml_path}")
    print(f"📋 Total de testes a executar: {len(testes_list)}")
    print("=" * 70)

    todas_linhas_bateria = []

    for idx, t_cfg in enumerate(testes_list, start=1):
        nome_teste = t_cfg.get("nome", f"teste_{idx}")
        m_path = resolver_caminho(t_cfg.get("model_path") or t_cfg.get("model-path"))
        if not m_path:
            print(f"⚠️ Teste '{nome_teste}' sem 'model_path' especificado. Pulando...")
            continue

        d_config = resolver_caminho(t_cfg.get("data", data_global))
        dl_dataset = t_cfg.get("download_dataset") or t_cfg.get("download-dataset")
        if dl_dataset:
            from src.prepara_dataset.prepara_dataset import preparar_dataset
            nome_yaml = dl_dataset if dl_dataset.endswith(".yaml") else f"{dl_dataset}.yaml"
            print(f"📥 Baixando e preparando dataset para o teste '{nome_teste}': {nome_yaml}...")
            preparar_dataset(nome_yaml)
            d_config = DEFAULT_DATASET_CONFIG

        c_thres = float(t_cfg.get("conf_thres", conf_thres_global))
        w_res = int(t_cfg.get("imgsz_w", t_cfg.get("width", t_cfg.get("imgsz", imgsz_w_global))))
        h_res = int(t_cfg.get("imgsz_h", t_cfg.get("height", t_cfg.get("imgsz", imgsz_h_global))))
        dev_str = str(t_cfg.get("device", device_global))
        t_diretorio_exato = bool(t_cfg.get("diretorio_exato", diretorio_exato_global))

        if t_diretorio_exato:
            pasta_teste_especifica = os.path.join(output_dir_base, nome_teste)
        else:
            pasta_teste_especifica = os.path.join(output_dir_base, timestamp_folder, nome_teste)
        os.makedirs(pasta_teste_especifica, exist_ok=True)
        out_csv_teste = os.path.join(pasta_teste_especifica, "metricas_modelos_validacao_hef.csv")

        print(f"\n▶️ [{idx}/{len(testes_list)}] Executando Teste: {nome_teste}")
        df_res = avaliar_modelo_validacao_hef(
            weights_path=m_path,
            data_yaml=d_config,
            output_csv=out_csv_teste,
            device=dev_str,
            conf_thres=c_thres,
            imgsz_w=w_res,
            imgsz_h=h_res
        )

        df_res_copy = df_res.copy()
        df_res_copy.insert(0, "teste_nome", nome_teste)
        todas_linhas_bateria.append(df_res_copy)

    if todas_linhas_bateria:
        df_consolidado = pd.concat(todas_linhas_bateria, ignore_index=True)
        if diretorio_exato_global:
            csv_consolidado_bateria = os.path.join(output_dir_base, "resultado_consolidado_bateria.csv")
        else:
            csv_consolidado_bateria = os.path.join(output_dir_base, timestamp_folder, "resultado_consolidado_bateria.csv")
        df_consolidado.to_csv(csv_consolidado_bateria, index=False, encoding="utf-8-sig")
        print("\n" + "=" * 70)
        print(f"🎉 Bateria de Testes HEF Finalizada com Sucesso!")
        print(f"💾 Resultado consolidado em: {csv_consolidado_bateria}")
        print("=" * 70 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Avaliação Individual ou em Bateria de Modelos .hef no Dataset de Validação (Hailo NPU).")
    parser.add_argument("--bateria-yaml", "--bateria_yaml", type=str, default=None, help="Caminho do YAML contendo a bateria de testes a ser executada em lote.")
    parser.add_argument("--model_path", "-m", type=str, default=None, help="Caminho para o modelo .hef.")
    parser.add_argument("--data", type=str, default=DEFAULT_DATASET_CONFIG, help="Caminho para o data.yaml.")
    parser.add_argument("--download-dataset", "--download_dataset", type=str, default=None, help="Nome do arquivo YAML em Datasets/criados (ex: dataset_v15 ou dataset_v15.yaml) para baixar e preparar automaticamente antes da avaliação.")
    parser.add_argument("--output_csv", type=str, default=None, help="Arquivo CSV de saída.")
    parser.add_argument("--output-dir", "--output_dir", type=str, default=None, help=f"Diretório base de saída (default: {DEFAULT_OUTPUT_BASE})")
    parser.add_argument("--diretorio-exato", action="store_true", default=False, help="Salva diretamente no diretório de saída sem criar subpasta de timestamp.")
    parser.add_argument("--device", type=str, default="hailo", help="Identificador do dispositivo.")
    parser.add_argument("--conf_thres", type=float, default=0.25, help="Limiar de confiança para detecção.")
    parser.add_argument("--imgsz", type=int, default=640, help="Resolução de entrada.")

    args = parser.parse_args()

    if args.bateria_yaml:
        executar_bateria_validacao_hef(args.bateria_yaml, diretorio_exato_cli=args.diretorio_exato)
    else:
        if not args.model_path:
            parser.error("❌ É necessário fornecer o parâmetro --model_path (-m) OU --bateria-yaml.")

        data_config = args.data
        if args.download_dataset:
            from src.prepara_dataset.prepara_dataset import preparar_dataset
            nome_yaml = args.download_dataset if args.download_dataset.endswith(".yaml") else f"{args.download_dataset}.yaml"
            print(f"📥 Baixando e preparando dataset: {nome_yaml}...")
            preparar_dataset(nome_yaml)
            data_config = DEFAULT_DATASET_CONFIG

        base_out = args.output_dir if args.output_dir else DEFAULT_OUTPUT_BASE
        out_csv = args.output_csv
        if out_csv is None:
            if args.diretorio_exato:
                out_dir = base_out
            else:
                timestamp_folder = datetime.now().strftime("%Y-%m-%d_%Hh%M")
                out_dir = os.path.join(base_out, timestamp_folder)
            os.makedirs(out_dir, exist_ok=True)
            out_csv = os.path.join(out_dir, "metricas_modelos_validacao_hef.csv")

        avaliar_modelo_validacao_hef(
            weights_path=args.model_path,
            data_yaml=data_config,
            output_csv=out_csv,
            device=args.device,
            conf_thres=args.conf_thres,
            imgsz=args.imgsz
        )


if __name__ == "__main__":
    main()

