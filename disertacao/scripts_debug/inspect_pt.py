import torch
from ultralytics import YOLO

pt_path = "Modelos/dataset_v20/yolo26n/treino_normal/2026-10-09-H02-M52/weights/best.pt"
model = YOLO(pt_path)
print("Classes do modelo:", model.names)
print("Tipo do modelo:", type(model.model))
detect = model.model.model[-1]
print("Detect layer:", type(detect))
print("Detect attributes:", dir(detect))
if hasattr(detect, 'nc'):
    print("Num classes:", detect.nc)
if hasattr(detect, 'nl'):
    print("Num layers (scales):", detect.nl)
if hasattr(detect, 'stride'):
    print("Strides:", detect.stride)
