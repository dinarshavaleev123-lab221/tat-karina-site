# config.py
# Загружает настройки из файла .env и хранит их в виде удобных переменных.

from pathlib import Path
from dotenv import load_dotenv
import os

# Загружаем переменные из .env
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

BOT_TOKEN: str = os.getenv('BOT_TOKEN', '')
ADMIN_ID: int = int(os.getenv('ADMIN_ID', '0'))
PORTFOLIO_URL: str = os.getenv('PORTFOLIO_URL', '')
CONTACT_URL: str = os.getenv('CONTACT_URL', '')
SECRET_KEY: str = os.getenv('SECRET_KEY', 'change-me-in-dotenv')
SITE_ADMIN_PASSWORD: str = os.getenv('SITE_ADMIN_PASSWORD', 'admin123')

# Путь к файлу базы данных SQLite
BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / 'data' / 'bot_database.sqlite3'

# Проверка: если токен не задан, бот работать не будет.
if not BOT_TOKEN:
    raise ValueError('BOT_TOKEN не найден в .env. Пожалуйста, проверьте файл .env')
