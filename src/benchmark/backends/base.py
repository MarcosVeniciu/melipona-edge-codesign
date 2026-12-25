# -*- coding: utf-8 -*-
"""
Interface abstrata para backends de inferência.

Define o contrato que todos os backends (PyTorch/CUDA, Hailo, etc.) devem
implementar para serem utilizados pelo nó de inferência do benchmark.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List

import numpy as np


@dataclass
class Detection:
    """Detecção individual retornada por um backend de inferência.

    Coordenadas em pixels relativos à fatia (não ao frame original).
    O nó de reconstrução é responsável por remapear para o frame original.
    """

    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_id: int


@dataclass
class SliceDetections:
    """Detecções de uma fatia, mantendo os metadados de origem."""

    frame_id: int
    slice_index: int
    total_slices: int
    slice_coords: tuple  # (x_offset, y_offset, width, height) no frame original
    detections: List[Detection] = field(default_factory=list)


class InferenceBackend(ABC):
    """Interface abstrata para backends de inferência.

    Cada backend encapsula a lógica de carregamento de modelo e inferência
    em batch para um hardware específico (GPU CUDA, Hailo, etc.).
    """

    @abstractmethod
    def load_model(self, model_path: str, device: str, **kwargs) -> None:
        """Carrega o modelo de detecção.

        Args:
            model_path: Caminho para os pesos do modelo (.pt, .hef, etc.).
            device: Dispositivo de inferência ('cuda:0', 'cpu', 'hailo', etc.).
            **kwargs: Parâmetros adicionais específicos do backend.
        """
        ...

    @abstractmethod
    def predict_batch(self, images: List[np.ndarray]) -> List[List[Detection]]:
        """Executa inferência em um batch de imagens.

        Args:
            images: Lista de arrays numpy (H, W, 3) BGR.

        Returns:
            Lista de listas de Detection, uma lista por imagem do batch.
        """
        ...

    @abstractmethod
    def get_max_batch_size(self) -> int:
        """Retorna o tamanho máximo de batch suportado pelo backend.

        Este valor é determinado pelo pre-flight test ou pela configuração.
        """
        ...

    @abstractmethod
    def warmup(self, imgsz: int = 640) -> None:
        """Executa um warmup do modelo para estabilizar tempos de inferência.

        Args:
            imgsz: Tamanho da imagem de entrada para o warmup.
        """
        ...

    @abstractmethod
    def release(self) -> None:
        """Libera os recursos do modelo (memória GPU, handles, etc.)."""
        ...

    def get_device_name(self) -> str:
        """Retorna o nome do dispositivo/hardware de inferência."""
        return "N/A"

    def synchronize(self) -> None:
        """Sincroniza a execução do hardware de inferência se necessário."""
        pass

