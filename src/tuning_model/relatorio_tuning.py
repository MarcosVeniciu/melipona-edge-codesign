import os
import datetime
from typing import Optional, Union, Dict, Any
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from fpdf import FPDF
from fpdf.enums import XPos, YPos


class TuningPDFReport(FPDF):
    """Classe customizada FPDF para o Relatório de Tuning de Hiperparâmetros."""

    def header(self):
        self.set_font("helvetica", "B", 8)
        self.set_text_color(128, 128, 128)
        self.cell(
            0, 10, "Relatorio de Tuning de Hiperparametros - Melipona Tracking", border=0, align="R"
        )
        self.ln(12)

    def footer(self):
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Pagina {self.page_no()}/{{nb}}", align="C")


def _extrair_dataframe_tuning(tune_results: Any, metrica_alvo: str) -> pd.DataFrame:
    """Extrai ou constrói um DataFrame pandas unificado dos resultados do Ray Tune ou fallback."""
    if hasattr(tune_results, "get_dataframe"):
        df = tune_results.get_dataframe()
    elif hasattr(tune_results, "to_pandas"):
        df = tune_results.to_pandas()
    elif isinstance(tune_results, pd.DataFrame):
        df = tune_results.copy()
    elif isinstance(tune_results, list) and all(isinstance(x, dict) for x in tune_results):
        df = pd.DataFrame(tune_results)
    else:
        df = pd.DataFrame()

    if df.empty:
        return pd.DataFrame()

    # Normalizar colunas de métricas se oriundas do Ray Tune (ex: metrics/mAP50-95(B) ou config/lr0)
    col_map = {}
    for col in df.columns:
        if col.startswith("metrics/"):
            col_map[col] = col.replace("metrics/", "")
        elif col.startswith("config/"):
            col_map[col] = col.replace("config/", "")

    df = df.rename(columns=col_map)
    return df


def _gerar_grafico_metricas_trials(df: pd.DataFrame, metrica_alvo: str, output_path: str) -> bool:
    """Gera gráfico da métrica avaliada ao longo dos trials."""
    metrica_limpa = metrica_alvo.replace("metrics/", "")
    col_metrica = metrica_limpa if metrica_limpa in df.columns else (metrica_alvo if metrica_alvo in df.columns else None)

    if not col_metrica or df.empty:
        return False

    plt.figure(figsize=(8, 4))
    trials = range(1, len(df) + 1)
    valores = df[col_metrica].values

    best_idx = np.nanargmax(valores) if not np.isnan(valores).all() else 0

    plt.plot(trials, valores, marker='o', color='#1f77b4', linestyle='-', linewidth=2, label=f'{metrica_limpa}')
    plt.plot(best_idx + 1, valores[best_idx], marker='*', color='#d62728', markersize=15, label=f'Melhor (Trial {best_idx + 1}: {valores[best_idx]:.4f})')

    plt.title(f"Comportamento da Métrica ({metrica_limpa}) por Trial", fontsize=12, fontweight='bold')
    plt.xlabel("Número do Trial", fontsize=10)
    plt.ylabel(metrica_limpa, fontsize=10)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='best')
    plt.tight_layout()

    plt.savefig(output_path, dpi=200)
    plt.close()
    return True


def _gerar_grafico_parametros_metrica(df: pd.DataFrame, metrica_alvo: str, output_path: str) -> bool:
    """Gera gráficos de dispersão dos principais hiperparâmetros vs métrica avaliada."""
    metrica_limpa = metrica_alvo.replace("metrics/", "")
    col_metrica = metrica_limpa if metrica_limpa in df.columns else (metrica_alvo if metrica_alvo in df.columns else None)

    if not col_metrica or df.empty:
        return False

    params_interessantes = ["lr0", "weight_decay", "degrees", "translate", "scale", "mosaic", "erasing", "shear"]
    params_presentes = [p for p in params_interessantes if p in df.columns]

    if not params_presentes:
        return False

    n_params = len(params_presentes)
    ncols = min(3, n_params)
    nrows = (n_params + ncols - 1) // ncols

    fig, axes = plt.subplots(nrows, ncols, figsize=(4 * ncols, 3.2 * nrows))
    axes = np.array(axes).reshape(-1)

    for idx, p in enumerate(params_presentes):
        ax = axes[idx]
        sc = ax.scatter(df[p], df[col_metrica], c=df[col_metrica], cmap='viridis', edgecolors='k', alpha=0.8)
        ax.set_title(f"{p} vs {metrica_limpa}", fontsize=10, fontweight='bold')
        ax.set_xlabel(p, fontsize=9)
        ax.set_ylabel(metrica_limpa, fontsize=9)
        ax.grid(True, linestyle='--', alpha=0.5)

    # Esconde subplots não utilizados
    for idx in range(len(params_presentes), len(axes)):
        fig.delaxes(axes[idx])

    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()
    return True


def _gerar_grafico_duracao_trials(df: pd.DataFrame, output_path: str) -> bool:
    """Gera gráfico de barras da duração de execução de cada trial."""
    col_tempo = None
    for c in ["time_total_s", "time_this_iter_s", "duracao_segundos", "time_total"]:
        if c in df.columns:
            col_tempo = c
            break

    if not col_tempo or df.empty:
        return False

    plt.figure(figsize=(8, 4))
    trials = range(1, len(df) + 1)
    tempos_min = df[col_tempo].values / 60.0  # Converte para minutos
    media_min = np.nanmean(tempos_min)

    plt.bar(trials, tempos_min, color='#2ca02c', alpha=0.7, edgecolor='green', label='Tempo por Trial (min)')
    plt.axhline(media_min, color='#d62728', linestyle='--', linewidth=2, label=f'Média: {media_min:.2f} min')

    plt.title("Tempo de Execução dos Trials", fontsize=12, fontweight='bold')
    plt.xlabel("Número do Trial", fontsize=10)
    plt.ylabel("Duração (Minutos)", fontsize=10)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='best')
    plt.tight_layout()

    plt.savefig(output_path, dpi=200)
    plt.close()
    return True


def _gerar_grafico_curva_treino_melhor_case(progress_csv_path: str, output_path: str) -> bool:
    """Gera gráfico com as curvas de aprendizado (época a época) do melhor trial."""
    if not os.path.exists(progress_csv_path):
        return False

    try:
        df_prog = pd.read_csv(progress_csv_path)
        if df_prog.empty:
            return False

        # Trata espaços extras nos nomes de colunas do Ray / Ultralytics
        df_prog.columns = df_prog.columns.str.strip()

        col_epoch = "epoch" if "epoch" in df_prog.columns else ("training_iteration" if "training_iteration" in df_prog.columns else None)
        if not col_epoch:
            col_epoch = df_prog.index

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

        # 1. Pérdidas / Losses se existirem
        col_losses = [c for c in df_prog.columns if 'loss' in c.lower() or 'train/' in c.lower()]
        if col_losses:
            for c in col_losses[:4]:
                ax1.plot(df_prog[col_epoch], df_prog[c], label=c)
            ax1.set_title("Evolução das Perdas (Losses)", fontsize=11, fontweight='bold')
            ax1.set_xlabel("Época", fontsize=9)
            ax1.set_ylabel("Loss", fontsize=9)
            ax1.grid(True, linestyle='--', alpha=0.5)
            ax1.legend(fontsize=8)

        # 2. Métricas (mAP, Precision, Recall)
        col_metrics = [c for c in df_prog.columns if 'map' in c.lower() or 'precision' in c.lower() or 'recall' in c.lower() or 'metrics/' in c.lower()]
        if col_metrics:
            for c in col_metrics[:4]:
                ax2.plot(df_prog[col_epoch], df_prog[c], label=c.replace("metrics/", ""))
            ax2.set_title("Evolução das Métricas", fontsize=11, fontweight='bold')
            ax2.set_xlabel("Época", fontsize=9)
            ax2.set_ylabel("Valor", fontsize=9)
            ax2.grid(True, linestyle='--', alpha=0.5)
            ax2.legend(fontsize=8)

        plt.tight_layout()
        plt.savefig(output_path, dpi=200)
        plt.close()
        return True
    except Exception:
        return False


def _gerar_grafico_epocas_vs_metrica(df: pd.DataFrame, metrica_alvo: str, output_path: str) -> bool:
    """Gera gráfico de dispersão comparando Épocas Treinadas por Trial vs Métrica atingida."""
    metrica_limpa = metrica_alvo.replace("metrics/", "")
    col_metrica = metrica_limpa if metrica_limpa in df.columns else (metrica_alvo if metrica_alvo in df.columns else None)
    col_epocas = next((c for c in ["training_iteration", "epoch", "epochs", "iter"] if c in df.columns), None)

    if not col_metrica or not col_epocas or df.empty:
        return False

    plt.figure(figsize=(8, 4))
    epocas = df[col_epocas].values
    valores = df[col_metrica].values
    trials = np.arange(1, len(df) + 1)

    sc = plt.scatter(epocas, valores, c=trials, cmap='Blues', s=100, edgecolors='k', zorder=3)
    cbar = plt.colorbar(sc)
    cbar.set_label('Número do Trial', fontsize=9)

    best_idx = np.nanargmax(valores) if not np.isnan(valores).all() else 0
    plt.plot(epocas[best_idx], valores[best_idx], marker='*', color='#d62728', markersize=15, zorder=4,
             label=f'Melhor Trial (T{best_idx+1}: {epocas[best_idx]} épocas, {metrica_limpa}={valores[best_idx]:.4f})')

    plt.title(f"Épocas Treinadas vs Métrica ({metrica_limpa}) por Trial", fontsize=12, fontweight='bold')
    plt.xlabel("Épocas Treinadas", fontsize=10)
    plt.ylabel(metrica_limpa, fontsize=10)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='best', fontsize=9)
    plt.tight_layout()

    plt.savefig(output_path, dpi=200)
    plt.close()
    return True


def _gerar_grafico_convergencia_tuning(df: pd.DataFrame, metrica_alvo: str, output_path: str) -> bool:
    """Gera gráfico de convergência cumulativa (Best-So-Far) ao longo das iterações."""
    metrica_limpa = metrica_alvo.replace("metrics/", "")
    col_metrica = metrica_limpa if metrica_limpa in df.columns else (metrica_alvo if metrica_alvo in df.columns else None)

    if not col_metrica or df.empty:
        return False

    plt.figure(figsize=(8, 4))
    trials = range(1, len(df) + 1)
    valores = df[col_metrica].values

    best_so_far = np.maximum.accumulate(np.nan_to_num(valores, nan=-np.inf))

    plt.step(trials, best_so_far, where='post', color='#ff7f0e', linewidth=2.5, label='Melhor Métrica Acumulada (Best So Far)')
    plt.scatter(trials, valores, color='#1f77b4', alpha=0.6, label='Resultado do Trial Individual')

    plt.title(f"Convergência da Otimização Bayesiana ({metrica_limpa})", fontsize=12, fontweight='bold')
    plt.xlabel("Número do Trial", fontsize=10)
    plt.ylabel(f"Melhor {metrica_limpa} Atingido", fontsize=10)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='lower right', fontsize=9)
    plt.tight_layout()

    plt.savefig(output_path, dpi=200)
    plt.close()
    return True


def gerar_relatorio_tuning_pdf(
    tune_results: Any,
    dataset_alvo: str,
    modelo_base: str,
    metrica_alvo: str,
    pasta_experimento: str,
    best_config: Optional[Dict[str, Any]] = None,
    best_trial_id: Optional[str] = None
) -> str:
    """Gera um relatório completo em formato PDF contendo estatísticas, tabelas e gráficos do tuning.

    Args:
        tune_results: Resultados do tuning (Ray ResultGrid, DataFrame ou dicionário/lista).
        dataset_alvo: Nome do dataset utilizado (ex: 'dataset_v15.yaml').
        modelo_base: Nome do modelo base utilizado (ex: 'yolo26n.pt', 'rtdetr-l.pt').
        metrica_alvo: Nome da métrica priorizada (ex: 'metrics/mAP50-95(B)').
        pasta_experimento: Caminho do diretório de destino do experimento.
        best_config: Dicionário contendo os melhores hiperparâmetros.
        best_trial_id: Identificador do melhor trial.

    Returns:
        Caminho absoluto do arquivo PDF gerado.
    """
    df = _extrair_dataframe_tuning(tune_results, metrica_alvo)
    
    # Cria diretório de gráficos temporários dentro do experimento
    pasta_graficos = os.path.join(pasta_experimento, "temp_charts")
    os.makedirs(pasta_graficos, exist_ok=True)

    img_metricas = os.path.join(pasta_graficos, "grafico_metricas.png")
    img_params = os.path.join(pasta_graficos, "grafico_params.png")
    img_duracao = os.path.join(pasta_graficos, "grafico_duracao.png")
    img_curva_best = os.path.join(pasta_graficos, "grafico_curva_best.png")
    img_epocas_vs_m = os.path.join(pasta_graficos, "grafico_epocas_vs_m.png")
    img_convergencia = os.path.join(pasta_graficos, "grafico_convergencia.png")

    tem_g_metricas = _gerar_grafico_metricas_trials(df, metrica_alvo, img_metricas)
    tem_g_params = _gerar_grafico_parametros_metrica(df, metrica_alvo, img_params)
    tem_g_duracao = _gerar_grafico_duracao_trials(df, img_duracao)
    tem_g_epocas_vs_m = _gerar_grafico_epocas_vs_metrica(df, metrica_alvo, img_epocas_vs_m)
    tem_g_convergencia = _gerar_grafico_convergencia_tuning(df, metrica_alvo, img_convergencia)

    progress_csv_path = os.path.join(pasta_experimento, "progress.csv")
    tem_g_curva_best = _gerar_grafico_curva_treino_melhor_case(progress_csv_path, img_curva_best)

    pdf = TuningPDFReport()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.alias_nb_pages()
    pdf.add_page()

    # Título Principal
    pdf.set_font("helvetica", "B", 18)
    pdf.set_text_color(33, 33, 33)
    pdf.cell(0, 10, "Relatorio de Tuning de Hiperparametros", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, f"Experimento: {os.path.basename(pasta_experimento)}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    # Linha divisória
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    # 1. Informações Gerais do Tuning
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "1. Informacoes Gerais e Contexto", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(33, 33, 33)
    pdf.cell(0, 6, f"Dataset Alvo: {dataset_alvo}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(0, 6, f"Modelo Base: {modelo_base}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(0, 6, f"Metrica Priorizada: {metrica_alvo.replace('metrics/', '')}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    total_trials = len(df) if not df.empty else 0
    pdf.cell(0, 6, f"Total de Trials Avaliados: {total_trials}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    col_tempo = next((c for c in ["time_total_s", "duracao_segundos"] if c in df.columns), None)
    if col_tempo and not df.empty:
        tempo_total_min = df[col_tempo].sum() / 60.0
        tempo_medio_min = df[col_tempo].mean() / 60.0
        pdf.cell(0, 6, f"Tempo Total de Tuning: {tempo_total_min:.2f} minutos", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.cell(0, 6, f"Tempo Medio por Trial: {tempo_medio_min:.2f} minutos", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    col_epocas = next((c for c in ["training_iteration", "epoch", "epochs", "iter"] if c in df.columns), None)
    if col_epocas and not df.empty:
        epocas_medias = df[col_epocas].mean()
        pdf.cell(0, 6, f"Media de Epocas por Trial: {epocas_medias:.1f} epocas", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(5)

    # 2. Tabela dos Melhores Hiperparâmetros
    if best_config:
        pdf.set_font("helvetica", "B", 13)
        pdf.set_text_color(0, 51, 102)
        pdf.cell(0, 10, "2. Melhores Hiperparametros Otimizados", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        pdf.set_font("helvetica", "B", 9)
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(90, 7, "Parametro", border=1, fill=True)
        pdf.cell(70, 7, "Valor Encontrado", border=1, align="R", fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        pdf.set_font("helvetica", "", 9)
        for k, v in best_config.items():
            valor_fmt = f"{v:.6f}" if isinstance(v, float) else str(v)
            pdf.cell(90, 6, str(k), border=1)
            pdf.cell(70, 6, valor_fmt, border=1, align="R", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(5)

    # 3. Gráficos de Desempenho e Comportamento
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "3. Graficos do Processo de Tuning", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    if tem_g_metricas:
        pdf.image(img_metricas, x=10, w=190)
        pdf.ln(5)

    if tem_g_convergencia:
        pdf.image(img_convergencia, x=10, w=190)
        pdf.ln(5)

    if tem_g_epocas_vs_m:
        pdf.image(img_epocas_vs_m, x=10, w=190)
        pdf.ln(5)

    if tem_g_duracao:
        pdf.image(img_duracao, x=10, w=190)
        pdf.ln(5)

    if tem_g_params:
        pdf.add_page()
        pdf.set_font("helvetica", "B", 13)
        pdf.set_text_color(0, 51, 102)
        pdf.cell(0, 10, "Dispersao: Hiperparametros vs Metrica", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.image(img_params, x=10, w=190)
        pdf.ln(5)

    # 4. Análise Detalhada do Melhor Trial (Best Case)
    pdf.add_page()
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "4. Analise Detalhada do Melhor Caso (Best Case)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(33, 33, 33)

    if best_trial_id:
        pdf.cell(0, 6, f"Identificador do Trial: {best_trial_id}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    metrica_limpa = metrica_alvo.replace("metrics/", "")
    col_m = metrica_limpa if metrica_limpa in df.columns else (metrica_alvo if metrica_alvo in df.columns else None)

    if col_m and not df.empty:
        best_row = df.loc[df[col_m].idxmax()]
        pdf.cell(0, 6, f"Valor de Pico ({metrica_limpa}): {best_row[col_m]:.4f}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.ln(3)

    if tem_g_curva_best:
        pdf.set_font("helvetica", "B", 11)
        pdf.cell(0, 8, "Curvas de Treinamento do Melhor Trial (Epoca a Epoca)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.image(img_curva_best, x=10, w=190)
        pdf.ln(5)

    # Salva o arquivo PDF no destino do experimento
    pdf_destino = os.path.join(pasta_experimento, "relatorio_tuning.pdf")
    pdf.output(pdf_destino)
    print(f"Relatório de Tuning PDF gerado com sucesso em: {pdf_destino}")

    # Limpeza dos gráficos temporários
    try:
        import shutil
        shutil.rmtree(pasta_graficos, ignore_errors=True)
    except Exception:
        pass

    return pdf_destino
