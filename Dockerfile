FROM ultralytics/ultralytics:latest

# Define o diretório de trabalho padrão
WORKDIR /workspace/melipona-tracking

# Copia apenas o requirements primeiro para aproveitar o cache do Docker
COPY requirements.txt /tmp/requirements.txt

# Instala as bibliotecas de forma definitiva na imagem
RUN pip install --no-cache-dir -r /tmp/requirements.txt
