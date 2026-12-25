import onnx

model = onnx.load("/home/marcos.veniciu/melipona-traking-hailo/shared_with_docker/dicertacao/yolo26n_custom_batch1.onnx")
print("Nós Conv da camada model.7:")
for node in model.graph.node:
    if "model.7" in node.name and ("Conv" in node.name or "Conv" in node.op_type):
        print(f"  {node.op_type}: {node.name}")


