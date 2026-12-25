# -*- coding: utf-8 -*-
"""
Utilitário para Resolução Dinâmica de Caminhos de Arquivos e Diretórios.
Garante compatibilidade de caminhos entre diferentes máquinas e usuários.
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def resolver_caminho(path_str: str) -> str:
    """Resolve caminhos absolutos desatualizados (ex: de outros usuários/ambientes) ou caminhos relativos ao projeto."""
    if not path_str or not isinstance(path_str, str):
        return path_str

    path_expanded = os.path.expanduser(path_str)
    if os.path.exists(path_expanded):
        return path_expanded

    # Se o caminho contém o nome do projeto (ex: melipona-tracking), redireciona para a raiz local (BASE_DIR)
    if "melipona-tracking/" in path_expanded:
        rel_part = path_expanded.split("melipona-tracking/", 1)[1]
        candidato = os.path.join(BASE_DIR, rel_part)
        if os.path.exists(candidato):
            return candidato

    # Se for um caminho relativo ao BASE_DIR
    if not os.path.isabs(path_expanded):
        candidato = os.path.join(BASE_DIR, path_expanded)
        if os.path.exists(candidato):
            return candidato

    return path_expanded
