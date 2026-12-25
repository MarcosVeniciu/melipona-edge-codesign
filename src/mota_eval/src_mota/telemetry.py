import os
import sys
import platform
import multiprocessing

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

try:
    import pynvml
    HAS_PYNVML = True
except ImportError:
    HAS_PYNVML = False


def obter_telemetria_sistema(device_str: str = "cuda:0") -> dict:
    """
    Coleta informações detalhadas do hardware do sistema (GPU, CPU, RAM).
    """
    info = {
        "gpu_name": "N/A",
        "gpu_vram_total_mb": None,
        "gpu_vram_peak_mb": None,
        "cpu_model": platform.processor() or platform.machine() or "CPU Desconhecida",
        "cpu_cores": psutil.cpu_count(logical=True) if HAS_PSUTIL else multiprocessing.cpu_count(),
        "ram_total_gb": round(psutil.virtual_memory().total / (1024 ** 3), 2) if HAS_PSUTIL else "N/A",
    }

    # Tenta obter o nome exato do modelo da CPU no Linux
    try:
        if os.path.exists("/proc/cpuinfo"):
            with open("/proc/cpuinfo", "r", encoding="utf-8") as f:
                for line in f:
                    if "model name" in line:
                        info["cpu_model"] = line.split(":")[1].strip()
                        break
    except Exception:
        pass

    # Coleta de telemetria da GPU via pynvml / PyTorch
    if HAS_PYNVML:
        try:
            pynvml.nvmlInit()
            device_idx = 0
            if ":" in device_str:
                try:
                    device_idx = int(device_str.split(":")[1])
                except ValueError:
                    device_idx = 0

            handle = pynvml.nvmlDeviceGetHandleByIndex(device_idx)
            info["gpu_name"] = pynvml.nvmlDeviceGetName(handle)
            if isinstance(info["gpu_name"], bytes):
                info["gpu_name"] = info["gpu_name"].decode("utf-8")

            memory_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            info["gpu_vram_total_mb"] = round(memory_info.total / (1024 ** 2), 2)
            info["gpu_vram_peak_mb"] = round(memory_info.used / (1024 ** 2), 2)
        except Exception as e:
            info["gpu_name"] = f"Erro NVML: {str(e)}"
    else:
        info["gpu_name"] = "pynvml não instalado"

    return info
