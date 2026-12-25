import re

with open("disertacao/modelos_raspberry/yolo26n_batch1.onnx", "rb") as f:
    content = f.read()

# Procura qualquer nó que use /model.23/Transpose como input
idx = content.find(b"/model.23/Transpose")
while idx != -1:
    snippet = content[max(0, idx-50):min(len(content), idx+150)]
    # filtra strings imprimíveis
    clean = "".join(chr(b) if 32 <= b <= 126 else " " for b in snippet)
    print("Snippet:", clean)
    idx = content.find(b"/model.23/Transpose", idx + 20)
