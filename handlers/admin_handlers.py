# handlers/admin_handlers.py
# Админ-функции: начисление баллов и рассылка для ADMIN_ID.

import asyncio
from typing import Tuple
from aiogram import Dispatcher, Bot, exceptions
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import ADMIN_ID
from database import add_points, get_all_users, add_user, get_points, add_promotion, delete_promotion, get_promotions
from keyboards.admin_kb import get_admin_keyboard
from keyboards.main_kb import get_main_keyboard


class AdminStates(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_points = State()
    waiting_for_broadcast = State()
    waiting_for_promo_title = State()
    waiting_for_promo_description = State()
    waiting_for_promo_image = State()
    waiting_for_delete_promo_id = State()


ADMIN_MENU_BUTTONS = {
    '🔧 Админ панель',
    '➕ Начислить баллы',
    '➖ Списать баллы',
    '👥 Все подписчики',
    '📊 Баланс клиента',
    '➕ Добавить акцию',
    '➖ Удалить акцию',
    '📋 Список акций',
    '📢 Рассылка',
    '🏠 Главное меню',
}


def register_admin_handlers(dp: Dispatcher) -> None:
    """Регистрирует админские обработчики в диспетчере."""
    dp.message.register(show_admin_panel, lambda message: message.text == '🔧 Админ панель')
    dp.message.register(start_add_points, lambda message: message.text == '➕ Начислить баллы')
    dp.message.register(start_subtract_points, lambda message: message.text == '➖ Списать баллы')
    dp.message.register(show_all_users, lambda message: message.text == '👥 Все подписчики')
    dp.message.register(start_check_user_balance, lambda message: message.text == '📊 Баланс клиента')
    dp.message.register(start_add_promotion, lambda message: message.text == '➕ Добавить акцию')
    dp.message.register(start_delete_promotion, lambda message: message.text == '➖ Удалить акцию')
    dp.message.register(show_promotions_list, lambda message: message.text == '📋 Список акций')
    dp.message.register(cancel_admin_state, lambda message: message.text in ADMIN_MENU_BUTTONS, AdminStates.waiting_for_user_id)
    dp.message.register(process_user_id_for_points, AdminStates.waiting_for_user_id)
    dp.message.register(cancel_admin_state, lambda message: message.text in ADMIN_MENU_BUTTONS, AdminStates.waiting_for_points)
    dp.message.register(process_points_amount, AdminStates.waiting_for_points)
    dp.message.register(cancel_admin_state, lambda message: message.text in ADMIN_MENU_BUTTONS, AdminStates.waiting_for_promo_title)
    dp.message.register(start_promo_description, AdminStates.waiting_for_promo_title)
    dp.message.register(cancel_admin_state, lambda message: message.text in ADMIN_MENU_BUTTONS, AdminStates.waiting_for_promo_description)
    dp.message.register(start_promo_image, AdminStates.waiting_for_promo_description)
    dp.message.register(cancel_admin_state, lambda message: message.text in ADMIN_MENU_BUTTONS, AdminStates.waiting_for_promo_image)
    dp.message.register(save_promotion, lambda message: message.content_type in {'photo', 'text', 'document'}, AdminStates.waiting_for_promo_image)
    dp.message.register(cancel_admin_state, lambda message: message.text in ADMIN_MENU_BUTTONS, AdminStates.waiting_for_delete_promo_id)
    dp.message.register(process_delete_promotion, AdminStates.waiting_for_delete_promo_id)
    dp.message.register(start_broadcast, lambda message: message.text == '📢 Рассылка')
    dp.message.register(process_broadcast, AdminStates.waiting_for_broadcast)
    dp.message.register(return_to_main_menu, lambda message: message.text == '🏠 Главное меню')


async def check_admin(message: Message) -> bool:
    """Проверка, что входящий пользователь — админ."""
    if message.from_user.id != ADMIN_ID:
        await message.answer('❌ У вас нет доступа к этой команде.')
        return False
    return True


async def cancel_admin_state(message: Message, state: FSMContext) -> None:
    """Обрабатывает кнопку админа во время активного FSM-состояния."""
    if message.from_user.id != ADMIN_ID:
        return

    current_text = message.text or ''
    await state.clear()

    if current_text == '🏠 Главное меню':
        await message.answer(
            '🏠 Возвращаемся в главное меню.',
            reply_markup=get_main_keyboard(is_admin=True),
        )
        return

    if current_text == '🔧 Админ панель':
        await show_admin_panel(message)
        return

    if current_text == '➕ Начислить баллы':
        await start_add_points(message, state)
        return

    if current_text == '➖ Списать баллы':
        await start_subtract_points(message, state)
        return

    if current_text == '👥 Все подписчики':
        await show_all_users(message)
        return

    if current_text == '📊 Баланс клиента':
        await start_check_user_balance(message, state)
        return

    if current_text == '📢 Рассылка':
        await start_broadcast(message, state)
        return

    await message.answer(
        '🔄 Текущее действие отменено. Выберите пункт заново.',
        reply_markup=get_admin_keyboard(),
    )


async def show_admin_panel(message: Message) -> None:
    """Показывает админскую панель с кнопками управления."""
    if not await check_admin(message):
        return

    await message.answer(
        '🔧 <b>Админ-панель</b>\n'
        'Здесь ты можешь управлять баллами, акциями и рассылкой.',
        reply_markup=get_admin_keyboard(),
        parse_mode='HTML'
    )


async def start_add_points(message: Message, state: FSMContext) -> None:
    """Запускает процесс начисления баллов."""
    if not await check_admin(message):
        return

    await state.set_state(AdminStates.waiting_for_user_id)
    await state.update_data(action='add_points')
    await message.answer(
        '🧾 Введите user_id клиента, которому нужно начислить баллы.',
    )


async def start_subtract_points(message: Message, state: FSMContext) -> None:
    """Запускает процесс списания баллов."""
    if not await check_admin(message):
        return

    await state.set_state(AdminStates.waiting_for_user_id)
    await state.update_data(action='subtract_points')
    await message.answer(
        '➖ Введите user_id клиента, у которого нужно списать баллы.',
    )


async def start_check_user_balance(message: Message, state: FSMContext) -> None:
    """Запускает процесс проверки баланса клиента."""
    if not await check_admin(message):
        return

    await state.set_state(AdminStates.waiting_for_user_id)
    await state.update_data(action='check_balance')
    await message.answer(
        '📊 Введите user_id клиента, чтобы посмотреть его баланс.',
    )


async def start_add_promotion(message: Message, state: FSMContext) -> None:
    """Запускает процесс добавления новой акции."""
    if not await check_admin(message):
        return

    await state.set_state(AdminStates.waiting_for_promo_title)
    await state.update_data(action='add_promotion')
    await message.answer(
        '📝 Введите название акции.',
    )


async def start_promo_description(message: Message, state: FSMContext) -> None:
    """Сохраняет название акции и запрашивает описание."""
    if message.from_user.id != ADMIN_ID:
        return

    title = message.text.strip()
    await state.update_data(promo_title=title)
    await state.set_state(AdminStates.waiting_for_promo_description)
    await message.answer('✍️ Теперь введите описание акции.')


async def start_promo_image(message: Message, state: FSMContext) -> None:
    """Сохраняет описание акции и запрашивает изображение или ссылку."""
    if message.from_user.id != ADMIN_ID:
        return

    description = message.text.strip()
    await state.update_data(promo_description=description)
    await state.set_state(AdminStates.waiting_for_promo_image)
    await message.answer(
        '🖼️ Пришлите изображение акции, ссылку на картинку или напишите "нет", если без картинки.',
    )


async def save_promotion(message: Message, state: FSMContext) -> None:
    """Сохраняет новую акцию в базу данных."""
    if message.from_user.id != ADMIN_ID:
        return

    data = await state.get_data()
    title = data.get('promo_title')
    description = data.get('promo_description')
    if not title or not description:
        await message.answer('❌ Не удалось прочитать данные акции. Попробуйте снова.')
        await state.clear()
        return

    image_url = ''
    if message.photo:
        image_url = message.photo[-1].file_id
    elif message.document and message.document.mime_type.startswith('image/'):
        image_url = message.document.file_id
    elif message.text:
        image_text = message.text.strip()
        if image_text.lower() != 'нет':
            image_url = image_text

    promo_id = await add_promotion(title, description, image_url)
    await message.answer(
        f'✅ Акция добавлена: {title} (ID {promo_id}).',
    )
    await message.answer(
        '👆 Теперь нажмите нужную кнопку или вернитесь в главное меню.',
        reply_markup=get_admin_keyboard(),
    )
    await state.clear()


async def start_delete_promotion(message: Message, state: FSMContext) -> None:
    """Запускает процесс удаления акции."""
    if not await check_admin(message):
        return

    await state.set_state(AdminStates.waiting_for_delete_promo_id)
    await message.answer(
        '🗑️ Введите ID акции, которую нужно удалить.',
    )


async def process_delete_promotion(message: Message, state: FSMContext) -> None:
    """Удаляет акцию по ID."""
    if message.from_user.id != ADMIN_ID:
        return

    try:
        promo_id = int(message.text.strip())
    except ValueError:
        await message.answer('⚠️ Укажите ID цифрами, без пробелов.')
        return

    await delete_promotion(promo_id)
    await message.answer(
        f'✅ Акция с ID {promo_id} удалена (если она существовала).',
        reply_markup=get_admin_keyboard(),
    )
    await state.clear()


async def show_promotions_list(message: Message) -> None:
    """Показывает список акций с их ID для админа."""
    if not await check_admin(message):
        return

    promotions = await get_promotions()
    if not promotions:
        await message.answer('🔔 Список акций пуст.')
        return

    text_lines = ['📋 <b>Список акций:</b>']
    for promo_id, title, description, image_url in promotions:
        text_lines.append(f'• ID {promo_id}: {title} — {description[:50]}...')

    await message.answer('\n'.join(text_lines), parse_mode='HTML')


async def show_all_users(message: Message) -> None:
    """Показывает всех пользователей из базы данных."""
    if not await check_admin(message):
        return

    users = await get_all_users()
    if not users:
        await message.answer('⚠️ В базе ещё нет пользователей.')
        return

    text_lines = ['👥 <b>Все подписчики:</b>']
    for user_id, username, points in users:
        username_display = username or 'без имени'
        text_lines.append(f'• <b>{username_display}</b> (ID: {user_id}) — {points} баллов')

    await message.answer('\n'.join(text_lines), parse_mode='HTML')


async def process_user_id_for_points(message: Message, state: FSMContext) -> None:
    """Сохраняет user_id клиента и продолжает процесс по выбранному действию."""
    if message.from_user.id != ADMIN_ID:
        return

    try:
        target_user_id = int(message.text.strip())
    except ValueError:
        await message.answer('⚠️ Неверный user_id. Введите только цифры без пробелов.')
        return

    data = await state.get_data()
    action = data.get('action')

    if action == 'check_balance':
        points = await get_points(target_user_id)
        await message.answer(
            f'📊 Баланс пользователя {target_user_id}: {points} баллов.',
        )
        await state.clear()
        return

    await state.update_data(target_user_id=target_user_id)
    await state.set_state(AdminStates.waiting_for_points)

    if action == 'subtract_points':
        await message.answer('📥 Введите количество баллов для списания (например, 50).')
    else:
        await message.answer('📥 Введите количество баллов для начисления (например, 100).')


async def process_points_amount(message: Message, state: FSMContext, bot: Bot) -> None:
    """Начисляет или списывает баллы и уведомляет клиента."""
    if message.from_user.id != ADMIN_ID:
        return

    data = await state.get_data()
    target_user_id = data.get('target_user_id')
    action = data.get('action')
    if target_user_id is None or action is None:
        await message.answer('❌ Не найдено действие или user_id. Попробуйте заново.')
        await state.clear()
        return

    try:
        amount = int(message.text.strip())
    except ValueError:
        await message.answer('⚠️ Введите число баллов. Например: 50 или 120.')
        return

    if amount <= 0:
        await message.answer('⚠️ Сумма должна быть больше нуля.')
        return

    await add_user(target_user_id, None)

    if action == 'subtract_points':
        current_points = await get_points(target_user_id)
        if current_points < amount:
            await message.answer(
                f'⚠️ У клиента недостаточно баллов. Текущий баланс: {current_points}.',
            )
            return

        new_balance = await add_points(target_user_id, -amount)
        await message.answer(
            f'✅ Списано {amount} баллов пользователю {target_user_id}.\n'
            f'Новый баланс: {new_balance} баллов.',
        )

        notify_text = (
            f'⚠️ С вашего счета списано {amount} баллов.\n'
            f'Текущий баланс: {new_balance} баллов.\n'
            'Если есть вопросы, напишите мастеру.'
        )
    else:
        new_balance = await add_points(target_user_id, amount)
        await message.answer(
            f'✅ Начислено {amount} баллов пользователю {target_user_id}.\n'
            f'Новый баланс: {new_balance} баллов.',
        )

        notify_text = (
            f'🎉 Вам начислено {amount} баллов!\n'
            f'Теперь у вас {new_balance} баллов.\n'
            'Спасибо, что выбрали Kar Tattoo!'
        )

    try:
        await bot.send_message(
            target_user_id,
            notify_text,
        )
        await message.answer('📩 Клиент был уведомлен.')
    except exceptions.TelegramForbiddenError:
        await message.answer('⚠️ Не удалось уведомить клиента — он мог заблокировать бота.')
    except exceptions.TelegramBadRequest:
        await message.answer('⚠️ Не удалось отправить уведомление клиенту. Проверьте правильность user_id.')

    await state.clear()


async def start_broadcast(message: Message, state: FSMContext) -> None:
    """Запускает процесс рассылки всем пользователям."""
    if not await check_admin(message):
        return

    await state.set_state(AdminStates.waiting_for_broadcast)
    await message.answer(
        '📢 Отправь текст или фото с подписью для рассылки всем подписчикам.',
    )


async def process_broadcast(message: Message, state: FSMContext, bot: Bot) -> None:
    """Рассылает текст или фото всем пользователям из БД."""
    if message.from_user.id != ADMIN_ID:
        return

    users = await get_all_users()
    if not users:
        await message.answer('⚠️ В базе пока нет пользователей.')
        await state.clear()
        return

    success_count = 0
    error_count = 0

    if message.photo:
        photo = message.photo[-1]
        caption = message.caption or '📢 Новое сообщение от Kar Tattoo'
        for user_id, _, _ in users:
            try:
                await bot.send_photo(chat_id=user_id, photo=photo.file_id, caption=caption)
                success_count += 1
            except (exceptions.TelegramForbiddenError, exceptions.TelegramBadRequest):
                error_count += 1
            await asyncio.sleep(0.05)
    elif message.text:
        text = message.text.strip()
        for user_id, _, _ in users:
            try:
                await bot.send_message(chat_id=user_id, text=text)
                success_count += 1
            except (exceptions.TelegramForbiddenError, exceptions.TelegramBadRequest):
                error_count += 1
            await asyncio.sleep(0.05)
    else:
        await message.answer('⚠️ Отправьте текст или фото для рассылки.')
        return

    await message.answer(
        f'✅ Рассылка завершена.\n'
        f'Доставлено: {success_count} \n'
        f'Ошибок: {error_count}',
    )
    await state.clear()


async def return_to_main_menu(message: Message) -> None:
    """Возвращает пользователя в главное меню."""
    if not await check_admin(message):
        return

    await message.answer(
        '🏠 Возвращаемся в главное меню.',
        reply_markup=get_main_keyboard(is_admin=True),
    )
