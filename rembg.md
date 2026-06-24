В rembg качество в основном настраивается через модель и постобработку маски. У функции remove() такие параметры:

Параметры remove()
Параметр	По умолчанию	Зачем
session
u2net
Главный рычаг качества — какая нейросеть режет фон
alpha_matting
False
Мягкие края (волосы, мех, полупрозрачность)
alpha_matting_foreground_threshold
240
Что считать «точно объектом» (0–255)
alpha_matting_background_threshold
10
Что считать «точно фоном»
alpha_matting_erode_size
10
Размер сглаживания границы trimap
post_process_mask
False
Сглаживает маску (морфология + blur)
only_mask
False
Вернуть только маску, без вырезки
bgcolor
None
Цвет фона (R, G, B, A) вместо прозрачности
putalpha (в kwargs)
False
Альтернативный способ наложения альфа-канала
Модели (через new_session)
Сейчас у вас по умолчанию u2net. Для лучшего качества обычно пробуют:

Модель	Когда использовать
birefnet-general
Универсально, часто лучше u2net
bria-rmbg
Очень хорошее качество, тяжелее
isnet-general-use
Хорошо для обычных объектов
u2net_human_seg
Люди
birefnet-portrait
Портреты
isnet-anime
Аниме/иллюстрации
u2netp
Быстрее, но хуже по качеству
Каждая модель при первом запуске скачивается отдельно (как u2net.onnx).

Пример для максимального качества
from rembg import remove, new_session
from PIL import Image
img = Image.open("cpo_r_1.png")
# Лучшая модель (нужно скачать отдельно)
session = new_session("birefnet-general")  # или "bria-rmbg"
output = remove(
    img,
    session=session,
    alpha_matting=True,              # мягкие края
    alpha_matting_foreground_threshold=240,
    alpha_matting_background_threshold=10,
    alpha_matting_erode_size=10,
    post_process_mask=True,            # сглаживание маски
)
output.save("cpo_r_output_rembg.png")
Что реально улучшает результат
session="birefnet-general" или "bria-rmbg" — самый заметный эффект.
alpha_matting=True — лучше края, но медленнее (в 3–10 раз).
post_process_mask=True — убирает «рваные» края маски.
Подкрутка порогов — если объект «съедается»:
уменьшите foreground_threshold (например, 230)
увеличьте background_threshold (например, 20)
Большое изображение — rembg лучше работает на крупных картинках; можно увеличить перед обработкой и уменьшить после.
Быстрый vs качественный режим
# Быстро (как сейчас)
output = remove(img)
# Баланс
output = remove(img, session=new_session("birefnet-general"), post_process_mask=True)
# Максимум качества (медленно)
output = remove(
    img,
    session=new_session("bria-rmbg"),
    alpha_matting=True,
    post_process_mask=True,
)
Для иконки/логотипа (cpo_r_1.png) обычно хватает birefnet-general + post_process_mask=True. alpha_matting имеет смысл, если есть тонкие детали по краям.

Если скажете, что на картинке (логотип, человек, предмет), подберу конкретную модель и значения порогов.