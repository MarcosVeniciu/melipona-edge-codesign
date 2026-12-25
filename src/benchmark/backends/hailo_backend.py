# -*- coding: utf-8 -*-
"""
Backend de inferência Hailo para aceleradores Hailo-8/8L.

Este é um PLACEHOLDER. A implementação real depende do HailoRT SDK estar
instalado na Raspberry Pi. A interface está completa para que o pipeline
funcione corretamente quando a implementação real for adicionada.

Para implementar o backend real:
1. Instalar hailo_platform (HailoRT SDK) na Raspberry Pi
2. Substituir os métodos com as chamadas ao HailoRT
3. O modelo deve ser um arquivo .hef (Hailo Executable Format)
"""

import logging
from typing import List, Optional

import numpy as np

from .base import Detection, InferenceBackend

logger = logging.getLogger(__name__)


class HailoBackend(InferenceBackend):
    """Backend de inferência para aceleradores Hailo-8/8L.

    PLACEHOLDER: A implementação real será adicionada quando o HailoRT
    estiver disponível na Raspberry Pi.
    """

    def __init__(self):
        self._model_path: Optional[str] = None
        self._device: str = "hailo"
        self._max_batch: int = 1
        self._imgsz: int = 640
        self._loaded: bool = False

    def load_model(self, model_path: str, device: str, **kwargs) -> None:
        """Carrega o modelo .hef no acelerador Hailo.

        Args:
            model_path: Caminho para o arquivo .hef do modelo.
            device: Deve ser 'hailo'.
            **kwargs:
                imgsz (int): Tamanho da imagem de entrada (default: 640).
        """
        self._model_path = model_path
        self._device = device
        self._imgsz = kwargs.get("imgsz", 640)

        # ------------------------------------------------------------------
        # TODO: Implementação real com HailoRT SDK
        #
        # from hailo_platform import (HEF, VDevice, HailoStreamInterface,
        #                             InferVStreams, ConfigureParams,
        #                             FormatType)
        #
        # self._hef = HEF(model_path)
        # self._target = VDevice()
        # configure_params = ConfigureParams.create_from_hef(
        #     self._hef, interface=HailoStreamInterface.PCIe
        # )
        # self._network_group = self._target.configure(
        #     self._hef, configure_params
        # )[0]
        # self._network_group_params = self._network_group.create_params()
        # ------------------------------------------------------------------

        self._loaded = True
        logger.warning(
            "⚠️ HailoBackend é um PLACEHOLDER. Modelo registrado mas não "
            f"carregado: {model_path}. Inferência retornará detecções vazias."
        )

    def predict_batch(self, images: List[np.ndarray]) -> List[List[Detection]]:
        """Executa inferência no acelerador Hailo.

        PLACEHOLDER: Retorna listas vazias de detecções.

        Args:
            images: Lista de arrays numpy (H, W, 3) BGR.

        Returns:
            Lista de listas vazias de Detection.
        """
        if not self._loaded:
            raise RuntimeError("Modelo não carregado. Chame load_model() antes.")

        # ------------------------------------------------------------------
        # TODO: Implementação real com HailoRT SDK
        #
        # Preprocessar imagens para o formato esperado pelo Hailo:
        #   - Redimensionar para self._imgsz
        #   - Converter BGR -> RGB
        #   - Normalizar (0-1 ou 0-255 conforme o modelo)
        #   - Criar batch como np.ndarray (N, H, W, 3)
        #
        # with InferVStreams(self._network_group, self._network_group_params) as pipeline:
        #     input_data = {input_vstream_info.name: batch_array}
        #     results = pipeline.infer(input_data)
        #
        # Pós-processar resultados do Hailo para extrair bounding boxes
        # ------------------------------------------------------------------

        return [[] for _ in images]

    def get_max_batch_size(self) -> int:
        """Retorna o batch size máximo do acelerador Hailo.

        O Hailo-8L tipicamente suporta batch=1 para modelos YOLO.
        O batch real depende do modelo e da configuração do HEF.
        """
        return self._max_batch

    def warmup(self, imgsz: int = 640) -> None:
        """Executa warmup no acelerador Hailo."""
        if not self._loaded:
            return
        logger.info("🔥 Warmup do HailoBackend (placeholder — sem efeito real).")

    def release(self) -> None:
        """Libera recursos do acelerador Hailo."""
        # ------------------------------------------------------------------
        # TODO: self._target.release() ou equivalente
        # ------------------------------------------------------------------
        self._loaded = False
        self._model_path = None
        logger.info("🧹 Recursos do HailoBackend liberados.")
