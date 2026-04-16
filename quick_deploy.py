#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
🚀 БЫСТРЫЙ ДЕПЛОЙ НА GITHUB И RENDER

Этот скрипт:
1. Инициализирует Git репо (если нужно)
2. Коммитит все файлы
3. Пушит на GitHub
4. Дает инструкцию для Render

Используй: python quick_deploy.py
"""

import os
import subprocess
import sys

def run_command(cmd, description=""):
    """Запустить команду и вывести результат"""
    print(f"\n▶ {description}")
    print(f"  Выполняю: {' '.join(cmd)}\n")
    
    result = subprocess.run(cmd, capture_output=False, text=True)
    if result.returncode != 0:
        print(f"❌ Ошибка при выполнении: {' '.join(cmd)}")
        return False
    return True

def main():
    print("=" * 70)
    print("🚀 БЫСТРЫЙ ДЕПЛОЙ САЙТА")
    print("=" * 70)
    
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    # Проверяем Git
    print("\n📍 Шаг 1: Проверяю Git...")
    if not os.path.exists(".git"):
        print("  Git репо не найден, инициализирую...\n")
        run_command(["git", "init"], "Инициализирую Git")
        run_command(["git", "config", "user.email", "you@example.com"], "Устанавливаю email")
        run_command(["git", "config", "user.name", "Kar Tattoo"], "Устанавливаю имя")
    else:
        print("  ✅ Git уже инициализирован\n")
    
    # Добавляем файлы
    print("📍 Шаг 2: Добавляю файлы в Git...")
    run_command(["git", "add", "-A"], "Добавляю все файлы")
    
    # Коммитим
    print("📍 Шаг 3: Создаю коммит...")
    run_command(["git", "commit", "-m", "Развертывание на Render"], 
                "Создаю коммит")
    
    # Пушим на GitHub
    print("📍 Шаг 4: Готово к пушу на GitHub!\n")
    
    print("=" * 70)
    print("📌 ИНСТРУКЦИЯ ДЛЯ RENDER")
    print("=" * 70)
    
    print("\n1️⃣  Загрузи репо на GitHub:")
    print("   • Создай новый репо на https://github.com/new")
    print("   • Назови его: tat-karina-site")
    print("   • Скопируй команды пуша из GitHub\n")
    
    print("2️⃣  Выполни в терминале (замени URL):")
    print("   git remote add origin https://github.com/ТВО_НИКНЕЙМ/tat-karina-site.git")
    print("   git branch -M main")
    print("   git push -u origin main\n")
    
    print("3️⃣  Разверни на Render:")
    print("   • Перейди на https://render.com")
    print("   • Нажми: New → Web Service")
    print("   • Выбери твой GitHub репо: tat-karina-site")
    print("   • Build Command: pip install -r requirements.txt")
    print("   • Start Command: gunicorn web:app")
    print("   • Нажми Create Web Service")
    print("   • Жди 2-3 минуты...")
    print("   • Получи публичный URL! 🎉\n")
    
    print("=" * 70)
    print("✅ ГОТОВО! Теперь:");
    print("  1. Загрузи на GitHub")
    print("  2. Разверни на Render")
    print("  3. Получи публичный URL")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
