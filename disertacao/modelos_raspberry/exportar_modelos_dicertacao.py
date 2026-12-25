import os
import sys
import shutil
import onnx
from ultralytics import YOLO

# ==============================================================================
# CONFIGURAÇÃO DE DIRETÓRIOS E MODELOS
# ==============================================================================
BASE_OUTPUT_DIR = "/home/marcos.veniciu/melipona-traking-hailo/shared_with_docker/dicertacao"
os.makedirs(BASE_OUTPUT_DIR, exist_ok=True)

MODELOS_CONFIG = [
    {
        "nome": "yolo26n_custom",
        "pt_path": "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v20/yolo26n_custon_28082026/treino_normal/2026-10-09-H03-M04/weights/best.pt",
        "onnx_name": "yolo26n_custom_batch1.onnx"
    },
    {
        "nome": "yolo26n",
        "pt_path": "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v20/yolo26n/treino_normal/2026-10-09-H02-M52/weights/best.pt",
        "onnx_name": "yolo26n_batch1.onnx"
    },
    {
        "nome": "yolo11n",
        "pt_path": "/home/marcos.veniciu/melipona-tracking/Modelos/dataset_v20/yolo11n/treino_normal/2026-10-09-H09-M03/weights/best.pt",
        "onnx_name": "yolo11n_batch1.onnx"
    }
]

print("=" * 80)
print(" EXPORTADOR PYTORCH (.pt) -> ONNX (opset 11, batch 1)")
print(" Destino:", BASE_OUTPUT_DIR)
print("=" * 80)

for item in MODELOS_CONFIG:
    nome = item["nome"]
    pt_path = item["pt_path"]
    onnx_dest = os.path.join(BASE_OUTPUT_DIR, item["onnx_name"])

    print(f"\n[{nome.upper()}]")
    print(f"-> Pesos de entrada: {pt_path}")
    print(f"-> ONNX de destino:  {onnx_dest}")

    if not os.path.exists(pt_path):
        print(f"❌ [ERRO] Arquivo de pesos {pt_path} não foi encontrado!")
        continue

    try:
        print(f"-> Carregando modelo YOLO com ultralytics...")
        model = YOLO(pt_path)

        # Detecta imgsz nativo configurado no treinamento (ex: 720 ou 640)
        imgsz = 720
        if hasattr(model, 'overrides') and 'imgsz' in model.overrides:
            imgsz = model.overrides['imgsz']
        print(f"-> Resolução de exportação detectada: {imgsz}")

        print(f"-> Exportando para ONNX (batch=1, opset=11, simplify=True)...")
        exported_path = model.export(
            format="onnx",
            imgsz=imgsz,
            batch=1,
            opset=11,
            simplify=True
        )

        if os.path.exists(exported_path):
            shutil.copy2(exported_path, onnx_dest)
            
            # Inspeciona dimensões e nós da cabeça de detecção no grafo ONNX
            onnx_model = onnx.load(onnx_dest)
            input_shape = [d.dim_value for d in onnx_model.graph.input[0].type.tensor_type.shape.dim]
            output_names = [out.name for out in onnx_model.graph.output]
            
            # Identifica os nós das últimas camadas (Detect)
            all_node_names = [node.name for node in onnx_model.graph.node if node.name]
            detect_nodes = [n for n in all_node_names if "/model." in n and any(k in n for k in ["Sigmoid", "Concat", "Conv", "Gather", "Detect"])]
            
            print(f"✅ Exportação concluída com sucesso!")
            print(f"   Arquivo: {onnx_dest}")
            print(f"   Input Shape: {input_shape}")
            print(f"   Outputs no grafo: {output_names}")
            print(f"   Últimos nós detectados no grafo:")
            for dn in detect_nodes[-10:]:
                print(f"     - {dn}")
        else:
            print(f"❌ [ERRO] O Ultralytics não gerou o arquivo esperado em {exported_path}")

    except Exception as e:
        print(f"❌ [ERRO AO EXPORTAR {nome}]: {e}")
        import traceback
        traceback.print_exc()

print("\n" + "=" * 80)
print(" PROCESSO DE EXPORTAÇÃO ONNX FINALIZADO!")
print("=" * 80)
