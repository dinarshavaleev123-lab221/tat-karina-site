# keyboards/admin_kb.py
# Создаёт клавиатуру для админ-панели.

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_admin_keyboard() -> ReplyKeyboardMarkup:
    """Возвращает клавиатуру для админских действий."""
    buttons = [
        [KeyboardButton(text='➕ Начислить баллы'), KeyboardButton(text='➖ Списать баллы')],
        [KeyboardButton(text='👥 Все подписчики'), KeyboardButton(text='📊 Баланс клиента')],
        [KeyboardButton(text='➕ Добавить акцию'), KeyboardButton(text='➖ Удалить акцию')],
        [KeyboardButton(text='📋 Список акций'), KeyboardButton(text='📢 Рассылка')],
        [KeyboardButton(text='🏠 Главное меню')],
    ]

    return ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=False,
    )
