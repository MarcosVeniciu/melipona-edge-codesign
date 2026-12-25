#!/usr/bin/env bash
set -e

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"

PYTHON="$BASE_DIR/venv_mota/bin/python -u"

echo "======================================================================"
echo "🚀 INICIANDO SUÍTE SEQUENCIAL DE TESTES HEF (HAILO-8L NPU)"
echo "Data de início: $(date)"
echo "Ambiente: $PYTHON"
echo "======================================================================"

echo ""
echo "----------------------------------------------------------------------"
echo "📌 [ETAPA 1/4] BATERIA DE AVALIAÇÃO DE INFERÊNCIA PURA (DATASET OFICIAL)"
echo "Arquivo: disertacao/baterias_hef/bateria_hef_inferencia.yaml"
echo "----------------------------------------------------------------------"
$PYTHON src/inferencia/avaliar_modelo_validacao_hef.py --bateria-yaml disertacao/baterias_hef/bateria_hef_inferencia.yaml

echo ""
echo "----------------------------------------------------------------------"
echo "📌 [ETAPA 2/4] BATERIA DE AUDITORIA FORENSE"
echo "Arquivo: disertacao/baterias_hef/bateria_hef_auditoria.yaml"
echo "----------------------------------------------------------------------"
$PYTHON src/auditorias/auditoria_deteccao.py --bateria-yaml disertacao/baterias_hef/bateria_hef_auditoria.yaml

echo ""
echo "----------------------------------------------------------------------"
echo "📌 [ETAPA 3/4] BATERIA DE AVALIAÇÃO MOTA E TRACKING"
echo "Arquivo: disertacao/baterias_hef/bateria_hef_mota.yaml"
echo "----------------------------------------------------------------------"
$PYTHON src/mota_eval/avaliar_mota_hef.py --bateria-yaml disertacao/baterias_hef/bateria_hef_mota.yaml

echo ""
echo "----------------------------------------------------------------------"
echo "📌 [ETAPA 4/4] BATERIA DE ESTRESSE E THROUGHPUT NPU"
echo "Arquivo: disertacao/baterias_hef/bateria_stress_throughput.yaml"
echo "----------------------------------------------------------------------"
$PYTHON src/teste_stress_NPU/stress_benchmark_npu.py --bateria-yaml disertacao/baterias_hef/bateria_stress_throughput.yaml

echo ""
echo "======================================================================"
echo "🎉 SUÍTE COMPLETA DE BATERIAS FINALIZADA COM SUCESSO!"
echo "Data de conclusão: $(date)"
echo "======================================================================"
