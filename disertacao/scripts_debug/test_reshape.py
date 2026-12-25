import os
import cv2
import numpy as np
from hailo_platform import (
    HEF, VDevice, HailoStreamInterface, ConfigureParams,
    InputVStreamParams, OutputVStreamParams, FormatType, InferVStreams
)

val_dir = "/home/pi5/Desktop/melipona-tracking/Datasets/em_treino/valid/images"
target_img = "2025_12_12_h10_M30_S55_frame3680_jpg.rf.4ac18dc113277db169f995220fdb359e.jpg"
img = cv2.imread(os.path.join(val_dir, target_img))
resized = cv2.resize(img, (736, 736))
tensor = np.expand_dims(cv2.cvtColor(resized, cv2.COLOR_BGR2RGB), axis=0)

model_path = "disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef"
hef = HEF(model_path)
target = VDevice()
params = ConfigureParams.create_from_hef(hef, interface=HailoStreamInterface.PCIe)
net_group = target.configure(hef, params)[0]
in_params = InputVStreamParams.make_from_network_group(net_group, format_type=FormatType.UINT8)
out_params = OutputVStreamParams.make_from_network_group(net_group, format_type=FormatType.FLOAT32)
in_name = hef.get_input_vstream_infos()[0].name

with net_group.activate():
    with InferVStreams(net_group, in_params, out_params) as pipeline:
        raw = pipeline.infer({in_name: tensor})

raw_v = raw['yolo26n/format_conversion13']
print("raw shape:", raw_v.shape) # (1, 1, 6, 11109)

# Hipótese A: a forma real é (11109, 6)
v_reshaped = raw_v.reshape(-1, 6)
print("Reshaped (-1, 6):")
print("  Min:", v_reshaped.min(axis=0))
print("  Max:", v_reshaped.max(axis=0))

# Hipótese B: a forma real é (6, 11109)
v_6_11 = raw_v.reshape(6, -1)
print("\nReshaped (6, -1):")
print("  Min:", v_6_11.min(axis=1))
print("  Max:", v_6_11.max(axis=1))

# Verifica se existe qualquer valor > 0.1 nas colunas de v_reshaped:
for col in range(6):
    col_data = v_reshaped[:, col]
    print(f"Col {col} em (-1, 6): min={col_data.min():.4f}, max={col_data.max():.4f}, >0.25: {(col_data > 0.25).sum()}")
