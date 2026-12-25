# -*- coding: utf-8 -*-
"""
Backend de inferência PyTorch/CUDA para modelos YOLO (Ultralytics).

Implementa a interface InferenceBackend usando a API da Ultralytics para
inferência em GPU CUDA. Inclui:
- Limitação de memória GPU via torch.cuda.set_per_process_memory_fraction()
- Pre-flight test automático para descobrir o batch size máximo
- Warmup para estabilizar latências
"""

import logging
import os
import sys
import warnings
from contextlib import contextmanager
from typing import List, Optional

import numpy as np
import torch
from ultralytics import YOLO

from .base import Detection, InferenceBackend

logger = logging.getLogger(__name__)


@contextmanager
def suppress_output():
    """Silencia stdout, stderr e warnings (incluindo logs C++ de CUDACachingAllocator)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        null_fd = None
        save_stdout = None
        save_stderr = None
        try:
            null_fd = os.open(os.devnull, os.O_RDWR)
            save_stdout = os.dup(1)
            save_stderr = os.dup(2)
            os.dup2(null_fd, 1)
            os.dup2(null_fd, 2)
            yield
        finally:
            if save_stdout is not None:
                os.dup2(save_stdout, 1)
                os.close(save_stdout)
            if save_stderr is not None:
                os.dup2(save_stderr, 2)
                os.close(save_stderr)
            if null_fd is not None:
                os.close(null_fd)


class PyTorchBackend(InferenceBackend):
    """Backend de inferência usando PyTorch/CUDA via Ultralytics YOLO."""

    def __init__(self):
        self._model: Optional[YOLO] = None
        self._device: str = "cpu"
        self._max_batch: int = 1
        self._imgsz: int = 640
        self._conf_threshold: float = 0.10

    def load_model(self, model_path: str, device: str, **kwargs) -> None:
        """Carrega o modelo YOLO e configura limites de memória GPU.

        Args:
            model_path: Caminho para os pesos .pt do modelo.
            device: Dispositivo PyTorch ('cuda:0', 'cpu', etc.).
            **kwargs:
                gpu_memoria_mb (int): Limite de memória GPU em MB. Se fornecido,
                    aplica torch.cuda.set_per_process_memory_fraction().
                imgsz (int): Tamanho da imagem de entrada (default: 640).
                conf_threshold (float): Limiar de confiança mínimo (default: 0.10).
        """
        gpu_mem_limit_mb = kwargs.get("gpu_memoria_mb", 0)
        self._imgsz = kwargs.get("imgsz", 640)
        self._conf_threshold = kwargs.get("conf_threshold", 0.10)

        # Aplicar limite de memória GPU antes de carregar o modelo
        if device.startswith("cuda") and gpu_mem_limit_mb > 0 and torch.cuda.is_available():
            gpu_idx = int(device.split(":")[1]) if ":" in device else 0
            torch.cuda.set_device(gpu_idx)
            dev_obj = torch.device(device)

            total_mem = torch.cuda.get_device_properties(dev_obj).total_memory
            total_mem_mb = total_mem / (1024 * 1024)

            if gpu_mem_limit_mb < total_mem_mb:
                fraction = gpu_mem_limit_mb / total_mem_mb
                fraction = max(0.05, min(fraction, 1.0))
                torch.cuda.set_per_process_memory_fraction(fraction, dev_obj)
                logger.info(
                    f"🔒 Memória GPU limitada a {gpu_mem_limit_mb}MB "
                    f"({fraction:.1%} de {total_mem_mb:.0f}MB total)"
                )
            else:
                logger.info(
                    f"ℹ️ Limite de GPU ({gpu_mem_limit_mb}MB) >= total "
                    f"({total_mem_mb:.0f}MB). Sem restrição aplicada."
                )

        self._device = device
        if "rtdetr" in model_path.lower():
            from ultralytics import RTDETR
            self._model = RTDETR(model_path)
            logger.info(f"✅ Modelo RT-DETR carregado: {model_path} no dispositivo {device}")
        else:
            self._model = YOLO(model_path)
            logger.info(f"✅ Modelo YOLO carregado: {model_path} no dispositivo {device}")

    def predict_batch(self, images: List[np.ndarray]) -> List[List[Detection]]:
        """Executa inferência YOLO em um batch de imagens.

        Args:
            images: Lista de arrays numpy (H, W, 3) BGR.

        Returns:
            Lista de listas de Detection, uma por imagem.
        """
        if not images or self._model is None:
            return [[] for _ in images] if images else []

        batch_size = self._max_batch if self._max_batch > 0 else len(images)

        batch_detections: List[List[Detection]] = []
        for i in range(0, len(images), batch_size):
            chunk = images[i : i + batch_size]
            try:
                with suppress_output():
                    results = self._model.predict(
                        source=chunk,
                        imgsz=self._imgsz,
                        device=self._device,
                        conf=self._conf_threshold,
                        verbose=False,
                        stream=False,
                    )
            except Exception as e:
                logger.warning(
                    f"⚠️ Erro ao processar batch de tamanho {len(chunk)}: {e}. "
                    f"Tentando processamento individual (fallback batch=1)."
                )
                results = []
                for img in chunk:
                    with suppress_output():
                        res = self._model.predict(
                            source=[img],
                            imgsz=self._imgsz,
                            device=self._device,
                            conf=self._conf_threshold,
                            verbose=False,
                            stream=False,
                        )
                    results.extend(res)

            for result in results:
                dets: List[Detection] = []
                if result.boxes is not None and len(result.boxes) > 0:
                    boxes = result.boxes.xyxy.cpu().numpy()
                    confs = result.boxes.conf.cpu().numpy()
                    cls_ids = result.boxes.cls.cpu().numpy().astype(int)

                    for box, conf, cls_id in zip(boxes, confs, cls_ids):
                        dets.append(Detection(
                            x1=float(box[0]),
                            y1=float(box[1]),
                            x2=float(box[2]),
                            y2=float(box[3]),
                            confidence=float(conf),
                            class_id=int(cls_id),
                        ))
                batch_detections.append(dets)

        return batch_detections

    def get_max_batch_size(self) -> int:
        """Retorna o batch size máximo determinado pelo pre-flight test."""
        return self._max_batch

    def run_preflight_batch_test(self, slice_size: int = 416, target_mem_pct: float = 0.80) -> int:
        """Descobre o batch size máximo que cabe na memória GPU configurada.

        Testa batch sizes **do maior para o menor** (busca descendente)
        para encontrar rapidamente o batch ótimo sem desperdiçar tempo
        testando batches pequenos que certamente funcionam.

        Args:
            slice_size: Tamanho da fatia SAHI (usado como dimensão da imagem de teste).
            target_mem_pct: Percentual alvo de uso da memória GPU (default: 0.80).

        Returns:
            O maior batch size que funcionou sem OOM.
        """
        if self._model is None:
            raise RuntimeError("Modelo não carregado. Chame load_model() antes.")

        if not self._device.startswith("cuda") or not torch.cuda.is_available():
            logger.info("ℹ️ Sem GPU CUDA disponível. Batch size fixo em 1.")
            self._max_batch = 1
            return 1

        dev_obj = torch.device(self._device)
        gpu_idx = int(self._device.split(":")[1]) if ":" in self._device else 0
        torch.cuda.set_device(gpu_idx)

        # Limpar cache antes do teste
        torch.cuda.empty_cache()
        try:
            torch.cuda.reset_peak_memory_stats(gpu_idx)
        except Exception:
            pass

        # Obter memória disponível (já respeitando o limite configurado)
        mem_total = torch.cuda.get_device_properties(dev_obj).total_memory
        # Se set_per_process_memory_fraction foi chamado, o limite efetivo
        # é menor que mem_total. Usamos memory_reserved como proxy.
        try:
            # Inferência de warmup com batch=1 para alocar memória base do modelo
            dummy = np.random.randint(0, 255, (slice_size, slice_size, 3), dtype=np.uint8)
            with suppress_output():
                self._model.predict(
                    source=[dummy], imgsz=self._imgsz, device=self._device,
                    conf=self._conf_threshold, verbose=False, stream=False
                )
        except Exception as e:
            logger.warning(f"⚠️ Warmup falhou: {e}. Batch size fixo em 1.")
            self._max_batch = 1
            return 1

        # Memória base consumida pelo modelo
        base_mem = torch.cuda.memory_allocated(dev_obj)
        mem_limit = mem_total * target_mem_pct
        mem_available = mem_limit - base_mem

        logger.info(
            f"🔍 Pre-flight test (busca descendente): "
            f"mem_total={mem_total / 1e6:.0f}MB, "
            f"base_model={base_mem / 1e6:.0f}MB, "
            f"disponível_para_batch={mem_available / 1e6:.0f}MB"
        )

        # Busca descendente: testar do maior para o menor
        test_sizes = [8192, 7680, 7168, 6144, 5120, 4096, 3072, 2048, 1500, 1100, 1024, 700, 512, 400, 300, 256, 128, 64, 32, 16, 8, 4, 2, 1]

        for batch_size in test_sizes:
            torch.cuda.empty_cache()
            try:
                torch.cuda.reset_peak_memory_stats(gpu_idx)
            except Exception:
                pass

            try:
                dummy_batch = [
                    np.random.randint(0, 255, (slice_size, slice_size, 3), dtype=np.uint8)
                    for _ in range(batch_size)
                ]
                with suppress_output():
                    self._model.predict(
                        source=dummy_batch, imgsz=self._imgsz, device=self._device,
                        conf=self._conf_threshold, verbose=False, stream=False
                    )

                peak_mem = torch.cuda.max_memory_allocated(dev_obj)
                if peak_mem <= mem_limit:
                    logger.info(f"   # Batch {batch_size}: Sucesso (uso: {peak_mem / 1e6:.0f}MB / {mem_limit / 1e6:.0f}MB)")
                    self._max_batch = batch_size
                    logger.info(f"🎯 Usando batch de {batch_size} para a simulação")
                    return batch_size
                else:
                    logger.info(f"   # Batch {batch_size}: Falha (excede limite configurado)")

            except Exception as e:
                logger.info(f"   # Batch {batch_size}: Falha ({type(e).__name__}: {e})")
                torch.cuda.empty_cache()

        # Fallback: batch=1 se nenhum tamanho funcionou
        self._max_batch = 1
        logger.info(f"🎯 Usando batch de 1 para a simulação (fallback)")
        return 1

    def warmup(self, imgsz: int = 640) -> None:
        """Executa warmup com imagem dummy para estabilizar latências."""
        if self._model is None:
            return
        dummy = np.random.randint(0, 255, (imgsz, imgsz, 3), dtype=np.uint8)
        for _ in range(3):
            self._model.predict(
                source=[dummy], imgsz=self._imgsz, device=self._device,
                conf=self._conf_threshold, verbose=False, stream=False
            )
        logger.info("🔥 Warmup do modelo concluído (3 iterações).")

    def release(self) -> None:
        """Libera recursos GPU."""
        self._model = None
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        logger.info("🧹 Recursos do PyTorchBackend liberados.")

    def get_device_name(self) -> str:
        """Retorna o nome amigável da GPU ou dispositivo PyTorch."""
        if self._device.startswith("cuda") and torch.cuda.is_available():
            gpu_idx = int(self._device.split(":")[1]) if ":" in self._device else 0
            return torch.cuda.get_device_name(gpu_idx)
        return self._device

    def synchronize(self) -> None:
        """Sincroniza a execução CUDA para garantir medições precisas de tempo."""
        if self._device.startswith("cuda") and torch.cuda.is_available():
            torch.cuda.synchronize()

