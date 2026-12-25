#!/usr/bin/env bash
set -e

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"
mkdir -p "$BASE_DIR/disertacao/testes_gpu"

# Prioriza o Python do ambiente virtual se disponível, senão usa o python do sistema
if [ -f "$BASE_DIR/.venv_mota/bin/python" ]; then
    PYTHON="$BASE_DIR/.venv_mota/bin/python -u"
elif [ -f "$BASE_DIR/venv_mota/bin/python" ]; then
    PYTHON="$BASE_DIR/venv_mota/bin/python -u"
elif [ -f "$BASE_DIR/.venv/bin/python" ]; then
    PYTHON="$BASE_DIR/.venv/bin/python -u"
elif command -v python3 &>/dev/null; then
    PYTHON="python3 -u"
else
    PYTHON="python -u"
fi

echo "======================================================================"
echo "🚀 INICIANDO SUÍTE SEQUENCIAL DE BATERIAS DE TESTE GPU (CUDA)"
echo "Data de início: $(date)"
echo "Ambiente Python: $PYTHON"
echo "Diretório de saída: $BASE_DIR/disertacao/testes_gpu"
echo "======================================================================"

echo ""
echo "----------------------------------------------------------------------"
echo "📌 [ETAPA 1/4] BATERIA DE AVALIAÇÃO DE INFERÊNCIA PURA (7 MODELOS)"
echo "Arquivo: disertacao/baterias_gpu/bateria_gpu_inferencia.yaml"
echo "----------------------------------------------------------------------"
$PYTHON src/inferencia/avaliar_modelo_validacao.py --bateria-yaml disertacao/baterias_gpu/bateria_gpu_inferencia.yaml

echo ""
echo "----------------------------------------------------------------------"
echo "📌 [ETAPA 2/4] BATERIA DE AUDITORIA FORENSE (720x720 ROI)"
echo "Arquivo: disertacao/baterias_gpu/bateria_gpu_auditoria.yaml"
echo "----------------------------------------------------------------------"
$PYTHON src/auditorias/auditoria_deteccao.py --bateria-yaml disertacao/baterias_gpu/bateria_gpu_auditoria.yaml

echo ""
echo "----------------------------------------------------------------------"
echo "📌 [ETAPA 3/4] BATERIA DE AVALIAÇÃO MOTA E TRACKING (20 CENÁRIOS)"
echo "Arquivo: disertacao/baterias_gpu/bateria_gpu_mota.yaml"
echo "----------------------------------------------------------------------"
$PYTHON src/mota_eval/avaliar_mota_gpu.py --bateria-yaml disertacao/baterias_gpu/bateria_gpu_mota.yaml

echo ""
echo "----------------------------------------------------------------------"
echo "📌 [ETAPA 4/4] BATERIA DE ESTRESSE E ESCALABILIDADE DE LOTE GPU (ATÉ 2048)"
echo "Arquivo: disertacao/baterias_gpu/bateria_stress_gpu.yaml"
echo "----------------------------------------------------------------------"
$PYTHON src/teste_stress_GPU/stress_benchmark_gpu.py --bateria-yaml disertacao/baterias_gpu/bateria_stress_gpu.yaml

echo ""
echo "======================================================================"
echo "🎉 SUÍTE COMPLETA DE BATERIAS GPU FINALIZADA COM SUCESSO!"
echo "Data de conclusão: $(date)"
echo "Resultados consolidados em: $BASE_DIR/disertacao/testes_gpu"
echo "======================================================================"
