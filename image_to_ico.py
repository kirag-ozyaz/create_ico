import argparse
from pathlib import Path

from PIL import Image


DEFAULT_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def convert_to_ico(input_path: Path, output_dir: Path, prefix: str) -> Path:
    if not input_path.is_file():
        raise FileNotFoundError(f"Файл не найден: {input_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{prefix}{input_path.stem}.ico"

    with Image.open(input_path) as img:
        img.save(output_path, format="ICO", sizes=DEFAULT_SIZES)

    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Конвертирует изображение в .ico с префиксом в имени файла."
    )
    parser.add_argument("input", help="Путь до изображения, из которого нужно сделать иконку.")
    parser.add_argument(
        "-p",
        "--prefix",
        default="ico_",
        help="Префикс для имени .ico файла. По умолчанию: ico_",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="ico",
        help="Папка для сохранения .ico файла. По умолчанию: ico",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = convert_to_ico(
        input_path=Path(args.input),
        output_dir=Path(args.output_dir),
        prefix=args.prefix,
    )
    print(f"Иконка сохранена: {output_path}")


if __name__ == "__main__":
    main()
