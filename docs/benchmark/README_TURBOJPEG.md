# Guia de Instalação e Configuração da LibTurboJPEG e PyTurboJPEG

Este documento instrui como instalar e configurar a biblioteca C **libturbojpeg** e seu binding Python **PyTurboJPEG** no ambiente do projeto.

A aceleração por instruções SIMD/AVX2 da `libturbojpeg` reduz significativamente o tempo de codificação e decodificação de imagens JPEG na CPU, otimizando o throughput do pipeline no *Slicer* e no *Producer*.

---

## 📋 Requisito do PyTurboJPEG no Python

No arquivo `requirements.txt`, assegure-se de que a biblioteca Python esteja limitada à versão 1.x para manter compatibilidade com instalações da `libjpeg-turbo` 2.x:

```txt
PyTurboJPEG<2.0.0
```

---

## 🛠️ Métodos de Instalação

Escolha uma das opções abaixo de acordo com as permissões de usuário disponíveis no seu servidor/sistema.

---

### Método 1: Instalação Padrão (Com permissão `sudo` / `root`)

Caso você tenha privilégios de administrador no sistema:

```bash
# 1. Atualizar repositórios e instalar a biblioteca do sistema
sudo apt-get update
sudo apt-get install -y libturbojpeg0-dev libjpeg-turbo8-dev

# 2. Ativar o seu ambiente virtual Python
source .venv_mota/bin/activate

# 3. Instalar o pacote Python
pip install "PyTurboJPEG<2.0.0"
```

---

### Método 2: Instalação Local na User Home (Sem `sudo` / Sem `root`)

Caso esteja rodando em um servidor compartilhado sem acesso root, você pode baixar, extrair o pacote `.deb` diretamente na sua diretório home (`~/.local`) e mapear as variáveis de ambiente.

#### Passo 1: Como descobrir o nome exato do pacote no repositório

Como os nomes das bibliotecas podem mudar entre versões do Ubuntu (ex: `libturbojpeg0`, `libturbojpeg`, `libturbojpeg0t64`), utilize os comandos de busca do `apt-cache`:

```bash
# Buscar pacotes relacionados a turbojpeg
apt-cache search turbojpeg
```

Exemplo de saída esperada:
```text
libturbojpeg - TurboJPEG runtime library - SIMD optimized
libturbojpeg-java - Java bindings for the TurboJPEG library
libturbojpeg0-dev - Development files for the TurboJPEG library
```

#### Passo 2: Baixar e extrair os pacotes na diretório `~/.local`

```bash
# 1. Criar e acessar a pasta de bibliotecas locais
mkdir -p ~/.local/lib
cd ~/.local

# 2. Baixar a biblioteca C do repositório (use o nome encontrado na busca do Passo 1)
apt-get download libturbojpeg
apt-get download libjpeg-turbo8

# 3. Extrair os pacotes na pasta ~/.local sem usar sudo
dpkg-deb -x libturbojpeg_*.deb ~/.local/
dpkg-deb -x libjpeg-turbo8_*.deb ~/.local/
```

#### Passo 3: Configurar as variáveis de ambiente

Adicione os caminhos das bibliotecas locais ao seu arquivo `~/.bashrc`:

```bash
echo 'export LD_LIBRARY_PATH=$HOME/.local/usr/lib/x86_64-linux-gnu:$HOME/.local/usr/lib:$LD_LIBRARY_PATH' >> ~/.bashrc
source ~/.bashrc
```

#### Passo 4: Instalar o pacote Python e testar no ambiente virtual

```bash
# 1. Navegar até a pasta do projeto e ativar o venv
cd ~/melipona-tracking
source .venv_mota/bin/activate

# 2. Instalar o PyTurboJPEG compatível
pip install "PyTurboJPEG<2.0.0"
```

---

## 🧪 Validação da Instalação

Para garantir que a biblioteca nativa C foi carregada com sucesso pelo Python, execute o script de teste:

```bash
python3 -c "
from turbojpeg import TurboJPEG
try:
    jpeg = TurboJPEG()
    print('✅ PyTurboJPEG carregado e funcionando com SUCESSO!')
except Exception as e:
    print('❌ Erro ao carregar PyTurboJPEG:', e)
"
```

Se o retorno for **`✅ PyTurboJPEG carregado e funcionando com SUCESSO!`**, o pipeline estará pronto para processar imagens com aceleração SIMD na CPU.

---

## 🔍 Resolução de Problemas (Troubleshooting)

### Erro: `Unable to locate turbojpeg library automatically` ou OpenCV fallback ativo

Se você instalou a biblioteca localmente (Método 2) e o benchmark exibir um aviso como `Não foi possível inicializar TurboJPEG. Usando OpenCV fallback.`, a variável `LD_LIBRARY_PATH` pode não estar carregada na sua sessão atual do terminal.

1. **Verifique se a variável está configurada na sessão atual:**
   ```bash
   echo $LD_LIBRARY_PATH
   ```
   A saída deve conter o caminho local da biblioteca (ex: `/home/marcos.veniciu/.local/usr/lib/x86_64-linux-gnu`).

2. **Carregue manualmente na sessão atual do terminal:**
   Se a variável estiver vazia ou não contiver o caminho, force a exportação antes de rodar o benchmark:
   ```bash
   export LD_LIBRARY_PATH=$HOME/.local/usr/lib/x86_64-linux-gnu:$HOME/.local/usr/lib:$LD_LIBRARY_PATH
   ```

3. **Verifique se o arquivo `.so` existe no local correto:**
   ```bash
   ls -la $HOME/.local/usr/lib/x86_64-linux-gnu/libturbojpeg.so*
   ```

