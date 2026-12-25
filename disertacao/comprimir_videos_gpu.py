#!/usr/bin/env python3
"""
Script para otimizar e comprimir vídeos de tracking da GPU.
Converte arquivos MP4 brutos (FourCC mp4v/MPEG-4) para H.264 (libx264) com CRF 26 e faststart.
Reduz os arquivos de ~58 MB para ~8-15 MB mantendo a fidelidade visual das detecções.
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
    path = shutil.which("ffmpeg")
    if path and test_ffmpeg(path):
        return path
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and test_ffmpeg(exe):
            return exe
    except ImportError:
        pass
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
        "-preset", "fast",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-an",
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
        if new_size > 0 and new_size < orig_size:
            # Substitui arquivo original com segurança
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
    target_dir = Path("disertacao/testes_gpu")
    if len(sys.argv) > 1:
        target_dir = Path(sys.argv[1])
        
    if not target_dir.exists():
        print(f"❌ Diretório não encontrado: {target_dir}")
        sys.exit(1)
        
    ffmpeg_bin = get_ffmpeg_path()
    if not ffmpeg_bin:
        print("❌ Nenhum FFmpeg funcional encontrado.")
        print("Instale no venv: .venv/bin/pip install imageio-ffmpeg")
        sys.exit(1)
        
    print(f"🎥 Utilizando FFmpeg: {ffmpeg_bin}")
        
    print(f"🎬 Localizando vídeos MP4 em: {target_dir}")
    videos = sorted(list(target_dir.rglob("*.mp4")))
    
    # Filtra apenas vídeos > 10MB ou todos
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
        print(f"[{idx}/{len(videos_to_compress)}] Processando: {video.relative_to(target_dir)} ({format_size(orig_bytes)})...", end=" ", flush=True)
        
        ok, orig_s, new_s = compress_video(ffmpeg_bin, video, crf=26)
        total_orig += orig_s
        total_new += new_s
        
        if ok:
            reduction = (1 - (new_s / orig_s)) * 100
            print(f"✅ Concluído! -> {format_size(new_s)} (-{reduction:.1f}%)")
            success_count += 1
        else:
            print("⚠️ Mantido original.")
            
    print("\n" + "=" * 50)
    print(f"📊 RESUMO DA OTIMIZAÇÃO:")
    print(f"   - Vídeos processados com sucesso: {success_count}/{len(videos_to_compress)}")
    print(f"   - Tamanho total original: {format_size(total_orig)}")
    print(f"   - Tamanho total pós-otimização: {format_size(total_new)}")
    saved_bytes = total_orig - total_new
    if total_orig > 0:
        saved_pct = (saved_bytes / total_orig) * 100
        print(f"   - Espaço economizado: {format_size(saved_bytes)} (-{saved_pct:.1f}%)")
    print("=" * 50)
    print("\n💡 Todos os vídeos agora estão otimizados e prontos para o Git!")

if __name__ == "__main__":
    main()
