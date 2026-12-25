with open("disertacao/modelos_raspberry/yolo26n_batch1.onnx", "rb") as f:
    c = f.read()

import re
nodes = re.findall(rb'name: "(/model\.23/[^"]+)"', c)
if not nodes:
    # tenta encontrar sem 'name: '
    nodes = re.findall(rb'(/model\.23/[a-zA-Z0-9_\.]+)', c)

unique_nodes = sorted(list(set(n.decode('latin1', errors='ignore') for n in nodes)))
print(f"Total de nós encontrados: {len(unique_nodes)}")
for n in unique_nodes:
    if any(k in n for k in ["Concat", "Split", "Transpose", "Reshape"]):
        print(" ->", n)
