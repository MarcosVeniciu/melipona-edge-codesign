import pytest
import time
from typing import List
from src.inferencia.inferir import (
    BoundingBox,
    BoxDTO,
    AuditoriaRow,
    calcular_iou,
    pareamento_guloso
)

# ==========================================
# HAPPY PATHS
# ==========================================

def test_calcular_iou_perfect_match():
    """Cenário Feliz: Duas caixas idênticas devem ter IoU = 1.0."""
    box1 = BoundingBox(x_center=100.0, y_center=100.0, width=50.0, height=50.0)
    box2 = BoundingBox(x_center=100.0, y_center=100.0, width=50.0, height=50.0)
    assert pytest.approx(calcular_iou(box1, box2)) == 1.0

def test_calcular_iou_disjoint():
    """Cenário Feliz: Duas caixas totalmente separadas devem ter IoU = 0.0."""
    box1 = BoundingBox(x_center=10.0, y_center=10.0, width=5.0, height=5.0)
    box2 = BoundingBox(x_center=100.0, y_center=100.0, width=5.0, height=5.0)
    assert calcular_iou(box1, box2) == 0.0

def test_calcular_iou_partial():
    """Cenário Feliz: Duas caixas com sobreposição parcial."""
    # Caixa 1: de x=[50, 150], y=[50, 150] (Área = 10000)
    box1 = BoundingBox(x_center=100.0, y_center=100.0, width=100.0, height=100.0)
    # Caixa 2: de x=[100, 200], y=[50, 150] (Área = 10000, interseção x=[100, 150], y=[50, 150] -> Área = 5000)
    box2 = BoundingBox(x_center=150.0, y_center=100.0, width=100.0, height=100.0)
    # IoU = Interseção / União = 5000 / (10000 + 10000 - 5000) = 5000 / 15000 = 1/3
    assert pytest.approx(calcular_iou(box1, box2)) == 1.0 / 3.0

def test_pareamento_guloso_true_positive():
    """Cenário Feliz: Uma predição bate perfeitamente com um GT da mesma classe (TP)."""
    gt = [BoxDTO(class_id=0, box=BoundingBox(100.0, 100.0, 50.0, 50.0))]
    pred = [BoxDTO(class_id=0, box=BoundingBox(100.0, 100.0, 50.0, 50.0), confidence=0.9)]
    
    rows = pareamento_guloso(pred, gt, "img1.jpg")
    
    # Deve gerar 2 linhas (1 para o GT mapeado e 1 para a predição mapeada)
    # Ou 1 linha unificada para o pareamento correto. 
    # De acordo com a especificação, salvamos a predição com os dados do GT associado,
    # e criamos linhas para os GTs não pareados (FNs).
    # Vamos verificar as linhas geradas:
    tp_rows = [r for r in rows if r.classificacao_erro == "TP"]
    assert len(tp_rows) == 1
    assert tp_rows[0].classe_alvo == 0
    assert tp_rows[0].classe_predita == 0
    assert tp_rows[0].iou_maximo >= 0.5
    assert tp_rows[0].origem_caixa == "Predicao"

def test_pareamento_guloso_class_error():
    """Cenário Feliz: Predição com boa IoU mas classe errada (FP-Cls)."""
    gt = [BoxDTO(class_id=0, box=BoundingBox(100.0, 100.0, 50.0, 50.0))]
    pred = [BoxDTO(class_id=1, box=BoundingBox(100.0, 100.0, 50.0, 50.0), confidence=0.8)]
    
    rows = pareamento_guloso(pred, gt, "img1.jpg")
    fp_cls_rows = [r for r in rows if r.classificacao_erro == "FP-Cls"]
    assert len(fp_cls_rows) == 1

def test_pareamento_guloso_location_error():
    """Cenário Feliz: Predição com classe correta mas IoU baixa/torto (FP-Loc)."""
    gt = [BoxDTO(class_id=0, box=BoundingBox(100.0, 100.0, 100.0, 100.0))]
    # Caixa deslocada resultando em IoU ~ 0.25
    pred = [BoxDTO(class_id=0, box=BoundingBox(140.0, 100.0, 100.0, 100.0), confidence=0.75)]
    
    rows = pareamento_guloso(pred, gt, "img1.jpg")
    fp_loc_rows = [r for r in rows if r.classificacao_erro == "FP-Loc"]
    assert len(fp_loc_rows) == 1

def test_pareamento_guloso_background_error():
    """Cenário Feliz: Predição sem qualquer GT próximo (FP-BG)."""
    gt = []
    pred = [BoxDTO(class_id=0, box=BoundingBox(100.0, 100.0, 50.0, 50.0), confidence=0.5)]
    
    rows = pareamento_guloso(pred, gt, "img1.jpg")
    fp_bg_rows = [r for r in rows if r.classificacao_erro == "FP-BG"]
    assert len(fp_bg_rows) == 1

def test_pareamento_guloso_false_negative():
    """Cenário Feliz: GT que o modelo ignorou completamente (FN)."""
    gt = [BoxDTO(class_id=0, box=BoundingBox(100.0, 100.0, 50.0, 50.0))]
    pred = []
    
    rows = pareamento_guloso(pred, gt, "img1.jpg")
    fn_rows = [r for r in rows if r.classificacao_erro == "FN"]
    assert len(fn_rows) == 1
    assert fn_rows[0].origem_caixa == "Ground_Truth"

# ==========================================
# EDGE CASES
# ==========================================

def test_pareamento_guloso_empty_inputs():
    """Caso de Borda: Ambos vazios."""
    rows = pareamento_guloso([], [], "img1.jpg")
    assert len(rows) == 0

def test_pareamento_guloso_multiple_overlap():
    """Caso de Borda: Múltiplas predições competindo pelo mesmo GT."""
    gt = [BoxDTO(class_id=0, box=BoundingBox(100.0, 100.0, 50.0, 50.0))]
    # Pred 1 (alta confiança, boa IoU) -> Deve virar TP
    pred1 = BoxDTO(class_id=0, box=BoundingBox(100.0, 100.0, 50.0, 50.0), confidence=0.9)
    # Pred 2 (baixa confiança, mas também sobrepõe) -> Deve virar FP-BG ou FP-Loc
    pred2 = BoxDTO(class_id=0, box=BoundingBox(101.0, 101.0, 50.0, 50.0), confidence=0.4)
    
    rows = pareamento_guloso([pred1, pred2], gt, "img1.jpg")
    
    tp_rows = [r for r in rows if r.classificacao_erro == "TP"]
    fp_rows = [r for r in rows if r.classificacao_erro in ("FP-BG", "FP-Loc")]
    
    assert len(tp_rows) == 1
    assert len(fp_rows) == 1

# ==========================================
# EXCEPTION PATHS
# ==========================================

def test_calcular_iou_invalid_dimensions():
    """Caminho de Exceção: Caixas com largura ou altura zero/negativa devem lançar ValueError."""
    box1 = BoundingBox(10.0, 10.0, 0.0, 5.0)
    box2 = BoundingBox(10.0, 10.0, 5.0, 5.0)
    with pytest.raises(ValueError):
        calcular_iou(box1, box2)

# ==========================================
# PERFORMANCE & SCALING
# ==========================================

def test_pareamento_guloso_performance():
    """Teste de Performance: Medição de complexidade para N itens crescentes."""
    sizes = [10, 100, 500]
    
    print("\n=== PERFORMANCE REPORT: pareamento_guloso ===")
    print("| N (Objetos) | Tempo (ms) |")
    print("|-------------|------------|")
    
    for n in sizes:
        # Gerar N caixas reais dispostas linearmente para evitar sobreposição excessiva
        gts = [
            BoxDTO(class_id=0, box=BoundingBox(float(i * 100), float(i * 100), 50.0, 50.0))
            for i in range(n)
        ]
        # Gerar N predições sobrepostas
        preds = [
            BoxDTO(class_id=0, box=BoundingBox(float(i * 100), float(i * 100), 50.0, 50.0), confidence=0.8)
            for i in range(n)
        ]
        
        start_time = time.perf_counter()
        _ = pareamento_guloso(preds, gts, "perf_test.jpg")
        end_time = time.perf_counter()
        
        elapsed_ms = (end_time - start_time) * 1000
        print(f"| {n:<11} | {elapsed_ms:<10.2f} |")
        
    print("=============================================")
