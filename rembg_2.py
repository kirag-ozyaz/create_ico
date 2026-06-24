from pathlib import Path

from rembg import remove, new_session
from PIL import Image

# Скачать модель вручную при проблемах с сетью:
# C:\Users\kirag\.u2net\
# u2net.onnx — https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx
# Остальные модели скачиваются автоматически при первом запуске варианта.

INPUT = "cpo_r_1.png"
PNG_DIR = Path("png")
PNG_DIR.mkdir(exist_ok=True)

# (имя файла, модель, параметры remove)
VARIANTS = [
    (
        "cpo_r_output_01_u2net_default.png",
        "u2net",
        {},
    ),
    (
        "cpo_r_output_02_birefnet_postprocess.png",
        "birefnet-general",
        {"post_process_mask": True},
    ),
    (
        "cpo_r_output_03_birefnet_alpha_postprocess.png",
        "birefnet-general",
        {
            "alpha_matting": True,
            "alpha_matting_foreground_threshold": 240,
            "alpha_matting_background_threshold": 10,
            "alpha_matting_erode_size": 10,
            "post_process_mask": True,
        },
    ),
    (
        "cpo_r_output_04_bria_postprocess.png",
        "bria-rmbg",
        {"post_process_mask": True},
    ),
    (
        "cpo_r_output_05_bria_alpha_postprocess_max.png",
        "bria-rmbg",
        {
            "alpha_matting": True,
            "alpha_matting_foreground_threshold": 240,
            "alpha_matting_background_threshold": 10,
            "alpha_matting_erode_size": 10,
            "post_process_mask": True,
        },
    ),
]

img = Image.open(INPUT)
sessions = {}

for filename, model, kwargs in VARIANTS:
    output_path = PNG_DIR / filename
    if model not in sessions:
        print(f"Загрузка модели: {model}")
        sessions[model] = new_session(model)

    print(f"Обработка: {output_path}")
    output = remove(img, session=sessions[model], **kwargs)
    output.save(output_path)
    print(f"Сохранено: {output_path}")

print("Готово.")
