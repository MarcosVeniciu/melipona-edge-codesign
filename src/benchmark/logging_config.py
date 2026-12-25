# -*- coding: utf-8 -*-
"""
Configuração de logging para processos filhos em multiprocessing.
"""

import logging
import os
import sys
from typing import Optional


def configurar_logging_processo_filho(nome_processo: str, log_file: Optional[str] = None) -> None:
    """Configura o root logger para um processo filho spawned pelo multiprocessing.

    Args:
        nome_processo: Nome identificador do processo filho.
        log_file: Caminho opcional do arquivo de log. Se None, tenta ler de os.environ["BENCHMARK_LOG_FILE"].
    """
    root_logger = logging.getLogger()
    if root_logger.handlers:
        return

    root_logger.setLevel(logging.INFO)

    fmt = f"%(asctime)s [%(levelname)s] %(name)s [{nome_processo}]: %(message)s"
    datefmt = "%H:%M:%S"
    formatter = logging.Formatter(fmt, datefmt=datefmt)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    target_log_file = log_file or os.environ.get("BENCHMARK_LOG_FILE")
    if target_log_file:
        try:
            file_handler = logging.FileHandler(target_log_file, encoding="utf-8")
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
        except Exception:
            pass

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(line_buffering=True)
        except Exception:
            pass
