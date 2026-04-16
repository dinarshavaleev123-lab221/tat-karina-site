# 🚀 Быстрый деплой на Render (Бесплатно)

## ✅ Вариант 1: Самый простой (5 минут)

### Шаг 1: Создай аккаунт на Render
1. Перейди на https://render.com
2. Нажми "Sign Up"
3. Зарегистрируйся через GitHub (или email)

### Шаг 2: Создай веб-сервис
1. После входа нажми "+ New" → "Web Service"
2. Выбери "Build and deploy from Git repository"
3. Выбери "GitHub"
4. Авторизуй GitHub

### Шаг 3: Разверни сайт Карины
1. **Repository URL:** Скопируй URL твоего GitHub репо (если нет - создам инструкцию)
2. **Branch:** main
3. **Build Command:** `pip install -r requirements.txt`
4. **Start Command:** `gunicorn web:app`
5. Нажми "Create Web Service"

### Шаг 4: Жди 2-3 минуты
Render автоматически развернет сайт и даст тебе URL типа:
```
https://tatoo-karina.onrender.com
```

**Это URL который ты даешь друзьям!** ✨

---

## 📝 Требования для Render

Нужны 2 файла (я их создам):
1. **requirements.txt** — список зависимостей Python
2. **Procfile** или **start command** — как запустить Flask

Сейчас создам оба! ⬇️

---

## 🔧 Вариант 2: Если нет GitHub

Если не хочешь создавать GitHub репо, используй **Heroku** (тоже бесплатный):
1. Перейди на https://www.heroku.com/
2. Нажми "Sign up"
3. В консоли установи Heroku CLI
4. `heroku login`
5. `git init` в папке проекта
6. `heroku create`
7. `git push heroku main`

---

## ⚡ Вариант 3: Если нужно срочно (прямо сейчас)

Используй простой скрипт локального туннеля:
```bash
pip install flask-tunnel
python localhost_tunnel.py
```

Получишь публичный URL, который работает пока запущен скрипт.
