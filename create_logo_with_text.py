from PIL import Image, ImageDraw, ImageFont, ImageEnhance

# Открываем логотип
logo = Image.open("static/logo.png").convert("RGBA")

# Уменьшаем логотип если нужно (для укладки в кучу с текстом)
logo_height = 60
aspect_ratio = logo.size[0] / logo.size[1]
logo_width = int(logo_height * aspect_ratio)
logo = logo.resize((logo_width, logo_height), Image.Resampling.LANCZOS)

# Создаем белый фон (широкий прямоугольник)
padding = 20
bg_width = logo_width + padding + 200  # место для текста
bg_height = logo_height + padding * 2

# Создаем изображение с белым фоном
img = Image.new('RGBA', (bg_width, bg_height), (255, 255, 255, 255))

# Вставляем логотип слева
logo_x = padding
logo_y = (bg_height - logo_height) // 2
img.paste(logo, (logo_x, logo_y), logo)

# Добавляем текст "KAR TATTOO"
draw = ImageDraw.Draw(img)

try:
    # Пытаемся использовать красивый шрифт
    font = ImageFont.truetype("arial.ttf", 24)
except:
    # Если шрифта нет, используем дефолтный
    font = ImageFont.load_default()

text = "KAR\nTATTOO"
text_x = logo_x + logo_width + padding
text_y = (bg_height - 50) // 2

# Рисуем текст черным цветом
draw.text((text_x, text_y), text, fill=(0, 0, 0, 255), font=font)

# Повышаем качество
enhancer = ImageEnhance.Sharpness(img)
img = enhancer.enhance(1.5)

# Сохраняем
img = img.convert('RGB')
img.save("static/logo.png", 'PNG', quality=95)

print(f"✅ Логотип с текстом создан!")
print(f"Размер: {img.size}")
print(f"Фон: белый")
print(f"Текст: KAR TATTOO")
