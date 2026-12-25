import os
import cv2
import numpy as np
from hailo_platform import (
    HEF, VDevice, HailoStreamInterface, ConfigureParams,
    InputVStreamParams, OutputVStreamParams, FormatType, InferVStreams
)

val_dir = "/home/pi5/Desktop/melipona-tracking/Datasets/em_treino/valid/images"
imgs = [f for f in os.listdir(val_dir) if f.endswith(('.jpg', '.png'))]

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
        for idx in range(min(5, len(imgs))):
            img_p = os.path.join(val_dir, imgs[idx])
            img = cv2.imread(img_p)
            resized = cv2.resize(img, (736, 736))
            tensor = np.expand_dims(resized, axis=0)
            raw = pipeline.infer({in_name: tensor})
            v = raw['yolo26n/format_conversion13'].squeeze()
            print(f"Img {idx} ({imgs[idx][:25]}):")
            for c in range(6):
                data = v[c]
                non_zero = np.count_nonzero(data)
                gt_zero = (data > 0).sum()
                lt_zero = (data < 0).sum()
                print(f"  C{c}: min={data.min():.4f}, max={data.max():.4f}, non_zeros={non_zero}, >0: {gt_zero}, <0: {lt_zero}")
