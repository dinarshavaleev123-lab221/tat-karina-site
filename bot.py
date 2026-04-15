# bot.py
# Запускает Telegram-бота и обрабатывает команду /start.

import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.bot import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message
from aiogram.filters import Command

from config import BOT_TOKEN, ADMIN_ID, PORTFOLIO_URL, CONTACT_URL
from database import init_db, add_user
from handlers.client_handlers import register_client_handlers
from handlers.admin_handlers import register_admin_handlers, show_admin_panel
from keyboards.main_kb import get_main_keyboard


async def start_command(message: Message, bot: Bot) -> None:
    """Обработчик команды /start. Регистрирует пользователя и показывает меню."""
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.full_name

    # Регистрируем пользователя в базе при первом запуске
    await add_user(user_id=user_id, username=username)

    is_admin = user_id == ADMIN_ID
    keyboard = get_main_keyboard(is_admin=is_admin)

    text = (
        'Привет! 👋 Добро пожаловать в Kar Tattoo.\n'
        'Здесь ты можешь узнать о наших акциях, посмотреть стили тату и связаться.\n'
        f'Портфолио: {PORTFOLIO_URL}\n'
        f'Связаться: {CONTACT_URL}\n'
    )

    if is_admin:
        text = (
            'Привет, админ! 🔐\n'
            'Ты можешь управлять баллами и рассылкой.\n'
            'Используй меню ниже.\n'
        )

    await message.answer(text, reply_markup=keyboard)


async def main() -> None:
    """Запускает бота и инициализирует базу данных."""
    await init_db()

    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode='HTML'))
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    dp.message.register(start_command, Command(commands=['start']))
    dp.message.register(show_admin_panel, Command(commands=['admin']))
    register_client_handlers(dp)
    register_admin_handlers(dp)

    print('Бот запущен. Нажми Ctrl+C для остановки.')
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == '__main__':
    asyncio.run(main())
