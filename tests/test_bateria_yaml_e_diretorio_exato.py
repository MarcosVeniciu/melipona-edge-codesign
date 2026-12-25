# -*- coding: utf-8 -*-
"""
Testes Unitários para Suporte a Bateria YAML e Diretório Exato.
Módulos testados:
- src.mota_eval.src_mota.config
- src.auditorias.auditoria_deteccao
- src.inferencia.avaliar_modelo_validacao
- src.inferencia.avaliar_modelo_validacao_hef

Padrão estrito AAA (Arrange-Act-Assert).
"""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch
import pandas as pd
import yaml

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.mota_eval.src_mota.config import parse_args as parse_args_mota
from src.auditorias.auditoria_deteccao import (
    parse_args as parse_args_auditoria,
    carregar_bateria_yaml as carregar_bateria_auditoria,
    _df_para_tabela_markdown
)
from src.inferencia.avaliar_modelo_validacao import carregar_bateria_yaml as carregar_bateria_validacao_gpu
from src.inferencia.avaliar_modelo_validacao_hef import carregar_bateria_yaml as carregar_bateria_validacao_hef


class TestMotaEvalDiretorioExato(unittest.TestCase):
    """Testes para o flag --diretorio-exato no mota_eval."""

    def test_parse_args_com_diretorio_exato(self):
        # Arrange
        test_args = [
            "avaliar_mota_gpu.py",
            "--model-path", "modelos/best.pt",
            "--tracker-config", "configs/bytetrack.yaml",
            "--test-dir", "videos/test",
            "--output-dir", "resultados/direto",
            "--diretorio-exato"
        ]

        # Act
        with patch.object(sys, "argv", test_args):
            args = parse_args_mota()

        # Assert
        self.assertTrue(args.diretorio_exato)
        self.assertEqual(args.output_dir, "resultados/direto")

    def test_parse_args_sem_diretorio_exato_default_false(self):
        # Arrange
        test_args = [
            "avaliar_mota_gpu.py",
            "--model-path", "modelos/best.pt",
            "--tracker-config", "configs/bytetrack.yaml",
            "--test-dir", "videos/test",
        ]

        # Act
        with patch.object(sys, "argv", test_args):
            args = parse_args_mota()

        # Assert
        self.assertFalse(args.diretorio_exato)


class TestAuditoriaBateriaYaml(unittest.TestCase):
    """Testes para suporte a bateria YAML no módulo de auditoria."""

    def test_parse_args_com_bateria_yaml(self):
        # Arrange
        test_args = [
            "auditoria_deteccao.py",
            "--bateria-yaml", "src/auditorias/bateria_auditoria.yaml",
            "--diretorio-exato"
        ]

        # Act
        with patch.object(sys, "argv", test_args):
            args = parse_args_auditoria()

        # Assert
        self.assertEqual(args.bateria_yaml, "src/auditorias/bateria_auditoria.yaml")
        self.assertTrue(args.diretorio_exato)
        self.assertIsNone(args.model_path)

    def test_parse_args_sem_bateria_e_sem_obrigatorios_gera_erro(self):
        # Arrange
        test_args = [
            "auditoria_deteccao.py",
            "--output-dir", "alguma/pasta"
        ]

        # Act & Assert
        with patch.object(sys, "argv", test_args):
            with self.assertRaises(SystemExit):
                parse_args_auditoria()

    def test_carregar_bateria_auditoria_yaml(self):
        # Arrange
        conteudo_yaml = {
            "output_dir": "./saida_teste",
            "diretorio_exato": True,
            "testes": [
                {
                    "nome": "teste_unitario_1",
                    "model_path": "modelos/best.pt",
                    "tracker_config": "trackers/bytetrack.yaml",
                    "video_dir": "videos/teste"
                }
            ]
        }
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
            yaml.dump(conteudo_yaml, f)
            temp_path = f.name

        try:
            # Act
            cfg = carregar_bateria_auditoria(temp_path)

            # Assert
            self.assertEqual(cfg["output_dir"], "./saida_teste")
            self.assertTrue(cfg["diretorio_exato"])
            self.assertEqual(len(cfg["testes"]), 1)
            self.assertEqual(cfg["testes"][0]["nome"], "teste_unitario_1")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_df_para_tabela_markdown(self):
        # Arrange
        df = pd.DataFrame([
            {"modelo": "YOLO26n", "recall": 0.95, "gops": 2.87},
            {"modelo": "RT-DETR-L", "recall": 0.98, "gops": 110.0}
        ])

        # Act
        md = _df_para_tabela_markdown(df)

        # Assert
        self.assertIn("| modelo | recall | gops |", md)
        self.assertIn("| YOLO26n | 0.95 | 2.87 |", md)
        self.assertIn("| RT-DETR-L | 0.98 | 110.0 |", md)


class TestInferenciaBateriaYamlEDiretorioExato(unittest.TestCase):
    """Testes para o flag --diretorio-exato nos scripts de validação de inferência."""

    def test_carregar_bateria_gpu_com_diretorio_exato(self):
        # Arrange
        conteudo = {
            "output_dir": "./resultados_gpu",
            "diretorio_exato": True,
            "testes": [{"nome": "t1", "model_path": "best.pt"}]
        }
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
            yaml.dump(conteudo, f)
            temp_path = f.name

        try:
            # Act
            cfg = carregar_bateria_validacao_gpu(temp_path)

            # Assert
            self.assertTrue(cfg["diretorio_exato"])
            self.assertEqual(cfg["output_dir"], "./resultados_gpu")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_carregar_bateria_hef_com_diretorio_exato(self):
        # Arrange
        conteudo = {
            "output_dir": "./resultados_hef",
            "diretorio_exato": True,
            "testes": [{"nome": "t1", "model_path": "model.hef"}]
        }
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
            yaml.dump(conteudo, f)
            temp_path = f.name

        try:
            # Act
            cfg = carregar_bateria_validacao_hef(temp_path)

            # Assert
            self.assertTrue(cfg["diretorio_exato"])
            self.assertEqual(cfg["output_dir"], "./resultados_hef")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


if __name__ == "__main__":
    unittest.main()
