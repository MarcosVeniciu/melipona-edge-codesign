"""Módulo para plotagem de curvas de histórico de treinamento e validação.

Suporta modelos da família YOLO (box_loss, dfl_loss) e RT-DETR (giou_loss, l1_loss).
"""

import argparse
import os
from typing import List, Optional
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def _encontrar_coluna(df: pd.DataFrame, candidatas: List[str]) -> Optional[str]:
    """Retorna o primeiro nome de coluna correspondente presente no DataFrame."""
    for col in candidatas:
        if col in df.columns:
            return col
    return None


def plotar_curvas_treino(results_csv_path: str, output_dir: str) -> Optional[str]:
    """Lê o arquivo results.csv e gera gráficos lado a lado de treino e validação.

    Detecta dinamicamente os nomes das métricas de perda para suportar tanto
    modelos YOLO (box_loss, dfl_loss) quanto RT-DETR (giou_loss, l1_loss).

    Args:
        results_csv_path: Caminho completo para o arquivo results.csv.
        output_dir: Diretório onde o gráfico final será salvo.

    Returns:
        Caminho do arquivo gerado se concluído com sucesso, ou None se arquivo não encontrado ou inválido.
    """
    if not os.path.exists(results_csv_path):
        print(f"Erro: Arquivo {results_csv_path} não encontrado.")
        return None

    # Ler dados
    df = pd.read_csv(results_csv_path)
    # Limpar espaços em branco dos nomes das colunas
    df.columns = [c.strip() for c in df.columns]

    if "epoch" not in df.columns or len(df) == 0:
        print(f"Erro: Arquivo {results_csv_path} inválido ou sem dados de época.")
        return None

    epochs = df["epoch"]

    # Criar figura com subplots
    # Grid de 5 linhas e 2 colunas para colocar lado a lado
    # Linha 1: box_loss ou giou_loss (train vs val)
    # Linha 2: cls_loss (train vs val)
    # Linha 3: dfl_loss ou l1_loss (train vs val)
    # Linha 4: precision vs recall
    # Linha 5: mAP50 vs mAP50-95
    fig, axes = plt.subplots(5, 2, figsize=(12, 20), sharex=False)

    # Estilos de plotagem
    color_train = "#1f77b4"  # Azul
    color_val = "#ff7f0e"    # Laranja

    def plot_metric(ax, col_name: Optional[str], title: str, color: str, label: str) -> None:
        if col_name and col_name in df.columns:
            ax.plot(epochs, df[col_name], label=label, color=color, linewidth=2, marker="o", markersize=3)
            ax.set_title(title, fontsize=12, fontweight="bold", pad=8)
            ax.grid(True, linestyle="--", alpha=0.6)
            ax.set_xlabel("Epoch", fontsize=9)
            ax.legend(loc="best")
        else:
            ax.text(0.5, 0.5, "Métrica não disponível", ha="center", va="center", fontsize=10, transform=ax.transAxes)
            ax.set_title(title, fontsize=12, fontweight="bold", pad=8)
            ax.grid(True, linestyle="--", alpha=0.3)

    # Linha 1: Box Loss (YOLO) ou GIoU Loss (RT-DETR)
    box_train = _encontrar_coluna(df, ["train/box_loss", "train/giou_loss"])
    box_val = _encontrar_coluna(df, ["val/box_loss", "val/giou_loss"])
    box_name = "GIoU Loss" if (box_train and "giou" in box_train) else "Box Loss"

    plot_metric(axes[0, 0], box_train, f"Train {box_name}", color_train, "train")
    plot_metric(axes[0, 1], box_val, f"Validation {box_name}", color_val, "val")

    # Linha 2: Class Loss
    cls_train = _encontrar_coluna(df, ["train/cls_loss"])
    cls_val = _encontrar_coluna(df, ["val/cls_loss"])
    plot_metric(axes[1, 0], cls_train, "Train Class Loss", color_train, "train")
    plot_metric(axes[1, 1], cls_val, "Validation Class Loss", color_val, "val")

    # Linha 3: DFL Loss (YOLO) ou L1 Loss (RT-DETR)
    aux_train = _encontrar_coluna(df, ["train/dfl_loss", "train/l1_loss"])
    aux_val = _encontrar_coluna(df, ["val/dfl_loss", "val/l1_loss"])
    aux_name = "L1 Loss" if (aux_train and "l1" in aux_train) else "DFL Loss"

    plot_metric(axes[2, 0], aux_train, f"Train {aux_name}", color_train, "train")
    plot_metric(axes[2, 1], aux_val, f"Validation {aux_name}", color_val, "val")

    # Linha 4: Precision & Recall
    prec_col = _encontrar_coluna(df, ["metrics/precision(B)", "metrics/precision"])
    rec_col = _encontrar_coluna(df, ["metrics/recall(B)", "metrics/recall"])
    plot_metric(axes[3, 0], prec_col, "Validation Precision", color_val, "precision")
    plot_metric(axes[3, 1], rec_col, "Validation Recall", color_val, "recall")

    # Linha 5: mAP50 & mAP50-95
    map50_col = _encontrar_coluna(df, ["metrics/mAP50(B)", "metrics/mAP50"])
    map50_95_col = _encontrar_coluna(df, ["metrics/mAP50-95(B)", "metrics/mAP50-95"])
    plot_metric(axes[4, 0], map50_col, "Validation mAP50", color_val, "mAP50")
    plot_metric(axes[4, 1], map50_95_col, "Validation mAP50-95", color_val, "mAP50-95")

    plt.tight_layout()

    # Garantir criação do diretório de saída
    os.makedirs(output_dir, exist_ok=True)
    out_img_path = os.path.join(output_dir, "curvas_treinamento.png")
    plt.savefig(out_img_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[Sucesso] Graficos de treinamento gerados em: {out_img_path}")
    return out_img_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Plota curvas de treinamento e validacao lado a lado.")
    parser.add_argument(
        "--csv",
        type=str,
        default="Modelos/dataset_v10_yolo26n/metrics/results.csv",
        help="Caminho para o arquivo results.csv",
    )
    parser.add_argument(
        "--out-dir",
        type=str,
        default="Modelos/dataset_v10_yolo26n/metrics",
        help="Diretorio para salvar a imagem das curvas",
    )
    args = parser.parse_args()
    plotar_curvas_treino(args.csv, args.out_dir)
