# -*- coding: utf-8 -*-
"""
Módulo de Contagem e Análise de Fluxo Direcional de Abelhas (Entrada / Saída / Incerto).
Responsável por rastrear centroides, filtrar ruídos e deslocamentos estáticos, classificar trajetórias
em relação à área da entrada da colmeia e exportar relatórios analíticos em Markdown.
"""

import math
import os
from typing import Dict, List, Optional, Tuple, Union, Any


def parse_coordenadas(coord: Union[str, List[int], Tuple[int, int, int, int]]) -> Tuple[int, int, int, int]:
    """
    Converte coordenadas de uma bounding box ou área para tupla (x1, y1, x2, y2).
    Aceita string delimitada por vírgula ("x1,y1,x2,y2") ou lista/tupla de inteiros.
    """
    if isinstance(coord, str):
        partes = [int(p.strip()) for p in coord.split(",") if p.strip()]
        if len(partes) != 4:
            raise ValueError(f"Coordenadas inválidas. Esperado formato 'x1,y1,x2,y2', recebido: '{coord}'")
        return tuple(partes)  # type: ignore
    elif isinstance(coord, (list, tuple)):
        if len(coord) != 4:
            raise ValueError(f"Lista/tupla deve conter exatamente 4 elementos, recebido: {coord}")
        return (int(coord[0]), int(coord[1]), int(coord[2]), int(coord[3]))
    raise TypeError(f"Tipo inválido para coordenadas: {type(coord)}")


def parse_ponto(ponto: Union[str, List[int], Tuple[int, int]]) -> Tuple[int, int]:
    """
    Converte ponto de origem (x0, y0) para tupla de inteiros.
    Aceita string delimitada por vírgula ("x0,y0") ou lista/tupla de 2 inteiros.
    """
    if isinstance(ponto, str):
        partes = [int(p.strip()) for p in ponto.split(",") if p.strip()]
        if len(partes) != 2:
            raise ValueError(f"Ponto inválido. Esperado formato 'x0,y0', recebido: '{ponto}'")
        return tuple(partes)  # type: ignore
    elif isinstance(ponto, (list, tuple)):
        if len(ponto) != 2:
            raise ValueError(f"Ponto deve conter exatamente 2 elementos, recebido: {ponto}")
        return (int(ponto[0]), int(ponto[1]))
    raise TypeError(f"Tipo inválido para ponto: {type(ponto)}")


def ajustar_coordenadas_roi(
    area_orig: Tuple[int, int, int, int],
    roi: Optional[Tuple[int, int]] = None
) -> Tuple[int, int, int, int]:
    """
    Recalcula as coordenadas da área da entrada em relação à nova origem do recorte ROI (x0, y0).
    Se o vídeo original de 1280x720 for recortado a partir de (x0, y0), as coordenadas da entrada
    são transladadas: x' = x - x0, y' = y - y0.
    """
    if roi is None:
        return area_orig
    x0, y0 = roi
    x1, y1, x2, y2 = area_orig
    return (x1 - x0, y1 - y0, x2 - x0, y2 - y0)


def formatar_tempo_video(frame_idx: int, fps: float) -> str:
    """
    Converte o índice do frame e o FPS do vídeo no formato textual 'HH:MM:SS.ss'.
    Exemplo: frame 2500 a 30 FPS -> '00:01:23.33'.
    """
    fps = max(1e-3, float(fps))
    segundos_totais = float(frame_idx) / fps
    horas = int(segundos_totais // 3600)
    minutos = int((segundos_totais % 3600) // 60)
    segundos = segundos_totais % 60.0
    return f"{horas:02d}:{minutos:02d}:{segundos:05.2f}"


def calcular_deslocamento(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    """Calcula a distância euclidiana ponta a ponta (deslocamento líquido) entre dois pontos."""
    return math.sqrt((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2)


def calcular_odometria(pontos: List[Tuple[float, float]]) -> float:
    """
    Calcula a odometria integrada (comprimento total acumulado da trajetória frame a frame).
    Mede cada movimento consecutivo do centróide ao longo de toda a vida da trajetória.
    """
    if len(pontos) < 2:
        return 0.0
    odo = 0.0
    for i in range(len(pontos) - 1):
        p1 = pontos[i]
        p2 = pontos[i + 1]
        odo += math.sqrt((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2)
    return float(odo)


def calcular_retidao(desloc_liquido: float, odometria: float) -> float:
    """
    Calcula o Índice de Retidão (Straightness Index / Eficiência de Rota):
    Retidão = Deslocamento_Líquido / Odometria_Total
    Retorna valor normalizado entre 0.0 (ziguezague/ruído estático aleatório) e 1.0 (linha reta perfeita).
    """
    if odometria <= 1e-6:
        return 0.0
    val = float(desloc_liquido) / float(odometria)
    return min(1.0, max(0.0, val))


def calcular_raio_dispersao(pontos: List[Tuple[float, float]]) -> Tuple[float, float]:
    """
    Calcula a dispersão espacial dos centróides da trajetória em relação ao seu centroide médio.
    Retorna tupla: (raio_dispersao_rms, raio_maximo)
    - raio_dispersao_rms: Raio de Giro (RMS da distância ao centróide médio)
    - raio_maximo: Distância máxima euclidiana de qualquer ponto da trajetória ao centróide médio
    """
    n = len(pontos)
    if n == 0:
        return 0.0, 0.0
    if n == 1:
        return 0.0, 0.0

    mean_x = sum(p[0] for p in pontos) / float(n)
    mean_y = sum(p[1] for p in pontos) / float(n)

    soma_sq = 0.0
    max_dist = 0.0
    for p in pontos:
        d2 = (p[0] - mean_x) ** 2 + (p[1] - mean_y) ** 2
        soma_sq += d2
        d = math.sqrt(d2)
        if d > max_dist:
            max_dist = d

    raio_rms = math.sqrt(soma_sq / float(n))
    return float(raio_rms), float(max_dist)


def ponto_em_area(p: Tuple[float, float], area: Tuple[int, int, int, int]) -> bool:
    """Retorna True se o ponto p (x, y) estiver contido no retângulo da área [x1, y1, x2, y2]."""
    x1, y1, x2, y2 = area
    min_x, max_x = min(x1, x2), max(x1, x2)
    min_y, max_y = min(y1, y2), max(y1, y2)
    return min_x <= p[0] <= max_x and min_y <= p[1] <= max_y


class BeeFlowCounter:
    """
    Contador de Fluxo Populacional de Abelhas.
    Classifica trajetórias rastreadas como 'Entrando', 'Saindo' ou 'Incerto' com base na área de entrada da colmeia.
    Aplica filtros de persistência mínima de frames e filtragem de movimento estático/ruído
    através de 3 técnicas configuráveis:
      - 'euclidiano': Deslocamento ponta a ponta (norma L2 entre primeiro e último centróide).
      - 'odometria': Índice de Retidão (Deslocamento Líquido / Odometria Integrada frame a frame).
      - 'dispersao': Raio de Dispersão do Centróide (Raio de Giro RMS em relação ao centróide médio).
    """

    METODOS_VALIDOS = ("euclidiano", "odometria", "dispersao")

    def __init__(
        self,
        area_entrada: Union[str, List[int], Tuple[int, int, int, int]],
        fps: float = 30.0,
        roi: Optional[Union[str, List[int], Tuple[int, int]]] = None,
        min_deslocamento: float = 30.0,
        min_frames_vida: int = 3,
        metodo_estatico: str = "euclidiano",
        min_retidao: float = 0.25,
        min_raio_dispersao: float = 15.0,
    ):
        self.area_entrada_orig = parse_coordenadas(area_entrada)
        self.roi = parse_ponto(roi) if roi is not None else None
        self.fps = float(fps) if fps > 0 else 30.0
        self.min_deslocamento = float(min_deslocamento)
        self.min_frames_vida = int(min_frames_vida)

        metodo_normalizado = str(metodo_estatico).lower().strip()
        if metodo_normalizado not in self.METODOS_VALIDOS:
            raise ValueError(
                f"Método estático inválido: '{metodo_estatico}'. Opções válidas: {self.METODOS_VALIDOS}"
            )
        self.metodo_estatico = metodo_normalizado
        self.min_retidao = float(min_retidao)
        self.min_raio_dispersao = float(min_raio_dispersao)

        # Área efetiva após eventual translação de ROI
        self.area_entrada_efetiva = ajustar_coordenadas_roi(self.area_entrada_orig, self.roi)

    def processar(self, resultados_tracker_dict: Dict[int, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """
        Analisa as trajetórias registradas no dicionário de predições do tracker.

        Args:
            resultados_tracker_dict: Dicionário mapeando frame_id para lista de tracks:
                { frame_id: [ {"bbox": [x1, y1, x2, y2], "track_id": int, ...}, ... ] }

        Returns:
            Dicionário com estatísticas consolidadas e lista de trajetórias detalhadas.
        """
        # 1. Agrupar detecções sequenciais por track_id
        tracks_data: Dict[int, List[Dict[str, Any]]] = {}
        for fid in sorted(resultados_tracker_dict.keys()):
            for det in resultados_tracker_dict[fid]:
                tid = int(det["track_id"])
                if tid not in tracks_data:
                    tracks_data[tid] = []
                bbox = det["bbox"]
                cx = (float(bbox[0]) + float(bbox[2])) / 2.0
                cy = (float(bbox[1]) + float(bbox[3])) / 2.0
                tracks_data[tid].append({
                    "frame_id": fid,
                    "bbox": bbox,
                    "centroid": (cx, cy),
                    "class_id": det.get("class_id", 0),
                    "conf": det.get("conf", 1.0),
                })

        total_ids = len(tracks_data)
        descartados_ruido_frames = 0
        descartados_deslocamento = 0

        trajetorias_analisadas = []
        total_entrando = 0
        total_saindo = 0
        total_incerto = 0

        # Para alimentar placar dinâmico acumulado no vídeo anotado
        # Mapeia frame_id -> incrementos ou eventos
        eventos_por_frame: Dict[int, List[str]] = {}

        for tid, pontos in tracks_data.items():
            num_frames = len(pontos)
            first_pt = pontos[0]
            last_pt = pontos[-1]

            # Filtro 1: Persistência mínima (evitar falsos positivos instantâneos de 1-2 frames)
            if num_frames < self.min_frames_vida:
                descartados_ruido_frames += 1
                continue

            # Extração de todos os centróides da vida da trajetória
            centroides = [pt["centroid"] for pt in pontos]

            # Cálculo integrado das métricas das 3 técnicas
            desloc = calcular_deslocamento(first_pt["centroid"], last_pt["centroid"])
            odometria = calcular_odometria(centroides)
            retidao = calcular_retidao(desloc, odometria)
            raio_disp, raio_max = calcular_raio_dispersao(centroides)

            # Filtro 2: Filtragem de Movimento Estático de acordo com a técnica escolhida
            if self.metodo_estatico == "odometria":
                # Válida se tiver retidão mínima E deslocamento mínimo de segurança (evita micro-jitter 2px com retidão 1.0)
                is_estatico = (retidao < self.min_retidao) or (desloc < 10.0)
            elif self.metodo_estatico == "dispersao":
                # Válida se a dispersão espacial RMS em torno do centróide médio for suficiente
                is_estatico = (raio_disp < self.min_raio_dispersao)
            else:
                # "euclidiano" (método tradicional ponta a ponta)
                is_estatico = (desloc < self.min_deslocamento)

            if is_estatico:
                descartados_deslocamento += 1
                continue

            # Classificação Espacial
            origem_dentro = ponto_em_area(first_pt["centroid"], self.area_entrada_efetiva)
            fim_dentro = ponto_em_area(last_pt["centroid"], self.area_entrada_efetiva)

            if not origem_dentro and fim_dentro:
                status = "Entrando"
                total_entrando += 1
                frame_evento = last_pt["frame_id"]
            elif origem_dentro and not fim_dentro:
                status = "Saindo"
                total_saindo += 1
                frame_evento = first_pt["frame_id"]
            else:
                status = "Incerto"
                total_incerto += 1
                frame_evento = last_pt["frame_id"]

            if frame_evento not in eventos_por_frame:
                eventos_por_frame[frame_evento] = []
            eventos_por_frame[frame_evento].append(status)

            trajetorias_analisadas.append({
                "track_id": tid,
                "status": status,
                "deslocamento": round(desloc, 2),
                "odometria": round(odometria, 2),
                "retidao": round(retidao, 4),
                "raio_dispersao": round(raio_disp, 2),
                "raio_maximo": round(raio_max, 2),
                "total_frames": num_frames,
                "frame_inicio": first_pt["frame_id"],
                "frame_fim": last_pt["frame_id"],
                "tempo_inicio": formatar_tempo_video(first_pt["frame_id"], self.fps),
                "tempo_fim": formatar_tempo_video(last_pt["frame_id"], self.fps),
                "origem": (round(first_pt["centroid"][0], 1), round(first_pt["centroid"][1], 1)),
                "origem_dentro": origem_dentro,
                "destino": (round(last_pt["centroid"][0], 1), round(last_pt["centroid"][1], 1)),
                "fim_dentro": fim_dentro,
            })

        # Ordenar trajetórias pelo frame de início
        trajetorias_analisadas.sort(key=lambda t: t["frame_inicio"])

        # Montar placar acumulado por frame para HUD em vídeo
        todos_frames = sorted(resultados_tracker_dict.keys())
        placar_acumulado_por_frame: Dict[int, Dict[str, int]] = {}
        cur_e = 0
        cur_s = 0
        cur_i = 0
        for f in todos_frames:
            for ev in eventos_por_frame.get(f, []):
                if ev == "Entrando":
                    cur_e += 1
                elif ev == "Saindo":
                    cur_s += 1
                elif ev == "Incerto":
                    cur_i += 1
            placar_acumulado_por_frame[f] = {
                "entrando": cur_e,
                "saindo": cur_s,
                "incerto": cur_i,
            }

        return {
            "total_ids": total_ids,
            "total_entrando": total_entrando,
            "total_saindo": total_saindo,
            "total_incerto": total_incerto,
            "total_validos": len(trajetorias_analisadas),
            "descartados_ruido_frames": descartados_ruido_frames,
            "descartados_deslocamento": descartados_deslocamento,
            "trajetorias": trajetorias_analisadas,
            "placar_acumulado_por_frame": placar_acumulado_por_frame,
            "area_entrada_efetiva": self.area_entrada_efetiva,
            "area_entrada_orig": self.area_entrada_orig,
            "roi": self.roi,
            "fps": self.fps,
            "metodo_estatico": self.metodo_estatico,
            "min_deslocamento": self.min_deslocamento,
            "min_retidao": self.min_retidao,
            "min_raio_dispersao": self.min_raio_dispersao,
            "min_frames_vida": self.min_frames_vida,
        }

    def comparar_metodos(
        self,
        resultados_tracker_dict: Dict[int, List[Dict[str, Any]]],
        gt_path_ou_df: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Executa os 3 métodos de filtragem estática (euclidiano, odometria e dispersao)
        sobre o mesmo conjunto de predições (e GT opcional) e gera um resumo comparativo.
        """
        metodos = ["euclidiano", "odometria", "dispersao"]
        resultados_por_metodo = {}
        tabela_comparativa = []

        metodo_original = self.metodo_estatico
        try:
            for met in metodos:
                self.metodo_estatico = met
                res_pred = self.processar(resultados_tracker_dict)
                res_gt = self.processar_ground_truth(gt_path_ou_df) if gt_path_ou_df is not None else None
                resultados_por_metodo[met] = {
                    "pred": res_pred,
                    "gt": res_gt,
                }

                if met == "euclidiano":
                    criterio_str = f"Deslocamento >= {self.min_deslocamento} px"
                elif met == "odometria":
                    criterio_str = f"Retidão >= {self.min_retidao} & Desloc >= 10.0 px"
                else:
                    criterio_str = f"Raio Dispersão RMS >= {self.min_raio_dispersao} px"

                item = {
                    "metodo": met,
                    "criterio": criterio_str,
                    "pred_entrando": res_pred["total_entrando"],
                    "pred_saindo": res_pred["total_saindo"],
                    "pred_incerto": res_pred["total_incerto"],
                    "pred_validos": res_pred["total_validos"],
                    "pred_descartados_estatico": res_pred["descartados_deslocamento"],
                }

                if res_gt and res_gt.get("total_validos", 0) >= 0:
                    item.update({
                        "gt_entrando": res_gt["total_entrando"],
                        "gt_saindo": res_gt["total_saindo"],
                        "gt_incerto": res_gt["total_incerto"],
                        "gt_validos": res_gt["total_validos"],
                        "gt_descartados_estatico": res_gt["descartados_deslocamento"],
                        "acuracia_fluxo": (
                            f"{round((res_pred['total_validos'] / res_gt['total_validos']) * 100.0, 1)}%"
                            if res_gt["total_validos"] > 0 else "N/A"
                        ),
                    })
                tabela_comparativa.append(item)
        finally:
            self.metodo_estatico = metodo_original

        return {
            "resultados_por_metodo": resultados_por_metodo,
            "tabela_comparativa": tabela_comparativa,
        }

    def processar_ground_truth(self, gt_path_ou_df: Any) -> Dict[str, Any]:
        """
        Processa anotações de Ground Truth (gt.txt ou DataFrame) usando a mesma lógica de
        recorte ROI, área de entrada e filtros de deslocamento/persistência do rastreador.

        Args:
            gt_path_ou_df: Caminho do arquivo gt.txt ou pd.DataFrame contendo o GT.

        Returns:
            Dicionário de estatísticas idêntico ao retornado por processar().
        """
        import pandas as pd
        if isinstance(gt_path_ou_df, str):
            if not os.path.exists(gt_path_ou_df):
                return {}
            try:
                from .mot_evaluator import carregar_gt_dataframe
                df_gt = carregar_gt_dataframe(gt_path_ou_df)
            except Exception:
                df_gt = pd.read_csv(gt_path_ou_df, header=None)
                col_names = ["frame_id", "track_id", "x", "y", "w", "h", "conf", "class_id", "vis"]
                df_gt.columns = col_names[:len(df_gt.columns)]
        elif isinstance(gt_path_ou_df, pd.DataFrame):
            df_gt = gt_path_ou_df.copy()
        else:
            return {}

        if df_gt.empty:
            return {}

        x0, y0 = self.roi if self.roi else (0, 0)
        gt_tracker_dict: Dict[int, List[Dict[str, Any]]] = {}

        for _, row in df_gt.iterrows():
            fid = int(row["frame_id"])
            tid = int(row["track_id"])
            gx = float(row["x"])
            gy = float(row["y"])
            gw = float(row["w"])
            gh = float(row["h"])

            # Se houver ROI ativa (720x720), ignorar anotações com truncamento de borda >= 80%
            if self.roi:
                orig_area = max(1.0, gw * gh)
                vx1 = max(gx, float(x0))
                vy1 = max(gy, float(y0))
                vx2 = min(gx + gw, float(x0 + 720))
                vy2 = min(gy + gh, float(y0 + 720))
                vis_w = max(0.0, vx2 - vx1)
                vis_h = max(0.0, vy2 - vy1)
                vis_area = vis_w * vis_h
                if vis_area <= 0.0 or (1.0 - (vis_area / orig_area)) >= 0.80:
                    continue
                gx = vx1 - float(x0)
                gy = vy1 - float(y0)
                gw = vis_w
                gh = vis_h
            else:
                gx -= float(x0)
                gy -= float(y0)

            if fid not in gt_tracker_dict:
                gt_tracker_dict[fid] = []

            gt_tracker_dict[fid].append({
                "track_id": tid,
                "bbox": [gx, gy, gx + gw, gy + gh],
                "class_id": int(row.get("class_id", 0)),
                "conf": 1.0,
            })

        return self.processar(gt_tracker_dict)

    def salvar_relatorio_markdown(
        self,
        caminho_md: str,
        video_name: str,
        stats: Dict[str, Any],
        metricas_eval: Optional[Dict[str, Any]] = None,
        stats_gt: Optional[Dict[str, Any]] = None,
        comparativo_metodos: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Exporta o relatório consolidado de fluxo no formato Markdown.

        Args:
            caminho_md: Caminho completo do arquivo .md a ser gravado.
            video_name: Nome do vídeo correspondente.
            stats: Dicionário retornado pelo método processar().
            metricas_eval: Dicionário opcional com métricas MOTA, HOTA, IDF1, AssA.
            stats_gt: Dicionário opcional com estatísticas reais do Ground Truth.
            comparativo_metodos: Dicionário opcional retornado por comparar_metodos().

        Returns:
            Caminho do arquivo gravado.
        """
        os.makedirs(os.path.dirname(os.path.abspath(caminho_md)), exist_ok=True)

        total_validos = stats["total_validos"]
        tot_e = stats["total_entrando"]
        tot_s = stats["total_saindo"]
        tot_i = stats["total_incerto"]

        pct_e = round((tot_e / total_validos) * 100.0, 1) if total_validos > 0 else 0.0
        pct_s = round((tot_s / total_validos) * 100.0, 1) if total_validos > 0 else 0.0
        pct_i = round((tot_i / total_validos) * 100.0, 1) if total_validos > 0 else 0.0

        metodo_usado = stats.get("metodo_estatico", "euclidiano")
        if metodo_usado == "odometria":
            criterio_estatico_desc = f"Retidão Mínima: `{stats.get('min_retidao', self.min_retidao)}` & Desloc Mínimo: `10.0 px`"
        elif metodo_usado == "dispersao":
            criterio_estatico_desc = f"Raio de Dispersão RMS Mínimo: `{stats.get('min_raio_dispersao', self.min_raio_dispersao)} px`"
        else:
            criterio_estatico_desc = f"Deslocamento Mínimo: `{stats['min_deslocamento']} px`"

        linhas = [
            f"# 🐝 Relatório de Contagem, Fluxo e Métricas MOT\n",
            f"- **Vídeo Analisado:** `{video_name}`",
            f"- **Taxa de Quadros (FPS):** `{stats['fps']}`",
            f"- **Área da Entrada (Original 1280x720):** `{stats['area_entrada_orig']}`",
            f"- **Recorte ROI (x0, y0):** `{stats['roi'] if stats['roi'] else 'Nenhum (Vídeo Completo)'}`",
            f"- **Área da Entrada (Efetiva no Frame):** `{stats['area_entrada_efetiva']}`",
            f"- **Método de Filtragem Estática:** `{metodo_usado}` ({criterio_estatico_desc})",
            f"- **Persistência Mínima:** `{stats['min_frames_vida']} frames`\n",
            f"---\n",
        ]

        # Comparativo das 3 técnicas de filtragem estática (se disponível)
        comp_dict = comparativo_metodos or stats.get("comparativo_metodos")
        if comp_dict and "tabela_comparativa" in comp_dict:
            linhas.extend([
                f"## 🔬 Comparativo das 3 Técnicas de Filtragem Estática\n",
                f"| Técnica | Critério de Filtragem | 🟢 Entrando | 🔵 Saindo | 🟡 Incerto | Descartados | Válidos | Acurácia Fluxo |",
                f"| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
            ])
            for row in comp_dict["tabela_comparativa"]:
                m_nome = row["metodo"].capitalize()
                crit_desc = row["criterio"]
                p_e = row["pred_entrando"]
                p_s = row["pred_saindo"]
                p_i = row["pred_incerto"]
                desc_est = row["pred_descartados_estatico"]
                val = row["pred_validos"]
                acc = row.get("acuracia_fluxo", "—")
                linhas.append(
                    f"| **{m_nome}** | {crit_desc} | `{p_e}` | `{p_s}` | `{p_i}` | `{desc_est}` | `{val}` | **{acc}** |"
                )
            linhas.extend([
                f"\n> [!TIP]",
                f"> **Interpretação das Técnicas:**",
                f"> - **Euclidiano:** Deslocamento em linha reta ponta a ponta ($\\|P_N - P_1\\|$). Rápido, mas sensível a jitter em sentinelas longas.",
                f"> - **Odometria:** Razão entre deslocamento e odometria integrada frame a frame (Retidão). Isola trajetórias direcionadas de ziguezagues.",
                f"> - **Dispersão:** Raio de Giro RMS ao redor do centróide médio da abelha. Imune a jitter de início/fim em abelhas estacionárias.\n",
                f"---\n",
            ])

        # Inclusão das métricas de rastreamento no cabeçalho se fornecidas
        if metricas_eval:
            m_resumo = metricas_eval.get("TODAS", metricas_eval.get("bee", metricas_eval))
            linhas.extend([
                f"## 🎯 Métricas de Rastreamento (MOT Benchmark)\n",
                f"| Métrica | Valor | Definição / Significado |",
                f"| :--- | :---: | :--- |",
                f"| **MOTA** | `{m_resumo.get('mota', 0.0)}%` | Multi-Object Tracking Accuracy |",
                f"| **HOTA** | `{m_resumo.get('hota', 0.0)}%` | Higher Order Tracking Accuracy |",
                f"| **IDF1** | `{m_resumo.get('idf1', 0.0)}%` | Identification F1-Score |",
                f"| **AssA (WSA)** | `{m_resumo.get('assa', 0.0)}%` | Association Accuracy (Precisão de Associação) |",
                f"| **DetA** | `{m_resumo.get('deta', 0.0)}%` | Detection Accuracy (Precisão de Detecção) |",
                f"| **LocA** | `{m_resumo.get('loca', 0.0)}%` | Localization Accuracy (Precisão de Localização) |",
                f"| **ID Switches (IDSW)** | `{m_resumo.get('idsw', 0)}` | Trocas de Identidade durante o Rastreamento |",
                f"| **Falsos Positivos (FP)** | `{m_resumo.get('fp', 0)}` | Detecções espúrias sem objeto real correspondente |",
                f"| **Falsos Negativos (FN)** | `{m_resumo.get('fn', 0)}` | Objetos reais não detectados pelo rastreador |\n",
                f"---\n",
            ])

        if stats_gt and stats_gt.get("total_validos", 0) >= 0:
            gt_e = stats_gt.get("total_entrando", 0)
            gt_s = stats_gt.get("total_saindo", 0)
            gt_i = stats_gt.get("total_incerto", 0)
            gt_validos = stats_gt.get("total_validos", 0)

            acc_e = f"{round((tot_e / gt_e) * 100.0, 1)}%" if gt_e > 0 else ("100.0%" if tot_e == 0 else "N/A")
            acc_s = f"{round((tot_s / gt_s) * 100.0, 1)}%" if gt_s > 0 else ("100.0%" if tot_s == 0 else "N/A")
            acc_tot = f"{round((total_validos / gt_validos) * 100.0, 1)}%" if gt_validos > 0 else ("100.0%" if total_validos == 0 else "N/A")

            linhas.extend([
                f"## 📊 Resumo Executivo da Contagem (Predição vs. Ground Truth Real)\n",
                f"| Categoria de Fluxo | Rastreamento (Predito) | Ground Truth (Real) | Acurácia da Contagem (%) |",
                f"| :--- | :---: | :---: | :---: |",
                f"| 🟢 **Entrando na Colmeia** | `{tot_e}` | `{gt_e}` | `{acc_e}` |",
                f"| 🔵 **Saindo da Colmeia** | `{tot_s}` | `{gt_s}` | `{acc_s}` |",
                f"| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `{tot_i}` | `{gt_i}` | — |",
                f"| **Total Válido Analisado** | `{total_validos}` | `{gt_validos}` | `{acc_tot}` |\n",
                f"> [!NOTE]",
                f"> **Estatísticas de Filtragem de Ruído e Comparativo com Ground Truth:**",
                f"> - **Total de IDs Rastreados:** {stats['total_ids']} (Predito) | {stats_gt['total_ids']} (Ground Truth Real)",
                f"> - **Descartados por Poucos Frames (< {stats['min_frames_vida']}f):** {stats['descartados_ruido_frames']} (Predito) | {stats_gt['descartados_ruido_frames']} (GT)",
                f"> - **Descartados por Movimento Estático:** {stats['descartados_deslocamento']} (Predito) | {stats_gt['descartados_deslocamento']} (GT)",
                f"> - **IDs Classificados com Fluxo Válido:** {total_validos} (Predito) | {gt_validos} (GT)\n",
                f"---\n",
            ])
        else:
            linhas.extend([
                f"## 📊 Resumo Executivo da Contagem\n",
                f"| Categoria de Fluxo | Total de Abelhas | Percentual (%) |",
                f"| :--- | :---: | :---: |",
                f"| 🟢 **Entrando na Colmeia** | `{tot_e}` | `{pct_e}%` |",
                f"| 🔵 **Saindo da Colmeia** | `{tot_s}` | `{pct_s}%` |",
                f"| 🟡 **Incertas (Origem/Fim no mesmo domínio)** | `{tot_i}` | `{pct_i}%` |",
                f"| **Total Válido Analisado** | `{total_validos}` | `100.0%` |\n",
                f"> [!NOTE]",
                f"> **Estatísticas de Filtragem de Ruído:**",
                f"> - **Total de IDs Rastreados:** {stats['total_ids']}",
                f"> - **Descartados por Poucos Frames (< {stats['min_frames_vida']}f):** {stats['descartados_ruido_frames']}",
                f"> - **Descartados por Movimento Estático:** {stats['descartados_deslocamento']}",
                f"> - **IDs Classificados:** {total_validos}\n",
                f"---\n",
            ])

        linhas.extend([
            f"## 📋 Registro Granular de Trajetórias do Rastreador (Por ID)\n",
            f"| ID | Status | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |",
            f"| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ])

        for t in stats["trajetorias"]:
            status_icone = (
                f"🟢 {t['status']}" if t['status'] == "Entrando"
                else (f"🔵 {t['status']}" if t['status'] == "Saindo" else f"🟡 {t['status']}")
            )
            orig_txt = f"{t['origem']} ({'Dentro' if t['origem_dentro'] else 'Fora'})"
            dest_txt = f"{t['destino']} ({'Dentro' if t['fim_dentro'] else 'Fora'})"
            frame_txt = f"{t['frame_inicio']} -> {t['frame_fim']} ({t['total_frames']}f)"
            tempo_txt = f"`{t['tempo_inicio']} -> {t['tempo_fim']}`"
            desloc_txt = f"`{t['deslocamento']} px`"
            retidao_txt = f"`{t.get('retidao', 0.0):.2f}`"
            disp_txt = f"`{t.get('raio_dispersao', 0.0)} px`"

            linhas.append(
                f"| `#{t['track_id']}` | {status_icone} | {desloc_txt} | {retidao_txt} | {disp_txt} | {tempo_txt} | {frame_txt} | {orig_txt} | {dest_txt} |"
            )

        if not stats["trajetorias"]:
            linhas.append("| — | Nenhuma abelha atendeu aos critérios de deslocamento e persistência | — | — | — | — | — | — | — |")

        # Inclusão da tabela com trajetórias reais do Ground Truth para auditoria detalhada
        if stats_gt and stats_gt.get("trajetorias"):
            linhas.extend([
                f"\n---\n",
                f"## 🎯 Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)\n",
                f"| ID Real | Status Real | Deslocamento | Retidão | Raio Disp | Intervalo de Tempo | Frames (Vida) | Ponto Origem | Ponto Destino |",
                f"| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ])
            for tgt in stats_gt["trajetorias"]:
                st_ico = (
                    f"🟢 {tgt['status']}" if tgt['status'] == "Entrando"
                    else (f"🔵 {tgt['status']}" if tgt['status'] == "Saindo" else f"🟡 {tgt['status']}")
                )
                orig_t = f"{tgt['origem']} ({'Dentro' if tgt['origem_dentro'] else 'Fora'})"
                dest_t = f"{tgt['destino']} ({'Dentro' if tgt['fim_dentro'] else 'Fora'})"
                frm_t = f"{tgt['frame_inicio']} -> {tgt['frame_fim']} ({tgt['total_frames']}f)"
                tmp_t = f"`{tgt['tempo_inicio']} -> {tgt['tempo_fim']}`"
                dsl_t = f"`{tgt['deslocamento']} px`"
                ret_t = f"`{tgt.get('retidao', 0.0):.2f}`"
                dsp_t = f"`{tgt.get('raio_dispersao', 0.0)} px`"
                linhas.append(
                    f"| `#{tgt['track_id']}` | {st_ico} | {dsl_t} | {ret_t} | {dsp_t} | {tmp_t} | {frm_t} | {orig_t} | {dest_t} |"
                )

        linhas.append("\n")

        with open(caminho_md, "w", encoding="utf-8") as f:
            f.write("\n".join(linhas))

        return caminho_md
