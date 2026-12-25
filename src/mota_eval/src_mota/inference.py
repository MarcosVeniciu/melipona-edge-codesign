import time
import torch
from torch.utils.data import DataLoader
from ultralytics import YOLO
from tqdm import tqdm


def executar_inferencia_batch_gpu(
    model_path: str,
    dataset,
    batch_size: int = 32,
    conf_thresh: float = 0.25,
    device_str: str = "cuda:0",
) -> tuple[dict, float]:
    """
    Executa a inferência na GPU usando DataLoader em batch e mede estritamente o tempo de GPU Forward Pass.

    Retorna:
        - deteccoes_por_frame: dict {frame_id: list_of_detections}
        - tempo_forward_gpu_sec: float (tempo total das chamadas de inferência na GPU)
    """
    device = torch.device(device_str if torch.cuda.is_available() else "cpu")
    if "rtdetr" in str(model_path).lower():
        from ultralytics import RTDETR
        model = RTDETR(model_path)
    else:
        model = YOLO(model_path, task="detect")
    if model_path.endswith(".pt"):
        model.to(device)

    data_loader = DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0 if "cpu" in device_str.lower() else 2,
        pin_memory=True if "cuda" in device_str else False,
    )

    deteccoes_por_frame = {}
    tempo_forward_gpu_sec = 0.0

    with torch.no_grad():
        for batch in tqdm(data_loader, desc=f"🚀 Inferência GPU (Batch {batch_size})", unit="batch", leave=False):
            images = batch["image"].to(device)
            frame_ids = batch["frame_id"].numpy()
            x_offsets = batch["x_offset"].numpy()
            y_offsets = batch["y_offset"].numpy()

            # Medição estrita do tempo de Forward Pass da GPU
            if torch.cuda.is_available() and "cuda" in device_str:
                torch.cuda.synchronize()
            start_gpu = time.perf_counter()

            # Predict em batch no YOLO
            results = model.predict(images, verbose=False, conf=conf_thresh, device=device_str)

            if torch.cuda.is_available() and "cuda" in device_str:
                torch.cuda.synchronize()
            end_gpu = time.perf_counter()
            tempo_forward_gpu_sec += (end_gpu - start_gpu)

            # Processar saídas e converter coordenadas locais para globais
            for i, result in enumerate(results):
                fid = int(frame_ids[i])
                x_off = float(x_offsets[i])
                y_off = float(y_offsets[i])

                if fid not in deteccoes_por_frame:
                    deteccoes_por_frame[fid] = []

                if result.boxes is not None and len(result.boxes) > 0:
                    boxes = result.boxes.xyxy.cpu().numpy()
                    confs = result.boxes.conf.cpu().numpy()
                    cls_ids = result.boxes.cls.cpu().numpy()

                    for box, conf, cid in zip(boxes, confs, cls_ids):
                        # Converter coordenadas locais para globais
                        x1_global = box[0] + x_off
                        y1_global = box[1] + y_off
                        x2_global = box[2] + x_off
                        y2_global = box[3] + y_off

                        deteccoes_por_frame[fid].append({
                            "bbox": [x1_global, y1_global, x2_global, y2_global],
                            "conf": float(conf),
                            "class_id": int(cid),
                        })

    return deteccoes_por_frame, tempo_forward_gpu_sec


# Exporta inferência HEF para acesso unificado via src_mota.inference
try:
    from .inference_hef import executar_inferencia_batch_hef, HailoBatchRunner
except ImportError:
    from inference_hef import executar_inferencia_batch_hef, HailoBatchRunner


def executar_inferencia_batch(
    model_path: str,
    dataset,
    batch_size: int = 32,
    conf_thresh: float = 0.25,
    device_str: str = "cuda:0",
) -> tuple[dict, float, str]:
    """
    Roteador unificado de inferência:
    - Se o modelo for .hef, direciona para NPU Hailo via executar_inferencia_batch_hef.
    - Caso contrário (.pt / .engine), direciona para PyTorch GPU/CPU via executar_inferencia_batch_gpu.

    Retorna:
        (deteccoes_por_frame, tempo_hardware_sec, device_identificado_str)
    """
    if str(model_path).endswith(".hef"):
        # Em HEF o batch costuma ser configurado pelo arquivo ou padrão 1
        dets, tempo = executar_inferencia_batch_hef(
            model_path_or_runner=model_path,
            dataset=dataset,
            batch_size=batch_size,
            conf_thresh=conf_thresh,
        )
        return dets, tempo, "Hailo-8L NPU"
    else:
        dets, tempo = executar_inferencia_batch_gpu(
            model_path=model_path,
            dataset=dataset,
            batch_size=batch_size,
            conf_thresh=conf_thresh,
            device_str=device_str,
        )
        return dets, tempo, device_str

