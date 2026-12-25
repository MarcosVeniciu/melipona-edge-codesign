#!/usr/bin/env python3
"""
Script para otimizar e comprimir vídeos de tracking e avaliação na Raspberry Pi 5.
Converte arquivos MP4 brutos (FourCC mp4v/MPEG-4) para H.264 (libx264) com CRF 26 e faststart.
Reduz drasticamente o tamanho dos vídeos (~70% a 90%) mantendo a qualidade das anotações e bounding boxes.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def test_ffmpeg(bin_path):
    try:
        res = subprocess.run([bin_path, "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return res.returncode == 0
    except Exception:
        return False

def get_ffmpeg_path():
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and test_ffmpeg(exe):
            return exe
    except ImportError:
        pass
        
    path = shutil.which("ffmpeg")
    if path and test_ffmpeg(path):
        return path

    return None

def format_size(bytes_val):
    return f"{bytes_val / (1024 * 1024):.2f} MB"

def compress_video(ffmpeg_bin, input_path: Path, crf: int = 26):
    temp_output = input_path.with_suffix(".compressed.mp4")
    orig_size = input_path.stat().st_size
    
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i", str(input_path),
        "-c:v", "libx264",
        "-crf", str(crf),
        "-preset", "veryfast",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-an",
        "-threads", "4",
        str(temp_output)
    ]
    
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if proc.returncode != 0:
            print(f"❌ Erro ao converter {input_path.name}: {proc.stderr[-300:]}")
            if temp_output.exists():
                temp_output.unlink()
            return False, orig_size, orig_size
            
        new_size = temp_output.stat().st_size
        if 0 < new_size < orig_size:
            shutil.move(str(temp_output), str(input_path))
            return True, orig_size, new_size
        else:
            if temp_output.exists():
                temp_output.unlink()
            return False, orig_size, orig_size
    except Exception as e:
        print(f"❌ Exceção ao converter {input_path.name}: {e}")
        if temp_output.exists():
            temp_output.unlink()
        return False, orig_size, orig_size

def main():
    target_dir = Path("disertacao/testes_raspberry")
    if len(sys.argv) > 1:
        target_dir = Path(sys.argv[1])
        
    if not target_dir.exists():
        print(f"❌ Diretório não encontrado: {target_dir}")
        sys.exit(1)
        
    ffmpeg_bin = get_ffmpeg_path()
    if not ffmpeg_bin:
        print("❌ Nenhum FFmpeg funcional encontrado via imageio-ffmpeg ou sistema.")
        sys.exit(1)
        
    print(f"🎥 Utilizando FFmpeg: {ffmpeg_bin}")
    print(f"🎬 Localizando vídeos MP4 em: {target_dir}")
    videos = sorted(list(target_dir.rglob("*.mp4")))
    videos_to_compress = [v for v in videos if not v.name.endswith(".compressed.mp4")]
    
    if not videos_to_compress:
        print("ℹ️ Nenhum vídeo MP4 encontrado para processar.")
        sys.exit(0)
        
    print(f"🔍 Encontrados {len(videos_to_compress)} vídeos. Iniciando compressão H.264 (CRF 26)...\n")
    
    total_orig = 0
    total_new = 0
    success_count = 0
    
    for idx, video in enumerate(videos_to_compress, 1):
        orig_bytes = video.stat().st_size
        print(f"[{idx:03d}/{len(videos_to_compress):03d}] {video.relative_to(target_dir)} ({format_size(orig_bytes)})...", end=" ", flush=True)
        
        ok, orig_s, new_s = compress_video(ffmpeg_bin, video, crf=26)
        total_orig += orig_s
        total_new += new_s
        
        if ok:
            reduction = (1 - (new_s / orig_s)) * 100
            print(f"✅ {format_size(new_s)} (-{reduction:.1f}%)")
            success_count += 1
        else:
            print("⚠️ Mantido original.")
            
    print("\n" + "=" * 60)
    print("📊 RESUMO DA OTIMIZAÇÃO (RASPBERRY PI):")
    print(f"   - Vídeos processados com sucesso: {success_count}/{len(videos_to_compress)}")
    print(f"   - Tamanho total original: {format_size(total_orig)}")
    print(f"   - Tamanho total pós-otimização: {format_size(total_new)}")
    saved_bytes = total_orig - total_new
    if total_orig > 0:
        saved_pct = (saved_bytes / total_orig) * 100
        print(f"   - Espaço economizado: {format_size(saved_bytes)} (-{saved_pct:.1f}%)")
    print("=" * 60)
    print("\n💡 Todos os vídeos agora estão otimizados e prontos para o Git!")

if __name__ == "__main__":
    main()
