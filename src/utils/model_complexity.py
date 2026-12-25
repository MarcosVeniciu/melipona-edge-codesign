# -*- coding: utf-8 -*-
"""
Utilitário para extração e cálculo de complexidade computacional (GOPs / GFLOPs e Parâmetros)
de modelos de detecção (.pt e .hef) para a resolução analisada.
"""

import os
import glob
from typing import Tuple, Optional


def extrair_gops_modelo(
    model_path: str,
    slice_w: int = 720,
    slice_h: int = 720,
    gops_manual: Optional[float] = None,
) -> Tuple[Optional[float], Optional[int], str]:
    """
    Retorna uma tupla (gops, params, descricao_origem).

    Args:
        model_path: Caminho para o modelo (.pt ou .hef).
        slice_w: Largura da fatia analisada (padrão: 720).
        slice_h: Altura da fatia analisada (padrão: 720).
        gops_manual: Valor opcional explicitado pelo usuário via CLI.

    Returns:
        Tupla: (gops_ou_gflops: float | None, params: int | None, origem_str: str)
    """
    # 1. Se fornecido manualmente pelo usuário
    if gops_manual is not None:
        try:
            return float(gops_manual), None, "Informado manualmente via CLI (--gops)"
        except (ValueError, TypeError):
            pass

    max_dim = max(int(slice_w), int(slice_h))
    model_path_str = str(model_path)
    base_name = os.path.basename(model_path_str).lower()

    # 2. Modelo PyTorch (.pt)
    if model_path_str.endswith(".pt"):
        try:
            if "rtdetr" in model_path_str.lower():
                from ultralytics import RTDETR
                model = RTDETR(model_path_str)
            else:
                from ultralytics import YOLO
                model = YOLO(model_path_str)
            info = model.info(detailed=False, imgsz=max_dim)
            if isinstance(info, (tuple, list)) and len(info) >= 4:
                params = int(info[1])
                gflops = float(info[3])
                return gflops, params, f"Calculado via Ultralytics model.info ({max_dim}x{max_dim}px)"
        except Exception as e:
            pass

        # Fallback estimando se for YOLO custom P3-only ou YOLO standard
        if "custom" in base_name or "p3" in base_name:
            gops_est = 2.87 if max_dim >= 720 else 1.9
            return gops_est, 132156, f"Estimativa de arquitetura YOLO26-Custom P3-Only ({max_dim}px)"
        elif "yolo26" in base_name:
            gops_est = 7.31 if max_dim >= 720 else 5.2
            return gops_est, 2504580, f"Estimativa de arquitetura YOLO26n Standard ({max_dim}px)"
        return None, None, "Não foi possível extrair automaticamente do arquivo .pt"

    # 3. Modelo Hailo Executable Format (.hef)
    if model_path_str.endswith(".hef"):
        # Tentativa A: Localizar modelo .pt correspondente na mesma árvore de pastas
        candidatos_pt = []
        dir_model = os.path.abspath(os.path.dirname(model_path_str))
        
        # Procura best.pt no diretório pai ou irmãos comuns
        candidatos_pt.append(os.path.join(dir_model, "best.pt"))
        candidatos_pt.append(os.path.join(os.path.dirname(dir_model), "best.pt"))
        candidatos_pt.append(os.path.join(os.path.dirname(dir_model), "weights", "best.pt"))
        if "hef_model" in dir_model:
            candidatos_pt.append(dir_model.replace("hef_model", "best.pt"))
            candidatos_pt.append(os.path.join(os.path.dirname(dir_model), "best.pt"))

        pt_encontrado = None
        for cand in candidatos_pt:
            if os.path.exists(cand) and cand.endswith(".pt"):
                pt_encontrado = cand
                break

        if pt_encontrado:
            try:
                from ultralytics import YOLO
                model = YOLO(pt_encontrado)
                info = model.info(detailed=False, imgsz=max_dim)
                if isinstance(info, (tuple, list)) and len(info) >= 4:
                    params = int(info[1])
                    gflops = float(info[3])
                    pt_rel = os.path.basename(os.path.dirname(os.path.dirname(pt_encontrado)))
                    return gflops, params, f"Calculado do modelo PyTorch original ({pt_rel}/best.pt em {max_dim}px)"
            except Exception:
                pass

        # Tentativa B: Inferência baseada no perfil da dissertação/artigo
        if "custom" in base_name or "p3" in base_name:
            # Em 720x720 / 736x736: ~2.87 - 3.0 GOPs | Em 640x640: 1.9 GOPs
            gops_est = 2.87 if max_dim >= 720 else 1.9
            return gops_est, 132156, f"Perfil arquitetural YOLO26-Custom P3-Only ({max_dim}px)"
        elif "yolo26" in base_name:
            # Em 720x720 / 736x736: ~7.31 - 7.64 GOPs | Em 640x640: 5.2 GOPs
            gops_est = 7.31 if max_dim >= 720 else 5.2
            return gops_est, 2504580, f"Perfil arquitetural YOLO26n Standard ({max_dim}px)"
        elif "yolo11" in base_name:
            return 6.3, 2582542, f"Perfil arquitetural YOLO11n Baseline ({max_dim}px)"

        return None, None, "Modelo .hef sem .pt correspondente (defina com --gops)"

    return None, None, "Formato não suportado para cálculo automático"
