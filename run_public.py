#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Скрипт для запуска сайта с публичным URL через ngrok
Используй: python run_public.py
"""

import os
import sys
import time
from pyngrok import ngrok

# Установим authtoken если нужен (опционально, для большей стабильности)
# ngrok.set_auth_token("YOUR_AUTH_TOKEN")

def run_public():
    print("=" * 60)
    print("🚀 ЗАПУСК САЙТА С ПУБЛИЧНЫМ URL")
    print("=" * 60)
    
    # Запускаем Flask на localhost:5000
    print("\n📱 Запускаю Flask сервер на http://localhost:5000...")
    print("⏳ Подождите 2 секунды...\n")
    time.sleep(2)
    
    try:
        # Создаем ngrok туннель
        print("🌐 Создаю туннель ngrok...")
        public_url = ngrok.connect(5000, "http")
        print(f"\n✅ Туннель создан!")
        print(f"\n{'=' * 60}")
        print(f"🎉 ПУБЛИЧНЫЙ URL (поделись с друзьями):")
        print(f"{'=' * 60}")
        print(f"\n📡 {public_url}\n")
        print(f"{'=' * 60}")
        print(f"\n💡 Советы:")
        print(f"   • Скопируй эту ссылку и отправь в чат")
        print(f"   • Она работает пока запущен этот скрипт")
        print(f"   • Люди смогут открыть на любом устройстве\n")
        print(f"🔴 Чтобы остановить: Нажми Ctrl+C\n")
        
        # Запускаем Flask сервер
        print("⌚ Flask запущен. Ожидаю запросов...\n")
        os.system('python -m flask --app web run --host=localhost')
        
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        print("Проверь интернет соединение и попробуй снова")
        sys.exit(1)

if __name__ == "__main__":
    run_public()
