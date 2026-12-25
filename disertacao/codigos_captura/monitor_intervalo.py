import psutil
import time
import csv
import os
import json 
import subprocess
from datetime import datetime

# --- CONFIGURAÇÕES DE ESTIMATIVA (Base, MaxCPU, Periféricos) ---
# AJUSTE REALIZADO: Perfil Raspberry Pi 5 + Câmera (Sem SSD/Cooler)
# Base: ~2.5W (Pi 5 Idle)
# MaxCPU: ~7.5W a 9W (Dependendo da carga)
# Periféricos: Câmera ativa consome ~1.5W. SD é baixo (~0.2W).

CONF_MIN = [2.5, 6.0, 0.2]  # Otimista: Sistema ocioso, câmera em standby
CONF_MED = [2.7, 7.5, 1.5]  # Provável: Gravando vídeo (Câmera ativa + Processamento)
CONF_MAX = [3.0, 9.0, 2.0]  # Pessimista: Picos de CPU, escrita intensa no SD e WiFi

ARQUIVO_CSV = "log_energia_intervalo.csv"
ARQUIVO_STATUS_REALTIME = "estado_atual.json" 
INTERVALO_SEGUNDOS = 5 

# Pasta onde os videos estão sendo salvos
PASTA_VIDEOS = "/home/pi5/Desktop/codigos/videos" 

def obter_temperatura():
    try:
        temp = subprocess.check_output(["vcgencmd", "measure_temp"]).decode("utf-8")
        return float(temp.replace("temp=", "").replace("'C\n", ""))
    except:
        return 0.0

def obter_clock_cpu():
    try:
        # Retorna clock em MHz
        clock = subprocess.check_output(["vcgencmd", "measure_clock", "arm"]).decode("utf-8")
        val_hz = int(clock.split("=")[1])
        return round(val_hz / 1000000, 0) 
    except:
        return 0

def obter_throttled_status():
    """
    Retorna código hexadecimal.
    0x0: OK
    0x50000: Throttling (Superaquecimento)
    0x50005: Throttling + Undervoltage
    """
    try:
        status = subprocess.check_output(["vcgencmd", "get_throttled"]).decode("utf-8")
        return status.split("=")[1].strip()
    except:
        return "0x0"

def calcular_watt(cpu_pct, config):
    base, max_cpu, perifericos = config
    return round(base + ((cpu_pct / 100) * max_cpu) + perifericos, 2)

def contar_videos():
    try:
        if os.path.exists(PASTA_VIDEOS):
            return len([n for n in os.listdir(PASTA_VIDEOS) if n.endswith(('.mp4', '.h264', '.mkv'))])
        return 0
    except:
        return 0

def registrar_dados():
    # 1. Obtém Boot Time (Fixo)
    boot_timestamp = psutil.boot_time()
    boot_time_str = datetime.fromtimestamp(boot_timestamp).strftime("%Y-%m-%d %H:%M:%S")
    
    print(f"[MONITOR] Sistema iniciado em: {boot_time_str}")
    print(f"[MONITOR] Estimando energia (Ajuste: Pi5 + Cam)...")

    # Cria cabeçalho CSV se não existir
    if not os.path.isfile(ARQUIVO_CSV):
        with open(ARQUIVO_CSV, mode='w', newline='') as file:
            writer = csv.writer(file)
            # Cabeçalho completo
            writer.writerow([
                "Data_Hora", "CPU%", "RAM%", "Disk%", "Free_GB", 
                "Temp_C", "Clock_MHz", "Throttled", 
                "W_Min", "W_Med", "W_Max", # <--- As 3 faixas aqui
                "Video_Count", "Boot_Time"
            ])

    print(f"[MONITOR] Iniciado. Atualizando a cada {INTERVALO_SEGUNDOS}s...")

    contador_csv = 0
    
    try:
        while True:
            agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Coleta métricas de Hardware
            cpu_pct = psutil.cpu_percent(interval=1)
            ram_pct = psutil.virtual_memory().percent
            
            disk_usage = psutil.disk_usage('/')
            disk_pct = disk_usage.percent
            disk_free_gb = round(disk_usage.free / (1024**3), 2)
            
            temp = obter_temperatura()
            clock = obter_clock_cpu()
            throttled = obter_throttled_status()
            
            qtd_videos = contar_videos()

            # Cálculos de Energia (As 3 faixas)
            w_min = calcular_watt(cpu_pct, CONF_MIN)
            w_med = calcular_watt(cpu_pct, CONF_MED)
            w_max = calcular_watt(cpu_pct, CONF_MAX)

            # 2. Salva JSON (Realtime)
            dados_atuais = {
                "timestamp": agora,
                "cpu": cpu_pct,
                "temp": temp,
                "watts_min": w_min,
                "watts_med": w_med,
                "watts_max": w_max,
                "disk_free_gb": disk_free_gb,
                "videos_gravados": qtd_videos,
                "throttled": throttled,
                "boot": boot_time_str
            }
            with open(ARQUIVO_STATUS_REALTIME, 'w') as f:
                json.dump(dados_atuais, f)

            # 3. Salva no CSV
            contador_csv += 1
            if contador_csv >= (60 / INTERVALO_SEGUNDOS): 
                with open(ARQUIVO_CSV, mode='a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow([
                        agora, cpu_pct, ram_pct, disk_pct, disk_free_gb,
                        temp, clock, throttled, 
                        w_min, w_med, w_max, # <--- Gravando as 3
                        qtd_videos, boot_time_str
                    ])
                contador_csv = 0
            
            time.sleep(INTERVALO_SEGUNDOS - 1)

    except KeyboardInterrupt:
        print("\n[MONITOR] Encerrado.")
        if os.path.exists(ARQUIVO_STATUS_REALTIME):
            os.remove(ARQUIVO_STATUS_REALTIME)

if __name__ == "__main__":
    registrar_dados()
