# -*- coding: utf-8 -*-
"""
Teste de integração do pipeline de benchmark com Ring Buffers.

Executa um cenário curto (5s) do pipeline completo usando Ring Buffers
para verificar:
- Inicialização e encerramento limpo de todos os processos e Ring Buffers
- Passagem de frames/fatias por todos os 5 nós sem exceções
- Métricas coletadas no DataFrame (incluindo Ring Buffer occupancy)
"""

import os
import pytest
import yaml

from src.benchmark.pipeline import executar_cenario


class TestPipelineRingBufferIntegration:
    """Teste de integração do pipeline completo com Ring Buffers."""

    def test_executar_cenario_curto(self):
        """Executa um cenário de 5 segundos e valida os resultados."""
        video_path = "/home/marcos.veniciu/melipona-tracking/mota_videos/marco/test/120FPS/10h00_Manhã_Alta_120fps/10h00_Manhã_Alta_120fps.mp4"
        model_path = "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v15/yolo26n/treino_normal/2026-07-18-H12-M59/weights/best.pt"
        tracker_yaml = "/home/marcos.veniciu/melipona-tracking/mota_videos/marco/validation/120FPS/tracker_120FPS_marco.yaml"

        if not os.path.exists(video_path) or not os.path.exists(model_path):
            pytest.skip("Vídeo ou modelo de teste não encontrados.")

        cenario = {
            "nome": "Test_Integration_RingBuffer",
            "frame_rate": 60,
            "ram_limite_mb": 4096,
            "ring_buffer_ram_pct": 0.50,
            "gpu_memoria_mb": 0,
            "cpu_cores": 4,
            "duracao_stress_segundos": 10.0,  # 10s para garantir fluxo completo do pipeline
            "video_loop": True,
            "video_path": video_path,
            "sahi": {
                "slice_size": 416,
                "overlap_ratio": 0.3,
            },
            "tracker_yaml": tracker_yaml,
            "model_path": model_path,
            "device": "cuda:0",
        }

        df = executar_cenario(cenario)

        # Verificações básicas no DataFrame resultante
        assert not df.empty, "DataFrame do timeseries não deve estar vazio"
        assert "ring_a_occupancy" in df.columns, "Coluna ring_a_occupancy deve estar presente"
        assert "ring_b_occupancy" in df.columns, "Coluna ring_b_occupancy deve estar presente"
        assert "produtor_frames_total" in df.columns
        assert "tracker_frames_total" in df.columns

        # Verificar se frames fluíram pelo pipeline
        produtor_total = df["produtor_frames_total"].iloc[-1]
        tracker_total = df["tracker_frames_total"].iloc[-1]

        assert produtor_total > 0, "Produtor deve ter enviado frames"
        assert tracker_total > 0, "Tracker deve ter processado frames"
