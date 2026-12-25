import os
import cv2
import numpy as np
import torchvision
import torch

from tqdm import tqdm

try:
    from src.utils.video_utils import otimizar_video_mp4
except ImportError:
    try:
        from utils.video_utils import otimizar_video_mp4
    except ImportError:
        otimizar_video_mp4 = lambda p: False

# Importação resiliente dos Trackers BoxMOT
try:
    from boxmot import BYTETracker as ByteTrack
except Exception:
    try:
        from boxmot.trackers.bbox.bytetrack import ByteTrack
    except Exception:
        try:
            from boxmot import ByteTrack
        except Exception:
            try:
                from boxmot.trackers.bytetrack.bytetrack import BYTETracker as ByteTrack
            except Exception:
                try:
                    from boxmot.trackers.bytetrack.bytetrack import ByteTrack
                except Exception:
                    try:
                        from boxmot.trackers.bystrack.bystrack import BysTrack as ByteTrack
                    except Exception:
                        from boxmot.trackers.bbox.bytetrack import BYTETracker as ByteTrack


try:
    from boxmot.trackers.bbox.ocsort import OcSort as OCSORT
except Exception:
    try:
        from boxmot import OCSORT
    except Exception:
        try:
            from boxmot.trackers.ocsort.ocsort import OCSORT
        except Exception:
            OCSORT = None

try:
    from boxmot.trackers.bbox.botsort import BotSort as BoTSORT
except Exception:
    try:
        from boxmot import BoTSORT
    except Exception:
        try:
            from boxmot.trackers.botsort.botsort import BoTSORT
        except Exception:
            BoTSORT = None


def instanciar_tracker(tracker_name: str, fps_video: float, params: dict):
    tracker_name = tracker_name.lower()
    if tracker_name == "bytetrack":
        try:
            tracker = ByteTrack(
                track_thresh=params.get("byte_track_thresh", 0.4),
                match_thresh=params.get("byte_match_thresh", 0.8),
                track_buffer=int(params.get("track_buffer", 120)),
                frame_rate=fps_video,
            )
        except Exception:
            tracker = ByteTrack()
        if hasattr(tracker, "det_thresh") and "byte_track_thresh" in params:
            tracker.det_thresh = params["byte_track_thresh"] + 0.10
        if hasattr(tracker, "low_thresh") and "min_conf_pre_tracking" in params:
            tracker.low_thresh = params["min_conf_pre_tracking"]
        return tracker

    elif tracker_name == "norfair":
        try:
            from norfair import Tracker
        except ImportError:
            raise ImportError("O pacote 'norfair' não está instalado. Instale usando: pip install norfair")
        return Tracker(
            distance_function="euclidean",
            distance_threshold=params.get("norfair_distance_threshold", 30.0),
            initialization_delay=1,
            hit_counter_max=int(params.get("norfair_hit_counter_max", 30))
        )

    elif tracker_name == "ocsort":
        if OCSORT is None:
            raise ImportError("OCSORT não está disponível na versão instalada do BoxMOT.")
        return OCSORT(
            det_thresh=params.get("ocsort_det_thresh", 0.4),
            max_age=int(params.get("ocsort_max_age", 30)),
            iou_threshold=params.get("ocsort_iou_threshold", 0.3),
            delta_t=int(params.get("ocsort_delta_t", 3)),
            asso_func=params.get("ocsort_asso_func", "iou"),
            inertia=float(params.get("ocsort_inertia", 0.2)),
            use_byte=bool(params.get("ocsort_use_byte", True)),
        )

    elif tracker_name == "botsort":
        if BoTSORT is None:
            raise ImportError("BoTSORT não está disponível na versão instalada do BoxMOT.")
        # Decisão de Projeto:
        # 1. use_cmc=False: A câmera é fixa na entrada da colmeia, eliminando a necessidade de
        #    Camera Motion Compensation (ECC) e evitando warnings de não-convergência e sobrecarga computacional.
        # 2. with_reid=False: Rastreamento puramente geométrico (IoU + Kalman Filter), sem necessidade de modelo de ReID.
        return BoTSORT(
            track_high_thresh=params.get("botsort_track_high_thresh", 0.4),
            track_buffer=int(params.get("botsort_track_buffer", 30)),
            match_thresh=params.get("botsort_match_thresh", 0.8),
            frame_rate=fps_video,
            use_cmc=False,
            with_reid=False,
            reid_model=None,
        )

    else:
        raise ValueError(f"Tracker desconhecido: {tracker_name}")


def executar_pipeline_limpeza_deteccoes(deteccoes: list, config: dict) -> list:
    """
    Executa a limpeza de detecções brutas por frame com base nas flags em config.
    Por padrão (se usar_limpeza=False), nenhuma filtragem é aplicada.
    """
    if not deteccoes:
        return []
    
    import pandas as pd
    linhas = []
    for d in deteccoes:
        x1, y1, x2, y2 = d["bbox"]
        linhas.append({
            "x": x1,
            "y": y1,
            "w": x2 - x1,
            "h": y2 - y1,
            "conf": d["conf"],
            "class_id": d["class_id"],
            "raw": d
        })
    df = pd.DataFrame(linhas)
    if df.empty:
        return []
    
    if config.get("usar_filtro_confianca", False):
        df = df[df["conf"] >= config.get("min_conf", 0.2)]
    if config.get("usar_filtro_tamanho", False):
        area = df["w"] * df["h"]
        df = df[(area >= config.get("min_area", 350)) & (area <= config.get("max_area", 20000))]
    if config.get("usar_filtro_proporcao", False):
        razao = np.maximum(df["w"] / np.maximum(df["h"], 1e-5), df["h"] / np.maximum(df["w"], 1e-5))
        df = df[razao <= config.get("max_aspect_ratio", 3.5)]
    if config.get("usar_filtro_bordas", False):
        margem = config.get("margem_px", 2)
        vw = config.get("largura_video", 1280)
        vh = config.get("altura_video", 720)
        x1 = df["x"]
        y1 = df["y"]
        x2 = df["x"] + df["w"]
        y2 = df["y"] + df["h"]
        tocando_esq = x1 <= margem
        tocando_dir = x2 >= (vw - margem)
        tocando_topo = y1 <= margem
        tocando_fundo = y2 >= (vh - margem)
        no_canto = (tocando_esq & tocando_topo) | (tocando_esq & tocando_fundo) | (tocando_dir & tocando_topo) | (tocando_dir & tocando_fundo)
        fatia_fina = (df["w"] < (margem * 4)) | (df["h"] < (margem * 4))
        frag_borda = (tocando_esq | tocando_dir | tocando_topo | tocando_fundo) & fatia_fina
        df = df[~frag_borda & ~no_canto]

    return df["raw"].tolist()


def executar_tracking_frame_a_frame(
    deteccoes_por_frame: dict,
    tracker_name: str,
    tracker_config: dict,
    video_w: int,
    video_h: int,
    fps_video: float = 30.0,
    usar_limpeza: bool = False,
) -> dict:
    tracker = instanciar_tracker(tracker_name, fps_video, tracker_config)
    resultados_dict = {}
    frame_dummy = np.zeros((int(video_h), int(video_w), 3), dtype=np.uint8)

    config_limp = {
        "usar_filtro_confianca": usar_limpeza,
        "min_conf": tracker_config.get("min_conf_pre_tracking", 0.2),
        "usar_filtro_tamanho": usar_limpeza,
        "min_area": 350,
        "max_area": 20000,
        "usar_filtro_proporcao": usar_limpeza,
        "max_aspect_ratio": 3.5,
        "usar_filtro_bordas": False,
        "largura_video": video_w,
        "altura_video": video_h,
    }

    frames_ordenados = sorted(deteccoes_por_frame.keys())
    for fid in tqdm(frames_ordenados, desc=f"🎯 Tracking ({tracker_name})", unit="frame", leave=False):
        dets_raw = deteccoes_por_frame[fid]
        dets_limpas = executar_pipeline_limpeza_deteccoes(dets_raw, config_limp)
        dets_nms = aplicar_nms_frame(dets_limpas, iou_threshold=0.5)

        if tracker_name.lower() == "norfair":
            from norfair import Detection
            norfair_dets = []
            for d in dets_nms:
                x1, y1, x2, y2 = d["bbox"]
                points = np.array([[x1, y1], [x2, y2]])
                norfair_dets.append(
                    Detection(
                        points=points,
                        scores=np.array([d["conf"], d["conf"]]),
                        data={"cls": int(d["class_id"])},
                    )
                )
            tracks = tracker.update(detections=norfair_dets)
            tracks_frame = []
            for t in tracks:
                bbox = t.estimate
                x1, y1 = bbox[0]
                x2, y2 = bbox[1]
                cls_id = t.last_detection.data["cls"] if t.last_detection else 0
                tracks_frame.append({
                    "bbox": [x1, y1, x2, y2],
                    "track_id": int(t.id),
                    "class_id": int(cls_id),
                    "conf": 1.0,
                })
            resultados_dict[fid] = tracks_frame
        else:  # BoxMOT trackers (bytetrack, ocsort, botsort)
            dets = np.array([
                [d["bbox"][0], d["bbox"][1], d["bbox"][2], d["bbox"][3], d["conf"], d["class_id"]]
                for d in dets_nms
            ])
            if len(dets) == 0:
                dets = np.empty((0, 6))
            tracks = tracker.update(dets, frame_dummy)
            tracks_frame = []
            for t in tracks:
                tracks_frame.append({
                    "bbox": [t[0], t[1], t[2], t[3]],
                    "track_id": int(t[4]),
                    "class_id": int(t[6]),
                    "conf": float(t[5]),
                })
            resultados_dict[fid] = tracks_frame

    return resultados_dict



def aplicar_nms_frame(deteccoes: list, iou_threshold: float = 0.5) -> list:
    """
    Aplica Non-Maximum Suppression (NMS) nas detecções fundidas de um frame.
    """
    if not deteccoes:
        return []

    boxes = torch.tensor([d["bbox"] for d in deteccoes], dtype=torch.float32)
    scores = torch.tensor([d["conf"] for d in deteccoes], dtype=torch.float32)
    cls_ids = torch.tensor([d["class_id"] for d in deteccoes], dtype=torch.int64)

    # NMS por classe
    keep_indices = torchvision.ops.batched_nms(boxes, scores, cls_ids, iou_threshold)
    return [deteccoes[i] for i in keep_indices.numpy()]


def carregar_ground_truth(gt_path: str) -> dict:
    """
    Carrega arquivo de Ground Truth no padrão MOT (frame_id, identity_id, bb_left, bb_top, bb_width, bb_height, ...).
    Retorna um dicionário indexado por frame_id.
    """
    gt_por_frame = {}
    if not os.path.exists(gt_path):
        return gt_por_frame

    with open(gt_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(",")
            if len(parts) < 6:
                continue
            frame_id = int(float(parts[0]))
            identity_id = int(float(parts[1]))
            bb_left = float(parts[2])
            bb_top = float(parts[3])
            bb_width = float(parts[4])
            bb_height = float(parts[5])

            x1 = bb_left
            y1 = bb_top
            x2 = bb_left + bb_width
            y2 = bb_top + bb_height

            if frame_id not in gt_por_frame:
                gt_por_frame[frame_id] = []
            gt_por_frame[frame_id].append({
                "bbox": [x1, y1, x2, y2],
                "identity_id": identity_id
            })

    return gt_por_frame


def desenhar_e_salvar_video_anotado(
    video_path_orig: str,
    output_video_path: str,
    resultados_tracking_por_frame: dict,
    gt_path: str = None,
    fps_video: float = 30.0,
    prefix_pred: str = "NPU",
    roi: tuple = None,
    area_entrada: tuple = None,
    placar_acumulado_por_frame: dict = None,
):
    """
    Lê o vídeo original frame a frame, desenha os bounding boxes reais (GT em verde)
    e preditos (NPU/GPU em vermelho/amarelo) com Track IDs, área de entrada,
    placar HUD de contagem de fluxo e salva em MP4.
    Se roi=(x0, y0) for fornecido, realiza o recorte para 720x720 antes de gravar.
    """
    cap = cv2.VideoCapture(video_path_orig)
    if not cap.isOpened():
        print(f"⚠️ Não foi possível abrir o vídeo para renderizar anotações: {video_path_orig}")
        return

    gt_por_frame = carregar_ground_truth(gt_path) if gt_path else {}

    orig_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    orig_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if roi is not None:
        out_w, out_h = 720, 720
        x0, y0 = int(roi[0]), int(roi[1])
    else:
        out_w, out_h = orig_width, orig_height
        x0, y0 = 0, 0

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_video_path, fourcc, fps_video, (out_w, out_h))

    frame_id = 0
    historico_trajetorias = {}  # {track_id: list of (cx, cy)}
    ultimo_frame_visto = {}     # {track_id: last_frame_id}

    def _obter_cor_id(tid: int):
        # Gera cores distintas e vibrantes deterministicamente para cada ID
        r = (int(tid) * 67 + 45) % 256
        g = (int(tid) * 113 + 70) % 256
        b = (int(tid) * 179 + 90) % 256
        return (int(b), int(g), int(r))

    pbar = tqdm(total=total_frames, desc="🎬 Renderizando Vídeo Anotado", unit="frame", leave=False)
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_id += 1
        pbar.update(1)

        # Aplicar recorte de ROI se ativo
        if roi is not None:
            frame = frame[y0 : y0 + 720, x0 : x0 + 720]

        # 1. Desenhar Área de Entrada da Colmeia (Ciano)
        if area_entrada is not None:
            ax1, ay1, ax2, ay2 = map(int, area_entrada)
            cv2.rectangle(frame, (ax1, ay1), (ax2, ay2), (255, 255, 0), 2)
            cv2.putText(frame, "ENTRADA COLMEIA", (ax1, max(15, ay1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 0), 2)

        # 2. Desenhar Ground Truth (Reais) - Verde
        gt_frame = gt_por_frame.get(frame_id, [])
        for gt in gt_frame:
            gx1, gy1, gx2, gy2 = map(int, gt["bbox"])
            if roi is not None:
                orig_area = max(1.0, float((gx2 - gx1) * (gy2 - gy1)))
                vx1 = max(gx1, x0)
                vy1 = max(gy1, y0)
                vx2 = min(gx2, x0 + 720)
                vy2 = min(gy2, y0 + 720)
                vis_w = max(0, vx2 - vx1)
                vis_h = max(0, vy2 - vy1)
                vis_area = float(vis_w * vis_h)
                if vis_area <= 0 or (1.0 - (vis_area / orig_area)) >= 0.80:
                    continue
                gx1 = vx1 - x0
                gx2 = vx2 - x0
                gy1 = vy1 - y0
                gy2 = vy2 - y0
            gt_id = gt["identity_id"]
            color_gt = (0, 255, 0) # Verde
            cv2.rectangle(frame, (gx1, gy1), (gx2, gy2), color_gt, 2)
            cv2.putText(frame, f"GT:{gt_id}", (gx1, max(15, gy1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, color_gt, 2)

        # 3. Processar Histórico de Trajetórias e Rastreamento
        max_history_len = max(120, int(fps_video * 1.5))
        frames_persistencia_perdido = max(15, int(fps_video * 0.5))

        tracks_frame = resultados_tracking_por_frame.get(frame_id, [])
        active_ids = set()

        for t in tracks_frame:
            x1, y1, x2, y2 = map(int, t["bbox"])
            track_id = int(t["track_id"])
            class_id = t.get("class_id", 0)
            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)
            active_ids.add(track_id)

            # Atualizar histórico de centroides da trajetória
            if track_id not in historico_trajetorias:
                historico_trajetorias[track_id] = []
            historico_trajetorias[track_id].append((cx, cy))
            ultimo_frame_visto[track_id] = frame_id

            if len(historico_trajetorias[track_id]) > max_history_len:
                historico_trajetorias[track_id].pop(0)

            cor_track = _obter_cor_id(track_id)

            # Desenhar linha de trajetória do objeto (rastro de movimento contínuo)
            pts = historico_trajetorias[track_id]
            for k in range(1, len(pts)):
                cv2.line(frame, pts[k - 1], pts[k], cor_track, 2, cv2.LINE_AA)
                if k % 3 == 0:
                    cv2.circle(frame, pts[k], 2, cor_track, -1)

            # Ponto de centroide atual com destaque
            cv2.circle(frame, (cx, cy), 4, cor_track, -1)
            cv2.circle(frame, (cx, cy), 1, (255, 255, 255), -1)

            # Desenhar Bounding Box e Rótulo Ativo
            cv2.rectangle(frame, (x1, y1), (x2, y2), cor_track, 2)
            label = f"{prefix_pred}:{track_id} C:{class_id}"
            cv2.putText(frame, label, (x1, max(25, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, cor_track, 2)

        # 3.1. Desenhar Objetos com Rastro Perdido Recentemente (Persistência Visual de Perda de Rastreio)
        for tid, last_f in list(ultimo_frame_visto.items()):
            if tid not in active_ids and (1 <= (frame_id - last_f) <= frames_persistencia_perdido):
                pts = historico_trajetorias.get(tid, [])
                if pts:
                    cor_track = _obter_cor_id(tid)
                    # Desenhar o rastro até o ponto onde foi perdido
                    for k in range(1, len(pts)):
                        cv2.line(frame, pts[k - 1], pts[k], cor_track, 1, cv2.LINE_AA)
                    # Marcador explícito de perda de rastro na última posição conhecida
                    last_pt = pts[-1]
                    cv2.circle(frame, last_pt, 4, (0, 165, 255), 2)  # Anel laranja indicando perda
                    cv2.putText(
                        frame,
                        f"[PERDIDO:{tid}]",
                        (last_pt[0] + 5, last_pt[1] - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.40,
                        (0, 165, 255),
                        1,
                        cv2.LINE_AA,
                    )

        # Limpar trajetórias de IDs inativos há mais tempo que max_history_len
        inativos = [tid for tid, last_f in ultimo_frame_visto.items() if frame_id - last_f > max_history_len]
        for tid in inativos:
            historico_trajetorias.pop(tid, None)
            ultimo_frame_visto.pop(tid, None)

        # 4. Legenda e HUD de Placar Acumulado no topo do vídeo
        cv2.putText(
            frame,
            f"VERDE: Ground Truth | CORES: {prefix_pred} Trajetorias ([PERDIDO]: Rastro perdido)",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.50,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        if placar_acumulado_por_frame is not None:
            placar = placar_acumulado_por_frame.get(frame_id, {"entrando": 0, "saindo": 0, "incerto": 0})
            hud_text = f"ENTRANDO: {placar['entrando']} | SAINDO: {placar['saindo']} | INCERTO: {placar['incerto']}"
            (tw, th), _ = cv2.getTextSize(hud_text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
            cv2.rectangle(frame, (8, 36), (16 + tw, 46 + th + 6), (20, 20, 20), -1)
            cv2.putText(frame, hud_text, (12, 42 + th), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2, cv2.LINE_AA)

        out.write(frame)

    pbar.close()
    cap.release()
    out.release()
    if output_video_path:
        otimizar_video_mp4(output_video_path)
    print(f"🎬 Vídeo final com rastreamento salvo em: {output_video_path}")

