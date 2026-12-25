import onnx

model = onnx.load("disertacao/modelos_raspberry/yolo26n_batch1.onnx")
print("Outputs do ONNX:")
for out in model.graph.output:
    dims = [d.dim_value for d in out.type.tensor_type.shape.dim]
    print(f"  Name: {out.name}, Shape: {dims}")

print("\nNós com Transpose ou Concat no final:")
for node in model.graph.node:
    if "Transpose" in node.name or "Concat" in node.name or "Detect" in node.name or "model.23" in node.name:
        if any(term in node.name for term in ["Transpose", "Concat", "Sigmoid", "Conv"]):
            print(f"  Op: {node.op_type:10} | Name: {node.name}")
