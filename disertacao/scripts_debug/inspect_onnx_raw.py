import re

with open("disertacao/modelos_raspberry/yolo26n_batch1.onnx", "rb") as f:
    content = f.read()

# Procura strings que comecem com /model.23 ou contenham Concat, Transpose, Sigmoid
matches = set(re.findall(rb'/model\.23/[a-zA-Z0-9_\./]+', content))
print(f"Total de nós encontrados na model.23: {len(matches)}")
for m in sorted(matches):
    s = m.decode('latin1', errors='ignore')
    if any(k in s for k in ["Transpose", "Concat", "Sigmoid", "Conv", "Detect", "one2one", "one2many"]):
        print(" ", s)
