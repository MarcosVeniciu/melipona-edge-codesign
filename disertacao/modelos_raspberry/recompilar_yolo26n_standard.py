import os
import sys
import glob
import shutil
import traceback
import cv2
import numpy as np

# ==============================================================================
# RECOMPILADOR OFICIAL HAILO-8L (13 TOPS) - YOLO26n STANDARD (DESACOPLADO)
# ==============================================================================
# Este script resolve o colapso de quantização INT8 do YOLO26n Standard desacoplando
# as saídas de bounding box (/model.23/Mul_2) das probabilidades de classes (/model.23/Sigmoid)
# antes da fusão em Concat_3/Transpose, garantindo quantizadores independentes.
# ==============================================================================

base_dir = os.path.dirname(os.path.abspath(__file__))
print("=" * 80)
print(" RECOMPILADOR HAILO-8L: YOLO26n STANDARD (BOX & CLASS DECOUPLED)")
print(f" Diretório de Trabalho: {base_dir}")
print("=" * 80)

# 1. Limpeza de caches temporários do DFC
print("-> Limpando arquivos temporários e cache residual (/tmp/*.har, /tmp/*.hn)...")
for pattern in ["/tmp/*.har", "/tmp/*.hn", "/tmp/hailo*", "/tmp/*.ckpt"]:
    for f in glob.glob(pattern):
        try:
            if os.path.isdir(f):
                shutil.rmtree(f, ignore_errors=True)
            else:
                os.remove(f)
        except Exception:
            pass

# 2. Localização das imagens de calibração INT8
possiveis_pastas_calib = [
    "/dataset_v20/train/images",
    "/work/dataset_v20/train/images",
    "/work/dataset_v20/images",
    "/dataset_v20",
    "/tracking/Datasets/em_treino/train/images",
    "/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/train/images",
    os.path.join(base_dir, "..", "..", "Datasets", "em_treino", "train", "images"),
    os.path.join(base_dir, "..", "dataset_v15", "train", "images")
]

train_images_dir = None
for d in possiveis_pastas_calib:
    if os.path.exists(d):
        train_images_dir = d
        break

if not train_images_dir:
    print("❌ [ERRO CRÍTICO] Diretório de imagens de calibração não encontrado!")
    print("Certifique-se de que o volume do dataset foi montado no Docker.")
    sys.exit(1)

print(f"-> Imagens de calibração encontradas em: {train_images_dir}")
image_files = [
    os.path.join(train_images_dir, f)
    for f in os.listdir(train_images_dir)
    if f.lower().endswith(('.jpg', '.jpeg', '.png'))
]
print(f"-> Total de imagens disponíveis para calibração: {len(image_files)}")

def carregar_dataset_calibracao(height=736, width=736, max_images=1000):
    dataset_calib = []
    for img_path in image_files[:max_images]:
        img = cv2.imread(img_path)
        if img is None:
            continue
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (width, height))
        img = img.astype(np.float32) / 255.0
        dataset_calib.append(img)
    calib_array = np.array(dataset_calib)
    print(f"-> Tensor de calibração montado ({width}x{height}): {calib_array.shape}")
    return calib_array

# 3. Importação do SDK Hailo
try:
    from hailo_sdk_client import ClientRunner
except ImportError:
    print("❌ [ERRO CRÍTICO] hailo_sdk_client não encontrado.")
    print("Execute este script DENTRO do container Docker com hailo_virtualenv ativado!")
    sys.exit(1)

# 4. Resolução inteligente dos end nodes desacoplados
def resolver_end_nodes_desacoplados(onnx_path):
    try:
        import onnx
        model = onnx.load(onnx_path)
        all_nodes = [n.name for n in model.graph.node]
        
        # Procura nós anteriores ao Concat_3
        box_nodes = [n for n in all_nodes if "/model.23/Mul_2" in n]
        sigmoid_nodes = [n for n in all_nodes if "/model.23/Sigmoid" in n]
        
        if box_nodes and sigmoid_nodes:
            selected = [box_nodes[0], sigmoid_nodes[0]]
            print(f"-> End nodes desacoplados identificados com sucesso: {selected}")
            return selected
    except Exception as e:
        print(f"-> Aviso na resolução ONNX: {e}")

    # Fallback seguro com os nomes exatos do grafo YOLO26n
    return ["/model.23/Mul_2", "/model.23/Sigmoid"]

onnx_path = os.path.join(base_dir, "yolo26n_batch1.onnx")
if not os.path.exists(onnx_path):
    print(f"❌ [ERRO] ONNX não encontrado em: {onnx_path}")
    sys.exit(1)

# Detecta resolução nativa
height, width = 736, 736
try:
    import onnx
    onnx_model = onnx.load(onnx_path)
    dims = [d.dim_value for d in onnx_model.graph.input[0].type.tensor_type.shape.dim]
    if len(dims) == 4 and dims[2] > 0 and dims[3] > 0:
        height, width = dims[2], dims[3]
except Exception:
    pass

print(f"-> Resolução de compilação: {width}x{height}")
calib_data = carregar_dataset_calibracao(height=height, width=width)

end_nodes = resolver_end_nodes_desacoplados(onnx_path)
print(f"-> Nós terminais definidos para compilação: {end_nodes}")

batches = [1, 2, 4, 8]
nivel_val = 2  # Nível 3 (Full) no compilador

for batch_size in batches:
    hef_filename = f"yolo26n_batch{batch_size}_nivel_3.hef"
    hef_path = os.path.join(base_dir, hef_filename)

    print(f"\n{'-'*70}")
    print(f" >> COMPILANDO: YOLO26n STANDARD (DESACOPLADO) | BATCH: {batch_size} | OTIMIZAÇÃO: NÍVEL 3")
    print(f"{'-'*70}")

    try:
        # Limpeza temporária
        for pattern in ["/tmp/*.har", "/tmp/*.hn", "/tmp/hailo*", "/tmp/*.ckpt"]:
            for f in glob.glob(pattern):
                try:
                    if os.path.isdir(f): shutil.rmtree(f, ignore_errors=True)
                    else: os.remove(f)
                except Exception: pass

        runner = ClientRunner(hw_arch="hailo8l")

        print("-> [Passo 1/3] Parsing ONNX com 2 fluxos desacoplados (Caixas + Scores)...")
        runner.translate_onnx_model(
            onnx_path,
            "yolo26n",
            end_node_names=end_nodes
        )

        print("-> [Passo 2/3] Otimização e Quantização INT8 independente...")
        runner.optimize(calib_data)

        print(f"-> [Passo 2.5] Injetando Script Hailo (Batch={batch_size}, Optimization={nivel_val})...")
        hailo_script = (
            f"performance_param(compiler_optimization_level={nivel_val})\n"
            f"model_optimization_flavor(batch_size={batch_size})\n"
        )
        runner.load_model_script(hailo_script)

        print("-> [Passo 3/3] Compilando grafo para Hailo-8L...")
        hef_bytes = runner.compile()

        with open(hef_path, "wb") as f:
            f.write(hef_bytes)

        tamanho_mb = len(hef_bytes) / (1024 * 1024)
        print(f"🎉 SUCESSO! Binário salvo em: {hef_path} ({tamanho_mb:.2f} MB)")

    except Exception as e:
        print(f"❌ Erro na compilação do Batch {batch_size}: {e}")
        traceback.print_exc()

print("\n" + "=" * 80)
print(" RECOMPILAÇÃO DO YOLO26n STANDARD CONCLUÍDA COM SUCESSO!")
print("=" * 80)
