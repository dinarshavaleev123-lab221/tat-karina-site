# keyboards/client_kb.py
# Создаёт inline-клавиатуры для клиентских разделов.

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import PORTFOLIO_URL, CONTACT_URL


def get_tattoo_types_kb() -> InlineKeyboardMarkup:
    """Клавиатура со ссылками на статьи про стили тату."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Реализм 🎯', url='https://ru.wikipedia.org/wiki/Реализм_(татуировка)')],
        [InlineKeyboardButton(text='Олдскул 🧭', url='https://ru.wikipedia.org/wiki/Олдскул_(татуировка)')],
        [InlineKeyboardButton(text='Геометрия 📐', url='https://ru.wikipedia.org/wiki/Геометрическая_татуировка')],
        [InlineKeyboardButton(text='Япония 🗾', url='https://ru.wikipedia.org/wiki/Ирэдзуми')],
        [InlineKeyboardButton(text='Леттеринг ✍️', url='https://ru.wikipedia.org/wiki/Леттеринг')],
    ])


def get_portfolio_contact_kb() -> InlineKeyboardMarkup:
    """Кнопки для портфолио и связи с мастером."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='📁 Портфолио', url=PORTFOLIO_URL)],
        [InlineKeyboardButton(text='💬 Связаться', url=CONTACT_URL)],
    ])
