# Solução de Incompatibilidade HailoRT NPU e NumPy (Métricas Zeradas / High FPS)

Este documento registra a causa raiz e a solução técnica do problema em que os testes de avaliação de modelos `.hef` no acelerador Hailo-8L NPU (Raspberry Pi 5) resultavam em **métricas zeradas (Precision/Recall/F1/mAP = 0.0)** e **FPS excessivamente alto (400.000+ FPS)**.

---

## 🔍 Causa Raiz

### 1. Incompatibilidade da C-API do NumPy 2.x com `_pyhailort.so`
- A biblioteca C/C++ nativa do SDK Hailo (`_pyhailort.cpython-311-aarch64-linux-gnu.so` localizada em `/usr/lib/python3/dist-packages/hailo_platform/pyhailort/`) foi compilada utilizando a C-API do **NumPy 1.x**.
- Quando o ambiente virtual Python utiliza o **NumPy 2.x** (como o NumPy 2.2.6), a estrutura de ponteiros de memória C `PyArrayObject` sofre alterações binárias que quebram o envio do buffer da imagem para o driver PCIe da Hailo.
- O driver emitia o erro:
  `[HailoRT] [error] CHECK failed - Memory size of vstream yolo26n/input_layer1 does not match the frame count! (Expected 1228800, got 0)`
- Como o script capturava a exceção de fallback, a inferência retornava uma lista vazia `[]` em `0.0 ms`. A função de métricas interpretava 0 detecções, gerando métricas 0.0 e FPS infinito/inflacionado.

### 2. Modelo HEF sem NMS Integrado
- Os arquivos `.hef` compilados sem a camada Hailo NMS integrada no Dataflow Compiler retornam 2 tensores brutos float32:
  - `yolo26n/ne_activation_activation3`: Probabilidades das classes `(1, 1, 8400, num_classes)`
  - `yolo26n/concat20`: Offsets de caixas delimitadoras `(1, 1, 8400, 4)`
- O código original esperava a estrutura de saída do Hailo Model Zoo (lista post-processada de 80 elementos), o que resultava em 0 detecções válidas.

---

## 🛠️ Solução Aplicada

### 1. Restrição de Versão do NumPy
O arquivo `requirements_raspberry.txt` foi configurado para travar rigorosamente a versão do NumPy abaixo de 2.0:
```text
numpy>=1.24.0,<2.0.0
```
*(No Raspberry Pi OS Bookworm, recomenda-se vincular ao NumPy 1.24.2 ou instalar NumPy 1.26.4)*.

### 2. Vinculação das Bibliotecas de Sistema (`hailo.pth`)
Para garantir que o ambiente virtual `.venv_raspberry` acesse as extensões `.so` compiladas do sistema sem poluir com bibliotecas conflitantes, criamos o arquivo `.venv_raspberry/lib/python3.11/site-packages/hailo.pth`:
```text
/usr/local/lib/python3.11/dist-packages
/usr/lib/python3/dist-packages
/usr/lib/python3.11/dist-packages
```

### 3. Decodificação Vetorizada de Tensores YOLOv8/v11
Implementamos uma função de decodificação no `HailoRunner` que mapeia os tensores brutos para coordenadas reais de imagem através dos grids de âncoras/strides `(80x80, 40x40, 20x20)`:

$$\text{x1} = (\text{anchor}_x - \text{box}_0) \times \text{stride}$$
$$\text{y1} = (\text{anchor}_y - \text{box}_1) \times \text{stride}$$
$$\text{x2} = (\text{anchor}_x + \text{box}_2) \times \text{stride}$$
$$\text{y2} = (\text{anchor}_y + \text{box}_3) \times \text{stride}$$

Seguido de Non-Maximum Suppression (NMS) via `cv2.dnn.NMSBoxes`.

---

## ⚡ Resultados Obtidos

Após a aplicação da solução, a avaliação gerou resultados reais e confiáveis:
- **Latência média**: ~13 a 17 ms por frame.
- **Throughput real NPU**: ~58 a 73 FPS.
- **Precision (bee)**: ~0.630
- **Recall (bee)**: ~0.8306
- **mAP@0.5 (bee)**: ~0.7634
