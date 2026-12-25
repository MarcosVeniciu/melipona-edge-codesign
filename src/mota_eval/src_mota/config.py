import argparse


def str2bool(v):
    if isinstance(v, bool):
        return v
    if str(v).lower() in ("yes", "true", "t", "y", "1"):
        return True
    elif str(v).lower() in ("no", "false", "f", "n", "0"):
        return False
    else:
        raise argparse.ArgumentTypeError("Valor booleano esperado (True/False).")


def parse_args():
    parser = argparse.ArgumentParser(description="Avaliação MOTA e Throughput de Inferência em GPU e NPU")
    parser.add_argument("--bateria-yaml", type=str, default=None, help="Caminho do arquivo YAML contendo a bateria granular de testes")
    parser.add_argument("--model-path", type=str, default=None, help="Caminho do modelo (.pt, .engine ou .hef)")
    parser.add_argument("--tracker-config", type=str, default=None, help="Caminho exato do arquivo de configuração YAML do tracker")
    parser.add_argument("--test-dir", type=str, default=None, help="Diretório contendo as pastas de cenas/vídeos do FPS (ou caminho de vídeo .mp4)")
    parser.add_argument("--output-dir", type=str, default="./output_mota", help="Diretório base para salvar resultados")
    parser.add_argument("--batch", type=int, default=32, help="Tamanho máximo do batch para GPU/NPU")
    parser.add_argument("--tracker", type=str, default="bytetrack", choices=["bytetrack", "norfair", "ocsort", "botsort"], help="Algoritmo de rastreamento")
    parser.add_argument("--save-video", action="store_true", help="Se ativado, gera o vídeo anotado com o resultado do tracker")
    parser.add_argument("--device", type=str, default="cuda:0", help="Dispositivo PyTorch (ex: cuda:0)")
    parser.add_argument("--limpeza", "-limpeza", type=str2bool, nargs="?", const=True, default=False, help="Se True, ativa a limpeza pós-detecção (área, proporção, bordas, confiança). Padrão: False.")
    parser.add_argument("--area-entrada", type=str, default=None, help="Coordenadas da área de entrada da colmeia no formato 'x1,y1,x2,y2' (baseadas na resolução original 1280x720).")
    parser.add_argument("--roi", type=str, default=None, help="Ponto de origem para recorte 720x720 no formato 'x0,y0'. Se fornecido, avalia e salva vídeo recortado em 720x720.")
    parser.add_argument("--min-deslocamento", type=float, default=30.0, help="Deslocamento mínimo em pixels para considerar trajetória válida no método euclidiano. Padrão: 30.0.")
    parser.add_argument("--metodo-estatico", type=str, default="euclidiano", choices=["euclidiano", "odometria", "dispersao"], help="Método de filtragem de ruído/estático de abelhas: 'euclidiano' (ponta a ponta), 'odometria' (índice de retidão) ou 'dispersao' (raio de dispersão RMS). Padrão: euclidiano.")
    parser.add_argument("--min-retidao", type=float, default=0.25, help="Índice de retidão mínimo (0.0 a 1.0) para método 'odometria'. Padrão: 0.25.")
    parser.add_argument("--min-raio-dispersao", type=float, default=15.0, help="Raio de dispersão RMS mínimo em pixels para método 'dispersao'. Padrão: 15.0.")
    parser.add_argument("--comparar-metodos", action="store_true", default=False, help="Executa e gera tabela comparativa consolidada das 3 técnicas de filtragem estática.")
    parser.add_argument("--diretorio-exato", action="store_true", default=False, help="Salva diretamente no --output-dir sem criar subpasta adicional de timestamp.")
    args = parser.parse_args()
    if not args.bateria_yaml and not (args.model_path and args.tracker_config and args.test_dir):
        parser.error("É necessário fornecer (--model-path, --tracker-config, --test-dir) OU --bateria-yaml.")
    return args

