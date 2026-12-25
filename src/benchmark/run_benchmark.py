# -*- coding: utf-8 -*-
"""
CLI Entrypoint para o Benchmark de Pipeline de Tracking.

Carrega cenários a partir de um arquivo YAML e executa cada um
sequencialmente, gerando CSVs de timeseries e resumo consolidado.

Uso:
    python -m src.benchmark.run_benchmark --config cenarios_gpu.yaml
    python -m src.benchmark.run_benchmark --config cenarios_raspberry.yaml
"""

import argparse
import logging
import multiprocessing as mp
import os
import sys
from datetime import datetime

import pandas as pd
import yaml

# Ajuste de caminho para importar módulos do projeto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.benchmark.pipeline import executar_cenario, gerar_resumo, gerar_resumo_gpu
from src.utils.path_utils import resolver_caminho


def configurar_logging(output_dir: str) -> None:
    """Configura logging para console e arquivo."""
    log_file = os.path.join(output_dir, "benchmark.log")
    os.environ["BENCHMARK_LOG_FILE"] = log_file

    # Formato
    fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    datefmt = "%H:%M:%S"

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # Handler de console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(fmt, datefmt=datefmt))
    root_logger.addHandler(console_handler)

    # Forçar unbuffered output
    sys.stdout.reconfigure(line_buffering=True) if hasattr(sys.stdout, "reconfigure") else None

    # Handler de arquivo
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(fmt, datefmt=datefmt))
    root_logger.addHandler(file_handler)



def validar_cenario(cenario: dict, idx: int) -> bool:
    """Valida os campos obrigatórios de um cenário.

    Args:
        cenario: Dict com configuração do cenário.
        idx: Índice do cenário na lista (para log de erro).

    Returns:
        True se o cenário é válido.
    """
    logger = logging.getLogger(__name__)
    campos_obrigatorios = [
        "nome", "frame_rate", "ram_limite_mb", "cpu_cores",
        "duracao_stress_segundos", "video_path", "model_path",
        "tracker_yaml",
    ]

    for campo in campos_obrigatorios:
        if campo not in cenario:
            logger.error(f"❌ Cenário #{idx}: campo obrigatório '{campo}' ausente.")
            return False

    # Validar sub-campos SAHI
    if "sahi" not in cenario:
        logger.error(f"❌ Cenário #{idx}: seção 'sahi' ausente.")
        return False

    for sub in ["slice_size", "overlap_ratio"]:
        if sub not in cenario["sahi"]:
            logger.error(f"❌ Cenário #{idx}: campo 'sahi.{sub}' ausente.")
            return False

    # Resolver caminhos desatualizados ou relativos
    cenario["video_path"] = resolver_caminho(cenario.get("video_path"))
    cenario["model_path"] = resolver_caminho(cenario.get("model_path"))
    cenario["tracker_yaml"] = resolver_caminho(cenario.get("tracker_yaml"))

    # Validar existência de arquivos
    if not os.path.exists(cenario["video_path"]):
        logger.error(f"❌ Cenário #{idx}: vídeo não encontrado: {cenario['video_path']}")
        return False

    if not os.path.exists(cenario["model_path"]):
        logger.error(f"❌ Cenário #{idx}: modelo não encontrado: {cenario['model_path']}")
        return False

    if not os.path.exists(cenario["tracker_yaml"]):
        logger.error(f"❌ Cenário #{idx}: tracker YAML não encontrado: {cenario['tracker_yaml']}")
        return False

    return True


def main():
    # 'spawn' é obrigatório para concorrência com PyTorch CUDA
    try:
        mp.set_start_method("spawn", force=True)
    except RuntimeError:
        pass

    parser = argparse.ArgumentParser(
        description="Benchmark de Pipeline de Tracking com Simulação de Recursos.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python -m src.benchmark.run_benchmark --config cenarios_gpu.yaml
  python -m src.benchmark.run_benchmark --config cenarios_raspberry.yaml
  python -m src.benchmark.run_benchmark --config cenarios_gpu.yaml --output_dir resultados_benchmark
        """
    )

    parser.add_argument(
        "--config", "-c",
        type=str,
        required=True,
        help="Caminho para o arquivo YAML de cenários.",
    )
    parser.add_argument(
        "--output_dir", "-o",
        type=str,
        default="resultados_benchmark",
        help="Diretório base para salvar resultados (default: resultados_benchmark/).",
    )

    args = parser.parse_args()

    # Criar diretório de saída com timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d_%Hh%M")
    output_dir = os.path.join(args.output_dir, timestamp)
    os.makedirs(output_dir, exist_ok=True)

    # Configurar logging
    configurar_logging(output_dir)
    logger = logging.getLogger(__name__)

    # Carregar YAML de cenários
    args.config = resolver_caminho(args.config)
    if not os.path.exists(args.config):
        logger.error(f"❌ Arquivo de configuração não encontrado: {args.config}")
        sys.exit(1)

    with open(args.config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    cenarios = config.get("cenarios", [])
    if not cenarios:
        logger.error("❌ Nenhum cenário encontrado no arquivo de configuração.")
        sys.exit(1)

    logger.info(f"📋 {len(cenarios)} cenário(s) carregado(s) de {args.config}")
    logger.info(f"💾 Resultados serão salvos em: {output_dir}")

    # Validar todos os cenários antes de começar
    cenarios_validos = []
    for idx, cenario in enumerate(cenarios, 1):
        if validar_cenario(cenario, idx):
            cenarios_validos.append(cenario)
        else:
            logger.warning(f"⚠️ Cenário #{idx} ('{cenario.get('nome', '?')}') ignorado por erro de validação.")

    if not cenarios_validos:
        logger.error("❌ Nenhum cenário válido para executar.")
        sys.exit(1)

    logger.info(f"✅ {len(cenarios_validos)} cenário(s) válido(s) para execução.\n")

    # Executar cada cenário sequencialmente
    dfs_cenarios = {}
    for idx, cenario in enumerate(cenarios_validos, 1):
        nome = cenario["nome"]
        logger.info(f"\n{'#'*70}")
        logger.info(f"# CENÁRIO {idx}/{len(cenarios_validos)}: {nome}")
        logger.info(f"{'#'*70}")

        try:
            df_timeseries = executar_cenario(cenario)

            if not df_timeseries.empty:
                # Salvar timeseries CSV
                ts_filename = f"{nome}_timeseries.csv"
                ts_path = os.path.join(output_dir, ts_filename)
                df_timeseries.to_csv(ts_path, index=False, encoding="utf-8-sig")
                logger.info(f"💾 Timeseries salvo: {ts_path}")

                dfs_cenarios[nome] = df_timeseries
            else:
                logger.warning(f"⚠️ Cenário '{nome}' não gerou dados de timeseries.")

        except Exception as e:
            logger.error(f"❌ Erro ao executar cenário '{nome}': {e}", exc_info=True)
            continue

    # Gerar resumo consolidado
    if dfs_cenarios:
        df_resumo = gerar_resumo(dfs_cenarios)
        resumo_path = os.path.join(output_dir, "benchmark_resumo.csv")
        df_resumo.to_csv(resumo_path, index=False, encoding="utf-8-sig")
        logger.info(f"\n💾 Resumo consolidado salvo: {resumo_path}")

        # Imprimir resumo no console
        logger.info(f"\n{'='*70}")
        logger.info("📊 RESUMO CONSOLIDADO DE TODOS OS CENÁRIOS")
        logger.info(f"{'='*70}")

        colunas_resumo = [c for c in df_resumo.columns if c in [
            "cenario",
            "produtor_fps_media",
            "slicer_fps_media",
            "inferencia_fatias_ps_media",
            "reconstructor_fps_media",
            "tracker_fps_media", "tracker_fps_max",
            "ram_mb_max", "gpu_mem_mb_max",
            "latencia_media_ms_media",
            "fila_1_size_max", "fila_2_size_max",
        ]]
        if colunas_resumo:
            logger.info(f"\n{df_resumo[colunas_resumo].to_string(index=False)}")

        # Resumo GPU
        df_gpu_resumo = gerar_resumo_gpu(dfs_cenarios)
        if not df_gpu_resumo.empty:
            gpu_resumo_path = os.path.join(output_dir, "benchmark_gpu_resumo.csv")
            df_gpu_resumo.to_csv(gpu_resumo_path, index=False, encoding="utf-8-sig")
            logger.info(f"\n💾 Resumo GPU salvo: {gpu_resumo_path}")

            gpu_name = df_gpu_resumo["gpu_modelo"].iloc[0] if "gpu_modelo" in df_gpu_resumo.columns else "GPU"
            logger.info(f"\n{'='*70}")
            logger.info(f"Resumo GPU {gpu_name}")
            logger.info("-----")
            colunas_gpu_print = [c for c in ["Tempo medio inferencia (ms)", "Menor tempo inferencia (ms)", "Maior tempo inferencia (ms)"] if c in df_gpu_resumo.columns]
            logger.info(f"\n{df_gpu_resumo[colunas_gpu_print].to_string(index=False)}")
            logger.info(f"{'='*70}")
    else:
        logger.warning("⚠️ Nenhum cenário gerou resultados.")


    logger.info(f"\n✅ Benchmark finalizado! Resultados em: {output_dir}")


if __name__ == "__main__":
    main()
