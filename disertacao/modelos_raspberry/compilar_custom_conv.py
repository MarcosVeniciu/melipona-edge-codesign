import os
import sys
import glob
import shutil
import traceback
import cv2
import numpy as np

# ==============================================================================
# COMPILADOR HAILO-8L PARA YOLO26-CUSTOM (CABEÇAS CONVOLUCIONAIS PURAS)
# ==============================================================================
base_dir = os.path.dirname(os.path.abspath(__file__))
print("=" * 80)
print(" COMPILADOR HAILO-8L: YOLO26-CUSTOM (NATIVE CONV END-NODES)")
print("=" * 80)

# Limpeza de caches
for pattern in ["/tmp/*.har", "/tmp/*.hn", "/tmp/hailo*", "/tmp/*.ckpt"]:
    for f in glob.glob(pattern):
        try:
            if os.path.isdir(f): shutil.rmtree(f, ignore_errors=True)
            else: os.remove(f)
        except Exception: pass

possiveis_pastas_calib = [
    "/dataset_v20/train/images",
    "/work/dataset_v20/train/images",
    "/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/train/images",
    os.path.join(base_dir, "..", "dataset_v15", "train", "images")
]

train_images_dir = None
for d in possiveis_pastas_calib:
    if os.path.exists(d):
        train_images_dir = d
        break

if not train_images_dir:
    print("❌ Diretório de calibração não encontrado.")
    sys.exit(1)

image_files = [
    os.path.join(train_images_dir, f) 
    for f in os.listdir(train_images_dir) 
    if f.lower().endswith(('.jpg', '.jpeg', '.png'))
]

def carregar_dataset_calibracao(height=736, width=736, max_images=1000):
    dataset_calib = []
    for img_path in image_files[:max_images]:
        img = cv2.imread(img_path)
        if img is None: continue
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (width, height))
        img = img.astype(np.float32) / 255.0
        dataset_calib.append(img)
    return np.array(dataset_calib)

calib_data = carregar_dataset_calibracao()

try:
    from hailo_sdk_client import ClientRunner
except ImportError:
    print("❌ hailo_sdk_client não encontrado. Execute dentro do Docker.")
    sys.exit(1)

onnx_path = os.path.join(base_dir, "yolo26n_custom_batch1.onnx")
batches = [1, 2, 4, 8]
nivel_val = 2  # Nível 3 Full

# ==============================================================================
# RESOLUÇÃO DINÂMICA DOS NÓS DE CONVOLUÇÃO NATIVOS (HAILORT CONV HEADS)
# ==============================================================================
def obter_conv_end_nodes(onnx_file):
    import onnx
    model = onnx.load(onnx_file)
    conv_nodes = [n.name for n in model.graph.node if "model.7" in n.name and (n.op_type == "Conv" or "Conv" in n.name)]
    
    cv2_convs = [n for n in conv_nodes if "cv2" in n]
    cv3_convs = [n for n in conv_nodes if "cv3" in n]
    
    selected = []
    if cv2_convs: selected.append(cv2_convs[-1])
    if cv3_convs: selected.append(cv3_convs[-1])
    
    if len(selected) == 2:
        return selected
    return conv_nodes[-2:] if len(conv_nodes) >= 2 else conv_nodes

end_nodes = obter_conv_end_nodes(onnx_path)
print(f"-> Nós convolucionais finais identificados no grafo: {end_nodes}")

for batch_size in batches:
    hef_filename = f"yolo26n_custom_batch{batch_size}_nivel_3.hef"
    hef_path = os.path.join(base_dir, hef_filename)

    print(f"\n{'='*70}")
    print(f" COMPILANDO: YOLO26-CUSTOM (CONV HEADS) | BATCH: {batch_size} | OTIMIZAÇÃO: NÍVEL 3")
    print(f"{'='*70}")
    try:
        # Limpeza pré-compilação
        for pattern in ["/tmp/*.har", "/tmp/*.hn", "/tmp/hailo*", "/tmp/*.ckpt"]:
            for f in glob.glob(pattern):
                try:
                    if os.path.isdir(f): shutil.rmtree(f, ignore_errors=True)
                    else: os.remove(f)
                except Exception: pass

        runner = ClientRunner(hw_arch="hailo8l")
        print("-> [Passo 1/3] Parsing ONNX com cabeças convolucionais puras...")
        runner.translate_onnx_model(onnx_path, "yolo26n_custom", end_node_names=end_nodes)
        
        print("-> [Passo 2/3] Otimização e Quantização INT8 com Dataset v20...")
        runner.optimize(calib_data)

        print(f"-> [Passo 2.5] Injetando Hailo Script (Batch={batch_size}, Optimization={nivel_val})...")
        hailo_script = (
            f"performance_param(compiler_optimization_level={nivel_val})\n"
            f"model_optimization_flavor(batch_size={batch_size})\n"
        )
        runner.load_model_script(hailo_script)
        
        print("-> [Passo 3/3] Compilando grafo para a NPU Hailo-8L...")
        hef_bytes = runner.compile()

        with open(hef_path, "wb") as f:
            f.write(hef_bytes)

        tamanho_mb = len(hef_bytes) / (1024 * 1024)
        print(f"🎉 SUCESSO! Binário salvo em: {hef_path} ({tamanho_mb:.2f} MB)")
        
        # Cria cópia identificada como conv para rastreabilidade
        alias_path = os.path.join(base_dir, f"yolo26n_custom_conv_batch{batch_size}_nivel_3.hef")
        shutil.copy2(hef_path, alias_path)
        
    except Exception as e:
        print(f"❌ Erro na compilação de YOLO26-Custom (Batch {batch_size}): {e}")
        traceback.print_exc()

print("\n" + "=" * 80)
print(" COMPILAÇÃO DO YOLO26-CUSTOM FINALIZADA!")
print("=" * 80)
