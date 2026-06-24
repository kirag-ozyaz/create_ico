import cv2
import numpy as np
from pathlib import Path
from PIL import Image

INPUT = "cpo_r_1.png"
PNG_DIR = Path("png")
ICO_DIR = Path("ico")
PNG_DIR.mkdir(exist_ok=True)
ICO_DIR.mkdir(exist_ok=True)

OUTPUT_PNG = PNG_DIR / "cpo_r_output_opencv.png"

# Читаем изображение
img = cv2.imread(INPUT)
if img is None:
    raise FileNotFoundError(f"Не удалось открыть: {INPUT}")

# Конвертируем в HSV
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# Маска для белого/светлого фона
lower = np.array([0, 0, 200])
upper = np.array([180, 50, 255])
mask = cv2.inRange(hsv, lower, upper)

# Инвертируем маску — оставляем объект
mask_inv = cv2.bitwise_not(mask)

# Применяем маску
result = cv2.bitwise_and(img, img, mask=mask_inv)

# Добавляем альфа-канал
b, g, r = cv2.split(result)
alpha = mask_inv
result = cv2.merge([b, g, r, alpha])

cv2.imwrite(str(OUTPUT_PNG), result)

# ************ Создаём иконку ************

img_ico = Image.open(OUTPUT_PNG)
img_ico.save(
    ICO_DIR / "cpo_r_output_opencv.ico",
    format="ICO",
    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)

# ************ Создаём иконку 2 ************

img1 = Image.open(OUTPUT_PNG).convert("RGBA")
img1.save(
    ICO_DIR / "cpo_r_output_opencv_2.ico",
    format="ICO",
    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)

# ************ Создаём иконку 3 (полупрозрачная) ************

img3 = Image.open(OUTPUT_PNG).convert("RGBA")
r, g, b, a = img3.split()
a = a.point(lambda x: x // 2)
img3 = Image.merge("RGBA", (r, g, b, a))
img3.save(PNG_DIR / "cpo_r_semi_transparent_opencv.png")
img3.save(
    ICO_DIR / "cpo_r_semi_transparent_opencv.ico",
    format="ICO",
    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)

print(f"Готово: {OUTPUT_PNG}")
