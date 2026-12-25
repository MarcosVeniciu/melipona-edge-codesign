"""
==============================================================================
HAILO UNIFIED INFERENCE PIPELINE & TELEMETRY MODULE
==============================================================================
Módulo centralizado e modular para aceleração de inferência na NPU Hailo-8L.
Utilizado de forma unificada por:
  - Avaliação de Validação / Inferência (src/inferencia/)
  - MOTA Evaluation & Tracking (src/mota_eval/)
  - Auditoria de Detecção e Rastreamento (src/auditorias/)
  - Benchmark e Testes de Estresse da NPU (src/teste_stress_NPU/)
==============================================================================
"""

import os
import sys
import time
import threading
import subprocess
from datetime import datetime
from typing import List, Dict, Any, Tuple, Optional, Generator

import cv2
import numpy as np

# Hailo Platform
try:
    from hailo_platform import (
        HEF, VDevice, Device, HailoStreamInterface, ConfigureParams,
        InputVStreamParams, OutputVStreamParams, FormatType, InferVStreams
    )
    HAILO_AVAILABLE = True
except ImportError:
    HAILO_AVAILABLE = False


# ==============================================================================
# 1. HARDWARE TELEMETRY (MONITOR TÉRMICO E ENERGÉTICO)
# ==============================================================================

class HardwareTelemetry:
    """
    Monitor de telemetria em segundo plano para o Raspberry Pi 5 e NPU Hailo-8L.
    Coleta em tempo real:
      - Temperatura de silício da NPU Hailo-8L (ts0 e ts1 em °C)
      - Estado de Throttling da NPU
      - Temperatura do SoC Raspberry Pi 5 (ARM Cortex-A76 em °C)
      - Potência total e por trilha (Watts via ADC PMIC DA9091)
      - Energia acumulada (Joules = Integral de Potência * tempo)
    """

    def __init__(self, sample_interval: float = 0.2):
        self.sample_interval = sample_interval
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self.records: List[Dict[str, Any]] = []
        self._device: Optional[Any] = None
        self._lock = threading.Lock()

        # Inicializa conexão de controle Hailo se disponível
        if HAILO_AVAILABLE:
            try:
                dev_ids = Device.scan()
                if dev_ids:
                    self._device = Device(dev_ids[0])
            except Exception:
                self._device = None

    def _read_pmic_power(self) -> Tuple[float, float, float, float]:
        """Lê tensões e correntes do PMIC DA9091 via vcgencmd e calcula Watts."""
        try:
            out = subprocess.check_output(["vcgencmd", "pmic_read_adc"], timeout=1).decode()
            currents: Dict[str, float] = {}
            volts: Dict[str, float] = {}
            for line in out.strip().split("\n"):
                parts = line.strip().split()
                if len(parts) >= 2:
                    name = parts[0]
                    val_str = parts[1]
                    if "current" in val_str:
                        currents[name] = float(val_str.split("=")[1].replace("A", ""))
                    elif "volt" in val_str:
                        volts[name] = float(val_str.split("=")[1].replace("V", ""))

            p_total = sum(
                currents[k] * volts[k.replace("_A", "_V")]
                for k in currents if k.replace("_A", "_V") in volts
            )
            p_core = currents.get("VDD_CORE_A", 0.0) * volts.get("VDD_CORE_V", 0.0)
            p_ddr = currents.get("DDR_VDD2_A", 0.0) * volts.get("DDR_VDD2_V", 0.0)
            p_pcie = currents.get("3V3_SYS_A", 0.0) * volts.get("3V3_SYS_V", 0.0)
            return p_total, p_core, p_ddr, p_pcie
        except Exception:
            return 0.0, 0.0, 0.0, 0.0

    def _read_soc_temp(self) -> float:
        """Lê a temperatura da CPU ARM do Raspberry Pi 5."""
        try:
            out = subprocess.check_output(["vcgencmd", "measure_temp"], timeout=1).decode()
            return float(out.replace("temp=", "").replace("'C", "").strip())
        except Exception:
            try:
                with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
                    return float(f.read().strip()) / 1000.0
            except Exception:
                return 0.0

    def _read_npu_telemetry(self) -> Tuple[float, float, bool]:
        """Lê os sensores térmicos ts0 e ts1 e estado de throttling da NPU Hailo-8L."""
        if self._device is not None:
            try:
                temp_info = self._device.control.get_chip_temperature()
                ts0 = float(temp_info.ts0_temperature)
                ts1 = float(temp_info.ts1_temperature)
                throttling = bool(self._device.control.get_throttling_state())
                return ts0, ts1, throttling
            except Exception:
                pass
        return 0.0, 0.0, False

    def _monitor_loop(self):
        t_start = time.perf_counter()
        last_t = t_start
        cumulative_joules = 0.0

        while self._running:
            now = time.perf_counter()
            dt = now - last_t
            last_t = now

            p_total, p_core, p_ddr, p_pcie = self._read_pmic_power()
            soc_t = self._read_soc_temp()
            npu_ts0, npu_ts1, npu_throt = self._read_npu_telemetry()

            cumulative_joules += p_total * dt

            dt_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            with self._lock:
                self.records.append({
                    "timestamp_s": round(now - t_start, 3),
                    "datetime": dt_str,
                    "npu_temp_ts0_c": npu_ts0,
                    "npu_temp_ts1_c": npu_ts1,
                    "npu_throttling": npu_throt,
                    "soc_temp_c": soc_t,
                    "potencia_total_w": p_total,
                    "potencia_cpu_w": p_core,
                    "potencia_ddr_w": p_ddr,
                    "potencia_pcie_w": p_pcie,
                    "energia_acumulada_j": cumulative_joules
                })

            time.sleep(self.sample_interval)

    def start(self):
        """Inicia a coleta em segundo plano com amostra imediata."""
        if not self._running:
            self._running = True
            self.records.clear()
            # Coleta primeira amostra síncrona
            p_total, p_core, p_ddr, p_pcie = self._read_pmic_power()
            soc_t = self._read_soc_temp()
            npu_ts0, npu_ts1, npu_throt = self._read_npu_telemetry()
            dt_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            self.records.append({
                "timestamp_s": 0.0,
                "datetime": dt_str,
                "npu_temp_ts0_c": npu_ts0,
                "npu_temp_ts1_c": npu_ts1,
                "npu_throttling": npu_throt,
                "soc_temp_c": soc_t,
                "potencia_total_w": p_total,
                "potencia_cpu_w": p_core,
                "potencia_ddr_w": p_ddr,
                "potencia_pcie_w": p_pcie,
                "energia_acumulada_j": 0.0
            })
            self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self._thread.start()

    def get_latest_temperature(self) -> Tuple[float, float]:
        """Retorna a temperatura mais recente registrada (npu_max, soc_temp) de forma thread-safe."""
        with self._lock:
            if self.records:
                r = self.records[-1]
                npu_t = max(r.get("npu_temp_ts0_c", 0.0), r.get("npu_temp_ts1_c", 0.0))
                soc_t = r.get("soc_temp_c", 0.0)
                return npu_t, soc_t
            return 0.0, 0.0

    def stop(self) -> Dict[str, Any]:
        """Para a coleta e retorna um sumário estatístico."""
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2.0)

        with self._lock:
            if not self.records:
                return {}

            npu_ts0_vals = [r["npu_temp_ts0_c"] for r in self.records if r["npu_temp_ts0_c"] > 0]
            soc_vals = [r["soc_temp_c"] for r in self.records if r["soc_temp_c"] > 0]
            p_vals = [r["potencia_total_w"] for r in self.records if r["potencia_total_w"] > 0]
            duracao = self.records[-1]["timestamp_s"] if len(self.records) > 1 else 0.001
            avg_p = float(np.mean(p_vals)) if p_vals else 0.0
            total_j = avg_p * duracao

            return {
                "npu_temp_inicial_c": npu_ts0_vals[0] if npu_ts0_vals else 0.0,
                "npu_temp_min_c": min(npu_ts0_vals) if npu_ts0_vals else 0.0,
                "npu_temp_max_c": max(npu_ts0_vals) if npu_ts0_vals else 0.0,
                "npu_temp_media_c": float(np.mean(npu_ts0_vals)) if npu_ts0_vals else 0.0,
                "npu_delta_temp_c": (max(npu_ts0_vals) - npu_ts0_vals[0]) if npu_ts0_vals else 0.0,
                "soc_temp_inicial_c": soc_vals[0] if soc_vals else 0.0,
                "soc_temp_min_c": min(soc_vals) if soc_vals else 0.0,
                "soc_temp_max_c": max(soc_vals) if soc_vals else 0.0,
                "soc_temp_media_c": float(np.mean(soc_vals)) if soc_vals else 0.0,
                "soc_delta_temp_c": (max(soc_vals) - soc_vals[0]) if soc_vals else 0.0,
                "potencia_media_w": avg_p,
                "potencia_pico_w": max(p_vals) if p_vals else 0.0,
                "energia_total_joules": total_j,
                "total_amostras": len(self.records),
                "duracao_segundos": duracao
            }


    def save_csv(self, filepath: str):
        """Salva a série temporal completa em CSV."""
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        import csv
        with self._lock:
            if not self.records:
                return
            keys = list(self.records[0].keys())
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(self.records)


# ==============================================================================
# 2. FRAME MEMORY QUEUE (FILA PRÉ-CARREGADA NA RAM)
# ==============================================================================

class FrameMemoryQueue:
    """
    Fila em memória RAM com buffers contíguos uint8 RGB no formato exato da NPU.
    Elimina a latência de disco, decodificação de vídeo e cv2.resize do loop crítico.
    """

    def __init__(self, target_w: int = 736, target_h: int = 736):
        self.target_w = target_w
        self.target_h = target_h
        self.frames: List[np.ndarray] = []
        self.metadata: List[Dict[str, Any]] = []

    def add_image(self, img_bgr: np.ndarray, meta: Optional[Dict[str, Any]] = None):
        """Redimensiona, converte para RGB e armazena array uint8 contíguo."""
        h, w = img_bgr.shape[:2]
        if w != self.target_w or h != self.target_h:
            resized = cv2.resize(img_bgr, (self.target_w, self.target_h))
        else:
            resized = img_bgr

        # Converte BGR para RGB
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        contiguous_rgb = np.ascontiguousarray(rgb, dtype=np.uint8)

        self.frames.append(contiguous_rgb)
        self.metadata.append(meta if meta is not None else {"orig_shape": (h, w)})

    def load_from_paths(self, img_paths: List[str], max_images: Optional[int] = None):
        """Carrega e enfileira uma lista de imagens a partir do disco."""
        targets = img_paths[:max_images] if max_images else img_paths
        for p in targets:
            img = cv2.imread(p)
            if img is not None:
                self.add_image(img, {"path": p, "id": os.path.splitext(os.path.basename(p))[0]})

    def load_from_video(
        self,
        video_path: str,
        max_frames: Optional[int] = None,
        roi: Optional[Tuple[int, int, int, int]] = None
    ):
        """Extrai, aplica ROI/recorte se configurado, redimensiona e enfileira na RAM."""
        cap = cv2.VideoCapture(video_path)
        frame_idx = 0
        try:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                if roi is not None:
                    rx1, ry1, rx2, ry2 = roi
                    frame = frame[ry1:ry2, rx1:rx2]

                self.add_image(frame, {"video_path": video_path, "frame_idx": frame_idx})
                frame_idx += 1
                if max_frames and frame_idx >= max_frames:
                    break
        finally:
            cap.release()

    def __len__(self) -> int:
        return len(self.frames)

    def get_batches(self, batch_size: int) -> Generator[Tuple[np.ndarray, List[Dict[str, Any]]], None, None]:
        """Gera lotes contíguos de shape (B, H, W, 3)."""
        total = len(self.frames)
        for i in range(0, total, batch_size):
            chunk = self.frames[i:i + batch_size]
            chunk_meta = self.metadata[i:i + batch_size]
            batch_array = np.ascontiguousarray(np.stack(chunk, axis=0))
            yield batch_array, chunk_meta

    def get_full_array(self) -> np.ndarray:
        """Retorna todos os frames em um único array contíguo (N, H, W, 3)."""
        return np.ascontiguousarray(np.stack(self.frames, axis=0))


# ==============================================================================
# 3. GERADOR DE ÂNCORAS DINÂMICO
# ==============================================================================

def gerar_ancoras_hailo(imgsz_w: int = 736, imgsz_h: int = 736, strides: Optional[List[int]] = None) -> Tuple[np.ndarray, np.ndarray]:
    """
    Gera coordenadas centrais de âncoras para decodificação na NPU.
    Suporta P3-Only (stride [8]) ou Multi-Scale (strides [8, 16, 32]).
    """
    if strides is None:
        strides = [8, 16, 32]
    anchors_list = []
    strides_list = []
    for s in strides:
        grid_w = imgsz_w // s
        grid_h = imgsz_h // s
        grid_x, grid_y = np.meshgrid(np.arange(grid_w), np.arange(grid_h))
        grid = np.stack([grid_x, grid_y], axis=-1).reshape(-1, 2) + 0.5
        anchors_list.append(grid)
        strides_list.append(np.full((grid.shape[0], 1), s))

    anchors = np.concatenate(anchors_list, axis=0).astype(np.float32)
    strides_arr = np.concatenate(strides_list, axis=0).astype(np.float32)
    return anchors, strides_arr


# ==============================================================================
# 4. HAILO UNIFIED INFERENCE PIPELINE
# ==============================================================================

class HailoUnifiedPipeline:
    """
    Pipeline unificado de inferência Hailo-8L.
    Gerencia:
      - Inicialização de VDevice, NetworkGroup e VStreams
      - Ingestão de lotes arbitrários (1, 8, 16, 42, 60, etc.)
      - Decodificação de cabeças convolucionais (Custom) ou desacopladas (Standard)
      - NMS vetorial de alta velocidade
    """

    def __init__(self, model_path: str, imgsz_w: int = 736, imgsz_h: int = 736):
        self.model_path = model_path
        self.imgsz_w = imgsz_w
        self.imgsz_h = imgsz_h
        self.is_hailo = HAILO_AVAILABLE and model_path.endswith(".hef")

        self.hef = None
        self.target = None
        self.network_group = None
        self.network_group_params = None
        self.input_vstreams_params = None
        self.output_vstreams_params = None
        self.infer_pipeline = None
        self.input_name = None
        self.active_context = None

        self.anchors, self.strides = gerar_ancoras_hailo(self.imgsz_w, self.imgsz_h)

        if self.is_hailo:
            self._init_hardware()

    def _init_hardware(self):
        try:
            self.hef = HEF(self.model_path)
            self.target = VDevice()
            configure_params = ConfigureParams.create_from_hef(self.hef, interface=HailoStreamInterface.PCIe)
            self.network_group = self.target.configure(self.hef, configure_params)[0]
            self.network_group_params = self.network_group.create_params()
            self.input_vstreams_params = InputVStreamParams.make_from_network_group(
                self.network_group, format_type=FormatType.UINT8
            )
            self.output_vstreams_params = OutputVStreamParams.make_from_network_group(
                self.network_group, format_type=FormatType.FLOAT32
            )

            input_info = self.hef.get_input_vstream_infos()[0]
            self.input_name = input_info.name

            if hasattr(input_info, "shape") and len(input_info.shape) >= 2:
                hef_h, hef_w = input_info.shape[0], input_info.shape[1]
                if hef_w != self.imgsz_w or hef_h != self.imgsz_h:
                    self.imgsz_w = hef_w
                    self.imgsz_h = hef_h
                    self.anchors, self.strides = gerar_ancoras_hailo(self.imgsz_w, self.imgsz_h)
        except Exception as e:
            print(f"⚠️ Erro ao inicializar NPU Hailo ({e}). Alternando para modo fallback.")
            self.is_hailo = False

    def __enter__(self):
        if self.is_hailo:
            self.activation_context = self.network_group.activate(self.network_group_params)
            self.activation_context.__enter__()
            self.infer_pipeline = InferVStreams(
                self.network_group, self.input_vstreams_params, self.output_vstreams_params
            )
            self.active_context = self.infer_pipeline.__enter__()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.is_hailo:
            if self.active_context:
                try: self.infer_pipeline.__exit__(exc_type, exc_val, exc_tb)
                except Exception: pass
            if self.activation_context:
                try: self.activation_context.__exit__(exc_type, exc_val, exc_tb)
                except Exception: pass

    def infer_batch(
        self,
        batch_uint8: np.ndarray,
        conf_thresh: float = 0.25,
        nms_thresh: float = 0.45,
        infer_pipeline=None
    ) -> List[List[Dict[str, Any]]]:
        """
        Executa inferência na NPU para um lote contíguo (B, H, W, 3) uint8.
        Retorna uma lista de listas de detecções: [ [dets_frame_0], [dets_frame_1], ... ]
        """
        pipeline_to_use = infer_pipeline if infer_pipeline is not None else self.infer_pipeline
        if not self.is_hailo or pipeline_to_use is None:
            return [[] for _ in range(batch_uint8.shape[0])]

        batch_size = batch_uint8.shape[0]

        # Ingestão DMA direta na NPU
        raw_output = pipeline_to_use.infer({self.input_name: batch_uint8})
        output_keys = list(raw_output.keys())
        if not output_keys:
            return [[] for _ in range(batch_size)]

        batch_detections: List[List[Dict[str, Any]]] = []

        # Identificação da arquitetura das saídas do HEF
        # Caso 1: Duas saídas (Boxes + Scores) — Ex: YOLO26-Custom (conv25/conv28) ou Standard Desacoplado
        if len(output_keys) >= 2 or any(hasattr(raw_output[k], "shape") and raw_output[k].shape[-1] == 4 for k in output_keys):
            boxes_key = [k for k in output_keys if hasattr(raw_output[k], "shape") and raw_output[k].shape[-1] == 4][0]
            scores_key = [k for k in output_keys if k != boxes_key][0]

            raw_boxes_all = raw_output[boxes_key]
            raw_scores_all = raw_output[scores_key]

            # Re-formata para (B, N, 4) e (B, N, C)
            b_boxes = raw_boxes_all.reshape(batch_size, -1, 4)
            b_scores = raw_scores_all.reshape(batch_size, -1, raw_scores_all.shape[-1])

            # Aplica sigmoid apenas se os scores forem logits (possuírem valores negativos ou fora de [0, 1])
            if np.any(b_scores < 0) or np.max(b_scores) > 1.05:
                b_scores = 1.0 / (1.0 + np.exp(-np.clip(b_scores, -50.0, 50.0)))

            num_boxes = b_boxes.shape[1]
            p3_count = (self.imgsz_h // 8) * (self.imgsz_w // 8)
            if num_boxes == p3_count and len(self.anchors) != p3_count:
                anchors, strides = gerar_ancoras_hailo(self.imgsz_w, self.imgsz_h, strides=[8])
            else:
                anchors, strides = self.anchors, self.strides

            for i in range(batch_size):
                boxes = b_boxes[i]
                scores = b_scores[i]

                # OTIMIZAÇÃO 1: Early Masking SIMD - descarta 98% das âncoras antes de decodificar
                max_scores = np.max(scores, axis=1)
                mask = max_scores >= conf_thresh
                if not np.any(mask):
                    batch_detections.append([])
                    continue

                boxes_f = boxes[mask]
                scores_f = scores[mask]
                anchors_f = anchors[mask]
                strides_f = strides[mask]
                confidences_f = max_scores[mask]
                classes_f = np.argmax(scores_f, axis=1)

                # Decodificação adaptativa: caixas absolutas em pixel (Standard ew_mult1) vs relativas DFL (Custom)
                if np.max(boxes_f) > 50.0:
                    x1_f = boxes_f[:, 0]
                    y1_f = boxes_f[:, 1]
                    x2_f = boxes_f[:, 2]
                    y2_f = boxes_f[:, 3]
                else:
                    x1_f = (anchors_f[:, 0] - boxes_f[:, 0]) * strides_f[:, 0]
                    y1_f = (anchors_f[:, 1] - boxes_f[:, 1]) * strides_f[:, 0]
                    x2_f = (anchors_f[:, 0] + boxes_f[:, 2]) * strides_f[:, 0]
                    y2_f = (anchors_f[:, 1] + boxes_f[:, 3]) * strides_f[:, 0]

                w_f = x2_f - x1_f
                h_f = y2_f - y1_f

                boxes_cv = np.column_stack([x1_f, y1_f, w_f, h_f]).tolist()
                confs_cv = confidences_f.tolist()

                # NMS em C++ nativo acelerado (OpenCV DNN C++ / ARM NEON)
                indices = cv2.dnn.NMSBoxes(boxes_cv, confs_cv, conf_thresh, nms_thresh)
                if len(indices) == 0:
                    batch_detections.append([])
                    continue

                if isinstance(indices, np.ndarray):
                    indices = indices.flatten()

                dets = []
                for idx in indices:
                    dets.append({
                        "class_id": int(classes_f[idx]),
                        "conf": float(confidences_f[idx]),
                        "box": [float(x1_f[idx]), float(y1_f[idx]), float(x2_f[idx]), float(y2_f[idx])]
                    })
                batch_detections.append(dets)

            return batch_detections

        # Caso 2: Saída Única Transposta (formato antigo YOLO26n: 1, 6, 11109)
        single_t = raw_output[output_keys[0]]
        s_reshaped = single_t.reshape(batch_size, 6, -1)

        for i in range(batch_size):
            item = s_reshaped[i]
            boxes = item[:4].T   # (N, 4)
            scores = item[4:].T  # (N, 2)

            if np.any(scores < 0) or np.max(scores) > 1.0:
                scores = 1.0 / (1.0 + np.exp(-np.clip(scores, -50.0, 50.0)))

            x1 = boxes[:, 0]
            y1 = boxes[:, 1]
            x2 = boxes[:, 2]
            y2 = boxes[:, 3]

            dets = self._filter_and_nms(x1, y1, x2, y2, scores, conf_thresh, nms_thresh)
            batch_detections.append(dets)

        return batch_detections

    def _filter_and_nms(
        self,
        x1: np.ndarray,
        y1: np.ndarray,
        x2: np.ndarray,
        y2: np.ndarray,
        scores: np.ndarray,
        conf_thresh: float,
        nms_thresh: float
    ) -> List[Dict[str, Any]]:
        """Aplica limiarização de confiança e NMS rápido em CPU."""
        max_scores = np.max(scores, axis=1)
        mask = max_scores >= conf_thresh
        if not np.any(mask):
            return []

        x1_f = x1[mask]
        y1_f = y1[mask]
        x2_f = x2[mask]
        y2_f = y2[mask]
        scores_f = scores[mask]
        classes_f = np.argmax(scores_f, axis=1)
        confidences_f = max_scores[mask]

        w_f = x2_f - x1_f
        h_f = y2_f - y1_f

        # OpenCV NMSBoxes requer coordenadas [x, y, w, h]
        boxes_cv = np.column_stack([x1_f, y1_f, w_f, h_f]).tolist()
        confs_cv = confidences_f.tolist()

        indices = cv2.dnn.NMSBoxes(boxes_cv, confs_cv, conf_thresh, nms_thresh)
        if len(indices) == 0:
            return []

        if isinstance(indices, np.ndarray):
            indices = indices.flatten()

        detections = []
        for idx in indices:
            detections.append({
                "class_id": int(classes_f[idx]),
                "conf": float(confidences_f[idx]),
                "box": [float(x1_f[idx]), float(y1_f[idx]), float(x2_f[idx]), float(y2_f[idx])]
            })
        return detections

    def infer_images(
        self,
        images_list: List[np.ndarray],
        infer_pipeline=None,
        conf_thres: float = 0.25,
        nms_thres: float = 0.45,
        batch_size: Optional[int] = None
    ) -> Tuple[List[List[Dict[str, Any]]], float]:
        """
        Executa inferência para uma lista de imagens arbitrárias (BGR numpy arrays).
        Aplica redimensionamento automático, conversão uint8 RGB contígua,
        padding automático caso len(images_list) < batch_size,
        medição precisa do tempo de hardware da NPU e escalonamento para dimensões originais.
        Retorna (batch_results[:num_real], tempo_npu_hardware_sec).
        """
        num_real = len(images_list)
        if num_real == 0:
            return [], 0.0

        target_batch = batch_size if batch_size is not None else num_real

        processed_batch = []
        orig_shapes = []
        for img in images_list:
            if not isinstance(img, np.ndarray):
                img = np.array(img)
            if img.dtype != np.uint8:
                img = np.nan_to_num(img, nan=0.0, posinf=255, neginf=0).clip(0, 255).astype(np.uint8)
            h_orig, w_orig = img.shape[:2]
            orig_shapes.append((h_orig, w_orig))

            if w_orig != self.imgsz_w or h_orig != self.imgsz_h:
                img_resized = cv2.resize(img, (self.imgsz_w, self.imgsz_h))
            else:
                img_resized = img

            img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
            processed_batch.append(np.ascontiguousarray(img_rgb, dtype=np.uint8))

        # Padding para preencher o lote configurado no hardware
        if num_real < target_batch:
            num_pads = target_batch - num_real
            dummy_pad = np.zeros((self.imgsz_h, self.imgsz_w, 3), dtype=np.uint8)
            for _ in range(num_pads):
                processed_batch.append(dummy_pad)
                orig_shapes.append((self.imgsz_h, self.imgsz_w))

        input_tensor = np.ascontiguousarray(np.stack(processed_batch, axis=0))

        # Pipeline ativo
        pipeline_to_use = infer_pipeline if infer_pipeline is not None else self.infer_pipeline
        auto_ctx = False
        if pipeline_to_use is None and self.is_hailo:
            self.__enter__()
            pipeline_to_use = self.infer_pipeline
            auto_ctx = True

        tempo_hardware = 0.0
        try:
            if self.is_hailo and pipeline_to_use is not None:
                t0 = time.perf_counter()
                raw_output = pipeline_to_use.infer({self.input_name: input_tensor})
                t1 = time.perf_counter()
                tempo_hardware = t1 - t0
            else:
                raw_output = {}

            if not raw_output:
                return [[] for _ in range(num_real)], tempo_hardware

            output_keys = list(raw_output.keys())

            # Caso 1: NMS Integrado no HEF
            first_val = raw_output[output_keys[0]][0]
            if isinstance(first_val, list):
                batch_results = []
                for b_idx in range(num_real):
                    h_orig, w_orig = orig_shapes[b_idx]
                    preds_b = raw_output[output_keys[0]][b_idx]
                    detections = []
                    if isinstance(preds_b, list):
                        for cls_id, class_dets in enumerate(preds_b):
                            for det in class_dets:
                                if len(det) >= 5:
                                    ymin, xmin, ymax, xmax, conf = det[:5]
                                    if conf >= conf_thres:
                                        detections.append({
                                            "class_id": int(cls_id),
                                            "conf": float(conf),
                                            "box": [
                                                float(xmin * w_orig),
                                                float(ymin * h_orig),
                                                float(xmax * w_orig),
                                                float(ymax * h_orig),
                                            ],
                                        })
                    batch_results.append(detections)
                return batch_results, tempo_hardware

            # Caso 2: Duas saídas de convolução (Custom P3 ou Standard Desacoplado)
            is_dual_tensor = len(output_keys) >= 2 or any(hasattr(raw_output[k], "shape") and raw_output[k].shape[-1] == 4 for k in output_keys)
            batch_results = []

            if is_dual_tensor:
                boxes_key = [k for k in output_keys if hasattr(raw_output[k], "shape") and raw_output[k].shape[-1] == 4][0]
                scores_key = [k for k in output_keys if k != boxes_key][0]
                all_boxes = raw_output[boxes_key]
                all_scores = raw_output[scores_key]

                b_boxes = all_boxes.reshape(input_tensor.shape[0], -1, 4)
                b_scores = all_scores.reshape(input_tensor.shape[0], -1, all_scores.shape[-1])

                if np.any(b_scores < 0) or np.max(b_scores) > 1.05:
                    b_scores = 1.0 / (1.0 + np.exp(-np.clip(b_scores, -50.0, 50.0)))

                num_boxes = b_boxes.shape[1]
                p3_count = (self.imgsz_h // 8) * (self.imgsz_w // 8)
                if num_boxes == p3_count and len(self.anchors) != p3_count:
                    anchors, strides = gerar_ancoras_hailo(self.imgsz_w, self.imgsz_h, strides=[8])
                else:
                    anchors, strides = self.anchors, self.strides

                for b_idx in range(num_real):
                    h_orig, w_orig = orig_shapes[b_idx]
                    scores = b_scores[b_idx]

                    # Early Masking: filtra âncoras antes de projetar coordenadas e aplicar scaling
                    max_scores = np.max(scores, axis=1)
                    mask = max_scores >= conf_thres
                    if not np.any(mask):
                        batch_results.append([])
                        continue

                    boxes_f = b_boxes[b_idx][mask]
                    scores_f = scores[mask]
                    anchors_f = anchors[mask]
                    strides_f = strides[mask]
                    confidences_f = max_scores[mask]
                    classes_f = np.argmax(scores_f, axis=1)

                    # Decodificação adaptativa: caixas absolutas em pixel (Standard ew_mult1) vs relativas DFL (Custom)
                    if np.max(boxes_f) > 50.0:
                        x1 = boxes_f[:, 0]
                        y1 = boxes_f[:, 1]
                        x2 = boxes_f[:, 2]
                        y2 = boxes_f[:, 3]
                    else:
                        x1 = (anchors_f[:, 0] - boxes_f[:, 0]) * strides_f[:, 0]
                        y1 = (anchors_f[:, 1] - boxes_f[:, 1]) * strides_f[:, 0]
                        x2 = (anchors_f[:, 0] + boxes_f[:, 2]) * strides_f[:, 0]
                        y2 = (anchors_f[:, 1] + boxes_f[:, 3]) * strides_f[:, 0]


                    scale_x = w_orig / float(self.imgsz_w)
                    scale_y = h_orig / float(self.imgsz_h)
                    x1 = np.clip(x1 * scale_x, 0, w_orig)
                    y1 = np.clip(y1 * scale_y, 0, h_orig)
                    x2 = np.clip(x2 * scale_x, 0, w_orig)
                    y2 = np.clip(y2 * scale_y, 0, h_orig)

                    w_f = x2 - x1
                    h_f = y2 - y1

                    boxes_cv = np.column_stack([x1, y1, w_f, h_f]).tolist()
                    confs_cv = confidences_f.tolist()

                    indices = cv2.dnn.NMSBoxes(boxes_cv, confs_cv, conf_thres, nms_thres)
                    if len(indices) == 0:
                        batch_results.append([])
                        continue

                    if isinstance(indices, np.ndarray):
                        indices = indices.flatten()

                    dets = []
                    for idx in indices:
                        dets.append({
                            "class_id": int(classes_f[idx]),
                            "conf": float(confidences_f[idx]),
                            "box": [float(x1[idx]), float(y1[idx]), float(x2[idx]), float(y2[idx])]
                        })
                    batch_results.append(dets)
                return batch_results, tempo_hardware

            # Caso 3: Tensor único transposto
            single_output = raw_output[output_keys[0]]
            s_reshaped = single_output.reshape(input_tensor.shape[0], 6, -1)

            for b_idx in range(num_real):
                h_orig, w_orig = orig_shapes[b_idx]
                item = s_reshaped[b_idx]
                boxes = item[:4].T
                scores = item[4:].T

                if np.any(scores < 0) or np.max(scores) > 1.0:
                    scores = 1.0 / (1.0 + np.exp(-np.clip(scores, -50.0, 50.0)))

                cx = boxes[:, 0]
                cy = boxes[:, 1]
                w = boxes[:, 2]
                h = boxes[:, 3]

                if np.max(cx) <= 1.5 and np.max(cy) <= 1.5:
                    cx = cx * self.imgsz_w
                    cy = cy * self.imgsz_h
                    w = w * self.imgsz_w
                    h = h * self.imgsz_h

                x1 = cx - w / 2.0
                y1 = cy - h / 2.0
                x2 = cx + w / 2.0
                y2 = cy + h / 2.0

                scale_x = w_orig / float(self.imgsz_w)
                scale_y = h_orig / float(self.imgsz_h)
                x1 = np.clip(x1 * scale_x, 0, w_orig)
                y1 = np.clip(y1 * scale_y, 0, h_orig)
                x2 = np.clip(x2 * scale_x, 0, w_orig)
                y2 = np.clip(y2 * scale_y, 0, h_orig)

                dets = self._filter_and_nms(x1, y1, x2, y2, scores, conf_thres, nms_thres)
                batch_results.append(dets)

            return batch_results, tempo_hardware
        finally:
            if auto_ctx:
                self.__exit__(None, None, None)

    def infer_single(
        self,
        image_bgr: np.ndarray,
        infer_pipeline=None,
        conf_thresh: float = 0.25,
        nms_thresh: float = 0.45
    ) -> List[Dict[str, Any]]:
        """Wrapper de conveniência para inferência em um único quadro."""
        results, _ = self.infer_images(
            [image_bgr],
            infer_pipeline=infer_pipeline,
            conf_thres=conf_thresh,
            nms_thres=nms_thresh,
            batch_size=1
        )
        return results[0] if results else []


# ==============================================================================
# 5. HAILO BATCH RUNNER (COMPATIBILIDADE RETROATIVA MODULAR)
# ==============================================================================

class HailoBatchRunner:
    """
    Gerenciador de Inferência Hailo NPU com suporte a Lote Fixo,
    Padding Automático e Decodificação YOLO. Utiliza internamente HailoUnifiedPipeline.
    """

    def __init__(
        self,
        model_path: str,
        imgsz: int = 640,
        imgsz_w: int = None,
        imgsz_h: int = None,
        batch_size: int = 1,
    ):
        model_path = os.path.abspath(model_path)
        self.model_path = model_path

        if imgsz_w is not None and imgsz_h is not None:
            self.imgsz_w = int(imgsz_w)
            self.imgsz_h = int(imgsz_h)
        elif isinstance(imgsz, (list, tuple)) and len(imgsz) >= 2:
            self.imgsz_w = int(imgsz[0])
            self.imgsz_h = int(imgsz[1])
        else:
            self.imgsz_w = int(imgsz or 640)
            self.imgsz_h = int(imgsz or 640)

        self.batch_size = max(1, batch_size)
        self.pipeline = HailoUnifiedPipeline(model_path, imgsz_w=self.imgsz_w, imgsz_h=self.imgsz_h)
        self.is_hailo = self.pipeline.is_hailo
        self.imgsz_w = self.pipeline.imgsz_w
        self.imgsz_h = self.pipeline.imgsz_h
        self.network_group = self.pipeline.network_group
        self.network_group_params = self.pipeline.network_group_params
        self.input_vstreams_params = self.pipeline.input_vstreams_params
        self.output_vstreams_params = self.pipeline.output_vstreams_params
        self.input_name = self.pipeline.input_name
        self.anchors = self.pipeline.anchors
        self.strides = self.pipeline.strides

    def infer_batch(
        self,
        images_list: List[np.ndarray],
        infer_pipeline=None,
        conf_thres: float = 0.25,
        nms_thres: float = 0.45,
    ) -> Tuple[List[List[Dict[str, Any]]], float]:
        """
        Executa a inferência em lote de imagens (BGR).
        Se len(images_list) < self.batch_size, aplica PADDING com frames nulos para preencher o lote estático.
        Após inferência, trunca os resultados mantendo apenas as predições das imagens reais.
        Retorna (batch_results, infer_hardware_time_sec).
        """
        return self.pipeline.infer_images(
            images_list=images_list,
            infer_pipeline=infer_pipeline,
            conf_thres=conf_thres,
            nms_thres=nms_thres,
            batch_size=self.batch_size
        )

