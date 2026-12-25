import os
import cv2
import numpy as np
import torch
from torch.utils.data import Dataset
from sahi.slicing import slice_image


class SlicedFrameDataset(Dataset):
    """
    Dataset PyTorch para fatiamento SAHI preguiçoso (lazy loading) sob demanda.
    Calcula a grade de fatiamento apenas no primeiro frame e lê/recorta os frames
    à medida que são solicitados, reduzindo o consumo de memória RAM de gigabytes para megabytes.
    """

    def __init__(
        self,
        video_path: str,
        slice_height: int = 640,
        slice_width: int = 640,
        overlap_height_ratio: float = 0.2,
        overlap_width_ratio: float = 0.2,
        transform=None,
        roi=None,
    ):
        self.video_path = video_path
        self.slice_height = slice_height
        self.slice_width = slice_width
        self.overlap_height_ratio = overlap_height_ratio
        self.overlap_width_ratio = overlap_width_ratio
        self.transform = transform

        if roi is not None:
            if isinstance(roi, str):
                partes = [int(p.strip()) for p in roi.split(",") if p.strip()]
                self.roi = (partes[0], partes[1])
            elif isinstance(roi, (list, tuple)):
                self.roi = (int(roi[0]), int(roi[1]))
            else:
                self.roi = None
        else:
            self.roi = None

        self.slices = []
        self._cap = None
        self._current_frame_id = -1
        self._current_frame_bgr = None

        self._init_grid_and_metadata()

    def _init_grid_and_metadata(self):
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            raise ValueError(f"Não foi possível abrir o vídeo: {self.video_path}")

        self.num_video_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        orig_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        orig_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fps = float(cap.get(cv2.CAP_PROP_FPS))

        ret, dummy_frame = cap.read()
        cap.release()

        if not ret or dummy_frame is None:
            raise ValueError(f"O vídeo contém um quadro inicial inválido: {self.video_path}")

        if self.roi is not None:
            x0, y0 = self.roi
            dummy_frame = dummy_frame[y0 : y0 + 720, x0 : x0 + 720]
            self.video_w = 720
            self.video_h = 720
        else:
            self.video_w = orig_w
            self.video_h = orig_h

        # Gera a grade de fatiamento SAHI apenas no primeiro frame
        slice_result = slice_image(
            image=dummy_frame,
            slice_height=self.slice_height,
            slice_width=self.slice_width,
            overlap_height_ratio=self.overlap_height_ratio,
            overlap_width_ratio=self.overlap_width_ratio,
        )

        grid = []
        for idx, sliced_image in enumerate(slice_result.sliced_image_list):
            x, y = sliced_image.starting_pixel
            h_slice, w_slice = sliced_image.image.shape[:2]
            grid.append((idx, x, y, w_slice, h_slice))

        # Monta metadados leves (apenas inteiros, ~2 MB total)
        for fid in range(1, self.num_video_frames + 1):
            for idx, x, y, w_s, h_s in grid:
                self.slices.append({
                    "frame_id": fid,
                    "slice_id": idx,
                    "x_offset": x,
                    "y_offset": y,
                    "w": w_s,
                    "h": h_s,
                })

    def _get_cap(self):
        if self._cap is None or not self._cap.isOpened():
            self._cap = cv2.VideoCapture(self.video_path)
            self._current_frame_id = -1
        return self._cap

    def __len__(self):
        return len(self.slices)

    def __getitem__(self, idx):
        item = self.slices[idx]
        fid = item["frame_id"]
        x, y, w_s, h_s = item["x_offset"], item["y_offset"], item["w"], item["h"]

        cap = self._get_cap()

        # Cache inteligente do frame sequencial
        if self._current_frame_id != fid:
            if self._current_frame_id + 1 == fid:
                ret, frame = cap.read()
            else:
                cap.set(cv2.CAP_PROP_POS_FRAMES, fid - 1)
                ret, frame = cap.read()

            if not ret or frame is None:
                frame = np.zeros((self.video_h, self.video_w, 3), dtype=np.uint8)
            elif self.roi is not None:
                x0, y0 = self.roi
                frame = frame[y0 : y0 + 720, x0 : x0 + 720]

            self._current_frame_bgr = frame
            self._current_frame_id = fid
        else:
            frame = self._current_frame_bgr

        # Recorte da fatia BGR
        slice_bgr = frame[y : y + h_s, x : x + w_s]

        # Garantir que a fatia tenha dimensões divisíveis por 32 (stride do YOLO, ex: 720 -> 736)
        target_h = int(np.ceil(self.slice_height / 32.0) * 32)
        target_w = int(np.ceil(self.slice_width / 32.0) * 32)

        if slice_bgr.shape[0] != target_h or slice_bgr.shape[1] != target_w:
            pad_h = max(0, target_h - slice_bgr.shape[0])
            pad_w = max(0, target_w - slice_bgr.shape[1])
            slice_bgr = cv2.copyMakeBorder(
                slice_bgr, 0, pad_h, 0, pad_w, cv2.BORDER_CONSTANT, value=(0, 0, 0)
            )

        # Conversão BGR -> RGB para Tensor PyTorch float32 CHW [0, 1]
        img_rgb = cv2.cvtColor(slice_bgr, cv2.COLOR_BGR2RGB)
        img_tensor = torch.from_numpy(np.ascontiguousarray(img_rgb)).permute(2, 0, 1).float() / 255.0

        if self.transform:
            img_tensor = self.transform(img_tensor)

        return {
            "image": img_tensor,
            "image_np": slice_bgr,
            "frame_id": fid,
            "slice_id": item["slice_id"],
            "x_offset": x,
            "y_offset": y,
        }

    def __del__(self):
        if self._cap is not None and self._cap.isOpened():
            self._cap.release()

