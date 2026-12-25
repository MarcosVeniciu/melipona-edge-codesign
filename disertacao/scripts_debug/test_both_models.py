import os
import cv2
import numpy as np
from hailo_platform import (
    HEF, VDevice, HailoStreamInterface, ConfigureParams,
    InputVStreamParams, OutputVStreamParams, FormatType, InferVStreams
)

val_dir = "/home/pi5/Desktop/melipona-tracking/Datasets/em_treino/valid/images"
target_img = "2025_12_12_h10_M30_S55_frame3680_jpg.rf.4ac18dc113277db169f995220fdb359e.jpg"
img_path = os.path.join(val_dir, target_img)
if not os.path.exists(img_path):
    print("Imagem alvo não encontrada, pegando primeira")
    img_path = os.path.join(val_dir, os.listdir(val_dir)[0])

img = cv2.imread(img_path)
print(f"Testando na imagem: {os.path.basename(img_path)}")

def test_model(model_name, model_path):
    print("\n" + "="*60)
    print(f"Modelo: {model_name}")
    hef = HEF(model_path)
    target = VDevice()
    params = ConfigureParams.create_from_hef(hef, interface=HailoStreamInterface.PCIe)
    net_group = target.configure(hef, params)[0]
    in_params = InputVStreamParams.make_from_network_group(net_group, format_type=FormatType.UINT8)
    out_params = OutputVStreamParams.make_from_network_group(net_group, format_type=FormatType.FLOAT32)

    in_name = hef.get_input_vstream_infos()[0].name
    resized = cv2.resize(img, (736, 736))
    img_rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    tensor = np.expand_dims(img_rgb, axis=0)

    with net_group.activate():
        with InferVStreams(net_group, in_params, out_params) as pipeline:
            raw = pipeline.infer({in_name: tensor})

    for k, v in raw.items():
        print(f"  Key: {k}, Shape: {v.shape}")
        flat = v.flatten()
        print(f"    Min: {v.min():.4f}, Max: {v.max():.4f}, AbsMax: {np.abs(v).max():.4f}")
        if v.ndim == 4 and v.shape[2] == 6:
            # (1, 1, 6, 11109)
            s = v.squeeze()
            for ch in range(6):
                c_data = s[ch]
                print(f"    Canal {ch}: min={c_data.min():.4f}, max={c_data.max():.4f}, non_zero={np.count_nonzero(c_data)}")
        elif v.ndim == 4 and v.shape[-1] in [2, 4]:
            s = v.reshape(-1, v.shape[-1])
            print(f"    Reshaped (-1, {v.shape[-1]}): min={s.min():.4f}, max={s.max():.4f}, top 3 max:\n{np.sort(s.max(axis=0))}")

test_model("yolo26n_standard", "disertacao/modelos_raspberry/yolo26n_batch1_nivel_3.hef")
test_model("yolo26n_custom", "disertacao/modelos_raspberry/yolo26n_custom_batch1_nivel_3.hef")
