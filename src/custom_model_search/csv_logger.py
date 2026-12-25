#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Gravador síncrono e thread-safe de métricas de trials em CSV.
Permite monitoramento em tempo real e retomada de estudos.
"""

import os
import csv
import threading
import pandas as pd
from typing import Dict, Any, List, Optional


COLUNAS_PADRAO: List[str] = [
    "trial_id",
    "depth",
    "width",
    "max_channels",
    "params",
    "gflops",
    "precision_pt",
    "recall_pt",
    "map50_pt",
    "map50_95_pt",
    "precision_int8",
    "recall_int8",
    "map50_int8",
    "map50_95_int8",
    "fitness_fp32",
    "fitness_int8",
    "fitness_score",
    "train_time_sec",
    "status",
    "error_msg"
]


class TrialCSVLogger:
    """Gerenciador de gravação de resultados dos trials em CSV com suporte a concorrência."""

    def __init__(self, caminho_csv: str):
        self.caminho_csv = os.path.abspath(caminho_csv)
        self._lock = threading.Lock()
        self._inicializar_arquivo()

    def _inicializar_arquivo(self) -> None:
        """Cria o diretório e inicializa o arquivo com cabeçalho se não existir."""
        os.makedirs(os.path.dirname(self.caminho_csv), exist_ok=True)
        if not os.path.exists(self.caminho_csv):
            with open(self.caminho_csv, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=COLUNAS_PADRAO)
                writer.writeheader()

    def registrar_trial(self, dados: Dict[str, Any]) -> None:
        """Registra uma linha correspondente ao trial finalizado no CSV.

        Args:
            dados: Dicionário contendo os campos definidos em COLUNAS_PADRAO.
        """
        linha = {col: dados.get(col, "") for col in COLUNAS_PADRAO}
        with self._lock:
            with open(self.caminho_csv, "a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=COLUNAS_PADRAO)
                writer.writerow(linha)
                f.flush()
                os.fsync(f.fileno())

    def obter_dataframe(self) -> pd.DataFrame:
        """Retorna o conteúdo atual do CSV como um DataFrame pandas."""
        with self._lock:
            if not os.path.exists(self.caminho_csv):
                return pd.DataFrame(columns=COLUNAS_PADRAO)
            return pd.read_csv(self.caminho_csv)

    def obter_top_trials(
        self,
        k: int = 3,
        criterio: str = "fitness_score"
    ) -> List[Dict[str, Any]]:
        """Retorna a lista dos Top-K melhores trials com base no critério especificado.

        Args:
            k: Número de melhores modelos a retornar (padrão: 3).
            criterio: Coluna numérica usada para ordenação decrescente.

        Returns:
            Lista de dicionários com os dados dos Top-K trials.
        """
        df = self.obter_dataframe()
        if df.empty:
            return []
        
        # Filtra apenas trials com sucesso
        df_sucesso = df[df["status"] == "SUCCESS"].copy()
        if df_sucesso.empty:
            return []

        # Converte coluna de critério para numérico
        df_sucesso[criterio] = pd.to_numeric(df_sucesso[criterio], errors="coerce")
        df_ordenado = df_sucesso.sort_values(by=criterio, ascending=False)
        top_df = df_ordenado.head(k)
        return top_df.to_dict(orient="records")
