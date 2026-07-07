import argparse
from pathlib import Path

from PIL import Image


# Если rembg не может скачать модель автоматически:
# 1. Создайте папку C:\Users\kirag\.u2net
# 2. Скачайте u2net.onnx:
#    https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx
# 3. Положите файл в C:\Users\kirag\.u2net\u2net.onnx
# 4. Запустите: python scripts/image_to_ico/rembg_1.py

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = PROJECT_ROOT / "picture" / "1.png"
DEFAULT_PNG_DIR = PROJECT_ROOT / "png"
DEFAULT_ICO_DIR = PROJECT_ROOT / "ico"
ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def remove_background(input_path: Path, output_path: Path) -> Path:
    if not input_path.is_file():
        raise FileNotFoundError(f"Файл не найден: {input_path}")

    from rembg import remove

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(input_path) as image:
        output = remove(image)
        output.save(output_path)

    return output_path


def save_ico_variants(output_png: Path, png_dir: Path, ico_dir: Path) -> None:
    png_dir.mkdir(parents=True, exist_ok=True)
    ico_dir.mkdir(parents=True, exist_ok=True)

    image = Image.open(output_png)
    image.save(
        ico_dir / "cpo_r_output_rembg.ico",
        format="ICO",
        sizes=ICO_SIZES,
    )

    rgba_image = Image.open(output_png).convert("RGBA")
    rgba_image.save(
        ico_dir / "cpo_r_output_rembg_2.ico",
        format="ICO",
        sizes=ICO_SIZES,
    )

    red, green, blue, alpha = rgba_image.split()
    alpha = alpha.point(lambda value: value // 2)
    semi_transparent = Image.merge("RGBA", (red, green, blue, alpha))
    semi_transparent.save(png_dir / "cpo_r_semi_transparent.png")
    semi_transparent.save(
        ico_dir / "cpo_r_semi_transparent.ico",
        format="ICO",
        sizes=ICO_SIZES,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Удаляет фон через rembg и создает PNG/ICO."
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
    parser.add_argument(
        "--ico-output-dir",
        type=Path,
        default=DEFAULT_ICO_DIR,
        help=f"Папка для ICO. По умолчанию: {DEFAULT_ICO_DIR}",
    )
    parser.add_argument(
        "--skip-ico",
        action="store_true",
        help="Не создавать .ico файлы.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_png = args.output_dir / "cpo_r_output_rembg.png"
    saved_png = remove_background(args.input, output_png)
    print(f"PNG сохранен: {saved_png}")

    if args.skip_ico:
        return

    save_ico_variants(saved_png, args.output_dir, args.ico_output_dir)
    print(f"ICO сохранены в: {args.ico_output_dir}")


if __name__ == "__main__":
    main()
