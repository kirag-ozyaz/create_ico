import argparse
from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "picture" / "1783305836.png"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "picture" / "extracted_icons"
DEFAULT_ICO_OUTPUT_DIR = PROJECT_ROOT / "ico"
DEFAULT_PNG_SIZE = 512
DEFAULT_PADDING = 24
ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]

# Coordinates are stored as (left, top, right, bottom).
ICON_COORDS = [
    (71, 80, 411, 420),
    (461, 80, 801, 420),
    (856, 80, 1196, 420),
    (71, 500, 411, 850),
    (461, 500, 801, 850),
    (856, 500, 1196, 850),
    (1246, 500, 1610, 850),
]


def is_white_pixel(red: int, green: int, blue: int) -> bool:
    return (
        red >= 210
        and green >= 210
        and blue >= 210
        and max(red, green, blue) - min(red, green, blue) <= 55
    )


def validate_icon_coordinates(
    index: int,
    coords: tuple[int, int, int, int],
    image_size: tuple[int, int],
) -> None:
    left, top, right, bottom = coords
    width, height = image_size

    if left < 0 or top < 0 or right > width or bottom > height:
        raise ValueError(
            f"Координаты иконки {index} выходят за границы изображения: {coords}"
        )

    if left >= right or top >= bottom:
        raise ValueError(f"Некорректные координаты иконки {index}: {coords}")


def create_white_border_mask(image: Image.Image) -> Image.Image:
    rgb_image = image.convert("RGB")
    mask = Image.new("L", rgb_image.size, 0)
    mask_pixels = mask.load()

    for y in range(rgb_image.height):
        for x in range(rgb_image.width):
            red, green, blue = rgb_image.getpixel((x, y))
            if is_white_pixel(red, green, blue):
                mask_pixels[x, y] = 255

    return mask.filter(ImageFilter.MaxFilter(7))


def make_outside_border_transparent(image: Image.Image) -> Image.Image:
    rgba_image = image.convert("RGBA")
    border_mask = create_white_border_mask(rgba_image)
    border_pixels = border_mask.load()

    width, height = rgba_image.size
    outside_pixels = set()
    queue = deque()

    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))

    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    while queue:
        x, y = queue.popleft()
        if (x, y) in outside_pixels or border_pixels[x, y] > 0:
            continue

        outside_pixels.add((x, y))

        if x > 0:
            queue.append((x - 1, y))
        if x < width - 1:
            queue.append((x + 1, y))
        if y > 0:
            queue.append((x, y - 1))
        if y < height - 1:
            queue.append((x, y + 1))

    pixels = rgba_image.load()
    for x, y in outside_pixels:
        red, green, blue, _alpha = pixels[x, y]
        pixels[x, y] = (red, green, blue, 0)

    return rgba_image


def get_resample_filter() -> int:
    if hasattr(Image, "Resampling"):
        return Image.Resampling.LANCZOS

    return Image.LANCZOS


def place_on_square_canvas(
    image: Image.Image,
    size: int,
    padding: int,
) -> Image.Image:
    rgba_image = image.convert("RGBA")
    content_bbox = rgba_image.getchannel("A").getbbox()
    square_image = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    if content_bbox is None:
        return square_image

    content = rgba_image.crop(content_bbox)
    max_content_size = size - padding * 2
    scale = min(max_content_size / content.width, max_content_size / content.height)
    resized_size = (
        max(1, round(content.width * scale)),
        max(1, round(content.height * scale)),
    )
    content = content.resize(resized_size, get_resample_filter())

    offset = ((size - content.width) // 2, (size - content.height) // 2)
    square_image.paste(content, offset, content)
    return square_image


def validate_saved_png(output_path: Path, expected_size: int) -> None:
    if not output_path.is_file():
        raise FileNotFoundError(f"PNG не сохранен: {output_path}")

    with Image.open(output_path) as image:
        rgba_image = image.convert("RGBA")
        width, height = rgba_image.size

        if width != expected_size or height != expected_size:
            raise ValueError(
                f"{output_path.name} должен быть {expected_size}x{expected_size}, "
                f"получилось {width}x{height}"
            )

        corner_points = [
            (0, 0),
            (width - 1, 0),
            (0, height - 1),
            (width - 1, height - 1),
        ]
        opaque_corner_points = [
            point for point in corner_points if rgba_image.getpixel(point)[3] != 0
        ]

        if opaque_corner_points:
            raise ValueError(
                f"У {output_path.name} углы не стали прозрачными: "
                f"{opaque_corner_points}"
            )

        center_alpha = rgba_image.getpixel((width // 2, height // 2))[3]
        if center_alpha == 0:
            raise ValueError(f"У {output_path.name} центр стал прозрачным")


def convert_to_ico(input_path: Path, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"ico_{input_path.stem}.ico"

    with Image.open(input_path) as image:
        image.save(output_path, format="ICO", sizes=ICO_SIZES)

    return output_path


def extract_icons(
    input_path: Path,
    output_dir: Path,
    png_size: int,
    padding: int,
) -> list[Path]:
    if not input_path.is_file():
        raise FileNotFoundError(f"Файл не найден: {input_path}")

    if png_size <= 0:
        raise ValueError("Размер квадратного PNG должен быть больше 0")

    if padding < 0 or padding * 2 >= png_size:
        raise ValueError("Отступ должен быть меньше половины размера PNG")

    output_dir.mkdir(parents=True, exist_ok=True)

    saved_paths: list[Path] = []
    with Image.open(input_path) as image:
        width, height = image.size
        print(f"Размер изображения: {width}x{height}")

        for index, coords in enumerate(ICON_COORDS, start=1):
            validate_icon_coordinates(index, coords, image.size)
            left, top, right, bottom = coords

            output_path = output_dir / f"icon_{index}.png"
            cropped = image.crop((left, top, right, bottom))
            transparent_icon = make_outside_border_transparent(cropped)
            square_icon = place_on_square_canvas(transparent_icon, png_size, padding)
            square_icon.save(output_path)
            validate_saved_png(output_path, png_size)
            saved_paths.append(output_path)

    return saved_paths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Нарезает лист с несколькими иконками на отдельные PNG-файлы."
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
        default=DEFAULT_OUTPUT_DIR,
        help=f"Папка для сохранения иконок. По умолчанию: {DEFAULT_OUTPUT_DIR}",
    )
    parser.add_argument(
        "--ico-output-dir",
        type=Path,
        default=DEFAULT_ICO_OUTPUT_DIR,
        help=f"Папка для сохранения .ico файлов. По умолчанию: {DEFAULT_ICO_OUTPUT_DIR}",
    )
    parser.add_argument(
        "--png-size",
        type=int,
        default=DEFAULT_PNG_SIZE,
        help=f"Размер квадратных PNG. По умолчанию: {DEFAULT_PNG_SIZE}",
    )
    parser.add_argument(
        "--padding",
        type=int,
        default=DEFAULT_PADDING,
        help=f"Отступ внутри квадратного PNG. По умолчанию: {DEFAULT_PADDING}",
    )
    parser.add_argument(
        "--skip-ico",
        action="store_true",
        help="Не создавать .ico файлы после сохранения квадратных PNG.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    saved_paths = extract_icons(
        input_path=args.input,
        output_dir=args.output_dir,
        png_size=args.png_size,
        padding=args.padding,
    )

    for saved_path in saved_paths:
        print(f"PNG сохранен: {saved_path}")

    if args.skip_ico:
        return

    for saved_path in saved_paths:
        ico_path = convert_to_ico(saved_path, args.ico_output_dir)
        print(f"ICO сохранен: {ico_path}")


if __name__ == "__main__":
    main()
