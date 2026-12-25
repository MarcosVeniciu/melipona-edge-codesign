# -*- coding: utf-8 -*-
"""
Módulo de Codificação e Decodificação Acelerada de Quadros.

Fornece classes e estratégias para comprimir (encode) frames BGR em JPEG
e descomprimir (decode) de volta para matrizes BGR, com suporte a autodetecção
de hardware (NVIDIA GPU vs Raspberry Pi ARM NEON) e fallback transparente.
"""

import logging
import os
import platform
from abc import ABC, abstractmethod
from typing import Optional, Tuple

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# Tentar importar PyTurboJPEG para aceleração via SIMD/NEON/AVX2
try:
    from turbojpeg import TurboJPEG, TJPF_BGR
    _TURBO_JPEG_AVAILABLE = True
except ImportError:
    _TURBO_JPEG_AVAILABLE = False


class BaseFrameEncoderDecoder(ABC):
    """Interface base para codificação/decodificação de quadros em JPEG."""

    @abstractmethod
    def encode(self, frame: np.ndarray, quality: int = 90) -> np.ndarray:
        """Codifica imagem BGR (H, W, 3) para bytes JPEG (1D uint8 array)."""
        pass

    @abstractmethod
    def decode(self, jpeg_bytes: np.ndarray) -> np.ndarray:
        """Decodifica bytes JPEG (1D uint8 array) para imagem BGR (H, W, 3)."""
        pass


class TurboJPEGEncoderDecoder(BaseFrameEncoderDecoder):
    """Encoder/Decoder acelerado via PyTurboJPEG (SIMD/AVX2/NEON)."""

    def __init__(self, platform_name: str = "auto"):
        if not _TURBO_JPEG_AVAILABLE:
            raise RuntimeError("PyTurboJPEG não está instalado no ambiente.")
        self.tj = TurboJPEG()
        self.platform_name = platform_name
        logger.info(f"⚡ TurboJPEG Encoder/Decoder ativo (Aceleração: {platform_name})")

    def encode(self, frame: np.ndarray, quality: int = 90) -> np.ndarray:
        # TurboJPEG encode_bgr
        compressed_bytes = self.tj.encode(frame, pixel_format=TJPF_BGR, quality=quality)
        return np.frombuffer(compressed_bytes, dtype=np.uint8)

    def decode(self, jpeg_bytes: np.ndarray) -> np.ndarray:
        # TurboJPEG decode BGR
        bgr_array = self.tj.decode(jpeg_bytes.tobytes(), pixel_format=TJPF_BGR)
        return bgr_array


class OpenCVEncoderDecoder(BaseFrameEncoderDecoder):
    """Encoder/Decoder usando OpenCV (cv2.imencode / cv2.imdecode)."""

    def __init__(self):
        logger.info("ℹ️ OpenCV Encoder/Decoder (CPU) ativo.")

    def encode(self, frame: np.ndarray, quality: int = 90) -> np.ndarray:
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
        success, enc_img = cv2.imencode(".jpg", frame, encode_param)
        if not success:
            raise ValueError("Falha ao codificar frame com cv2.imencode.")
        return enc_img.reshape(-1)

    def decode(self, jpeg_bytes: np.ndarray) -> np.ndarray:
        dec_img = cv2.imdecode(jpeg_bytes, cv2.IMREAD_COLOR)
        if dec_img is None:
            raise ValueError("Falha ao decodificar frame com cv2.imdecode.")
        return dec_img


def obter_encoder_decoder(
    decoder_backend: str = "auto",
    config_path: str = "",
) -> BaseFrameEncoderDecoder:
    """Instancia o melhor encoder/decoder baseado na plataforma e configuração.

    Args:
        decoder_backend: 'auto', 'nvidia', 'raspberry', ou 'opencv'.
        config_path: Caminho para o YAML de configuração (usado no fallback).

    Returns:
        Instância de BaseFrameEncoderDecoder.
    """
    backend_solicitado = decoder_backend.lower()

    # Resolução automática de plataforma se 'auto'
    if backend_solicitado == "auto":
        is_gpu = False
        try:
            import torch
            is_gpu = torch.cuda.is_available()
        except ImportError:
            pass

        is_arm = "arm" in platform.machine().lower() or "aarch64" in platform.machine().lower()

        if "gpu" in config_path.lower() or is_gpu:
            plataforma_alvo = "NVIDIA CUDA / AVX2"
        elif "raspberry" in config_path.lower() or is_arm:
            plataforma_alvo = "Raspberry Pi ARM NEON"
        else:
            plataforma_alvo = "CPU Generic"
    elif backend_solicitado == "nvidia":
        plataforma_alvo = "NVIDIA CUDA / AVX2"
    elif backend_solicitado == "raspberry":
        plataforma_alvo = "Raspberry Pi ARM NEON"
    else:
        plataforma_alvo = "OpenCV CPU"

    # Tentar TurboJPEG se disponível
    if _TURBO_JPEG_AVAILABLE and backend_solicitado != "opencv":
        try:
            return TurboJPEGEncoderDecoder(platform_name=plataforma_alvo)
        except Exception as e:
            logger.warning(f"⚠️ Não foi possível inicializar TurboJPEG ({e}). Usando OpenCV fallback.")

    return OpenCVEncoderDecoder()
