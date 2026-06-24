from pathlib import Path

from rembg import remove
from PIL import Image

#  Скачать модель вручную (самый надёжный способ)
# Создайте папку:
# C:\Users\kirag\.u2net
# Скачайте файл u2net.onnx (~176 МБ) по ссылке: https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx
# (через браузер, VPN или другой канал, если GitHub не открывается)
# Положите файл сюда:
# C:\Users\kirag\.u2net\u2net.onnx
# Снова запустите:
# python rembg_1.py

PNG_DIR = Path("png")
ICO_DIR = Path("ico")
PNG_DIR.mkdir(exist_ok=True)
ICO_DIR.mkdir(exist_ok=True)

OUTPUT_PNG = PNG_DIR / "cpo_r_output_rembg.png"

# Открываем изображение
img = Image.open("cpo_r_1.png")

# Удаляем фон
output = remove(img)

# Сохраняем с прозрачным фоном
output.save(OUTPUT_PNG)

# ************ Создаем иконку ************

img = Image.open(OUTPUT_PNG)
img.save(
    ICO_DIR / "cpo_r_output_rembg.ico",
    format="ICO",
    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)

# ************ Создаем иконку 2 ************

img1 = Image.open(OUTPUT_PNG).convert("RGBA")
img1.save(
    ICO_DIR / "cpo_r_output_rembg_2.ico",
    format="ICO",
    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)

# ************ Создаем иконку 3 ************

img3 = Image.open(OUTPUT_PNG).convert("RGBA")
r, g, b, a = img3.split()

# Делаем изображение полупрозрачным (50%)
a = a.point(lambda x: x // 2)

# Собираем обратно
img3 = Image.merge("RGBA", (r, g, b, a))
img3.save(PNG_DIR / "cpo_r_semi_transparent.png")
img3.save(
    ICO_DIR / "cpo_r_semi_transparent.ico",
    format="ICO",
    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)
