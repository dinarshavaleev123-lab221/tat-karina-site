#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
⚡ ПРОСТОЙ ТУННЕЛЬ БЕЗ РЕГИСТРАЦИИ
Используй: python simple_tunnel.py

Это создаст публичный URL используя localhost.run
Людям просто отправь URL и они смогут открыть сайт на любом устройстве!
"""

import subprocess
import os
import sys

def main():
    print("=" * 70)
    print("🚀 ЗАПУСК САЙТА С ПУБЛИЧНЫМ ДОСТУПОМ")
    print("=" * 70)
    
    print("\n📍 Шаг 1: Запускаю Flask локально на порту 5000...")
    print("⏳ Подождите 2 секунды для инициализации...\n")
    
    # Проверяем, есть ли Flask
    try:
        import flask
        print("✅ Flask найден\n")
    except ImportError:
        print("❌ Flask не установлен! Установи: pip install flask\n")
        sys.exit(1)
    
    print("=" * 70)
    print("🌐 ПУБЛИЧНЫЙ ТУННЕЛЬ")
    print("=" * 70)
    print("\n💡 Используем localhost.run (без регистрации):")
    print("\n⚠️  ВНИМАНИЕ: Для работы этого способа нужен SSH клиент.")
    print("\nЕсли у тебя Windows 10+, SSH уже встроена!")
    print("\n🔗 После запуска ты получишь URL типа:")
    print("   https://[random].lhrtunnel.link/\n")
    print("=" * 70 + "\n")
    
    # Запускаем Flask в фоне
    flask_process = subprocess.Popen(
        [sys.executable, "-m", "flask", "--app", "web", "run", "--host", "localhost"],
        cwd=os.path.dirname(os.path.abspath(__file__))
    )
    
    print("✅ Flask запущен на http://localhost:5000\n")
    
    print("📞 Теперь создаю SSH туннель...\n")
    print("Выполняю команду:\n  ssh -R 80:localhost:5000 ssh.localhost.run\n")
    print("-" * 70)
    
    try:
        # Запускаем SSH туннель
        subprocess.run([
            "ssh", "-R", "80:localhost:5000", "ssh.localhost.run"
        ], check=False)
    except FileNotFoundError:
        print("\n❌ SSH не найден!")
        print("\nАльтернативный способ:")
        print("1. Перейди на https://render.com")
        print("2. Создай новый Web Service")
        print("3. Подключи твой GitHub репо")
        print("4. Получишь постоянный URL 🎉\n")
    finally:
        flask_process.terminate()

if __name__ == "__main__":
    main()
