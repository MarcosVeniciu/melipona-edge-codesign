import pytest
import os
import tempfile
from src.mota_eval.src_mota.bee_counter import (
    parse_coordenadas,
    parse_ponto,
    ajustar_coordenadas_roi,
    formatar_tempo_video,
    calcular_deslocamento,
    calcular_odometria,
    calcular_retidao,
    calcular_raio_dispersao,
    BeeFlowCounter,
)


def test_parse_coordenadas():
    # Arrange
    coord_str = "100, 200, 300, 400"
    coord_list = [100, 200, 300, 400]

    # Act
    res_str = parse_coordenadas(coord_str)
    res_list = parse_coordenadas(coord_list)

    # Assert
    assert res_str == (100, 200, 300, 400)
    assert res_list == (100, 200, 300, 400)


def test_parse_ponto():
    # Arrange
    ponto_str = "280, 0"
    ponto_list = [280, 0]

    # Act
    res_str = parse_ponto(ponto_str)
    res_list = parse_ponto(ponto_list)

    # Assert
    assert res_str == (280, 0)
    assert res_list == (280, 0)


def test_ajustar_coordenadas_roi():
    # Arrange
    area_orig = (150, 200, 300, 400)
    roi = (100, 50)

    # Act
    area_ajustada = ajustar_coordenadas_roi(area_orig, roi)
    area_sem_roi = ajustar_coordenadas_roi(area_orig, None)

    # Assert
    assert area_ajustada == (50, 150, 200, 350)
    assert area_sem_roi == (150, 200, 300, 400)


def test_formatar_tempo_video():
    # Arrange
    fps = 30.0
    frame_0 = 0
    frame_90 = 90
    frame_2500 = 2500

    # Act
    t0 = formatar_tempo_video(frame_0, fps)
    t90 = formatar_tempo_video(frame_90, fps)
    t2500 = formatar_tempo_video(frame_2500, fps)

    # Assert
    assert t0 == "00:00:00.00"
    assert t90 == "00:00:03.00"
    assert t2500 == "00:01:23.33"


def test_calcular_deslocamento():
    # Arrange
    p1 = (0.0, 0.0)
    p2 = (30.0, 40.0)

    # Act
    dist = calcular_deslocamento(p1, p2)

    # Assert
    assert pytest.approx(dist, 0.001) == 50.0


def test_bee_flow_counter_classificacao_entrando_saindo_incerto():
    # Arrange
    # Area de entrada: x in [500, 650], y in [300, 450]
    area = (500, 300, 650, 450)
    counter = BeeFlowCounter(area_entrada=area, fps=30.0, min_deslocamento=100.0, min_frames_vida=3)

    # Track 1 (Entrando): nasce fora (100, 100) -> termina dentro (550, 350) com deslocamento > 100px
    # Track 2 (Saindo): nasce dentro (550, 350) -> termina fora (200, 200) com deslocamento > 100px
    # Track 3 (Incerto fora): nasce fora (100, 100) -> termina fora (300, 300) com deslocamento > 100px
    # Track 4 (Incerto dentro): nasce dentro (510, 310) -> termina dentro (640, 440) com deslocamento > 100px
    # Track 5 (Descarte por deslocamento): nasce fora (100, 100) -> termina em (120, 120) (deslocamento ~28px < 100px)
    # Track 6 (Descarte por persistência): só tem 2 frames (< 3 frames)
    resultados_tracker = {
        1: [
            {"track_id": 1, "bbox": [90, 90, 110, 110], "conf": 0.9, "class_id": 0},  # centro (100, 100) - Fora
            {"track_id": 2, "bbox": [540, 340, 560, 360], "conf": 0.9, "class_id": 0},  # centro (550, 350) - Dentro
            {"track_id": 3, "bbox": [90, 90, 110, 110], "conf": 0.9, "class_id": 0},  # centro (100, 100) - Fora
            {"track_id": 4, "bbox": [500, 300, 520, 320], "conf": 0.9, "class_id": 0},  # centro (510, 310) - Dentro
            {"track_id": 5, "bbox": [90, 90, 110, 110], "conf": 0.9, "class_id": 0},  # centro (100, 100)
            {"track_id": 6, "bbox": [50, 50, 70, 70], "conf": 0.9, "class_id": 0},
        ],
        2: [
            {"track_id": 1, "bbox": [300, 200, 320, 220], "conf": 0.9, "class_id": 0},
            {"track_id": 2, "bbox": [400, 300, 420, 320], "conf": 0.9, "class_id": 0},
            {"track_id": 3, "bbox": [200, 200, 220, 220], "conf": 0.9, "class_id": 0},
            {"track_id": 4, "bbox": [550, 350, 570, 370], "conf": 0.9, "class_id": 0},
            {"track_id": 5, "bbox": [100, 100, 120, 120], "conf": 0.9, "class_id": 0},
            {"track_id": 6, "bbox": [250, 250, 270, 270], "conf": 0.9, "class_id": 0},  # Fim do track 6 (2 frames)
        ],
        3: [
            {"track_id": 1, "bbox": [540, 340, 560, 360], "conf": 0.9, "class_id": 0},  # centro (550, 350) - Dentro
            {"track_id": 2, "bbox": [190, 190, 210, 210], "conf": 0.9, "class_id": 0},  # centro (200, 200) - Fora
            {"track_id": 3, "bbox": [290, 290, 310, 310], "conf": 0.9, "class_id": 0},  # centro (300, 300) - Fora
            {"track_id": 4, "bbox": [630, 430, 650, 450], "conf": 0.9, "class_id": 0},  # centro (640, 440) - Dentro (dist=184px)
            {"track_id": 5, "bbox": [110, 110, 130, 130], "conf": 0.9, "class_id": 0},  # centro (120, 120) - dist=28.28px < 100px
        ],
    }

    # Act
    stats = counter.processar(resultados_tracker)

    # Assert
    assert stats["total_entrando"] == 1
    assert stats["total_saindo"] == 1
    assert stats["total_incerto"] == 2  # tracks 3 e 4
    assert stats["descartados_ruido_frames"] == 1  # track 6
    assert stats["descartados_deslocamento"] == 1  # track 5

    # Validar detalhes dos IDs analisados
    trajetorias = stats["trajetorias"]
    t1 = next(t for t in trajetorias if t["track_id"] == 1)
    assert t1["status"] == "Entrando"
    assert t1["deslocamento"] > 100.0

    t2 = next(t for t in trajetorias if t["track_id"] == 2)
    assert t2["status"] == "Saindo"

    t3 = next(t for t in trajetorias if t["track_id"] == 3)
    assert t3["status"] == "Incerto"

    t4 = next(t for t in trajetorias if t["track_id"] == 4)
    assert t4["status"] == "Incerto"


def test_bee_flow_counter_salvar_markdown():
    # Arrange
    area = (500, 300, 650, 450)
    counter = BeeFlowCounter(area_entrada=area, fps=30.0, roi=(100, 0), min_deslocamento=100.0)
    resultados_tracker = {
        1: [{"track_id": 1, "bbox": [50, 50, 70, 70], "conf": 0.9, "class_id": 0}],
        2: [{"track_id": 1, "bbox": [200, 200, 220, 220], "conf": 0.9, "class_id": 0}],
        3: [{"track_id": 1, "bbox": [450, 350, 470, 370], "conf": 0.9, "class_id": 0}],  # centro (460, 360) está na área ajustada (400, 300, 550, 450)
    }

    # Act
    stats = counter.processar(resultados_tracker)
    with tempfile.TemporaryDirectory() as tmpdir:
        md_path = os.path.join(tmpdir, "relatorio_teste.md")
        counter.salvar_relatorio_markdown(md_path, video_name="video_teste.mp4", stats=stats)

        # Assert
        assert os.path.exists(md_path)
        with open(md_path, "r", encoding="utf-8") as f:
            content = f.read()
            assert "Relatório de Contagem" in content
            assert "video_teste.mp4" in content
            assert "Entrando na Colmeia" in content
            assert "Deslocamento" in content
            assert "#1" in content


def test_bee_flow_counter_salvar_markdown_com_metricas_eval():
    # Arrange
    area = (500, 300, 650, 450)
    counter = BeeFlowCounter(area_entrada=area, fps=30.0, roi=(100, 0), min_deslocamento=100.0)
    resultados_tracker = {
        1: [{"track_id": 1, "bbox": [50, 50, 70, 70], "conf": 0.9, "class_id": 0}],
        2: [{"track_id": 1, "bbox": [450, 350, 470, 370], "conf": 0.9, "class_id": 0}],
    }
    stats = counter.processar(resultados_tracker)
    mock_metricas = {
        "TODAS": {
            "mota": 85.5,
            "hota": 74.2,
            "idf1": 88.0,
            "assa": 81.3,
            "deta": 70.1,
            "loca": 89.4,
            "idsw": 2,
            "fp": 3,
            "fn": 5,
        }
    }

    # Act
    with tempfile.TemporaryDirectory() as tmpdir:
        md_path = os.path.join(tmpdir, "relatorio_metricas.md")
        counter.salvar_relatorio_markdown(
            md_path,
            video_name="video_metricas.mp4",
            stats=stats,
            metricas_eval=mock_metricas,
        )

        # Assert
        assert os.path.exists(md_path)
        with open(md_path, "r", encoding="utf-8") as f:
            content = f.read()
            assert "Métricas de Rastreamento (MOT Benchmark)" in content
            assert "85.5%" in content  # MOTA
            assert "74.2%" in content  # HOTA
            assert "88.0%" in content  # IDF1
            assert "81.3%" in content  # AssA (WSA)
            assert "Trocas de Identidade" in content


def test_bee_flow_counter_processar_ground_truth_e_comparativo():
    # Arrange
    import pandas as pd
    area = (500, 300, 650, 450)
    counter = BeeFlowCounter(area_entrada=area, fps=30.0, roi=(100, 0), min_deslocamento=50.0)

    # Criar um DataFrame simulando gt.txt com 2 objetos:
    # Objeto 1: entra na colmeia (origem x=150, y=150 -> destino x=550, y=350 dentro de area_entrada)
    # Objeto 2: ruído estacionário (< 50px deslocamento)
    gt_df = pd.DataFrame([
        # Objeto 1
        [1, 1, 150.0, 150.0, 20.0, 20.0, 1.0, 1, 1.0],
        [2, 1, 350.0, 250.0, 20.0, 20.0, 1.0, 1, 1.0],
        [3, 1, 550.0, 350.0, 20.0, 20.0, 1.0, 1, 1.0],
        # Objeto 2 (ruído estático)
        [1, 2, 200.0, 200.0, 20.0, 20.0, 1.0, 1, 1.0],
        [2, 2, 202.0, 201.0, 20.0, 20.0, 1.0, 1, 1.0],
        [3, 2, 201.0, 203.0, 20.0, 20.0, 1.0, 1, 1.0],
    ], columns=["frame_id", "track_id", "x", "y", "w", "h", "conf", "class_id", "vis"])

    resultados_tracker = {
        1: [{"track_id": 10, "bbox": [50, 150, 70, 170], "conf": 0.9, "class_id": 0}],
        2: [{"track_id": 10, "bbox": [450, 350, 470, 370], "conf": 0.9, "class_id": 0}],
    }
    stats_pred = counter.processar(resultados_tracker)

    # Act
    stats_gt = counter.processar_ground_truth(gt_df)

    with tempfile.TemporaryDirectory() as tmpdir:
        md_path = os.path.join(tmpdir, "relatorio_comparativo.md")
        counter.salvar_relatorio_markdown(
            md_path,
            video_name="video_comp.mp4",
            stats=stats_pred,
            stats_gt=stats_gt,
        )

        # Assert
        assert stats_gt["total_ids"] == 2
        assert stats_gt["descartados_deslocamento"] == 1
        assert stats_gt["total_entrando"] == 1
        assert stats_gt["total_validos"] == 1

        assert os.path.exists(md_path)
        with open(md_path, "r", encoding="utf-8") as f:
            content = f.read()
            assert "Resumo Executivo da Contagem (Predição vs. Ground Truth Real)" in content
            assert "Rastreamento (Predito)" in content
            assert "Ground Truth (Real)" in content
            assert "Acurácia da Contagem (%)" in content
            assert "Registro Granular de Trajetórias Reais (Ground Truth `gt.txt`)" in content


def test_calcular_odometria_e_retidao():
    # Arrange: Trajetória linear de 100px (4 passos de 25px)
    pontos_linha = [(0.0, 0.0), (25.0, 0.0), (50.0, 0.0), (75.0, 0.0), (100.0, 0.0)]
    # Trajetória em ziguezague/jitter (vai e volta, deslocamento ponta a ponta = 10px, odometria = 50px)
    pontos_ziguezague = [(0.0, 0.0), (20.0, 0.0), (5.0, 0.0), (25.0, 0.0), (10.0, 0.0)]

    # Act
    odo_linha = calcular_odometria(pontos_linha)
    desloc_linha = calcular_deslocamento(pontos_linha[0], pontos_linha[-1])
    retidao_linha = calcular_retidao(desloc_linha, odo_linha)

    odo_zig = calcular_odometria(pontos_ziguezague)
    desloc_zig = calcular_deslocamento(pontos_ziguezague[0], pontos_ziguezague[-1])
    retidao_zig = calcular_retidao(desloc_zig, odo_zig)

    # Assert
    assert pytest.approx(odo_linha, 0.001) == 100.0
    assert pytest.approx(desloc_linha, 0.001) == 100.0
    assert pytest.approx(retidao_linha, 0.001) == 1.0  # Linha reta = 100% retidão

    assert pytest.approx(desloc_zig, 0.001) == 10.0
    assert odo_zig > 50.0
    assert retidao_zig < 0.2  # Ziguezague = baixa retidão (< 20%)


def test_calcular_raio_dispersao():
    # Arrange: Pontos concentrados em torno de (100, 100) com oscilação máxima de 5px (simulando sentinela com jitter)
    pontos_sentinela = [
        (100.0, 100.0),
        (102.0, 98.0),
        (99.0, 103.0),
        (101.0, 101.0),
        (98.0, 99.0),
    ]
    # Pontos de voo livre cruzando a cena de (50, 50) a (450, 450)
    pontos_voo = [
        (50.0, 50.0),
        (150.0, 150.0),
        (250.0, 250.0),
        (350.0, 350.0),
        (450.0, 450.0),
    ]

    # Act
    raio_rms_sentinela, raio_max_sentinela = calcular_raio_dispersao(pontos_sentinela)
    raio_rms_voo, raio_max_voo = calcular_raio_dispersao(pontos_voo)

    # Assert
    assert raio_rms_sentinela < 5.0
    assert raio_max_sentinela < 6.0

    assert raio_rms_voo > 100.0
    assert raio_max_voo > 200.0


def test_bee_flow_counter_metodo_odometria_filtra_jitter_estatico():
    # Arrange
    area = (500, 300, 650, 450)
    # Contador usando o método de odometria com retidão mínima de 0.40
    counter = BeeFlowCounter(
        area_entrada=area,
        fps=30.0,
        metodo_estatico="odometria",
        min_retidao=0.40,
        min_frames_vida=3,
    )

    # Track 1: Voo reto entrando (retidão ~ 1.0) -> Deve ser APROVADO
    # Track 2: Abelha sentinela oscilando no mesmo lugar (vai e volta, retidão < 0.25) -> Deve ser DESCARTADA
    resultados_tracker = {
        1: [
            {"track_id": 1, "bbox": [90, 90, 110, 110], "conf": 0.9},    # (100, 100)
            {"track_id": 2, "bbox": [540, 340, 560, 360], "conf": 0.9},  # (550, 350)
        ],
        2: [
            {"track_id": 1, "bbox": [300, 200, 320, 220], "conf": 0.9},  # (310, 210)
            {"track_id": 2, "bbox": [580, 380, 600, 400], "conf": 0.9},  # (590, 390) - andou 56px
        ],
        3: [
            {"track_id": 1, "bbox": [540, 340, 560, 360], "conf": 0.9},  # (550, 350) - centro dentro
            {"track_id": 2, "bbox": [545, 345, 565, 365], "conf": 0.9},  # (555, 355) - voltou! desloc líquido ~7px
        ],
    }

    # Act
    stats = counter.processar(resultados_tracker)

    # Assert
    assert stats["metodo_estatico"] == "odometria"
    assert stats["total_entrando"] == 1  # Track 1 entrou
    assert stats["descartados_deslocamento"] == 1  # Track 2 descartado por baixa retidão
    t1 = stats["trajetorias"][0]
    assert t1["track_id"] == 1
    assert t1["retidao"] > 0.8


def test_bee_flow_counter_metodo_dispersao_filtra_jitter_estatico():
    # Arrange
    area = (500, 300, 650, 450)
    # Contador usando o método de dispersão com raio RMS mínimo de 15.0 px
    counter = BeeFlowCounter(
        area_entrada=area,
        fps=30.0,
        metodo_estatico="dispersao",
        min_raio_dispersao=15.0,
        min_frames_vida=3,
    )

    # Track 1: Voo cruzando cena (raio RMS > 100px) -> APROVADO
    # Track 2: Sentinela no orifício com micro-jitter < 5px -> DESCARTADA
    resultados_tracker = {
        1: [
            {"track_id": 1, "bbox": [90, 90, 110, 110], "conf": 0.9},
            {"track_id": 2, "bbox": [540, 340, 560, 360], "conf": 0.9},  # (550, 350)
        ],
        2: [
            {"track_id": 1, "bbox": [300, 200, 320, 220], "conf": 0.9},
            {"track_id": 2, "bbox": [542, 342, 562, 362], "conf": 0.9},  # (552, 352)
        ],
        3: [
            {"track_id": 1, "bbox": [540, 340, 560, 360], "conf": 0.9},
            {"track_id": 2, "bbox": [539, 339, 559, 359], "conf": 0.9},  # (549, 349)
        ],
    }

    # Act
    stats = counter.processar(resultados_tracker)

    # Assert
    assert stats["metodo_estatico"] == "dispersao"
    assert stats["total_entrando"] == 1
    assert stats["descartados_deslocamento"] == 1
    t1 = stats["trajetorias"][0]
    assert t1["raio_dispersao"] > 50.0


def test_bee_flow_counter_comparar_metodos():
    # Arrange
    area = (500, 300, 650, 450)
    counter = BeeFlowCounter(area_entrada=area, fps=30.0, min_deslocamento=30.0, min_frames_vida=3)
    resultados_tracker = {
        1: [{"track_id": 1, "bbox": [90, 90, 110, 110], "conf": 0.9}],
        2: [{"track_id": 1, "bbox": [300, 200, 320, 220], "conf": 0.9}],
        3: [{"track_id": 1, "bbox": [540, 340, 560, 360], "conf": 0.9}],
    }

    # Act
    comp = counter.comparar_metodos(resultados_tracker)

    # Assert
    assert "resultados_por_metodo" in comp
    assert "tabela_comparativa" in comp
    assert len(comp["tabela_comparativa"]) == 3
    metodos_na_tabela = [r["metodo"] for r in comp["tabela_comparativa"]]
    assert "euclidiano" in metodos_na_tabela
    assert "odometria" in metodos_na_tabela
    assert "dispersao" in metodos_na_tabela
