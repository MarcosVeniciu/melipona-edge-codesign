"""
Utilitários para processamento e otimização de vídeos.
"""

import os
import shutil
import subprocess
from pathlib import Path


def otimizar_video_mp4(caminho_video: str, crf: int = 26) -> bool:
    """
    Otimiza automaticamente um vídeo gerado pelo OpenCV para H.264 (CRF 26 e faststart),
    reduzindo o tamanho do arquivo em ~70% a 90% com fidelidade visual preservada.
    
    Utiliza imageio-ffmpeg do ambiente virtual ou ffmpeg do sistema.
    Caso nenhum esteja disponível, mantém o arquivo original sem interromper o fluxo.
    """
    if not caminho_video:
        return False

    video_path = Path(caminho_video)
    if not video_path.exists() or video_path.stat().st_size == 0:
        return False

    # 1. Localiza binário funcional do FFmpeg
    ffmpeg_bin = None
    try:
        import imageio_ffmpeg
        ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        pass

    if not ffmpeg_bin:
        ffmpeg_bin = shutil.which("ffmpeg")

    if not ffmpeg_bin:
        return False

    temp_path = video_path.with_suffix(".tmp.mp4")
    orig_size = video_path.stat().st_size

    cmd = [
        ffmpeg_bin,
        "-y",
        "-i", str(video_path),
        "-c:v", "libx264",
        "-crf", str(crf),
        "-preset", "fast",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-an",
        str(temp_path)
    ]

    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False
        )
        if proc.returncode == 0 and temp_path.exists():
            new_size = temp_path.stat().st_size
            if 0 < new_size < orig_size:
                shutil.move(str(temp_path), str(video_path))
                return True
        if temp_path.exists():
            temp_path.unlink()
    except Exception:
        if temp_path.exists():
            temp_path.unlink()

    return False
