# -*- coding: utf-8 -*-
"""
Script para Avaliação Individual de Modelos YOLO no Dataset de Validação.

Métricas extraídas:
- Precision, Recall, F1-Score, AP50 (mAP@0.5), AP50-95 (mAP@0.5:0.95)
- Resultados consolidados globais (TODAS) e detalhados por classe (bee, pollen, etc.)

Os resultados são salvos e anexados em um arquivo CSV estruturado.
"""

import os
import sys
import argparse
import time
from datetime import datetime
import numpy as np
import pandas as pd
from ultralytics import YOLO

# Ajuste de caminho para importar utilitários do projeto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.utils.path_utils import resolver_caminho

DEFAULT_DATASET_CONFIG = os.path.join(BASE_DIR, "Datasets", "em_treino", "data.yaml")
DEFAULT_OUTPUT_BASE = os.path.join(BASE_DIR, "resultados_avaliacao", "validacao")


def extrair_nome_modelo(weights_path: str) -> str:
    """Extrai uma identificação amigável do modelo a partir do caminho dos pesos."""
    abs_path = os.path.abspath(weights_path)
    partes = abs_path.split(os.sep)
    
    # Procura padrões comuns de diretório como 'yolo11n', 'yolo26n', 'dataset_v15', etc.
    if "weights" in partes:
        idx = partes.index("weights")
        if idx > 0:
            # Ex: Modelos/dataset_v15/yolo11n/treino_normal/2026-07-18... -> yolo11n (2026-07-18...)
            nome_run = partes[idx - 1]
            nome_pai = partes[idx - 2] if idx >= 2 else ""
            nome_avo = partes[idx - 3] if idx >= 3 else ""
            return f"{nome_avo}/{nome_pai}/{nome_run}" if nome_avo else f"{nome_pai}/{nome_run}"
            
    return os.path.basename(os.path.dirname(abs_path)) or os.path.basename(abs_path)

def _df_para_tabela_markdown(df: pd.DataFrame) -> str:
    """Converte um DataFrame em tabela Markdown sem dependências externas."""
    cols = list(df.columns)
    header = "| " + " | ".join(cols) + " |"
    separator = "| " + " | ".join(["---"] * len(cols)) + "|"
    rows = []
    for _, row in df.iterrows():
        row_str = "| " + " | ".join(str(val) for val in row.values) + " |"
        rows.append(row_str)
    return "\n".join([header, separator] + rows)

def salvar_readme_validacao(
    output_dir: str,
    weights_path: str,
    data_yaml: str,
    timestamp_str: str,
    device: str,
    batch_size: int,
    imgsz: int,
    conf_thres: float,
    total_eval_time: float,
    df_novo: pd.DataFrame
):
    """Gera um arquivo README.md descrevendo o experimento de avaliação e suas métricas."""
    nome_modelo_id = extrair_nome_modelo(weights_path)
    readme_path = os.path.join(output_dir, "README.md")
    
    df_resumo = df_novo[["classe", "precision", "recall", "f1_score", "ap50", "ap50_95"]].copy()
    tabela_md = _df_para_tabela_markdown(df_resumo)
    
    content = f"""# 📊 Relatório de Avaliação do Modelo no Dataset de Validação

- **Data da Execução:** {timestamp_str}
- **Modelo Utilizado:** `{nome_modelo_id}`
- **Caminho dos Pesos:** `{weights_path}`
- **Dataset de Validação:** `{os.path.basename(data_yaml)}` (`{data_yaml}`)

---

## ⚙️ Parâmetros de Validação

- **Dispositivo (device):** `{device}`
- **Batch Size:** `{batch_size}`
- **Resolução de Entrada (imgsz):** `{imgsz}x{imgsz}`
- **Limiar de Confiança (conf_thres):** `{conf_thres}`
- **Tempo Total de Avaliação:** `{total_eval_time:.2f}s`

---

## 📈 Tabela Resumo de Métricas por Classe

{tabela_md}

---
*Gerado automaticamente pelo script `src/inferencia/avaliar_modelo_validacao.py`.*
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"📝 Relatório README.md salvo em: {readme_path}")

def avaliar_modelo_validacao(
    weights_path: str,
    data_yaml: str = DEFAULT_DATASET_CONFIG,
    output_csv: str = None,
    device: str = "0",
    batch_size: int = 1,
    imgsz: int = 640,
    conf_thres: float = 0.25
) -> pd.DataFrame:
    """Carrega o modelo YOLO, executa a validação e salva as métricas no CSV e README.md."""
    
    weights_path = resolver_caminho(weights_path)
    data_yaml = resolver_caminho(data_yaml)

    if not os.path.exists(weights_path):
        raise FileNotFoundError(f"❌ Pesos do modelo não encontrados: {weights_path}")
        
    if not os.path.exists(data_yaml):
        raise FileNotFoundError(f"❌ Arquivo data.yaml não encontrado em: {data_yaml}")

    timestamp_dt = datetime.now()
    timestamp_folder = timestamp_dt.strftime("%Y-%m-%d_%Hh%M")
    timestamp_str = timestamp_dt.strftime("%Y-%m-%d %H:%M:%S")

    # Define pasta de saída e arquivo CSV
    if output_csv is None:
        out_dir = os.path.join(DEFAULT_OUTPUT_BASE, timestamp_folder)
        os.makedirs(out_dir, exist_ok=True)
        output_csv = os.path.join(out_dir, "metricas_modelos_validacao.csv")
    else:
        out_dir = os.path.dirname(os.path.abspath(output_csv))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        
    print(f"\n🚀 Iniciando avaliação do modelo: {weights_path}")
    print(f"📦 Dataset de validação: {data_yaml}")
    print(f"⚙️ Dispositivo: {device} | Batch Size: {batch_size} | Resolução: {imgsz}x{imgsz} | Conf Threshold: {conf_thres}")
    if "rtdetr" in str(weights_path).lower():
        from ultralytics import RTDETR
        model = RTDETR(weights_path)
    else:
        model = YOLO(weights_path)
    
    # Trata conversão do argumento device para int se for ID de GPU
    try:
        dev_arg = int(device)
    except ValueError:
        dev_arg = device
        
    start_eval = time.time()
    metrics = model.val(
        data=data_yaml,
        device=dev_arg,
        batch=batch_size,
        imgsz=imgsz,
        conf=conf_thres,
        plots=False,
        verbose=True
    )
    total_eval_time = time.time() - start_eval
    
    nome_modelo_id = extrair_nome_modelo(weights_path)
    
    # Extração de Métricas Globais
    box_metrics = metrics.box
    p_global = float(box_metrics.mp)
    r_global = float(box_metrics.mr)
    f1_global = (2 * p_global * r_global / (p_global + r_global + 1e-16)) if (p_global + r_global) > 0 else 0.0
    ap50_global = float(box_metrics.map50)
    ap50_95_global = float(box_metrics.map)
    
    rows = []
    
    # Linha Global (TODAS as classes)
    linha_global = {
        "data_execucao": timestamp_str,
        "modelo": nome_modelo_id,
        "weights_path": weights_path,
        "classe": "TODAS",
        "precision": round(p_global, 4),
        "recall": round(r_global, 4),
        "f1_score": round(f1_global, 4),
        "ap50": round(ap50_global, 4),
        "ap50_95": round(ap50_95_global, 4),
        "batch_size": batch_size,
        "imgsz": imgsz,
        "conf_thres": conf_thres,
        "device": str(device)
    }
    rows.append(linha_global)
    
    # Linhas Individuais por Classe
    class_names = getattr(model, "names", {})
    for cls_idx in range(len(box_metrics.p)):
        c_name = class_names.get(cls_idx, f"classe_{cls_idx}")
        p_c = float(box_metrics.p[cls_idx])
        r_c = float(box_metrics.r[cls_idx])
        f1_c = (2 * p_c * r_c / (p_c + r_c + 1e-16)) if (p_c + r_c) > 0 else 0.0
        ap50_c = float(box_metrics.ap50[cls_idx])
        ap50_95_c = float(box_metrics.ap[cls_idx])
        
        linha_c = {
            "data_execucao": timestamp_str,
            "modelo": nome_modelo_id,
            "weights_path": weights_path,
            "classe": c_name,
            "precision": round(p_c, 4),
            "recall": round(r_c, 4),
            "f1_score": round(f1_c, 4),
            "ap50": round(ap50_c, 4),
            "ap50_95": round(ap50_95_c, 4),
            "batch_size": batch_size,
            "imgsz": imgsz,
            "conf_thres": conf_thres,
            "device": str(device)
        }
        rows.append(linha_c)
        
    df_novo = pd.DataFrame(rows)
    
    # Salvar / Anexar no CSV
    if os.path.exists(output_csv):
        df_existente = pd.read_csv(output_csv, encoding="utf-8-sig")
        df_final = pd.concat([df_existente, df_novo], ignore_index=True)
    else:
        df_final = df_novo
        
    df_final.to_csv(output_csv, index=False, encoding="utf-8-sig")
    
    # Gerar README.md no mesmo diretório
    salvar_readme_validacao(
        output_dir=out_dir,
        weights_path=weights_path,
        data_yaml=data_yaml,
        timestamp_str=timestamp_str,
        device=str(device),
        batch_size=batch_size,
        imgsz=imgsz,
        conf_thres=conf_thres,
        total_eval_time=total_eval_time,
        df_novo=df_novo
    )
    
    print("\n" + "=" * 70)
    print(f"📊 AVALIAÇÃO DO MODELO FINALIZADA COM SUCESSO!")
    print(f"💾 Resultados salvos em: {output_csv}")
    print("=" * 70)
    print("\nResumo das métricas extraídas:")
    print(df_novo[["modelo", "classe", "precision", "recall", "f1_score", "ap50", "ap50_95"]].to_string(index=False))
    print("=" * 70 + "\n")
    
    return df_novo

def carregar_bateria_yaml(yaml_path: str) -> dict:
    import yaml
    yaml_path = resolver_caminho(yaml_path)
    if not os.path.exists(yaml_path):
        raise FileNotFoundError(f"❌ Arquivo de bateria YAML não encontrado: {yaml_path}")
    with open(yaml_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def executar_bateria_validacao_gpu(yaml_path: str, diretorio_exato_cli: bool = False):
    """Executa uma bateria de testes definida em um arquivo YAML para modelos GPU."""
    bateria_cfg = carregar_bateria_yaml(yaml_path)
    output_dir_base = bateria_cfg.get("output_dir", DEFAULT_OUTPUT_BASE)
    device_global = str(bateria_cfg.get("device", "0"))
    batch_size_global = bateria_cfg.get("batch_size", 1)
    imgsz_global = bateria_cfg.get("imgsz", 640)
    conf_thres_global = float(bateria_cfg.get("conf_thres", 0.25))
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
    print(f"🚀 Iniciando Bateria de Avaliação GPU via YAML: {yaml_path}")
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
            
        b_size = t_cfg.get("batch_size", t_cfg.get("batch", batch_size_global))
        res_imgsz = t_cfg.get("imgsz", imgsz_global)
        c_thres = float(t_cfg.get("conf_thres", conf_thres_global))
        dev_str = str(t_cfg.get("device", device_global))
        t_diretorio_exato = bool(t_cfg.get("diretorio_exato", diretorio_exato_global))
        
        if t_diretorio_exato:
            pasta_teste_especifica = os.path.join(output_dir_base, nome_teste)
        else:
            pasta_teste_especifica = os.path.join(output_dir_base, timestamp_folder, nome_teste)
        os.makedirs(pasta_teste_especifica, exist_ok=True)
        out_csv_teste = os.path.join(pasta_teste_especifica, "metricas_modelos_validacao.csv")
        
        print(f"\n▶️ [{idx}/{len(testes_list)}] Executando Teste: {nome_teste}")
        df_res = avaliar_modelo_validacao(
            weights_path=m_path,
            data_yaml=d_config,
            output_csv=out_csv_teste,
            device=dev_str,
            batch_size=b_size,
            imgsz=res_imgsz,
            conf_thres=c_thres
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
        print(f"🎉 Bateria de Testes GPU Finalizada com Sucesso!")
        print(f"💾 Resultado consolidado em: {csv_consolidado_bateria}")
        print("=" * 70 + "\n")

def main():
    parser = argparse.ArgumentParser(description="Avaliação Individual ou em Bateria de Métricas do Modelo YOLO no Dataset de Validação.")
    parser.add_argument("--bateria-yaml", "--bateria_yaml", type=str, default=None, help="Caminho do YAML contendo a bateria de testes a ser executada em lote.")
    parser.add_argument("--model_path", "-m", type=str, default=None, help="Caminho completo para os pesos (.pt ou .engine) do modelo.")
    parser.add_argument("--data", type=str, default=DEFAULT_DATASET_CONFIG, help=f"Caminho do data.yaml de validação (default: {DEFAULT_DATASET_CONFIG})")
    parser.add_argument("--download-dataset", "--download_dataset", type=str, default=None, help="Nome do arquivo YAML em Datasets/criados (ex: dataset_v15 ou dataset_v15.yaml) para baixar e preparar automaticamente antes da avaliação.")
    parser.add_argument("--output_csv", type=str, default=None, help=f"Arquivo CSV de saída (default: salva em subpasta temporal sob {DEFAULT_OUTPUT_BASE})")
    parser.add_argument("--output-dir", "--output_dir", type=str, default=None, help=f"Diretório base de saída (default: {DEFAULT_OUTPUT_BASE})")
    parser.add_argument("--diretorio-exato", action="store_true", default=False, help="Salva diretamente no diretório de saída sem criar subpasta de timestamp.")
    parser.add_argument("--device", type=str, default="0", help="Dispositivo PyTorch (ex: 0, cpu)")
    parser.add_argument("--batch_size", type=int, default=1, help="Tamanho do batch de validação para benchmark de latência (default: 1)")
    parser.add_argument("--imgsz", type=int, default=640, help="Tamanho da imagem de entrada (default: 640)")
    parser.add_argument("--conf_thres", "--conf-thres", type=float, default=0.25, help="Limiar de confiança para validação (default: 0.25)")
    
    args = parser.parse_args()
    
    if args.bateria_yaml:
        executar_bateria_validacao_gpu(args.bateria_yaml, diretorio_exato_cli=args.diretorio_exato)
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
            out_csv = os.path.join(out_dir, "metricas_modelos_validacao.csv")
        
        avaliar_modelo_validacao(
            weights_path=args.model_path,
            data_yaml=data_config,
            output_csv=out_csv,
            device=args.device,
            batch_size=args.batch_size,
            imgsz=args.imgsz,
            conf_thres=args.conf_thres
        )

if __name__ == "__main__":
    main()



