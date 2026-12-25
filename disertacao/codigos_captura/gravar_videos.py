# Câmera de referência e modos disponíveis para o sensor imx708.
# -----------------------------------------------------------------
# Available cameras
# -----------------
# 0 : imx708 [4608x2592 10-bit RGGB]
# -----------------------------------------------------------------

import time
import datetime
import subprocess
import os
import shutil
import json
import sys
from pathlib import Path

# --- CONFIGURAÇÕES GLOBAIS ---
VIDEO_DURATION_SEC = 60
HORA_INICIO_GRAVACAO = 4
HORA_TERMINO_GRAVACAO = 19
LIMITE_ESPACO_LIVRE_GB = 5.0

# --- CAMINHOS ---
SCRIPT_DIR = Path(__file__).parent
BASE_VIDEO_DIR = SCRIPT_DIR / "videos_colmeia"
SETTINGS_FILE = SCRIPT_DIR / "camera_settings.txt"
STATUS_FILE = "estado_atual.json" 
LOG_MARKDOWN = "RELATORIO_EXECUCAO.md" 

# --- FUNÇÕES DE LOG E UTILITÁRIOS ---

def setup_markdown():
    header = """# Relatório de Execução - Sistema Colmeia

| Data/Hora | Evento | Arq. Vídeo | CPU | Temp | Watts (Min/Med/Max) | Throttled | Boot Time | Espaço (GB) | Status |
|:---:|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
"""
    if not os.path.exists(LOG_MARKDOWN):
        with open(LOG_MARKDOWN, "w") as f:
            f.write(header)

def log_to_markdown(evento, arquivo_video, cpu, temp, w_min, w_med, w_max, throttled, boot, espaco, status_msg):
    now = datetime.datetime.now().strftime("%d/%m %H:%M:%S")
    cpu_s = f"{cpu}%" if cpu is not None else "-"
    temp_s = f"{temp}°C" if temp is not None else "-"
    watts_s = f"{w_min} / **{w_med}** / {w_max}" if w_med is not None else "-"
    throttled_s = f"`{throttled}`" if throttled else "-"
    boot_s = str(boot) if boot else "-"
    
    line = f"| {now} | {evento} | `{arquivo_video}` | {cpu_s} | {temp_s} | {watts_s} | {throttled_s} | {boot_s} | {espaco:.2f} | {status_msg} |\n"
    
    with open(LOG_MARKDOWN, "a") as f:
        f.write(line)

def get_system_status():
    try:
        with open(STATUS_FILE, 'r') as f:
            return json.load(f) 
    except (FileNotFoundError, json.JSONDecodeError):
        return None

def print_banner(text):
    print("\n" + "═"*60)
    print(f"   {text}")
    print("═"*60)

def load_camera_settings():
    defaults = {
        "MODE": "HIGH_QUALITY", 
        "SHUTTER_SPEED": 8000, 
        "ANALOGUE_GAIN": 10.0, 
        "LENS_POSITION": 0.0, 
        "AWB_ENABLE": "True",
        "AUTO_GAIN": "False",
        "EXPOSURE_VALUE": 0.0
    }
    try:
        settings = defaults.copy()
        if SETTINGS_FILE.exists():
            with open(SETTINGS_FILE, 'r') as f:
                for line in f:
                    if ':' in line:
                        k, v = line.strip().split(':', 1)
                        settings[k.strip()] = v.strip()
        
        return (
            settings["MODE"],
            int(float(settings["SHUTTER_SPEED"])),
            float(settings["ANALOGUE_GAIN"]),
            float(settings["LENS_POSITION"]),
            settings["AWB_ENABLE"] == "True",
            settings["AUTO_GAIN"] == "True",
            float(settings["EXPOSURE_VALUE"])
        )
    except Exception as e:
        print(f"[ERRO] Falha ao carregar settings: {e}")
        return defaults["MODE"], 8000, 10.0, 0.0, True, False, 0.0

def check_disk_space(path):
    try:
        _, _, free = shutil.disk_usage(path)
        return free / (1024**3)
    except:
        return 0.0

def create_filepath():
    while True:
        now = datetime.datetime.now()
        output_dir = BASE_VIDEO_DIR / now.strftime("%Y_%m_%d") / now.strftime("h%H")
        if not output_dir.exists():
            output_dir.mkdir(parents=True, exist_ok=True)
        yield str(output_dir / now.strftime("%Y_%m_%d_h%H_M%M_S%S")), output_dir

def main():
    setup_markdown()
    print_banner("SISTEMA DE GRAVAÇÃO INICIADO - MODO COLMEIA")
    
    if not BASE_VIDEO_DIR.exists():
        BASE_VIDEO_DIR.mkdir(exist_ok=True)

    # Carrega configurações
    mode, shutter, gain, lens, awb_enabled, auto_gain, ev_val = load_camera_settings()
    
    config_modes = {
        "HIGH_QUALITY": ((2304, 1296), 56),
        "FHD_MODE": ((1920, 1080), 56),
        "HD_MODE": ((1280, 720), 120),
        "HIGH_SPEED": ((1536, 864), 120)
    }
    res, fps = config_modes.get(mode, config_modes["HIGH_QUALITY"])
    width, height = res

    filepath_gen = create_filepath()
    duration_ms = VIDEO_DURATION_SEC * 1000

    print(f"► Resolução: {width}x{height} @ {fps}fps | Modo: {mode}")
    print(f"► Foco (Lens Position): {lens}")
    
    if auto_gain:
        print(f"► Exposição: PRIORIDADE DE SHUTTER (Auto Gain)")
        print(f"   └─ Shutter fixo: {shutter}µs")
        print(f"   └─ Compensação EV: {ev_val} (Só funciona se o ganho não atingir o teto)")
    else:
        print(f"► Exposição: MANUAL TOTAL")
        print(f"   └─ Shutter: {shutter}µs | Gain: {gain:.1f}")
        print(f"   └─ ⚠️ EV ({ev_val}) será IGNORADO neste modo.")

    print("-" * 60)

    try:
        while True:
            # 1. Checagem de Espaço
            free_gb = check_disk_space(BASE_VIDEO_DIR)
            if free_gb < LIMITE_ESPACO_LIVRE_GB:
                print(f"\n[CRITICO] Espaço insuficiente: {free_gb:.2f}GB")
                log_to_markdown("ERRO", "-", None, None, None, None, None, None, None, free_gb, "Disco Cheio")
                break
            
            # 2. Checagem de Horário
            hora = datetime.datetime.now().hour
            if not (HORA_INICIO_GRAVACAO <= hora < HORA_TERMINO_GRAVACAO):
                sys.stdout.write(f"\r[ESPERA] Fora do horário ({hora}h). Aguardando...   ")
                sys.stdout.flush()
                time.sleep(60)
                continue
            
            # 3. Coleta de Status
            status = get_system_status()
            cpu_val = status.get('cpu') if status else None
            temp_val = status.get('temp') if status else None
            w_med = status.get('watts_med') if status else None
            
            # 4. Preparação do Arquivo
            base_path, folder = next(filepath_gen)
            filename_only = Path(base_path).name
            h264_path = base_path + ".h264"
            mkv_path = base_path + ".mkv"

            print(f"\n[REC] Gravando: {filename_only}")
            
            # 5. Montagem do Comando (Otimizada)
            cmd_cam = [
                "rpicam-vid", 
                "-o", h264_path, 
                "-t", str(duration_ms),
                "--width", str(width), 
                "--height", str(height),
                "--framerate", str(fps), 
                "--lens-position", str(lens),
                "--nopreview", 
                "--inline",
                "--metering", "matrix",
                "--denoise", "cdn_off",
                # Sempre definimos o shutter conforme pedido
                "--shutter", str(shutter) 
            ]

            # Lógica de Exposição / Ganho
            if auto_gain:
                # Prioridade de Shutter: Câmera escolhe o Gain, respeitando o EV se possível
                cmd_cam.extend(["--ev", str(ev_val)])
            else:
                # Manual Total: Gain fixo. EV é inútil aqui, então não passamos ou seria ignorado.
                cmd_cam.extend(["--gain", str(gain)])

            # Lógica AWB
            if awb_enabled:
                cmd_cam.extend(["--awb", "auto"])
            else:
                cmd_cam.extend(["--awbgains", "1.0,1.0"]) # Ou valores personalizados se tiver
            
            # LOG PARA DEBUG (Importante para verificar o que está indo para a câmera)
            # print("DEBUG CMD:", " ".join(cmd_cam)) 

            log_to_markdown("INICIO", filename_only, cpu_val, temp_val, None, w_med, None, None, None, free_gb, "Gravando")
            
            try:
                start_time = time.time()
                subprocess.run(cmd_cam, check=True)
                
                print(f"  ⚙️  Processando MKV...", end="")
                cmd_mkv = ["mkvmerge", "-o", mkv_path, "--default-duration", f"0:{fps}fps", h264_path]
                subprocess.run(cmd_mkv, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                if os.path.exists(h264_path):
                    os.remove(h264_path)
                    
                elapsed = time.time() - start_time
                print(f" OK ({elapsed:.1f}s)")
                log_to_markdown("SUCESSO", filename_only, cpu_val, temp_val, None, w_med, None, None, None, free_gb, "OK")

            except Exception as e:
                print(f"\n  ❌ ERRO: {e}")
                log_to_markdown("FALHA", filename_only, cpu_val, temp_val, None, w_med, None, None, None, free_gb, f"Erro: {str(e)}")
                time.sleep(5)

    except KeyboardInterrupt:
        print("\n[FIM] Interrompido pelo usuário.")
        log_to_markdown("INTERRUPCAO", "-", None, None, None, None, None, None, None, 0, "Cancelado")

if __name__ == "__main__":
    main()