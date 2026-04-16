from PIL import Image, ImageEnhance, ImageFilter
import os

# Открываем изображение
img_path = "static/logo.png"
img = Image.open(img_path)

print(f"Оригинальный размер: {img.size}")
print(f"Формат: {img.format}")

# Если размер меньше, масштабируем в 2 раза для лучшего качества
if img.size[0] < 500:
    new_size = (img.size[0] * 2, img.size[1] * 2)
    img = img.resize(new_size, Image.Resampling.LANCZOS)
    print(f"Масштабирован на: {new_size}")

# Повышаем резкость
enhancer = ImageEnhance.Sharpness(img)
img = enhancer.enhance(2)

# Повышаем контрастность
enhancer = ImageEnhance.Contrast(img)
img = enhancer.enhance(1.3)

# Применяем легкий фильтр улучшения
img = img.filter(ImageFilter.SMOOTH_MORE)

# Сохраняем в высоком качестве
img.save(img_path, 'PNG', optimize=True)

print(f"✅ Качество улучшено! Новый размер: {img.size}")
print(f"Сохранено: {img_path}")
