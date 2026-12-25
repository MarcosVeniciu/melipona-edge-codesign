from dataclasses import dataclass
from typing import List, Optional
import argparse
import os
from src.prepara_dataset.prepara_dataset import preparar_dataset
from src.utils.path_utils import resolver_caminho

DEFAULT_CONF_THRESHOLD = 0.001
DEFAULT_DATASET_CONFIG_PATH = os.path.join("Datasets", "em_treino", "data.yaml")

@dataclass
class BoundingBox:
    x_center: float
    y_center: float
    width: float
    height: float

@dataclass
class BoxDTO:
    class_id: int
    box: BoundingBox
    confidence: Optional[float] = None

@dataclass
class AuditoriaRow:
    id_objeto: str
    nome_imagem: str
    classe_alvo: int
    classe_predita: int
    confianca: Optional[float]
    coord_x_centro: float
    coord_y_centro: float
    coord_w: float
    coord_h: float
    iou_maximo: float
    classificacao_erro: str
    qtd_reais_imagem: int
    teve_multiplas_previsoes: bool
    nms_menor_area: Optional[float] = None
    nms_maior_area: Optional[float] = None
    nms_media_area: Optional[float] = None
    nms_std_area: Optional[float] = None

def calcular_iou(box1: BoundingBox, box2: BoundingBox) -> float:
    """Calcula a Intersection over Union (IoU) entre duas caixas.

    Adere ao Single Responsibility Principle (SRP) ao focar exclusivamente no
    cálculo matemático de sobreposição de duas caixas delimitadoras.

    Args:
        box1: Primeira caixa delimitadora.
        box2: Segunda caixa delimitadora.

    Returns:
        Um valor float no intervalo [0.0, 1.0] correspondente ao IoU.

    Raises:
        ValueError: Se a largura ou altura de qualquer uma das caixas for menor ou igual a zero.

    Domain Context:
        Utilizado para pareamento e categorização científica de previsões vs reais.
        Ref: Obsidian note [[meliponatracking_2026-07-02_post-training-inference-scope]]
    """
    if box1.width <= 0 or box1.height <= 0 or box2.width <= 0 or box2.height <= 0:
        return 0.0

    # Converte x_centro, y_centro, w, h para as coordenadas dos cantos (xmin, ymin, xmax, ymax)
    x1_1 = box1.x_center - box1.width / 2.0
    x2_1 = box1.x_center + box1.width / 2.0
    y1_1 = box1.y_center - box1.height / 2.0
    y2_1 = box1.y_center + box1.height / 2.0

    x1_2 = box2.x_center - box2.width / 2.0
    x2_2 = box2.x_center + box2.width / 2.0
    y1_2 = box2.y_center - box2.height / 2.0
    y2_2 = box2.y_center + box2.height / 2.0

    # Calcula interseção
    x_inter1 = max(x1_1, x1_2)
    y_inter1 = max(y1_1, y1_2)
    x_inter2 = min(x2_1, x2_2)
    y_inter2 = min(y2_1, y2_2)

    inter_w = max(0.0, x_inter2 - x_inter1)
    inter_h = max(0.0, y_inter2 - y_inter1)
    intersection = inter_w * inter_h

    # Calcula união
    area1 = box1.width * box1.height
    area2 = box2.width * box2.height
    union = area1 + area2 - intersection

    return intersection / union if union > 0.0 else 0.0

def aplicar_nms(predictions: List[BoxDTO], iou_threshold: float = 0.5) -> List[tuple[BoxDTO, List[BoxDTO]]]:
    """Aplica Non-Maximum Suppression para remover caixas sobrepostas duplicadas.
    
    Retorna uma lista de tuplas contendo:
    - BoxDTO: A previsão mantida.
    - List[BoxDTO]: Todas as caixas do grupo (incluindo a mantida e as suprimidas).
    """
    if not predictions:
        return []
        
    preds_ordenadas = sorted(predictions, key=lambda x: x.confidence if x.confidence is not None else 0.0, reverse=True)
    
    keep = []
    while preds_ordenadas:
        best_pred = preds_ordenadas.pop(0)
        grouped = [best_pred]
        remaining = []
        for p in preds_ordenadas:
            if best_pred.class_id == p.class_id and calcular_iou(best_pred.box, p.box) > iou_threshold:
                grouped.append(p)
            else:
                remaining.append(p)
                
        keep.append((best_pred, grouped))
        preds_ordenadas = remaining
        
    return keep

def calcular_estatisticas_areas(boxes: List[BoxDTO], img_w: float, img_h: float) -> tuple[float, float, float, float]:
    """Calcula a menor, maior, média e desvio padrão das áreas das caixas em pixels.

    Args:
        boxes: Lista de caixas delimitadoras do grupo NMS.
        img_w: Largura original da imagem em pixels.
        img_h: Altura original da imagem em pixels.

    Returns:
        Uma tupla contendo (menor_area, maior_area, media_area, desvio_padrao).
    """
    if not boxes:
        return 0.0, 0.0, 0.0, 0.0
    
    areas = []
    for b in boxes:
        # Conversão de área normalizada para pixels: (w * img_w) * (h * img_h)
        area_px = b.box.width * b.box.height * img_w * img_h
        areas.append(area_px)
        
    menor = min(areas)
    maior = max(areas)
    media = sum(areas) / len(areas)
    
    if len(areas) > 1:
        # Desvio padrão populacional (ddof=0)
        variancia = sum((x - media) ** 2 for x in areas) / len(areas)
        std = variancia ** 0.5
    else:
        std = 0.0
        
    return menor, maior, media, std

def pareamento_guloso(
    predictions: List[BoxDTO], 
    ground_truths: List[BoxDTO],
    image_name: str,
    img_w: float,
    img_h: float,
    nms_iou_threshold: float = 0.5
) -> List[AuditoriaRow]:
    """Pareia predições e caixas reais de forma única usando maior IoU.

    Implementa a heurística gulosa de correspondência entre predições de um modelo
    de detecção de objetos e as caixas reais de anotação (Ground Truth - GT),
    classificando os erros conforme categorização padrão (TP, FP-Loc, FP-Cls, FP-BG, FN).

    Adere ao Single Responsibility Principle (SRP) ao gerenciar exclusivamente
    a lógica de pareamento e rotulação dos resultados da inferência.

    Args:
        predictions: Lista de predições contendo a classe e a caixa delimitadora.
        ground_truths: Lista de objetos reais de validação.
        image_name: Nome do arquivo da imagem correspondente.
        img_w: Largura original da imagem em pixels.
        img_h: Altura original da imagem em pixels.

    Returns:
        Uma lista de objetos AuditoriaRow contendo o mapeamento de auditoria.

    Domain Context:
        ESSENCIAL para a análise estatística fina (Prediction Dataframe) pós-treino.
        Ref: Obsidian note [[meliponatracking_2026-07-02_post-training-inference-scope]]
    """
    rows: List[AuditoriaRow] = []
    qtd_reais = len(ground_truths)
    
    # Se a imagem é puro background (sem anotações) e o modelo acertou não prevendo nada (True Negative)
    if not predictions and not ground_truths:
        return [AuditoriaRow(
            id_objeto="img_vazia",
            nome_imagem=image_name,
            classe_alvo=-1,
            classe_predita=-1,
            confianca=None,
            coord_x_centro=0.0,
            coord_y_centro=0.0,
            coord_w=0.0,
            coord_h=0.0,
            iou_maximo=0.0,
            classificacao_erro="TN",
            qtd_reais_imagem=0,
            teve_multiplas_previsoes=False,
            nms_menor_area=None,
            nms_maior_area=None,
            nms_media_area=None,
            nms_std_area=None
        )]
    
    # 1. Aplicar NMS
    preds_nms = aplicar_nms(predictions, iou_threshold=nms_iou_threshold)
    
    matched_gts = set()
    objeto_id_counter = 1

    # 2. Parear predições com Ground Truths
    for p, grouped_boxes in preds_nms:
        best_gt_idx = None
        max_iou = 0.0
        
        # Encontra o GT não pareado com maior IoU
        for gt_idx, gt in enumerate(ground_truths):
            if gt_idx in matched_gts:
                continue
            iou = calcular_iou(p.box, gt.box)
            if iou > max_iou:
                max_iou = iou
                best_gt_idx = gt_idx
                
        # Calcula o IoU máximo com QUALQUER caixa real (para métrica informativa da linha)
        abs_max_iou = 0.0
        for gt in ground_truths:
            iou = calcular_iou(p.box, gt.box)
            if iou > abs_max_iou:
                abs_max_iou = iou

        # Classificação do erro
        classe_alvo = None
        if best_gt_idx is not None and max_iou >= 0.1:
            classe_alvo = ground_truths[best_gt_idx].class_id
            if max_iou >= 0.5:
                if p.class_id == ground_truths[best_gt_idx].class_id:
                    erro_str = "TP"
                else:
                    erro_str = "FP-Cls"
                matched_gts.add(best_gt_idx)
            else:
                erro_str = "FP-Loc"
                matched_gts.add(best_gt_idx)
        else:
            erro_str = "FP-BG"

        # Calcula estatísticas de área para o grupo NMS
        nms_menor, nms_maior, nms_media, nms_std = calcular_estatisticas_areas(
            grouped_boxes, img_w, img_h
        )

        row = AuditoriaRow(
            id_objeto=f"obj_{objeto_id_counter}",
            nome_imagem=image_name,
            classe_alvo=classe_alvo if classe_alvo is not None else -1,
            classe_predita=p.class_id,
            confianca=p.confidence,
            coord_x_centro=p.box.x_center,
            coord_y_centro=p.box.y_center,
            coord_w=p.box.width,
            coord_h=p.box.height,
            iou_maximo=abs_max_iou,
            classificacao_erro=erro_str,
            qtd_reais_imagem=qtd_reais,
            teve_multiplas_previsoes=len(grouped_boxes) > 1,
            nms_menor_area=nms_menor,
            nms_maior_area=nms_maior,
            nms_media_area=nms_media,
            nms_std_area=nms_std
        )
        rows.append(row)
        objeto_id_counter += 1

    # 3. Mapear Falsos Negativos (GTs não pareados)
    for gt_idx, gt in enumerate(ground_truths):
        if gt_idx in matched_gts:
            continue
            
        # Calcula o maior IoU desse GT contra QUALQUER predição filtrada
        max_iou_contra_preds = 0.0
        for p, _ in preds_nms:
            iou = calcular_iou(p.box, gt.box)
            if iou > max_iou_contra_preds:
                max_iou_contra_preds = iou

        row = AuditoriaRow(
            id_objeto=f"obj_{objeto_id_counter}",
            nome_imagem=image_name,
            classe_alvo=gt.class_id,
            classe_predita=-1,
            confianca=1.0,  # Valor fixado para GTs conforme especificação
            coord_x_centro=gt.box.x_center,
            coord_y_centro=gt.box.y_center,
            coord_w=gt.box.width,
            coord_h=gt.box.height,
            iou_maximo=max_iou_contra_preds,
            classificacao_erro="FN",
            qtd_reais_imagem=qtd_reais,
            teve_multiplas_previsoes=False,
            nms_menor_area=None,
            nms_maior_area=None,
            nms_media_area=None,
            nms_std_area=None
        )
        rows.append(row)
        objeto_id_counter += 1

    return rows

def carregar_ground_truth(label_path: str) -> List[BoxDTO]:
    """Carrega as anotações reais no formato YOLO.

    Adere ao Single Responsibility Principle (SRP) ao ter como única função
    o carregamento e parsing de coordenadas de anotações do sistema de arquivos.

    Args:
        label_path: Caminho completo para o arquivo .txt de anotação.

    Returns:
        Uma lista de objetos BoxDTO representando os objetos reais de Ground Truth.

    Domain Context:
        Lê as caixas de verdade de base anotadas na imagem para realizar o cruzamento de IoU.
        Ref: Obsidian note [[meliponatracking_2026-07-02_post-training-inference-scope]]
    """
    import os
    boxes: List[BoxDTO] = []
    
    if not os.path.exists(label_path):
        # Se o arquivo não existir, significa que não há objetos reais anotados nesta imagem
        return boxes
        
    with open(label_path, 'r', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split()
            if not parts:
                continue
            if len(parts) >= 5:
                try:
                    class_id = int(parts[0])
                    x_center = float(parts[1])
                    y_center = float(parts[2])
                    width = float(parts[3])
                    height = float(parts[4])
                    boxes.append(BoxDTO(
                        class_id=class_id,
                        box=BoundingBox(
                            x_center=x_center,
                            y_center=y_center,
                            width=width,
                            height=height
                        ),
                        confidence=None
                    ))
                except ValueError:
                    # Ignora linhas mal formatadas silenciosamente para robustez
                    continue
    return boxes

def resolver_caminhos_dataset(data_yaml_path: str) -> tuple[str, str]:
    """Resolve os caminhos de imagens e anotações a partir do data.yaml.

    Adere ao Single Responsibility Principle (SRP) ao focar estritamente na
    resolução lógica de caminhos físicos do dataset.

    Args:
        data_yaml_path: Caminho completo para o arquivo data.yaml do dataset.

    Returns:
        Uma tupla (caminho_imagens_val, caminho_labels_val).

    Raises:
        FileNotFoundError: Se o arquivo data.yaml não existir.
        ValueError: Se o data.yaml não tiver as chaves obrigatórias de validação.
    """
    import os
    import yaml

    if not os.path.exists(data_yaml_path):
        raise FileNotFoundError(f"Arquivo data.yaml não encontrado em: {data_yaml_path}")
        
    with open(data_yaml_path, 'r', encoding='utf-8') as f:
        data_config = yaml.safe_load(f)

    data_dir = os.path.dirname(os.path.abspath(data_yaml_path))
    base_path = data_config.get('path', data_dir)
    if not os.path.isabs(base_path):
        base_path = os.path.normpath(os.path.join(os.getcwd(), base_path))

    val_images_sub = data_config.get('val') or data_config.get('test')
    if not val_images_sub:
        raise ValueError("O arquivo data.yaml deve conter uma chave 'val' ou 'test' apontando para as imagens de validação.")

    if os.path.isabs(val_images_sub):
        val_images_dir = val_images_sub
    else:
        val_images_dir = os.path.normpath(os.path.join(base_path, val_images_sub))

    # Resolução da pasta de anotações (labels)
    if 'images' in val_images_dir:
        parts = val_images_dir.rsplit('images', 1)
        val_labels_dir = 'labels'.join(parts)
    else:
        parent = os.path.dirname(val_images_dir)
        val_labels_dir = os.path.join(parent, 'labels')

    return val_images_dir, val_labels_dir


def organizar_graficos_validacao(test_dir: str, metricas_dir: str, temp_val_name: str) -> None:
    """Move e organiza os arquivos gerados de validação (gráficos/matrizes).

    Adere ao Single Responsibility Principle (SRP) ao gerenciar exclusivamente
    a transferência e limpeza física dos arquivos de métricas do YOLO.

    Args:
        test_dir: Diretório raiz do teste de inferência.
        metricas_dir: Diretório de destino final das métricas organizadas.
        temp_val_name: Nome do diretório temporário do YOLO val.
    """
    import os
    import shutil

    temp_val_path = os.path.join(test_dir, temp_val_name)
    if os.path.exists(temp_val_path):
        for item in os.listdir(temp_val_path):
            item_path = os.path.join(temp_val_path, item)
            if os.path.isfile(item_path):
                shutil.move(item_path, os.path.join(metricas_dir, item))
            elif os.path.isdir(item_path) and item != "weights":
                shutil.move(item_path, os.path.join(metricas_dir, item))
        try:
            shutil.rmtree(temp_val_path)
        except Exception:
            pass


def salvar_csv_auditoria(csv_out_path: str, all_auditoria_rows: List[AuditoriaRow]) -> None:
    """Grava as linhas de auditoria processadas em um arquivo CSV.

    Adere ao Single Responsibility Principle (SRP) ao encapsular exclusivamente
    a serialização dos resultados para arquivo persistido em disco.

    Args:
        csv_out_path: Caminho de saída do CSV.
        all_auditoria_rows: Lista com os registros a salvar.
    """
    import csv

    with open(csv_out_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            "id_objeto", "nome_imagem", "classe_alvo", 
            "classe_predita", "confianca", "coord_x_centro", "coord_y_centro", 
            "coord_w", "coord_h", "iou_maximo", "classificacao_erro", "qtd_reais_imagem", 
            "teve_multiplas_previsoes", "nms_menor_area", "nms_maior_area", "nms_media_area", "nms_std_area"
        ])
        
        for r in all_auditoria_rows:
            writer.writerow([
                r.id_objeto,
                r.nome_imagem,
                r.classe_alvo,
                r.classe_predita,
                f"{r.confianca:.6f}" if r.confianca is not None else "",
                f"{r.coord_x_centro:.6f}",
                f"{r.coord_y_centro:.6f}",
                f"{r.coord_w:.6f}",
                f"{r.coord_h:.6f}",
                f"{r.iou_maximo:.6f}",
                r.classificacao_erro,
                r.qtd_reais_imagem,
                "Sim" if r.teve_multiplas_previsoes else "Nao",
                f"{r.nms_menor_area:.2f}" if r.nms_menor_area is not None else "",
                f"{r.nms_maior_area:.2f}" if r.nms_maior_area is not None else "",
                f"{r.nms_media_area:.2f}" if r.nms_media_area is not None else "",
                f"{r.nms_std_area:.2f}" if r.nms_std_area is not None else ""
            ])


def salvar_relatorio_markdown(
    test_dir: str,
    metrics,
    total_imagens: int,
    contagem_classes: dict[int, int],
    class_names: dict[int, str]
) -> None:
    """Gera um relatório detalhado em Markdown com as métricas do modelo e estatísticas do dataset.

    Adere ao Single Responsibility Principle (SRP) ao focar unicamente na formatação
    e persistência do relatório Markdown de métricas.

    Args:
        test_dir: Diretório raiz do teste de inferência onde o relatório será salvo.
        metrics: O objeto de métricas retornado por model.val(). Pode ser None.
        total_imagens: Quantidade total de imagens analisadas.
        contagem_classes: Dicionário contendo a contagem de objetos Ground Truth por classe.
        class_names: Dicionário mapeando IDs de classe aos nomes correspondentes do modelo.
    """
    import os

    report_lines = []
    report_lines.append("# Relatório de Métricas e Validação do Modelo")
    report_lines.append(f"\nGerado em: {os.path.basename(test_dir)}\n")

    # 1. Estatísticas do Dataset de Validação
    report_lines.append("## Estatísticas do Dataset de Validação\n")
    report_lines.append(f"- **Total de Imagens:** {total_imagens}")

    report_lines.append("\n### Objetos Anotados (Ground Truth) por Classe\n")
    report_lines.append("| ID da Classe | Nome da Classe | Quantidade de Objetos |")
    report_lines.append("| --- | --- | --- |")

    total_objetos = 0
    todas_classes = sorted(list(set(list(class_names.keys()) + list(contagem_classes.keys()))))
    for class_id in todas_classes:
        nome = class_names.get(class_id, f"Classe {class_id}")
        qtd = contagem_classes.get(class_id, 0)
        total_objetos += qtd
        report_lines.append(f"| {class_id} | {nome} | {qtd} |")

    report_lines.append(f"| **Total** | **Geral** | **{total_objetos}** |")
    report_lines.append("\n")

    # 2. Métricas Gerais
    report_lines.append("## Métricas Gerais do Modelo\n")
    if metrics is not None and hasattr(metrics, 'results_dict') and metrics.results_dict:
        rd = metrics.results_dict
        prec = rd.get('metrics/precision(B)', rd.get('metrics/precision', 0.0))
        rec = rd.get('metrics/recall(B)', rd.get('metrics/recall', 0.0))
        map50 = rd.get('metrics/mAP50(B)', rd.get('metrics/mAP50', 0.0))
        map95 = rd.get('metrics/mAP50-95(B)', rd.get('metrics/mAP50-95', 0.0))

        report_lines.append("| Métrica | Valor |")
        report_lines.append("| --- | --- |")
        report_lines.append(f"| Precision | {prec:.6f} |")
        report_lines.append(f"| Recall | {rec:.6f} |")
        report_lines.append(f"| mAP50 | {map50:.6f} |")
        report_lines.append(f"| mAP50-95 | {map95:.6f} |")
    else:
        report_lines.append("*Métricas gerais indisponíveis ou falha ao executar model.val().*\n")
    report_lines.append("\n")

    # 3. Métricas por Classe
    report_lines.append("## Métricas por Classe\n")
    if metrics is not None and hasattr(metrics, 'box') and metrics.box:
        box = metrics.box
        p_per_class = getattr(box, 'p', [])
        r_per_class = getattr(box, 'r', [])
        f1_per_class = getattr(box, 'f1', [])
        ap50_per_class = getattr(box, 'ap50', [])
        ap95_per_class = getattr(box, 'ap', [])  # ap é mAP50-95 por classe no YOLO

        report_lines.append("| ID Classe | Nome da Classe | Precision | Recall | F1-Score | AP50 | AP50-95 |")
        report_lines.append("| --- | --- | --- | --- | --- | --- | --- |")

        for idx, class_id in enumerate(sorted(class_names.keys())):
            nome = class_names[class_id]
            p_val = p_per_class[idx] if idx < len(p_per_class) else 0.0
            r_val = r_per_class[idx] if idx < len(r_per_class) else 0.0
            f1_val = f1_per_class[idx] if idx < len(f1_per_class) else 0.0
            ap50_val = ap50_per_class[idx] if idx < len(ap50_per_class) else 0.0
            ap95_val = ap95_per_class[idx] if idx < len(ap95_per_class) else 0.0

            report_lines.append(f"| {class_id} | {nome} | {p_val:.6f} | {r_val:.6f} | {f1_val:.6f} | {ap50_val:.6f} | {ap95_val:.6f} |")
    else:
        report_lines.append("*Métricas por classe indisponíveis ou falha ao executar model.val().*\n")
    report_lines.append("\n")

    # 4. Matriz de Confusão (Tabela de Dados)
    report_lines.append("## Matriz de Confusão (Frequências Absolutas)\n")
    if metrics is not None and hasattr(metrics, 'confusion_matrix') and metrics.confusion_matrix is not None:
        try:
            matrix = metrics.confusion_matrix.matrix
            class_ids = sorted(list(class_names.keys()))
            names_list = [class_names[cid] for cid in class_ids]
            
            # Construir cabeçalhos da tabela
            headers = ["Real \\ Predito"] + names_list + ["background"]
            report_lines.append("| " + " | ".join(headers) + " |")
            report_lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
            
            # Linhas da matriz (classes reais)
            for i in range(len(class_ids)):
                row_name = class_names[class_ids[i]]
                row_vals = []
                for j in range(len(class_ids)):
                    row_vals.append(str(int(matrix[i, j])))
                # Coluna background (Falsos Negativos)
                row_vals.append(str(int(matrix[i, len(class_ids)])))
                report_lines.append(f"| **{row_name}** | " + " | ".join(row_vals) + " |")
                
            # Linha background (Falsos Positivos)
            bg_row_vals = []
            for j in range(len(class_ids)):
                bg_row_vals.append(str(int(matrix[len(class_ids), j])))
            bg_row_vals.append("0") # background vs background não aplicável
            report_lines.append("| **background** | " + " | ".join(bg_row_vals) + " |")
        except Exception as e:
            report_lines.append(f"*Erro ao processar dados da matriz de confusão: {e}*\n")
    else:
        report_lines.append("*Dados da Matriz de Confusão indisponíveis.*\n")
    report_lines.append("\n")

    # 5. Gráficos de Validação (Movidos para o final)
    report_lines.append("## Gráficos de Validação (Anexos)\n")
    report_lines.append("Abaixo estão os gráficos gerados pelo processo de validação nativo do YOLO:\n")

    report_lines.append("### Matrizes de Confusão\n")
    report_lines.append("![Confusion Matrix](metricas/confusion_matrix.png)\n")
    report_lines.append("![Confusion Matrix Normalized](metricas/confusion_matrix_normalized.png)\n")

    # Detectar dinamicamente os nomes dos arquivos das curvas
    f1_curve_name = "BoxF1_curve.png" if os.path.exists(os.path.join(test_dir, "metricas", "BoxF1_curve.png")) else "F1_curve.png"
    pr_curve_name = "BoxPR_curve.png" if os.path.exists(os.path.join(test_dir, "metricas", "BoxPR_curve.png")) else "PR_curve.png"
    p_curve_name = "BoxP_curve.png" if os.path.exists(os.path.join(test_dir, "metricas", "BoxP_curve.png")) else "P_curve.png"
    r_curve_name = "BoxR_curve.png" if os.path.exists(os.path.join(test_dir, "metricas", "BoxR_curve.png")) else "R_curve.png"

    report_lines.append("### Curvas de Métricas\n")
    report_lines.append(f"- **Curva F1-Recall:**\n  ![F1 Curve](metricas/{f1_curve_name})\n")
    report_lines.append(f"- **Curva Precision-Recall:**\n  ![PR Curve](metricas/{pr_curve_name})\n")
    report_lines.append(f"- **Curva Precision-Confidence:**\n  ![Precision Curve](metricas/{p_curve_name})\n")
    report_lines.append(f"- **Curva Recall-Confidence:**\n  ![Recall Curve](metricas/{r_curve_name})\n\n")

    # Histórico de Treinamento
    curvas_treino_path = os.path.join(test_dir, "metricas", "curvas_treinamento.png")
    if os.path.exists(curvas_treino_path):
        report_lines.append("### Histórico de Treinamento e Validação\n")
        report_lines.append("![Curvas de Treinamento](metricas/curvas_treinamento.png)\n")

    report_path = os.path.join(test_dir, "relatorio_metricas.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    print(f"[Sucesso] Relatório Markdown gerado em: {report_path}")


def salvar_relatorio_pdf(
    test_dir: str,
    metrics,
    total_imagens: int,
    contagem_classes: dict[int, int],
    class_names: dict[int, str]
) -> None:
    """Gera um relatório formatado em PDF contendo métricas do modelo, dados e gráficos.

    Adere ao Single Responsibility Principle (SRP) ao focar unicamente na formatação
    e persistência do relatório PDF de métricas e gráficos.

    Args:
        test_dir: Diretório raiz do teste de inferência onde o PDF será salvo.
        metrics: O objeto de métricas retornado por model.val(). Pode ser None.
        total_imagens: Quantidade total de imagens analisadas.
        contagem_classes: Dicionário contendo a contagem de objetos Ground Truth por classe.
        class_names: Dicionário mapeando IDs de classe aos nomes correspondentes.
    """
    from fpdf import FPDF
    import os

    class PDFReport(FPDF):
        def header(self):
            self.set_font("helvetica", "B", 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 10, "Relatorio de Metricas e Validacao - Melipona Tracking", border=0, align="R")
            self.ln(12)

        def footer(self):
            self.set_y(-15)
            self.set_font("helvetica", "I", 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 10, f"Pagina {self.page_no()}/{{nb}}", align="C")

    pdf = PDFReport()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.alias_nb_pages()
    pdf.add_page()

    # Título Principal
    pdf.set_font("helvetica", "B", 18)
    pdf.set_text_color(33, 33, 33)
    pdf.cell(0, 10, "Relatorio de Metricas e Validacao do Modelo", ln=True, align="L")
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, f"Gerado em: {os.path.basename(test_dir)}", ln=True)
    pdf.ln(5)

    # Linha divisória
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    # 1. Estatísticas do Dataset
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "1. Estatisticas do Dataset de Validacao", ln=True)
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(33, 33, 33)
    pdf.cell(0, 6, f"Total de Imagens Processadas: {total_imagens}", ln=True)
    pdf.ln(3)

    # Tabela de contagem de objetos
    pdf.set_font("helvetica", "B", 9)
    # Cabeçalho da tabela
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(30, 7, "ID Classe", border=1, align="C", fill=True)
    pdf.cell(80, 7, "Nome da Classe", border=1, align="L", fill=True)
    pdf.cell(50, 7, "Quantidade de Objetos (GT)", border=1, align="R", fill=True)
    pdf.ln()

    pdf.set_font("helvetica", "", 9)
    total_objetos = 0
    todas_classes = sorted(list(set(list(class_names.keys()) + list(contagem_classes.keys()))))
    for class_id in todas_classes:
        nome = class_names.get(class_id, f"Classe {class_id}")
        qtd = contagem_classes.get(class_id, 0)
        total_objetos += qtd
        pdf.cell(30, 6, str(class_id), border=1, align="C")
        pdf.cell(80, 6, nome, border=1, align="L")
        pdf.cell(50, 6, str(qtd), border=1, align="R")
        pdf.ln()

    # Linha totalizador
    pdf.set_font("helvetica", "B", 9)
    pdf.cell(30, 6, "Total", border=1, align="C", fill=True)
    pdf.cell(80, 6, "Geral", border=1, align="L", fill=True)
    pdf.cell(50, 6, str(total_objetos), border=1, align="R", fill=True)
    pdf.ln(10)

    # 2. Métricas Gerais
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "2. Metricas Gerais do Modelo", ln=True)
    pdf.set_font("helvetica", "", 10)
    
    if metrics is not None and hasattr(metrics, 'results_dict') and metrics.results_dict:
        rd = metrics.results_dict
        prec = rd.get('metrics/precision(B)', rd.get('metrics/precision', 0.0))
        rec = rd.get('metrics/recall(B)', rd.get('metrics/recall', 0.0))
        map50 = rd.get('metrics/mAP50(B)', rd.get('metrics/mAP50', 0.0))
        map95 = rd.get('metrics/mAP50-95(B)', rd.get('metrics/mAP50-95', 0.0))

        pdf.set_font("helvetica", "B", 9)
        pdf.cell(80, 7, "Metrica", border=1, fill=True)
        pdf.cell(50, 7, "Valor", border=1, align="R", fill=True)
        pdf.ln()
        
        pdf.set_font("helvetica", "", 9)
        metricas_lista = [
            ("Precision", prec),
            ("Recall", rec),
            ("mAP50", map50),
            ("mAP50-95", map95)
        ]
        for metrica_nome, val in metricas_lista:
            pdf.cell(80, 6, metrica_nome, border=1)
            pdf.cell(50, 6, f"{val:.6f}", border=1, align="R")
            pdf.ln()
    else:
        pdf.cell(0, 6, "Metricas gerais indisponiveis ou falha ao executar model.val().", ln=True)
    pdf.ln(10)

    # 3. Métricas por Classe
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "3. Metricas por Classe", ln=True)

    if metrics is not None and hasattr(metrics, 'box') and metrics.box:
        box = metrics.box
        p_per_class = getattr(box, 'p', [])
        r_per_class = getattr(box, 'r', [])
        f1_per_class = getattr(box, 'f1', [])
        ap50_per_class = getattr(box, 'ap50', [])
        ap95_per_class = getattr(box, 'ap', [])

        pdf.set_font("helvetica", "B", 8)
        pdf.cell(20, 7, "ID Classe", border=1, align="C", fill=True)
        pdf.cell(40, 7, "Nome Classe", border=1, align="L", fill=True)
        pdf.cell(24, 7, "Precision", border=1, align="R", fill=True)
        pdf.cell(24, 7, "Recall", border=1, align="R", fill=True)
        pdf.cell(24, 7, "F1-Score", border=1, align="R", fill=True)
        pdf.cell(24, 7, "AP50", border=1, align="R", fill=True)
        pdf.cell(24, 7, "AP50-95", border=1, align="R", fill=True)
        pdf.ln()

        pdf.set_font("helvetica", "", 8)
        for idx, class_id in enumerate(sorted(class_names.keys())):
            nome = class_names[class_id]
            p_val = p_per_class[idx] if idx < len(p_per_class) else 0.0
            r_val = r_per_class[idx] if idx < len(r_per_class) else 0.0
            f1_val = f1_per_class[idx] if idx < len(f1_per_class) else 0.0
            ap50_val = ap50_per_class[idx] if idx < len(ap50_per_class) else 0.0
            ap95_val = ap95_per_class[idx] if idx < len(ap95_per_class) else 0.0

            pdf.cell(20, 6, str(class_id), border=1, align="C")
            pdf.cell(40, 6, nome, border=1, align="L")
            pdf.cell(24, 6, f"{p_val:.5f}", border=1, align="R")
            pdf.cell(24, 6, f"{r_val:.5f}", border=1, align="R")
            pdf.cell(24, 6, f"{f1_val:.5f}", border=1, align="R")
            pdf.cell(24, 6, f"{ap50_val:.5f}", border=1, align="R")
            pdf.cell(24, 6, f"{ap95_val:.5f}", border=1, align="R")
            pdf.ln()
    else:
        pdf.set_font("helvetica", "", 10)
        pdf.cell(0, 6, "Metricas por classe indisponiveis.", ln=True)
    pdf.ln(10)

    # 4. Matriz de Confusão (Tabela)
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "4. Matriz de Confusao (Frequencias Absolutas)", ln=True)

    if metrics is not None and hasattr(metrics, 'confusion_matrix') and metrics.confusion_matrix is not None:
        try:
            matrix = metrics.confusion_matrix.matrix
            class_ids = sorted(list(class_names.keys()))
            names_list = [class_names[cid] for cid in class_ids]
            
            headers = ["Real \\ Predito"] + names_list + ["background"]
            col_width = 160 / len(headers)
            
            pdf.set_font("helvetica", "B", 8)
            pdf.cell(col_width + 10, 7, headers[0], border=1, align="C", fill=True)
            for header in headers[1:]:
                pdf.cell(col_width, 7, header, border=1, align="C", fill=True)
            pdf.ln()
            
            pdf.set_font("helvetica", "", 8)
            # Linhas reais
            for i in range(len(class_ids)):
                pdf.set_font("helvetica", "B", 8)
                pdf.cell(col_width + 10, 6, class_names[class_ids[i]], border=1, align="L")
                pdf.set_font("helvetica", "", 8)
                for j in range(len(class_ids)):
                    pdf.cell(col_width, 6, str(int(matrix[i, j])), border=1, align="C")
                pdf.cell(col_width, 6, str(int(matrix[i, len(class_ids)])), border=1, align="C")
                pdf.ln()
                
            # Linha background
            pdf.set_font("helvetica", "B", 8)
            pdf.cell(col_width + 10, 6, "background", border=1, align="L")
            pdf.set_font("helvetica", "", 8)
            for j in range(len(class_ids)):
                pdf.cell(col_width, 6, str(int(matrix[len(class_ids), j])), border=1, align="C")
            pdf.cell(col_width, 6, "0", border=1, align="C")
            pdf.ln()
        except Exception as e:
            pdf.set_font("helvetica", "", 10)
            pdf.cell(0, 6, f"Erro ao processar dados da matriz de confusao: {e}", ln=True)
    else:
        pdf.set_font("helvetica", "", 10)
        pdf.cell(0, 6, "Dados da Matriz de Confusao indisponiveis.", ln=True)

    # 5. Gráficos de Validação (Em novas páginas)
    pdf.add_page()
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "5. Graficos de Validacao - Matrizes de Confusao", ln=True)
    pdf.ln(5)

    cf_path = os.path.join(test_dir, "metricas", "confusion_matrix.png")
    cf_norm_path = os.path.join(test_dir, "metricas", "confusion_matrix_normalized.png")

    y_start = pdf.get_y()
    if os.path.exists(cf_path):
        pdf.image(cf_path, x=10, y=y_start, w=90)
    if os.path.exists(cf_norm_path):
        pdf.image(cf_norm_path, x=105, y=y_start, w=90)
    
    # Avança página para as Curvas
    pdf.add_page()
    pdf.set_font("helvetica", "B", 13)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 10, "6. Graficos de Validacao - Curvas de Metricas", ln=True)
    pdf.ln(5)

    f1_curve_name = "BoxF1_curve.png" if os.path.exists(os.path.join(test_dir, "metricas", "BoxF1_curve.png")) else "F1_curve.png"
    pr_curve_name = "BoxPR_curve.png" if os.path.exists(os.path.join(test_dir, "metricas", "BoxPR_curve.png")) else "PR_curve.png"
    p_curve_name = "BoxP_curve.png" if os.path.exists(os.path.join(test_dir, "metricas", "BoxP_curve.png")) else "P_curve.png"
    r_curve_name = "BoxR_curve.png" if os.path.exists(os.path.join(test_dir, "metricas", "BoxR_curve.png")) else "R_curve.png"

    f1_path = os.path.join(test_dir, "metricas", f1_curve_name)
    pr_path = os.path.join(test_dir, "metricas", pr_curve_name)
    p_path = os.path.join(test_dir, "metricas", p_curve_name)
    r_path = os.path.join(test_dir, "metricas", r_curve_name)

    y_start_grid = pdf.get_y()
    if os.path.exists(f1_path):
        pdf.image(f1_path, x=10, y=y_start_grid, w=90)
    if os.path.exists(pr_path):
        pdf.image(pr_path, x=105, y=y_start_grid, w=90)
        
    y_start_grid_2 = y_start_grid + 80
    if os.path.exists(p_path):
        pdf.image(p_path, x=10, y=y_start_grid_2, w=90)
    if os.path.exists(r_path):
        pdf.image(r_path, x=105, y=y_start_grid_2, w=90)

    # Histórico de Treinamento
    curvas_treino_path = os.path.join(test_dir, "metricas", "curvas_treinamento.png")
    if os.path.exists(curvas_treino_path):
        pdf.add_page()
        pdf.set_font("helvetica", "B", 13)
        pdf.set_text_color(0, 51, 102)
        pdf.cell(0, 10, "7. Historico de Treinamento (Curvas)", ln=True)
        pdf.ln(5)
        pdf.image(curvas_treino_path, x=45, y=pdf.get_y(), w=120)

    pdf_out_path = os.path.join(test_dir, "relatorio_metricas.pdf")
    pdf.output(pdf_out_path)
    print(f"[Sucesso] Relatorio PDF gerado em: {pdf_out_path}")


def run_inference_pipeline(
    weights_path: str,
    data_yaml_path: str,
    conf_threshold: float = 0.001,
    device = 0,
    model_class = None
) -> None:
    """Orquestra a inferência, avaliação e geração da auditoria em CSV.

    Adere ao Single Responsibility Principle (SRP) ao focar na orquestração dos subprocessos,
    delegando resoluções de caminho, organização de arquivos e escritas de CSV a funções auxiliares.

    Args:
        weights_path: Caminho completo para os pesos do modelo (.pt).
        data_yaml_path: Caminho completo para o arquivo data.yaml do dataset.
        conf_threshold: Limiar mínimo de confiança das detecções (padrão: 0.001).
        device: Índice da GPU (int) ou string ("cpu").
        model_class: Classe do modelo injetável (RTDETR ou YOLO). Se None, autodetecta.

    Domain Context:
        Interface principal acionada pós-treinamento para auditoria estatística.
        Ref: Obsidian note [[meliponatracking_2026-07-02_post-training-inference-scope]]
    """
    import os
    import glob
    from datetime import datetime
    from ultralytics import YOLO, RTDETR
    from tqdm import tqdm

    # 1. Resolve os caminhos das imagens e anotações utilizando a função auxiliar
    val_images_dir, val_labels_dir = resolver_caminhos_dataset(data_yaml_path)

    # 2. Determina e cria diretório estruturado por timestamp
    weights_abs = os.path.abspath(weights_path)
    parent_dir = os.path.dirname(weights_abs)
    model_dir = os.path.dirname(parent_dir) if os.path.basename(parent_dir) == 'weights' else parent_dir

    timestamp = datetime.now().strftime("%Y-%m-%d-%H-%M")
    test_dir = os.path.join(model_dir, f"teste_inferencia_{timestamp}")
    metricas_dir = os.path.join(test_dir, "metricas")
    os.makedirs(metricas_dir, exist_ok=True)

    print(f"\n[Inferência] Iniciando auditoria para o modelo: {os.path.basename(model_dir)}")
    print(f"[Inferência] Pasta de saída: {test_dir}")

    # 3. Carrega o modelo (YOLO ou RT-DETR)
    if model_class is not None:
        model = model_class(weights_path)
    elif "rtdetr" in weights_path.lower():
        model = RTDETR(weights_path)
    else:
        # Verifica se args.yaml no diretório do modelo aponta para modelo RT-DETR
        eh_rtdetr = False
        args_yaml_path = os.path.join(model_dir, "args.yaml")
        if os.path.exists(args_yaml_path):
            try:
                import yaml
                with open(args_yaml_path, "r") as f:
                    args_data = yaml.safe_load(f)
                if isinstance(args_data, dict) and "rtdetr" in str(args_data.get("model", "")).lower():
                    eh_rtdetr = True
            except Exception:
                pass
        model = RTDETR(weights_path) if eh_rtdetr else YOLO(weights_path)

    # 4. Executa model.val() para gerar gráficos e métricas nativas
    print("[Inferência] Executando model.val() para gerar gráficos e matriz de confusão...")
    temp_val_name = "temp_val"
    val_metrics = None
    try:
        val_metrics = model.val(
            data=data_yaml_path,
            plots=True,
            device=device,
            project=test_dir,
            name=temp_val_name,
            exist_ok=True
        )
        # Delega organização de arquivos pós-validação para a função auxiliar
        organizar_graficos_validacao(test_dir, metricas_dir, temp_val_name)
    except RuntimeError as re:
        print(f"[Aviso] Erro de execução (CUDA/OpenCV) ao rodar model.val(): {re}")
    except Exception as e:
        print(f"[Aviso] Falha genérica ao rodar ou organizar model.val(): {e}")

    # 5. Executa inferência em lote
    img_extensions = ["*.jpg", "*.jpeg", "*.png", "*.JPG", "*.JPEG", "*.PNG"]
    image_paths = []
    for ext in img_extensions:
        image_paths.extend(glob.glob(os.path.join(val_images_dir, ext)))
    image_paths = sorted(list(set(image_paths)))

    if not image_paths:
        raise FileNotFoundError(f"Nenhuma imagem encontrada em {val_images_dir}")

    print(f"[Inferência] Rodando previsões com conf={conf_threshold} em {len(image_paths)} imagens (1 por vez para economizar RAM)...")

    # 6. Mapeia e pareia previsões com Ground Truth
    all_auditoria_rows = []
    contagem_classes = {}
    for img_path_single in tqdm(image_paths, desc="Progresso da Inferência"):
        results = model.predict(
            source=img_path_single,
            conf=conf_threshold,
            device=device,
            verbose=False,
            stream=False
        )
        result = results[0]

        img_path = result.path
        img_name = os.path.basename(img_path)
        
        # Obter dimensões originais da imagem em pixels
        img_h, img_w = result.orig_shape
        
        predictions_dto = []
        if result.boxes is not None:
            boxes_xywhn = result.boxes.xywhn.cpu().numpy()
            cls = result.boxes.cls.cpu().numpy()
            conf = result.boxes.conf.cpu().numpy()
            
            for i in range(len(boxes_xywhn)):
                coords = boxes_xywhn[i]
                predictions_dto.append(BoxDTO(
                    class_id=int(cls[i]),
                    box=BoundingBox(
                        x_center=float(coords[0]),
                        y_center=float(coords[1]),
                        width=float(coords[2]),
                        height=float(coords[3])
                    ),
                    confidence=float(conf[i])
                ))

        label_name = os.path.splitext(img_name)[0] + ".txt"
        label_path = os.path.join(val_labels_dir, label_name)
        gts_dto = carregar_ground_truth(label_path)

        # Contabiliza objetos por classe no ground truth
        for gt in gts_dto:
            contagem_classes[gt.class_id] = contagem_classes.get(gt.class_id, 0) + 1

        img_rows = pareamento_guloso(predictions_dto, gts_dto, img_name, img_w, img_h)
        all_auditoria_rows.extend(img_rows)

    # 7. Salva o CSV final chamando a função de persistência
    csv_out_path = os.path.join(test_dir, "auditoria_previsoes.csv")
    salvar_csv_auditoria(csv_out_path, all_auditoria_rows)

    # 7.5. Gera as curvas de treinamento histórico se o arquivo results.csv estiver disponível
    from src.inferencia.plotar_historico import plotar_curvas_treino
    results_csv_orig = os.path.join(model_dir, "metrics", "results.csv")
    if not os.path.exists(results_csv_orig):
        results_csv_orig = os.path.join(model_dir, "results.csv")
        
    if os.path.exists(results_csv_orig):
        print(f"[Inferência] Encontrado results.csv em: {results_csv_orig}. Gerando curvas de treinamento...")
        try:
            plotar_curvas_treino(results_csv_orig, metricas_dir)
        except Exception as e:
            print(f"[Aviso] Falha ao plotar curvas de treinamento histórico: {e}")

    # 8. Salva o relatório Markdown de métricas e estatísticas
    salvar_relatorio_markdown(
        test_dir=test_dir,
        metrics=val_metrics,
        total_imagens=len(image_paths),
        contagem_classes=contagem_classes,
        class_names=model.names
    )

    # 9. Salva o relatório PDF formatado
    salvar_relatorio_pdf(
        test_dir=test_dir,
        metrics=val_metrics,
        total_imagens=len(image_paths),
        contagem_classes=contagem_classes,
        class_names=model.names
    )

    print(f"[Sucesso] Auditoria finalizada. CSV gerado em: {csv_out_path}")


def parse_args(args_list: Optional[List[str]] = None) -> argparse.Namespace:
    """Faz o parse dos argumentos da linha de comando para a inferência.

    Adere ao Open-Closed Principle (OCP) ao estender as capacidades da CLI
    com opções de download sem modificar o core do parser original.

    Args:
        args_list: Lista opcional de strings (usada primariamente para testes).
            Se None, sys.argv será utilizado.

    Returns:
        Um objeto Namespace com os argumentos validados.

    Domain Context:
        Implementa a porta de entrada descrita no artefato SDD de Opt-in Dataset.
        Ref: Obsidian note [[meliponatracking_2026-07-02_opt-in-dataset-inference-artefatos]]
    """
    parser = argparse.ArgumentParser(description="Auditoria e Inferência Pós-Treino de Modelos YOLO.")
    parser.add_argument("--weights", type=str, required=True, help="Caminho do arquivo de pesos (.pt)")
    parser.add_argument(
        "--data", 
        type=str, 
        required=False, 
        default=DEFAULT_DATASET_CONFIG_PATH,
        help=f"Caminho do arquivo de configuração (padrão: {DEFAULT_DATASET_CONFIG_PATH})"
    )
    parser.add_argument(
        "--download-dataset", 
        type=str, 
        required=False, 
        help="Nome do dataset para forçar download antes da inferência (ex: dataset_v9)"
    )
    parser.add_argument(
        "--conf", 
        type=float, 
        default=DEFAULT_CONF_THRESHOLD, 
        help=f"Limiar de confiança para previsões (padrão: {DEFAULT_CONF_THRESHOLD})"
    )
    parser.add_argument("--device", type=str, default="0", help="Dispositivo para execução (ex: 0, cpu)")
    
    return parser.parse_args(args_list)

def main_cli(args_list: Optional[List[str]] = None) -> None:
    """Ponto de entrada do CLI de inferência, orquestrando downloads e pipeline.

    Adere ao Single Responsibility Principle (SRP) no nível de CLI, isolando a resolução
    de entrada (download via YAML) da lógica de negócios pesada de tracking e métricas.

    Args:
        args_list: Argumentos explícitos opcionais para injeção via testes automatizados.

    Domain Context:
        Orquestra a regra de negócio opt-in de carregamento de datasets remotos on-demand.
        Ref: Obsidian note [[meliponatracking_2026-07-02_opt-in-dataset-inference-artefatos]]
    """
    args = parse_args(args_list)
    args.weights = resolver_caminho(args.weights)
    args.data = resolver_caminho(args.data)
    
    # Tratamento Opt-In Download
    if args.download_dataset:
        nome_yaml = args.download_dataset
        if not nome_yaml.endswith(".yaml"):
            nome_yaml = f"{nome_yaml}.yaml"
            
        print(f"[Inferência] Download explícito requisitado. Baixando dataset baseado em {nome_yaml}...")
        preparar_dataset(nome_yaml)
        
        # Sobrescreve silenciosamente a variável 'data' para forçar o path padrão
        args.data = DEFAULT_DATASET_CONFIG_PATH
        print(f"[Inferência] Dataset configurado dinamicamente para: {args.data}")

    try:
        dev = int(args.device)
    except ValueError:
        dev = args.device
        
    run_inference_pipeline(
        weights_path=args.weights,
        data_yaml_path=args.data,
        conf_threshold=args.conf,
        device=dev
    )

if __name__ == "__main__":
    main_cli()
