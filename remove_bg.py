from PIL import Image
import os

# Открываем изображение
img_path = "static/logo.png"
img = Image.open(img_path).convert("RGBA")

# Получаем пиксели
pixels = img.load()

# Удаляем белый фон (255, 255, 255) и похожие светлые цвета
width, height = img.size
for y in range(height):
    for x in range(width):
        r, g, b, a = pixels[x, y]
        # Если пиксель светлый (почти белый), делаем его прозрачным
        if r > 240 and g > 240 and b > 240:
            pixels[x, y] = (r, g, b, 0)

# Сохраняем результат
img.save(img_path)
print(f"✅ Фон удален! Изображение сохранено: {img_path}")
