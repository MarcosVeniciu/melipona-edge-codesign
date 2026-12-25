# Configuração do Ambiente Hailo-8/8L NPU na Raspberry Pi 5

Este guia instrui o passo a passo completo para configurar o suporte ao acelerador de IA **Hailo-8** / **Hailo-8L** (Raspberry Pi AI Kit / HAT+) do zero em uma nova Raspberry Pi 5 rodando Raspberry Pi OS (64-bit Bookworm).

---

## 1. Ativação da Interface PCIe Gen 3

O Raspberry Pi AI Kit utiliza o conector PCIe FPC da Raspberry Pi 5.

1. Edite o arquivo de inicialização do sistema:
   ```bash
   sudo nano /boot/firmware/config.txt
   ```
2. Adicione as seguintes linhas ao final do arquivo:
   ```ini
   # Ativa PCIe Gen 3 para o acelerador Hailo-8L / HAT+
   dtparam=nvme
   dtparam=pciex1_gen=3
   ```
3. Salve e reinicie a placa:
   ```bash
   sudo reboot
   ```

---

## 2. Instalação dos Drivers de Sistema e SDK HailoRT

Após reiniciar, instale a pilha de software nativa do Hailo via repositórios oficiais da Raspberry Pi:

```bash
sudo apt update
sudo apt install -y hailo-all
```

Este comando instala:
- Driver de Kernel PCIe (`hailo-pci`)
- Firmware do módulo Hailo-8L
- HailoRT Daemon e utilitário CLI (`hailortcli`)
- Módulo Python nativo do sistema (`python3-hailort` / `hailo_platform`)

### Verificação do Hardware
Execute o comando de identificação do chip:
```bash
hailortcli fw-control identify
```
*Saída esperada:*
```text
Executing on device: 0000:01:00.0
Device Network Handshake completed successfully
Device Architecture: HAILO8L
...
```

---

## 3. Criação e Configuração do Ambiente Virtual (`.venv_raspberry`)

Para evitar conflitos entre as dependências Python do projeto e o SDK nativo da Hailo, padronizamos o uso do ambiente **`.venv_raspberry`**.

### Passo 3.1: Criar o ambiente virtual
Navegue até a raiz do projeto e crie o ambiente Python 3.11:
```bash
cd ~/melipona-tracking
python3 -m venv .venv_raspberry
```

### Passo 3.2: Configurar o arquivo `hailo.pth`
O ambiente virtual precisa enxergar a extensão binária C/C++ `_pyhailort.so` instalada pelo sistema operacional. Execute o comando abaixo para criar o ponteiro de caminhos:

```bash
cat <<EOF > .venv_raspberry/lib/python3.11/site-packages/hailo.pth
/usr/local/lib/python3.11/dist-packages
/usr/lib/python3/dist-packages
/usr/lib/python3.11/dist-packages
EOF
```

### Passo 3.3: Ativar a venv e instalar dependências
```bash
source .venv_raspberry/bin/activate
pip install --upgrade pip
pip install -r requirements_raspberry.txt
```

> [!CAUTION]
> **NUNCA ATUALIZE O NUMPY PARA A VERSÃO 2.X!**
> O SDK nativo Hailo exige `numpy<2.0.0`. O arquivo `requirements_raspberry.txt` já possui essa trava garantida.

---

## 4. Testando a Inferência no Acelerador Hailo NPU

Com o ambiente ativado, você pode testar a inferência e avaliação dos modelos `.hef`:

### Avaliação de Validação no Hailo:
```bash
python src/inferencia/avaliar_modelo_validacao_hef.py --bateria-yaml src/inferencia/bateria_hef.yaml
```

### Avaliação MOTA com Rastreador e SAHI no Hailo:
```bash
python src/mota_eval/avaliar_mota_hef.py --bateria-yaml src/mota_eval/bateria_mota_hef.yaml
```
