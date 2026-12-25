#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
BENCHMARK DE THROUGHPUT E ESCALABILIDADE DE LOTE NA GPU (RTX 5090)
==============================================================================
Avalia o comportamento de Throughput (FPS) e Latência (ms) na GPU para faixas
amplas de tamanho de lote (ex: 1 até 2048) na resolução 736x736 (stride 32).

Inclui salvaguarda estrita contra OOM (Out Of Memory):
- Caso um lote exceda a VRAM da GPU, registra FPS = -1.0 e Latência = -1.0,
  libera a memória com torch.cuda.empty_cache() e prossegue para os próximos ensaios.
==============================================================================
"""

import os
import sys
import gc
import time
import glob
import argparse
from typing import List, Dict, Any, Optional

import cv2
import numpy as np
import pandas as pd
import torch
import yaml

# Ajuste de path para utilitários do repositório
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.utils.path_utils import resolver_caminho


def carregar_lote_imagens_pre_aquecidas(
    images_dir: str,
    target_count: int,
    imgsz: int = 736
) -> List[np.ndarray]:
    """Carrega ou sintetiza imagens de entrada conformadas em Buffer RGB direto em RAM (imgsz x imgsz x 3)."""
    # Garante que imgsz seja estritamente múltiplo de 32 (stride máximo dos backbones YOLO/RT-DETR)
    imgsz = ((imgsz + 31) // 32) * 32
    images_dir = resolver_caminho(images_dir)
    img_files = []
    if os.path.exists(images_dir) and os.path.isdir(images_dir):
        for ext in ("*.jpg", "*.jpeg", "*.png"):
            img_files.extend(glob.glob(os.path.join(images_dir, ext)))

    pool_imgs = []
    if img_files:
        for p in img_files[:min(len(img_files), 100)]:
            im = cv2.imread(p)
            if im is not None:
                # Converte BGR (OpenCV) para RGB e redimensiona diretamente na RAM para 736x736
                im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
                if im.shape[0] != imgsz or im.shape[1] != imgsz:
                    im = cv2.resize(im, (imgsz, imgsz), interpolation=cv2.INTER_LINEAR)
                pool_imgs.append(im)

    # Se não houver imagens reais disponíveis, cria sintéticas estáticas RGB
    if not pool_imgs:
        np.random.seed(42)
        print(f"⚠️ Imagens reais não encontradas em '{images_dir}'. Gerando quadros sintéticos ({imgsz}x{imgsz} RGB)...")
        for _ in range(32):
            dummy = np.random.randint(0, 255, (imgsz, imgsz, 3), dtype=np.uint8)
            pool_imgs.append(dummy)

    # Referencia as imagens em memória até atingir a contagem alvo (zero cópia de buffers pesados)
    result = []
    for i in range(target_count):
        result.append(pool_imgs[i % len(pool_imgs)])
    return result


def carregar_modelo_dinamico(weights_path: str, device_str: str):
    """Instancia RTDETR se rtdetr estiver no caminho, ou YOLO caso contrário."""
    weights_path = resolver_caminho(weights_path)
    if "rtdetr" in weights_path.lower():
        from ultralytics import RTDETR
        model = RTDETR(weights_path)
    else:
        from ultralytics import YOLO
        model = YOLO(weights_path)

    device = torch.device(device_str if torch.cuda.is_available() else "cpu")
    if weights_path.endswith(".pt"):
        model.to(device)
    return model


def executar_ensaio_lote_gpu(
    model,
    images_pool: List[np.ndarray],
    batch_size: int,
    total_frames_target: int,
    model_name: str,
    device_str: str = "cuda:0",
    imgsz: int = 736,
) -> Dict[str, Any]:
    """
    Executa a medição de FPS para um lote específico com salvaguarda estrita contra OOM.
    Caso ocorra OOM, retorna FPS = -1.0 e status 'OOM'.
    """
    imgsz = ((imgsz + 31) // 32) * 32

    # Determina quantidade de batches necessários para atingir total_frames_target
    num_batches = max(1, total_frames_target // batch_size)
    batches_list = []
    idx = 0
    for _ in range(num_batches):
        batch_slice = images_pool[idx : idx + batch_size]
        if len(batch_slice) < batch_size:
            batch_slice = batch_slice + images_pool[: batch_size - len(batch_slice)]
        batches_list.append(batch_slice)
        idx = (idx + batch_size) % len(images_pool)

    try:
        # Warmup na GPU para estabilizar kernels, buffers e caches CUDA
        warmup_batch = batches_list[0]
        for _ in range(2):
            for _ in model.predict(warmup_batch, imgsz=imgsz, device=device_str, verbose=False, stream=True):
                pass
        if torch.cuda.is_available() and "cuda" in device_str:
            torch.cuda.synchronize()

        # Barreira de sincronização inicial
        t0 = time.perf_counter()

        for batch in batches_list:
            for _ in model.predict(batch, imgsz=imgsz, device=device_str, verbose=False, stream=True):
                pass

        # Barreira de sincronização final
        if torch.cuda.is_available() and "cuda" in device_str:
            torch.cuda.synchronize()
        t1 = time.perf_counter()

        elapsed = t1 - t0
        frames_processed = num_batches * batch_size
        fps = round(frames_processed / elapsed, 2) if elapsed > 0 else 0.0
        lat_frame_ms = round((elapsed / frames_processed) * 1000.0, 2) if frames_processed > 0 else 0.0
        lat_batch_ms = round((elapsed / num_batches) * 1000.0, 2) if num_batches > 0 else 0.0
        status = "OK"

    except (torch.cuda.OutOfMemoryError, RuntimeError, Exception) as e:
        err_msg = str(e)
        is_oom = "out of memory" in err_msg.lower() or isinstance(e, torch.cuda.OutOfMemoryError)
        status = "OOM (Out Of Memory)" if is_oom else f"Falha ({type(e).__name__})"

        # Limpeza agressiva da memória VRAM para não contaminar os próximos testes
        if "batches_list" in locals():
            del batches_list
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        fps = -1.0
        lat_frame_ms = -1.0
        lat_batch_ms = -1.0
        elapsed = -1.0
        frames_processed = 0

    return {
        "modelo": model_name,
        "batch_size": batch_size,
        "status": status,
        "fps": fps,
        "latencia_frame_ms": lat_frame_ms,
        "latencia_batch_ms": lat_batch_ms,
        "frames_processados": frames_processed,
        "tempo_total_s": round(elapsed, 4) if elapsed >= 0 else -1.0,
    }


def executar_bateria_throughput_gpu(yaml_path: str):
    yaml_path = resolver_caminho(yaml_path)
    if not os.path.exists(yaml_path):
        print(f"❌ Arquivo de configuração não encontrado: {yaml_path}")
        sys.exit(1)

    with open(yaml_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    output_dir = resolver_caminho(cfg.get("output_dir", "./disertacao/testes_gpu/stress_gpu/throughput"))
    images_dir = resolver_caminho(cfg.get("images_dir", "Datasets/em_treino/valid/images"))
    frames_target = int(cfg.get("frames_per_batch", 300))
    device_str = cfg.get("device", "cuda:0")
    imgsz_global = int(cfg.get("imgsz", 736))
    imgsz_global = ((imgsz_global + 31) // 32) * 32
    batches_global = cfg.get("batches", [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048])
    modelos_list = cfg.get("modelos", [])

    os.makedirs(output_dir, exist_ok=True)

    print("=" * 75)
    print("🚀 INICIANDO BENCHMARK DE ESCALABILIDADE DE LOTE E THROUGHPUT NA GPU")
    print(f"Data: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Dispositivo: {device_str}")
    print(f"Resolução Padrão: {imgsz_global}x{imgsz_global} RGB (Múltiplo de Stride 32)")
    print(f"Diretório de Saída: {output_dir}")
    print("=" * 75)

    # Identifica o maior batch a ser avaliado para dimensionar a fila de imagens em RAM
    todos_batches = list(batches_global)
    for m in modelos_list:
        todos_batches.extend(m.get("batches", []))
    max_batch_global = max(todos_batches) if todos_batches else 2048
    target_pool_count = max(frames_target, max_batch_global)

    print(f"\n📥 Pré-carregando pool de imagens em RAM (Alvo: {target_pool_count} quadros, {imgsz_global}x{imgsz_global} RGB)...")
    images_pool = carregar_lote_imagens_pre_aquecidas(
        images_dir,
        target_count=target_pool_count,
        imgsz=imgsz_global
    )
    print(f"✅ Pool de imagens alocado com sucesso em memória RAM ({len(images_pool)} quadros a {imgsz_global}x{imgsz_global} RGB).")

    resultados_gerais: List[Dict[str, Any]] = []

    for mod_cfg in modelos_list:
        m_nome = mod_cfg.get("nome", "modelo")
        m_path = resolver_caminho(mod_cfg.get("model_path"))
        m_batches = mod_cfg.get("batches", batches_global)
        m_imgsz = int(mod_cfg.get("imgsz", imgsz_global))
        m_imgsz = ((m_imgsz + 31) // 32) * 32

        if not os.path.exists(m_path):
            print(f"\n⚠️ Pesos do modelo não encontrados ({m_path}). Pulando {m_nome}...")
            continue

        print(f"\n📦 Carregando Modelo: {m_nome} ({m_path})")
        try:
            model = carregar_modelo_dinamico(m_path, device_str)
        except Exception as e:
            print(f"❌ Erro ao instanciar modelo {m_nome}: {e}")
            continue

        for b_size in m_batches:
            print(f"   ▶️ Testando Lote {b_size:4d} ... ", end="", flush=True)
            res = executar_ensaio_lote_gpu(
                model=model,
                images_pool=images_pool,
                batch_size=b_size,
                total_frames_target=frames_target,
                model_name=m_nome,
                device_str=device_str,
                imgsz=m_imgsz,
            )
            resultados_gerais.append(res)
            if res["status"] == "OK":
                print(f"Concluído! {res['fps']:7.2f} FPS | {res['latencia_batch_ms']:7.2f} ms/lote | {res['latencia_frame_ms']:5.2f} ms/frame")
            else:
                print(f"❌ {res['status']} | FPS = {res['fps']}")

        # Libera modelo da memória após os testes do modelo
        del model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    if not resultados_gerais:
        print("❌ Nenhum ensaio foi concluído com sucesso!")
        return

    # Salva CSV Consolidado
    df_cons = pd.DataFrame(resultados_gerais)
    csv_consolidado = os.path.join(output_dir, "resultado_throughput_gpu.csv")
    df_cons.to_csv(csv_consolidado, index=False, encoding="utf-8-sig")

    # Gera Relatório Markdown
    cols_resumo = [
        "modelo", "batch_size", "status", "fps", "latencia_frame_ms",
        "latencia_batch_ms", "frames_processados", "tempo_total_s"
    ]
    df_resumo = df_cons[cols_resumo].copy()
    try:
        tabela_md = df_resumo.to_markdown(index=False)
    except Exception:
        tabela_md = df_resumo.to_string(index=False)

    md_path = os.path.join(output_dir, "relatorio_throughput_gpu.md")
    conteudo_md = f"""# 📊 Relatório de Throughput e Escalabilidade de Lote na GPU (CUDA)

- **Data da Execução:** {time.strftime('%Y-%m-%d %H:%M:%S')}
- **Arquivo de Configuração:** `{yaml_path}`
- **Dispositivo:** `{device_str}`
- **Resolução Espacial:** `{imgsz_global}x{imgsz_global}`
- **Frames por Ensaio:** `{frames_target}`

---

## 📈 Tabela Consolidada de Throughput e Latência (1 a {max_batch_global})

{tabela_md}

---
*Nota: Valores de FPS = -1.0 indicam esgotamento de memória VRAM (OOM - Out Of Memory).*  
*Gerado automaticamente por `src/teste_stress_GPU/stress_benchmark_gpu.py`.*
"""
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(conteudo_md)

    print("\n" + "=" * 75)
    print("🎉 Bateria de Throughput GPU Finalizada com Sucesso!")
    print(f"💾 CSV Consolidado: {csv_consolidado}")
    print(f"📝 Relatório Markdown: {md_path}")
    print("=" * 75 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Benchmark de Throughput e Escalabilidade de Lote na GPU.")
    parser.add_argument("--bateria-yaml", type=str, default=None, help="Caminho do YAML da bateria de throughput")
    parser.add_argument("--model-path", type=str, default=None, help="Caminho do modelo para teste individual")
    parser.add_argument("--batches", type=int, nargs="+", default=[1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048], help="Lista de lotes a testar")
    parser.add_argument("--frames-per-batch", type=int, default=300, help="Frames a processar por lote")
    parser.add_argument("--device", type=str, default="cuda:0", help="Dispositivo CUDA")
    parser.add_argument("--imgsz", type=int, default=736, help="Resolução de entrada múltiplo de 32 (default: 736)")
    parser.add_argument("--output-dir", type=str, default="./disertacao/testes_gpu/stress_gpu/throughput", help="Diretório de saída")

    args = parser.parse_args()

    if args.bateria_yaml:
        executar_bateria_throughput_gpu(args.bateria_yaml)
    else:
        if not args.model_path:
            parser.error("É necessário fornecer --bateria-yaml OU --model-path.")
        cfg_temp = {
            "output_dir": args.output_dir,
            "images_dir": "Datasets/em_treino/valid/images",
            "frames_per_batch": args.frames_per_batch,
            "device": args.device,
            "imgsz": args.imgsz,
            "batches": args.batches,
            "modelos": [{"nome": os.path.basename(args.model_path), "model_path": args.model_path, "batches": args.batches, "imgsz": args.imgsz}]
        }
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as tf:
            yaml.dump(cfg_temp, tf)
            temp_yaml = tf.name
        try:
            executar_bateria_throughput_gpu(temp_yaml)
        finally:
            if os.path.exists(temp_yaml):
                os.remove(temp_yaml)


if __name__ == "__main__":
    main()
