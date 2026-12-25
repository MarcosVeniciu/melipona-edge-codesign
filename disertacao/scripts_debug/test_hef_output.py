import os
import cv2
import numpy as np
from hailo_platform import (
    HEF, VDevice, HailoStreamInterface, ConfigureParams,
    InputVStreamParams, OutputVStreamParams, FormatType, InferVStreams
)

val_dir = "/home/pi5/Desktop/melipona-tracking/Datasets/em_treino/valid/images"
imgs = [f for f in os.listdir(val_dir) if f.endswith(('.jpg', '.png'))]
img_path = os.path.join(val_dir, imgs[0])
img = cv2.imread(img_path)

model_path = "disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef"
hef = HEF(model_path)
target = VDevice()
params = ConfigureParams.create_from_hef(hef, interface=HailoStreamInterface.PCIe)
net_group = target.configure(hef, params)[0]
in_params = InputVStreamParams.make_from_network_group(net_group, format_type=FormatType.UINT8)
out_params = OutputVStreamParams.make_from_network_group(net_group, format_type=FormatType.FLOAT32)

in_name = hef.get_input_vstream_infos()[0].name
resized = cv2.resize(img, (736, 736))
tensor = np.expand_dims(resized, axis=0)

with net_group.activate():
    with InferVStreams(net_group, in_params, out_params) as pipeline:
        raw = pipeline.infer({in_name: tensor})

v = raw['yolo26n/format_conversion13'].squeeze()
print("yolo26n shape squeezed:", v.shape) # (6, 11109)
for ch in range(v.shape[0]):
    channel_data = v[ch]
    print(f"Canal {ch}: min={channel_data.min():.4f}, max={channel_data.max():.4f}, mean={channel_data.mean():.4f}, sample={channel_data[:5]}")
