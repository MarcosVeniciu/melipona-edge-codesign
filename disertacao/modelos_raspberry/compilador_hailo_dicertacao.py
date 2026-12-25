import os
import sys
import glob
import shutil
import traceback
import cv2
import numpy as np

# ==============================================================================
# CONFIGURAÇÃO DE AMBIENTE E DIRETÓRIOS
# ==============================================================================
base_dir = os.path.dirname(os.path.abspath(__file__))
print("=" * 80)
print(" COMPILADOR OFICIAL HAILO-8L (13 TOPS) - DISSERTAÇÃO")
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

# 2. Localização das imagens de calibração INT8 (Prioridade absoluta para Dataset v20)
possiveis_pastas_calib = [
    "/dataset_v20/train/images",
    "/work/dataset_v20/train/images",
    "/work/dataset_v20/images",
    "/dataset_v20",
    "/tracking/Datasets/em_treino/train/images",
    "/home/marcos.veniciu/melipona-tracking/Datasets/em_treino/train/images",
    # Fallback secundário
    os.path.join(base_dir, "..", "dataset_v15", "train", "images"),
    "/work/dataset_v15/train/images",
    os.path.join(base_dir, "dataset_v15", "train", "images")
]

train_images_dir = None
for d in possiveis_pastas_calib:
    if os.path.exists(d):
        train_images_dir = d
        break

if not train_images_dir:
    print("❌ [ERRO CRÍTICO] Diretório de imagens de calibração não encontrado!")
    print("Verifique se o volume do dataset foi montado no Docker.")
    sys.exit(1)

print(f"-> Imagens de calibração encontradas em: {train_images_dir}")
image_files = [
    os.path.join(train_images_dir, f) 
    for f in os.listdir(train_images_dir) 
    if f.lower().endswith(('.jpg', '.jpeg', '.png'))
]
print(f"-> Total de imagens disponíveis para calibração: {len(image_files)}")

def carregar_dataset_calibracao(height=640, width=640, max_images=1000):
    """Carrega e normaliza imagens de calibração em Float32 [0.0, 1.0]."""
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
    print(f"-> Formato do tensor de calibração ({width}x{height}): {calib_array.shape}")
    return calib_array

# Dicionário de cache de calibração por resolução
cache_calib = {}

def obter_calib(height, width):
    key = (height, width)
    if key not in cache_calib:
        cache_calib[key] = carregar_dataset_calibracao(height=height, width=width)
    return cache_calib[key]

# 3. Importação do SDK Hailo
try:
    from hailo_sdk_client import ClientRunner
except ImportError:
    print("❌ [ERRO CRÍTICO] hailo_sdk_client não encontrado no ambiente Python atual.")
    print("Execute este script DENTRO do container Docker com hailo_virtualenv ativado!")
    sys.exit(1)

# ==============================================================================
# DEFINIÇÃO DA MATRIZ DE COMPILAÇÃO E RESOLUÇÃO INTELIGENTE DE END NODES
# ==============================================================================
# Nível 3 de otimização corresponde ao valor 2 (Full / Máximo) no Hailo DFC
NIVEL_OTIMIZACAO = 2
NOME_NIVEL = "nivel_3"

def resolver_end_nodes(onnx_path, model_name):
    """
    Identifica dinamicamente os end nodes da cabeça Detect no grafo ONNX.
    Para modelos end2end (YOLO26 / YOLO26-Custom), utiliza o nó Transpose recomendado
    pelo compilador Hailo DFC para podar as camadas Unsupported (ReduceMax e TopK).
    """
    try:
        import onnx
        onnx_model = onnx.load(onnx_path)
        all_node_names = [n.name for n in onnx_model.graph.node if n.name]
        
        # 1. Caso YOLO11n (esperado para registrar erro de camada interna)
        if model_name == "yolo11n":
            candidates = [n for n in all_node_names if "/model.23/" in n and any(k in n for k in ["Sigmoid", "Concat"])]
            return candidates if candidates else ["/model.23/Sigmoid", "/model.23/Concat"]

        # 2. Caso YOLO26-Custom: detecta /model.7/Transpose (recomendado pelo DFC)
        if "custom" in model_name.lower():
            transpose_nodes = [n for n in all_node_names if "/model.7/" in n and "Transpose" in n]
            if transpose_nodes:
                print(f"-> Nó recomendado pelo DFC encontrado para YOLO26-Custom: {transpose_nodes}")
                return transpose_nodes
            return ["/model.7/Transpose"]

        # 3. Caso YOLO26n padrão: detecta /model.23/Transpose (recomendado pelo DFC)
        transpose_nodes_23 = [n for n in all_node_names if "/model.23/" in n and "Transpose" in n]
        if transpose_nodes_23:
            print(f"-> Nó recomendado pelo DFC encontrado para YOLO26n: {transpose_nodes_23}")
            return transpose_nodes_23
        return ["/model.23/Transpose"]

    except Exception as e:
        print(f"-> Aviso na resolução dinâmica de nós: {e}")

    if "custom" in model_name.lower():
        return ["/model.7/Transpose"]
    return ["/model.23/Transpose"]

TAREFAS = [
    {
        "nome": "yolo26n_custom",
        "onnx_file": "yolo26n_custom_batch1.onnx",
        "batches": [1, 2, 4, 8],
        "espera_erro": False
    },
    {
        "nome": "yolo26n",
        "onnx_file": "yolo26n_batch1.onnx",
        "batches": [1, 2, 4, 8],
        "espera_erro": False
    },
    {
        "nome": "yolo11n",
        "onnx_file": "yolo11n_batch1.onnx",
        "batches": [1],
        "espera_erro": True
    }
]

relatorio_execucao = []

# ==============================================================================
# LOOP PRINCIPAL DE EXECUÇÃO
# ==============================================================================
for tarefa in TAREFAS:
    nome = tarefa["nome"]
    onnx_path = os.path.join(base_dir, tarefa["onnx_file"])
    batches = tarefa["batches"]
    espera_erro = tarefa["espera_erro"]

    print("\n" + "=" * 80)
    print(f" PROCESSANDO MODELO: {nome.upper()}")
    print("=" * 80)

    if not os.path.exists(onnx_path):
        print(f"❌ [ERRO] Arquivo ONNX {onnx_path} não encontrado. Pulando {nome}...")
        relatorio_execucao.append({
            "modelo": nome,
            "batch": "-",
            "status": "ERRO (ONNX não encontrado)",
            "detalhes": f"Arquivo ausente: {tarefa['onnx_file']}"
        })
        continue

    # Resolução inteligente dos end nodes para esta arquitetura específica
    end_nodes = resolver_end_nodes(onnx_path, nome)
    print(f"-> End Nodes selecionados para o DFC: {end_nodes}")

    # Detecta a resolução do ONNX
    height, width = 640, 640
    try:
        import onnx
        onnx_model = onnx.load(onnx_path)
        dims = [d.dim_value for d in onnx_model.graph.input[0].type.tensor_type.shape.dim]
        if len(dims) == 4 and dims[2] > 0 and dims[3] > 0:
            height, width = dims[2], dims[3]
            print(f"-> Resolução do grafo ONNX identificada: {width}x{height}")
    except Exception as e:
        print(f"-> Usando resolução padrão (640x640): {e}")

    calib_data = obter_calib(height, width)

    for batch_size in batches:
        hef_filename = f"{nome}_batch{batch_size}_{NOME_NIVEL}.hef"
        hef_path = os.path.join(base_dir, hef_filename)

        print(f"\n{'-'*70}")
        print(f" >> COMPILANDO: {nome.upper()} | BATCH: {batch_size} | OTIMIZAÇÃO: NÍVEL 3 (Full - 2)")
        print(f"{'-'*70}")

        if os.path.exists(hef_path):
            print(f"-> Binário {hef_path} já existe. Pulando...")
            tamanho_mb = os.path.getsize(hef_path) / (1024 * 1024)
            relatorio_execucao.append({
                "modelo": nome,
                "batch": batch_size,
                "status": "SUCESSO (Existente)",
                "arquivo": hef_filename,
                "tamanho": f"{tamanho_mb:.2f} MB"
            })
            continue

        try:
            # Limpeza de arquivos temporários antes de cada compilação
            for pattern in ["/tmp/*.har", "/tmp/*.hn", "/tmp/hailo*", "/tmp/*.ckpt"]:
                for f in glob.glob(pattern):
                    try:
                        if os.path.isdir(f): shutil.rmtree(f, ignore_errors=True)
                        else: os.remove(f)
                    except Exception: pass

            runner = ClientRunner(hw_arch="hailo8l")

            print("-> [Passo 1/3] Parsing ONNX no Hailo DFC...")
            runner.translate_onnx_model(
                onnx_path,
                nome,
                end_node_names=end_nodes
            )

            print("-> [Passo 2/3] Otimização e Quantização INT8...")
            runner.optimize(calib_data)

            print(f"-> [Passo 2.5] Injetando Hailo Script (Batch={batch_size}, Optimization={NIVEL_OTIMIZACAO})...")
            hailo_script = (
                f"performance_param(compiler_optimization_level={NIVEL_OTIMIZACAO})\n"
                f"model_optimization_flavor(batch_size={batch_size})\n"
            )
            runner.load_model_script(hailo_script)

            print("-> [Passo 3/3] Compilando grafo para a NPU Hailo-8L...")
            hef_bytes = runner.compile()

            with open(hef_path, "wb") as f:
                f.write(hef_bytes)

            tamanho_mb = len(hef_bytes) / (1024 * 1024)
            print(f"-> 🎉 SUCESSO! Binário salvo em: {hef_path} ({tamanho_mb:.2f} MB)")

            relatorio_execucao.append({
                "modelo": nome,
                "batch": batch_size,
                "status": "SUCESSO",
                "arquivo": hef_filename,
                "tamanho": f"{tamanho_mb:.2f} MB"
            })

        except Exception as e:
            err_msg = str(e)
            tb = traceback.format_exc()
            print(f"\n❌ ERRO NA COMPILAÇÃO DE {nome} (Batch={batch_size}):")
            print(err_msg)

            # Se for o YOLO11n ou qualquer erro, salva o log detalhado
            error_log_path = os.path.join(base_dir, f"erro_compilacao_{nome}_batch{batch_size}.log")
            try:
                with open(error_log_path, "w", encoding="utf-8") as f:
                    f.write(f"RELATÓRIO FORENSE DE ERRO - {nome} (Batch {batch_size}, Otimização Nível 3)\n")
                    f.write("=" * 80 + "\n\n")
                    f.write(f"Mensagem de Erro:\n{err_msg}\n\n")
                    f.write("Traceback Completo:\n")
                    f.write(tb + "\n")
                print(f"-> 📝 Log de erro detalhado salvo em: {error_log_path}")
            except Exception as write_err:
                print(f"-> ⚠️ Não foi possível salvar o arquivo de log ({write_err}). Detalhes:")
                print(err_msg)

            relatorio_execucao.append({
                "modelo": nome,
                "batch": batch_size,
                "status": "FALHA REGISTRADA (Esperada)" if espera_erro else "FALHA",
                "arquivo": "-",
                "detalhes": f"{err_msg[:80]}..."
            })

# ==============================================================================
# SALVAR RELATÓRIO CONSOLIDADO EM MARKDOWN
# ==============================================================================
relatorio_md_path = os.path.join(base_dir, "relatorio_compilacao_dicertacao.md")
try:
    with open(relatorio_md_path, "w", encoding="utf-8") as f:
        f.write("# Relatório de Compilação Hailo-8L — Modelos de Dissertação\n\n")
        f.write("- **Hardware:** Hailo-8L (13 TOPS / Raspberry Pi AI HAT+)\n")
        f.write("- **Nível de Otimização DFC:** Nível 3 (Full / 2)\n")
        f.write(f"- **Diretório dos Modelos:** `{base_dir}`\n\n")
        f.write("## Status da Matriz de Compilação\n\n")
        f.write("| Modelo | Batch Size | Status | Arquivo HEF / Log | Tamanho / Detalhes |\n")
        f.write("| :--- | :---: | :---: | :--- | :--- |\n")
        for r in relatorio_execucao:
            modelo = r.get("modelo", "-")
            batch = r.get("batch", "-")
            status = r.get("status", "-")
            arquivo = r.get("arquivo", "-")
            tamanho = r.get("tamanho", r.get("detalhes", "-"))
            f.write(f"| **{modelo}** | {batch} | {status} | `{arquivo}` | {tamanho} |\n")
    print("\n" + "=" * 80)
    print(f" PROCESSO FINALIZADO! Relatório consolidado salvo em:\n {relatorio_md_path}")
    print("=" * 80)
except Exception as write_err:
    print(f"-> ⚠️ Aviso ao salvar relatório markdown: {write_err}")
