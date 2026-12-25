import os
import sys
import glob
import shutil
import traceback
import cv2
import numpy as np

# ==============================================================================
# COMPILADOR DEFINITIVO HAILO-8L (13 TOPS) - MODELOS BATCH 1 (DISSERTAÇÃO)
# ==============================================================================
# Modelos Sintetizados:
#   1. YOLO26n Standard (Multi-Scale P3/P4/P5 Desacoplado: Mul_2 + Sigmoid)
#   2. YOLO26-Custom   (P3-Only, Cabeças Convolucionais Nativas 2D)
#
# Configurações de Compilação:
#   - Lote de Hardware: Batch 1 (Suporta lotes dinâmicos e mínima latência)
#   - Nível de Otimização: Nível 3 (Full / Máximo no Hailo DFC)
#   - Resolução de Entrada: 736x736 pixels RGB
#   - Calibração INT8: 2.352 imagens reais (100% do treino do Dataset v20; DFC CPU-only nível 0: 64 amostras)
# ==============================================================================

base_dir = os.path.dirname(os.path.abspath(__file__))
print("=" * 80)
print(" COMPILADOR OFICIAL HAILO-8L: BATCH 1 DEFINITIVO (DISSERTAÇÃO)")
print(f" Diretório Base: {base_dir}")
print("=" * 80)

# 1. Limpeza de caches temporários do DFC
print("-> Limpando arquivos residuais em /tmp...")
for pattern in ["/tmp/*.har", "/tmp/*.hn", "/tmp/hailo*", "/tmp/*.ckpt"]:
    for f in glob.glob(pattern):
        try:
            if os.path.isdir(f):
                shutil.rmtree(f, ignore_errors=True)
            else:
                os.remove(f)
        except Exception:
            pass

# 2. Localização das imagens de calibração INT8 (Dataset v20)
possiveis_pastas_calib = [
    "/dataset_v20/train/images",
    "/work/dataset_v20/train/images",
    "/work/dataset_v20/images",
    "/dataset_v20",
    "/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/train/images",
    "/tracking/Datasets/em_treino/train/images",
    os.path.join(base_dir, "..", "..", "Datasets", "em_treino", "train", "images")
]

train_images_dir = None
for d in possiveis_pastas_calib:
    if os.path.exists(d):
        train_images_dir = d
        break

if not train_images_dir:
    print("❌ [ERRO CRÍTICO] Diretório de imagens de calibração do Dataset v20 não encontrado!")
    print("Certifique-se de que o volume do dataset foi montado no Docker.")
    sys.exit(1)

print(f"-> Diretório de calibração: {train_images_dir}")
image_files = [
    os.path.join(train_images_dir, f)
    for f in os.listdir(train_images_dir)
    if f.lower().endswith(('.jpg', '.jpeg', '.png'))
]
print(f"-> Total de imagens encontradas: {len(image_files)}")

def carregar_dataset_calibracao(height=736, width=736, max_images=None):
    """
    Carrega 100% das imagens do dataset de treino oficial (2.352 amostras a 720p redimensionadas para 736p)
    utilizando pré-alocação contígua de memória para evitar duplicação de RAM e garantir máxima precisão.
    """
    target_files = image_files if max_images is None else image_files[:max_images]
    total_imgs = len(target_files)
    print(f"-> Carregando 100% das imagens de treino ({total_imgs} amostras do Dataset v20) para calibração INT8...")
    
    # Pré-alocação direta em NumPy para evitar estouro de memória por duplicação de lista
    tamanho_estimado_gb = (total_imgs * height * width * 3 * 4) / (1024 ** 3)
    print(f"-> Pré-alocando tensor contíguo em RAM: {tamanho_estimado_gb:.2f} GB...")
    calib_array = np.empty((total_imgs, height, width, 3), dtype=np.float32)
    
    valid_count = 0
    for idx, img_path in enumerate(target_files):
        img = cv2.imread(img_path)
        if img is None:
            continue
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        if img.shape[0] != height or img.shape[1] != width:
            img = cv2.resize(img, (width, height))
        calib_array[valid_count] = img.astype(np.float32) / 255.0
        valid_count += 1
        
        if (idx + 1) % 250 == 0 or (idx + 1) == total_imgs:
            print(f"   [{idx + 1}/{total_imgs}] imagens processadas e alocadas no tensor...")
            
    if valid_count < total_imgs:
        calib_array = calib_array[:valid_count]
        
    tamanho_real_gb = calib_array.nbytes / (1024 ** 3)
    print(f"-> Tensor de calibração concluído com sucesso: {calib_array.shape} ({tamanho_real_gb:.2f} GB em RAM)")
    return calib_array

# 3. Importação do SDK Hailo
try:
    from hailo_sdk_client import ClientRunner
except ImportError:
    print("❌ [ERRO CRÍTICO] hailo_sdk_client não encontrado.")
    print("Execute este script DENTRO do container Docker com hailo_virtualenv ativado!")
    sys.exit(1)

# 4. Funções de resolução de End Nodes
def resolver_end_nodes_standard(onnx_path):
    """
    Retorna os nós desacoplados antes da concatenação/transposição:
    - Caixas decodificadas em pixels: /model.23/Mul_2
    - Scores das classes via Sigmoid: /model.23/Sigmoid
    Garante quantizadores INT8 independentes com resolução fina (0.0039) para classes.
    """
    try:
        import onnx
        model = onnx.load(onnx_path)
        all_nodes = [n.name for n in model.graph.node]
        box_nodes = [n for n in all_nodes if "/model.23/Mul_2" in n]
        sigmoid_nodes = [n for n in all_nodes if "/model.23/Sigmoid" in n]
        if box_nodes and sigmoid_nodes:
            return [box_nodes[0], sigmoid_nodes[0]]
    except Exception as e:
        print(f"-> Aviso na resolução ONNX Standard: {e}")
    return ["/model.23/Mul_2", "/model.23/Sigmoid"]

def resolver_end_nodes_custom(onnx_path):
    """
    Retorna as convoluções nativas 2D antes da transposição do P3:
    - one2one_cv2...Conv (Caixas)
    - one2one_cv3...Conv (Classes)
    Garante síntese em Contexto Único de hardware na Hailo-8L.
    """
    try:
        import onnx
        model = onnx.load(onnx_path)
        conv_nodes = [n.name for n in model.graph.node if "model.7" in n.name and (n.op_type == "Conv" or "Conv" in n.name)]
        cv2_convs = [n for n in conv_nodes if "cv2" in n]
        cv3_convs = [n for n in conv_nodes if "cv3" in n]
        selected = []
        if cv2_convs: selected.append(cv2_convs[-1])
        if cv3_convs: selected.append(cv3_convs[-1])
        if len(selected) == 2:
            return selected
        return conv_nodes[-2:] if len(conv_nodes) >= 2 else conv_nodes
    except Exception as e:
        print(f"-> Aviso na resolução ONNX Custom: {e}")
    return [
        "/model.7/one2one_cv2.0/one2one_cv2.0.2/Conv",
        "/model.7/one2one_cv3.0/one2one_cv3.0.2/Conv"
    ]

# 5. Definição dos Modelos para Compilação em Batch 1
TAREFAS = [
    {
        "nome": "yolo26n_standard",
        "onnx_file": "yolo26n_batch1.onnx",
        "hef_file": "yolo26n_batch1_nivel_3.hef",
        "resolver_nodes": resolver_end_nodes_standard,
        "descricao": "YOLO26n Standard (Multi-Scale Desacoplado: Caixas + Classes)"
    },
    {
        "nome": "yolo26n_custom",
        "onnx_file": "yolo26n_custom_batch1.onnx",
        "hef_file": "yolo26n_custom_batch1_nivel_3.hef",
        "resolver_nodes": resolver_end_nodes_custom,
        "descricao": "YOLO26-Custom (P3-Only, Convoluções Nativas 2D, Contexto Único)"
    }
]

calib_data = carregar_dataset_calibracao(height=736, width=736, max_images=None)
nivel_val = 2  # Nível 3 (Full / Máximo) no compilador Hailo

print("\n" + "=" * 80)
print(" INICIANDO COMPILAÇÃO DOS MODELOS EM BATCH 1")
print("=" * 80)

resultados = []

for tarefa in TAREFAS:
    nome = tarefa["nome"]
    onnx_path = os.path.join(base_dir, tarefa["onnx_file"])
    hef_path = os.path.join(base_dir, tarefa["hef_file"])
    descricao = tarefa["descricao"]

    print(f"\n{'-'*70}")
    print(f" >> SINTETIZANDO: {descricao}")
    print(f"    ONNX Origem: {onnx_path}")
    print(f"    HEF Destino: {hef_path}")
    print(f"{'-'*70}")

    if not os.path.exists(onnx_path):
        print(f"❌ [ERRO] Arquivo ONNX {onnx_path} não encontrado!")
        resultados.append({"nome": nome, "status": "FALHA (ONNX ausente)", "tamanho": "-"})
        continue

    end_nodes = tarefa["resolver_nodes"](onnx_path)
    print(f"-> End Nodes selecionados para o DFC: {end_nodes}")

    try:
        # Limpeza prévia de memória
        for pattern in ["/tmp/*.har", "/tmp/*.hn", "/tmp/hailo*", "/tmp/*.ckpt"]:
            for f in glob.glob(pattern):
                try:
                    if os.path.isdir(f): shutil.rmtree(f, ignore_errors=True)
                    else: os.remove(f)
                except Exception: pass

        runner = ClientRunner(hw_arch="hailo8l")

        print("-> [Passo 1/3] Parsing e tradução do grafo ONNX...")
        runner.translate_onnx_model(onnx_path, nome, end_node_names=end_nodes)

        print("-> [Passo 2/3] Quantização INT8 calibrada com Dataset v20...")
        runner.optimize(calib_data)

        print("-> [Passo 2.5] Injetando script de configuração (Batch=1, Otimização=Nível 3)...")
        hailo_script = (
            f"performance_param(compiler_optimization_level={nivel_val})\n"
            f"model_optimization_flavor(batch_size=1)\n"
        )
        runner.load_model_script(hailo_script)

        print("-> [Passo 3/3] Síntese física e alocação de hardware para Hailo-8L...")
        hef_bytes = runner.compile()

        with open(hef_path, "wb") as f:
            f.write(hef_bytes)

        tamanho_mb = len(hef_bytes) / (1024 * 1024)
        print(f"🎉 SUCESSO! Binário gerado: {hef_path} ({tamanho_mb:.2f} MB)")

        resultados.append({
            "nome": nome,
            "status": "SUCESSO",
            "arquivo": tarefa["hef_file"],
            "tamanho": f"{tamanho_mb:.2f} MB",
            "end_nodes": end_nodes
        })

    except Exception as e:
        print(f"❌ [ERRO] Falha na compilação de {nome}: {e}")
        traceback.print_exc()
        resultados.append({"nome": nome, "status": "FALHA", "arquivo": "-", "tamanho": str(e)[:60]})

# ==============================================================================
# RELATÓRIO FINAL CONSOLIDADO
# ==============================================================================
print("\n" + "=" * 80)
print(" RESUMO DA COMPILAÇÃO DOS MODELOS BATCH 1")
print("=" * 80)
for r in resultados:
    print(f"* {r['nome']}: {r['status']} | Arquivo: {r.get('arquivo', '-')} | Tamanho: {r['tamanho']}")
print("=" * 80)
