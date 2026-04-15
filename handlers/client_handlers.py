# handlers/client_handlers.py
# Обработчики сообщений клиентской части бота.

from aiogram import Dispatcher, Bot, exceptions
from aiogram.types import Message

from database import get_points, get_promotions
from keyboards.client_kb import get_tattoo_types_kb, get_portfolio_contact_kb


def register_client_handlers(dp: Dispatcher) -> None:
    """Регистрирует все обработчики для клиента."""
    dp.message.register(handle_my_points, lambda message: message.text == '💎 Мои баллы')
    dp.message.register(handle_promotions, lambda message: message.text == '🔥 Акции')
    dp.message.register(handle_tattoo_styles, lambda message: message.text == '🎨 Виды тату')
    dp.message.register(handle_portfolio, lambda message: message.text == '🖼️ Портфолио')
    dp.message.register(handle_contact, lambda message: message.text == '💬 Связаться')


async def handle_my_points(message: Message) -> None:
    """Показывает баланс баллов пользователя."""
    user_id = message.from_user.id
    points = await get_points(user_id)
    await message.answer(
        f'💎 <b>Твой баланс:</b> {points} баллов\n'
        'Накопленные баллы можно использовать на скидки и подарки.\n'
        'Если хочешь, админ может начислить их по твоему ID.',
        parse_mode='HTML'
    )


async def handle_promotions(message: Message) -> None:
    """Показывает текущие акции из базы данных."""
    promotions = await get_promotions()
    if not promotions:
        await message.answer(
            '🔔 Акций пока нет в базе данных.\n'
            'Админ может добавить новую акцию через админ-панель.',
        )
        return

    for promo_id, title, description, image_url in promotions:
        caption = (
            f'🔥 <b>{title}</b>\n'
            f'{description}\n'
            f'ID акции: {promo_id}'
        )
        if image_url:
            try:
                await message.answer_photo(photo=image_url, caption=caption, parse_mode='HTML')
                continue
            except exceptions.TelegramBadRequest:
                pass

        await message.answer(caption, parse_mode='HTML')


async def handle_tattoo_styles(message: Message) -> None:
    """Показывает список стилей тату с ссылками на вики."""
    await message.answer(
        '🎨 <b>Виды тату</b>:\n'
        'Выбери стиль, чтобы перейти на статью о нём.',
        reply_markup=get_tattoo_types_kb(),
        parse_mode='HTML'
    )


async def handle_portfolio(message: Message) -> None:
    """Отправляет ссылку на портфолио."""
    await message.answer(
        '🖼️ Смотри портфолио наших работ в телеграме:',
        reply_markup=get_portfolio_contact_kb(),
    )


async def handle_contact(message: Message) -> None:
    """Отправляет контакты для связи."""
    await message.answer(
        '💬 Напиши мастеру прямо сейчас:',
        reply_markup=get_portfolio_contact_kb(),
    )
