import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = PROJECT_ROOT / "picture" / "1.png"
DEFAULT_PNG_DIR = PROJECT_ROOT / "png"
DEFAULT_ICO_DIR = PROJECT_ROOT / "ico"
ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def remove_light_background(
    input_path: Path,
    output_path: Path,
    lower_value: int,
    upper_saturation: int,
) -> Path:
    if not input_path.is_file():
        raise FileNotFoundError(f"Файл не найден: {input_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    image = cv2.imread(str(input_path), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(f"Не удалось открыть: {input_path}")

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    lower = np.array([0, 0, lower_value])
    upper = np.array([180, upper_saturation, 255])

    mask = cv2.inRange(hsv, lower, upper)
    alpha = cv2.bitwise_not(mask)
    result = cv2.bitwise_and(image, image, mask=alpha)

    blue, green, red = cv2.split(result)
    result = cv2.merge([blue, green, red, alpha])

    if not cv2.imwrite(str(output_path), result):
        raise OSError(f"Не удалось сохранить PNG: {output_path}")

    return output_path


def save_ico_variants(output_png: Path, png_dir: Path, ico_dir: Path) -> None:
    png_dir.mkdir(parents=True, exist_ok=True)
    ico_dir.mkdir(parents=True, exist_ok=True)

    image = Image.open(output_png)
    image.save(
        ico_dir / "cpo_r_output_opencv.ico",
        format="ICO",
        sizes=ICO_SIZES,
    )

    rgba_image = Image.open(output_png).convert("RGBA")
    rgba_image.save(
        ico_dir / "cpo_r_output_opencv_2.ico",
        format="ICO",
        sizes=ICO_SIZES,
    )

    red, green, blue, alpha = rgba_image.split()
    alpha = alpha.point(lambda value: value // 2)
    semi_transparent = Image.merge("RGBA", (red, green, blue, alpha))
    semi_transparent.save(png_dir / "cpo_r_semi_transparent_opencv.png")
    semi_transparent.save(
        ico_dir / "cpo_r_semi_transparent_opencv.ico",
        format="ICO",
        sizes=ICO_SIZES,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Удаляет светлый фон через OpenCV и создает PNG/ICO."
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
        "--lower-value",
        type=int,
        default=200,
        help="Нижняя граница яркости V для светлого фона. По умолчанию: 200",
    )
    parser.add_argument(
        "--upper-saturation",
        type=int,
        default=50,
        help="Верхняя граница насыщенности S для светлого фона. По умолчанию: 50",
    )
    parser.add_argument(
        "--skip-ico",
        action="store_true",
        help="Не создавать .ico файлы.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_png = args.output_dir / "cpo_r_output_opencv.png"
    saved_png = remove_light_background(
        input_path=args.input,
        output_path=output_png,
        lower_value=args.lower_value,
        upper_saturation=args.upper_saturation,
    )
    print(f"PNG сохранен: {saved_png}")

    if args.skip_ico:
        return

    save_ico_variants(saved_png, args.output_dir, args.ico_output_dir)
    print(f"ICO сохранены в: {args.ico_output_dir}")


if __name__ == "__main__":
    main()
