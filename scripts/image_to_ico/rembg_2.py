import argparse
from pathlib import Path

from PIL import Image


# При проблемах с сетью модели можно скачать вручную в C:\Users\kirag\.u2net.
# u2net.onnx:
# https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx
# Остальные модели rembg скачивает при первом запуске конкретного варианта.

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = PROJECT_ROOT / "picture" / "1.png"
DEFAULT_PNG_DIR = PROJECT_ROOT / "png"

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


def save_rembg_variants(input_path: Path, output_dir: Path) -> list[Path]:
    if not input_path.is_file():
        raise FileNotFoundError(f"Файл не найден: {input_path}")

    from rembg import new_session, remove

    output_dir.mkdir(parents=True, exist_ok=True)
    sessions = {}
    saved_paths = []

    with Image.open(input_path) as image:
        for filename, model, kwargs in VARIANTS:
            output_path = output_dir / filename
            if model not in sessions:
                print(f"Загрузка модели: {model}")
                sessions[model] = new_session(model)

            print(f"Обработка: {output_path}")
            output = remove(image, session=sessions[model], **kwargs)
            output.save(output_path)
            saved_paths.append(output_path)
            print(f"Сохранено: {output_path}")

    return saved_paths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Создает несколько PNG-вариантов удаления фона через rembg."
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help=f"Исходное изображение. По умолчанию: {DEFAULT_INPUT}",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=DEFAULT_PNG_DIR,
        help=f"Папка для PNG. По умолчанию: {DEFAULT_PNG_DIR}",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    save_rembg_variants(args.input, args.output_dir)
    print("Готово.")


if __name__ == "__main__":
    main()
