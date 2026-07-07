В `rembg` качество в основном настраивается через модель и постобработку маски.

Базовый запуск из корня проекта:

```powershell
python scripts/image_to_ico/rembg_1.py
```

Сравнение нескольких моделей:

```powershell
python scripts/image_to_ico/rembg_2.py
```

По умолчанию скрипты читают `picture/1.png` и сохраняют PNG в `png/`. `rembg_1.py` дополнительно сохраняет ICO в `ico/`. Другой файл можно передать явно:

```powershell
python scripts/image_to_ico/rembg_1.py --input picture/1_2.png
```

Если `rembg` не может скачать модель автоматически, скачайте `u2net.onnx` вручную:

```text
C:\Users\kirag\.u2net\u2net.onnx
```

Ссылка на модель:
https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx

Основные параметры `remove()`:

| Параметр | По умолчанию | Зачем |
| --- | --- | --- |
| `session` | `u2net` | Главный рычаг качества: какая нейросеть режет фон |
| `alpha_matting` | `False` | Мягкие края для волос, меха, полупрозрачности |
| `alpha_matting_foreground_threshold` | `240` | Что считать точно объектом |
| `alpha_matting_background_threshold` | `10` | Что считать точно фоном |
| `alpha_matting_erode_size` | `10` | Размер сглаживания границы trimap |
| `post_process_mask` | `False` | Сглаживает маску |
| `only_mask` | `False` | Вернуть только маску |
| `bgcolor` | `None` | Цвет фона вместо прозрачности |

Модели для `new_session()`:

| Модель | Когда использовать |
| --- | --- |
| `birefnet-general` | Универсально, часто лучше `u2net` |
| `bria-rmbg` | Хорошее качество, тяжелее |
| `isnet-general-use` | Обычные объекты |
| `u2net_human_seg` | Люди |
| `birefnet-portrait` | Портреты |
| `isnet-anime` | Аниме/иллюстрации |
| `u2netp` | Быстрее, но хуже по качеству |

Для иконки или логотипа обычно хватает `birefnet-general` с `post_process_mask=True`. `alpha_matting=True` имеет смысл, если есть тонкие детали по краям.
