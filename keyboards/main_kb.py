# keyboards/main_kb.py
# Создаёт основные клавиатуры для клиента и админа.

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_keyboard(is_admin: bool = False) -> ReplyKeyboardMarkup:
    """Возвращает клавиатуру с основными кнопками.

    Если пользователь админ, добавляется кнопка доступа в админ-панель.
    """
    buttons = [
        [KeyboardButton(text='💎 Мои баллы')],
        [KeyboardButton(text='🔥 Акции')],
        [KeyboardButton(text='🎨 Виды тату')],
        [KeyboardButton(text='🖼️ Портфолио')],
        [KeyboardButton(text='💬 Связаться')],
    ]

    if is_admin:
        buttons.append([KeyboardButton(text='🔧 Админ панель')])

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        one_time_keyboard=False,
    )
    return keyboard
