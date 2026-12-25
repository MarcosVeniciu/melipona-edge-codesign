import os
import cv2
import glob
import importlib.metadata

# Define os caminhos do projeto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TREINO_DIR = os.path.join(BASE_DIR, "Datasets", "em_treino")

def verifica_opencv():
    """
    Verifica se o opencv-python padrão está instalado, o que pode causar 
    Segmentation Fault em ambientes sem interface gráfica (Linux/Servidores).
    """
    print("="*50)
    print("1. VERIFICANDO CONFLITOS DE BIBLIOTECA (OPENCV)")
    print("="*50)
    
    try:
        pacotes = [pkg.metadata['Name'].lower() for pkg in importlib.metadata.distributions()]
        has_opencv_python = 'opencv-python' in pacotes
        has_opencv_headless = 'opencv-python-headless' in pacotes
        
        if has_opencv_python and not has_opencv_headless:
            print("[AVISO] 'opencv-python' padrão está instalado!")
            print("        Em servidores Linux, as dependências de GUI dessa versão")
            print("        costumam causar 'Segmentation fault' no DataLoader do PyTorch.")
            print("        Recomendado: pip uninstall opencv-python")
            print("                     pip install opencv-python-headless")
        elif has_opencv_python and has_opencv_headless:
            print("[AVISO] Ambos 'opencv-python' e 'opencv-python-headless' instalados.")
            print("        Isso pode causar conflitos durante o treinamento.")
            print("        Recomendado: pip uninstall opencv-python")
        elif has_opencv_headless:
            print("[OK] 'opencv-python-headless' detectado. (Versão correta para servidores)")
        else:
            print("[INFO] Nenhuma versão do pacote OpenCV via pip foi detectada. (Pode estar via Conda)")
            
    except Exception as e:
        print(f"[ERRO] Falha ao verificar as bibliotecas instaladas: {e}")
    print()

def valida_imagens_e_labels():
    """
    Verifica se existem imagens corrompidas e se as caixas delimitadoras (bounding boxes)
    estão dentro dos limites aceitáveis para o YOLO (entre 0.0 e 1.0).
    """
    print("="*50)
    print("2. VERIFICANDO IMAGENS E LIMITES DAS LABELS")
    print("="*50)
    
    # Procura imagens .jpg e .png recursivamente
    imagens = glob.glob(os.path.join(TREINO_DIR, "**", "*.jpg"), recursive=True) + \
              glob.glob(os.path.join(TREINO_DIR, "**", "*.png"), recursive=True)
              
    if not imagens:
        print(f"[INFO] Nenhuma imagem encontrada no diretório {TREINO_DIR}")
        return

    print(f"[INFO] Foram encontradas {len(imagens)} imagens para verificar.")
    
    corrompidas = 0
    labels_erro = 0
    
    for img_path in imagens:
        # --- A. Verifica imagem corrompida ---
        img = cv2.imread(img_path)
        if img is None:
            print(f"[ERRO] IMAGEM CORROMPIDA: {img_path}")
            corrompidas += 1
            continue
            
        # --- B. Verifica limites das labels ---
        # Tenta inferir o caminho da label com base na estrutura comum (images/ vs labels/)
        label_path = img_path.replace('/images/', '/labels/').rsplit('.', 1)[0] + '.txt'
        
        if not os.path.exists(label_path):
            # Tenta verificar se a label está na mesma pasta da imagem
            label_path_alt = img_path.rsplit('.', 1)[0] + '.txt'
            if os.path.exists(label_path_alt):
                label_path = label_path_alt
            else:
                # Se não tem label, não podemos checar limites, apenas pula
                continue
                
        with open(label_path, 'r', encoding='utf-8') as f:
            linhas = f.readlines()
            for i, linha in enumerate(linhas):
                partes = linha.strip().split()
                if len(partes) < 5:
                    continue
                
                try:
                    classe = int(partes[0])
                    x_center = float(partes[1])
                    y_center = float(partes[2])
                    w = float(partes[3])
                    h = float(partes[4])
                    
                    erros_label = []
                    
                    # Checagem de limites brutos [0, 1]
                    if not (0.0 <= x_center <= 1.0): erros_label.append(f"x_center fora de [0, 1]: {x_center}")
                    if not (0.0 <= y_center <= 1.0): erros_label.append(f"y_center fora de [0, 1]: {y_center}")
                    if not (0.0 <= w <= 1.0): erros_label.append(f"largura (w) fora de [0, 1]: {w}")
                    if not (0.0 <= h <= 1.0): erros_label.append(f"altura (h) fora de [0, 1]: {h}")
                        
                    # Checagem geométrica
                    x_min = x_center - (w / 2.0)
                    y_min = y_center - (h / 2.0)
                    x_max = x_center + (w / 2.0)
                    y_max = y_center + (h / 2.0)
                    
                    # Permite uma pequena margem de tolerância (0.01) para float errors
                    if x_min < -0.01 or y_min < -0.01 or x_max > 1.01 or y_max > 1.01:
                         erros_label.append(f"BBox ultrapassa a imagem (min_x:{x_min:.3f}, min_y:{y_min:.3f}, max_x:{x_max:.3f}, max_y:{y_max:.3f})")
                         
                    if erros_label:
                        print(f"[ERRO] PROBLEMA NA LABEL: {label_path} (Linha {i+1})")
                        for erro in erros_label:
                            print(f"       -> {erro}")
                        labels_erro += 1
                        
                except ValueError:
                    print(f"[ERRO] PARSING INCORRETO: {label_path} (Linha {i+1}) não possui apenas números.")
                    labels_erro += 1

    print("\n" + "="*50)
    print("RESUMO DA VERIFICAÇÃO")
    print("="*50)
    print(f"Total de imagens processadas : {len(imagens)}")
    print(f"Total de imagens corrompidas : {corrompidas}")
    print(f"Total de labels com defeito  : {labels_erro}")
    print("="*50)

def main():
    verifica_opencv()
    valida_imagens_e_labels()

if __name__ == '__main__':
    main()
