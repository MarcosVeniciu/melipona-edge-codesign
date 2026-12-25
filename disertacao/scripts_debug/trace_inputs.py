with open("disertacao/modelos_raspberry/yolo26n_batch1.onnx", "rb") as f:
    c = f.read()

import re

for node in ["/model.23/Concat_3", "/model.23/Split"]:
    pos = 0
    while True:
        idx = c.find(node.encode(), pos)
        if idx == -1: break
        snippet = c[max(0, idx-100):min(len(c), idx+150)]
        clean = "".join(chr(b) if 32 <= b <= 126 else " " for b in snippet)
        print(f"[{node}] {clean}")
        pos = idx + len(node) + 1
