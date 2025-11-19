import re
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.crud import (
    get_or_create_user, update_user_phone, create_order, get_user_orders,
    update_order_status, get_user, add_bonus_to_user, subtract_bonus_from_user,
    increment_user_total_spent
)
from handlers.client.menu import user_carts
from keyboards.client_kb import (
    get_share_contact_keyboard,
    get_pickup_time_keyboard,
    get_payment_method_keyboard,
    get_bonus_usage_keyboard,
    get_order_tracking_keyboard,
    get_main_menu
)
from utils.cart import Cart
from utils.bonuses import (
    calculate_max_bonus_usage,
    calculate_final_price,
    calculate_bonus_amount,
    get_loyalty_tier
)
from utils.notifications import notify_admins_new_order
from config import SHOP_ADDRESS
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo
import re

router = Router()

MOSCOW_TZ = ZoneInfo("Europe/Moscow")
MIN_LEAD_MINUTES = 20
WORKDAY_START_MIN = 7 * 60
WORKDAY_END_MIN = 24 * 60
BREAK_START_MIN = 20 * 60 + 30
BREAK_END_MIN = 21 * 60


def get_moscow_now() -> datetime:
    return datetime.now(MOSCOW_TZ)


def validate_pickup_datetime(target_dt: datetime, now: datetime) -> tuple[bool, str]:
    if target_dt.date() != now.date():
        return False, "Заказ можно оформить только на текущий день."
    if target_dt < now + timedelta(minutes=MIN_LEAD_MINUTES):
        return False, "Минимальное время приготовления — 20 минут."
    minutes = target_dt.hour * 60 + target_dt.minute
    if minutes < WORKDAY_START_MIN or minutes >= WORKDAY_END_MIN:
        return False, "Мы работаем с 07:00 до 00:00."
    if BREAK_START_MIN <= minutes < BREAK_END_MIN:
        return False, "Перерыв 20:30‑21:00."
    return True, ""


async def prompt_pickup_time(target: Message | CallbackQuery, state: FSMContext, prefixed_text: str = ""):
    """Отправить сообщение с выбором времени самовывоза"""
    await state.set_state(CheckoutStates.waiting_pickup_time)
    text = prefixed_text
    text += "🏃 *Самовывоз*\n\n"
    text += f"📍 Адрес: {SHOP_ADDRESS}\n"
    text += "⏰ Работаем с 07:00 до 00:00 (перерыв 20:30‑21:00)\n"
    text += "Выберите время получения:"
    keyboard = get_pickup_time_keyboard()
    if isinstance(target, Message):
        await target.answer(text, reply_markup=keyboard, parse_mode="Markdown")
    else:
        await target.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")


class CheckoutStates(StatesGroup):
    waiting_name = State()
    waiting_phone = State()
    waiting_pickup_time = State()
    waiting_custom_pickup_time = State()
    waiting_payment_method = State()
    waiting_bonus_usage = State()


@router.message(F.text == "◀️ Отмена")
async def cancel_checkout(message: Message, state: FSMContext):
    """Обработка кнопки отмены"""
    if await state.get_state() is None:
        return
    await state.clear()
    await message.answer("Оформление заказа отменено.", reply_markup=get_main_menu())


@router.message(CheckoutStates.waiting_name)
async def process_name(message: Message, state: FSMContext):
    """Обработка имени"""
    if len(message.text) < 2:
        await message.answer("Пожалуйста, введите корректное имя (минимум 2 символа):")
        return
    
    await state.update_data(customer_name=message.text)
    
    # Проверяем, есть ли сохраненный телефон
    user = await get_user(message.from_user.id)
    
    if user and user.phone:
        await state.update_data(customer_phone=user.phone)
        
        text = "✅ Имя сохранено\n\n"
        text += f"Телефон: {user.phone}\n\n"
        
        await prompt_pickup_time(message, state, prefixed_text=text)
    else:
        await state.set_state(CheckoutStates.waiting_phone)
        
        text = "✅ Имя сохранено\n\n"
        text += "Введите ваш телефон или поделитесь контактом:"
        
        keyboard = get_share_contact_keyboard()
        await message.answer(text, reply_markup=keyboard, parse_mode="Markdown")


@router.message(CheckoutStates.waiting_phone)
async def process_phone(message: Message, state: FSMContext):
    """Обработка телефона"""
    phone = None
    
    if message.contact:
        phone = message.contact.phone_number
    elif message.text and message.text.replace(" ", "").replace("-", "").replace("+", "").isdigit():
        phone = message.text
    else:
        await message.answer("Пожалуйста, введите корректный номер телефона или поделитесь контактом:")
        return
    
    await state.update_data(customer_phone=phone)
    await update_user_phone(message.from_user.id, phone)
    
    text = "✅ Телефон сохранен\n\n"
    
    await prompt_pickup_time(message, state, prefixed_text=text)


@router.callback_query(F.data.startswith("pickup_time:"), CheckoutStates.waiting_pickup_time)
async def process_pickup_time(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора времени самовывоза"""
    time_type = callback.data.split(":")[1]
    now = get_moscow_now()
    
    if time_type == "ASAP":
        await state.update_data(pickup_time="ASAP")
        await state.set_state(CheckoutStates.waiting_payment_method)
        text = "✅ Время: Как можно быстрее (~20 мин)\n\n"
        text += "Выберите способ оплаты:"
        keyboard = get_payment_method_keyboard()
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
        await callback.answer()
        return
    
    if time_type in {"30", "60"}:
        target_dt = now + timedelta(minutes=int(time_type))
        is_valid, error = validate_pickup_datetime(target_dt, now)
        if not is_valid:
            await callback.answer(error, show_alert=True)
            await prompt_pickup_time(callback, state)
            return
        pickup_text = target_dt.strftime("%H:%M")
        await state.update_data(pickup_time=pickup_text)
        await state.set_state(CheckoutStates.waiting_payment_method)
        text = f"✅ Время: {pickup_text}\n\nВыберите способ оплаты:"
        keyboard = get_payment_method_keyboard()
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
        await callback.answer()
        return
    
    # Пользователь выбрал "На своё время"
    await state.set_state(CheckoutStates.waiting_custom_pickup_time)
    instructions = (
        "⏰ Введите желаемое время в формате *HH:MM* (например, 18:45).\n\n"
        "• Работаем с 07:00 до 00:00\n"
        "• Перерыв 20:30–21:00\n"
        "• Минимум за 20 минут до получения\n"
    )
    await callback.message.edit_text(instructions, parse_mode="Markdown")
    await callback.answer()


@router.message(CheckoutStates.waiting_custom_pickup_time)
async def process_custom_pickup_time(message: Message, state: FSMContext):
    """Обработка времени, введенного вручную"""
    text = message.text.strip()
    match = re.fullmatch(r"(\d{1,2}):(\d{2})", text)
    if not match:
        await message.answer("⏰ Введите время в формате HH:MM, например 18:45.")
        return
    
    hour, minute = map(int, match.groups())
    if hour > 23 or minute > 59:
        await message.answer("Некорректное время. Используйте формат HH:MM (00-23:59).")
        return
    
    now = get_moscow_now()
    target_dt = datetime.combine(
        now.date(),
        time(hour, minute, tzinfo=MOSCOW_TZ)
    )
    is_valid, error = validate_pickup_datetime(target_dt, now)
    if not is_valid:
        await message.answer(error)
        return
    
    pickup_text = target_dt.strftime("%H:%M")
    await state.update_data(pickup_time=pickup_text)
    await state.set_state(CheckoutStates.waiting_payment_method)
    
    text = f"✅ Время: {pickup_text}\n\nВыберите способ оплаты:"
    keyboard = get_payment_method_keyboard()
    await message.answer(text, reply_markup=keyboard, parse_mode="Markdown")


@router.callback_query(F.data.startswith("payment:"), CheckoutStates.waiting_payment_method)
async def process_payment_method(callback: CallbackQuery, state: FSMContext):
    """Обработка способа оплаты"""
    payment_method = callback.data.split(":")[1]
    
    await state.update_data(payment_method=payment_method)
    
    # Проверяем бонусы
    user = await get_user(callback.from_user.id)
    cart = user_carts.get(callback.from_user.id, Cart())
    
    if user and user.bonus_balance > 0:
        max_bonus = calculate_max_bonus_usage(cart.get_total_price())
        bonus_to_use = min(user.bonus_balance, max_bonus)
        
        if bonus_to_use > 0:
            await state.update_data(pending_bonus_usage=bonus_to_use)
            await state.set_state(CheckoutStates.waiting_bonus_usage)
            
            text = f"💰 У вас {int(user.bonus_balance)} бонусов\n\n"
            text += f"Максимум к списанию: {int(bonus_to_use)}₽ (30% от суммы)\n\n"
            text += "Списать бонусы?"
            
            keyboard = get_bonus_usage_keyboard()
            await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
            await callback.answer()
            return
    
    # Если бонусов нет или не подходят, переходим к оформлению
    await complete_order(callback, state, 0)


@router.callback_query(F.data.startswith("bonus_use:"), CheckoutStates.waiting_bonus_usage)
async def process_bonus_usage(callback: CallbackQuery, state: FSMContext):
    """Обработка использования бонусов"""
    use_bonus = callback.data.split(":")[1] == "yes"
    data = await state.get_data()
    
    bonus_to_use = 0
    if use_bonus:
        bonus_to_use = data.get("pending_bonus_usage", 0)
    
    await complete_order(callback, state, bonus_to_use)


async def complete_order(callback: CallbackQuery, state: FSMContext, bonus_used: float):
    """Завершить оформление заказа"""
    data = await state.get_data()
    user_id = callback.from_user.id
    
    if user_id not in user_carts or not user_carts[user_id].items:
        await callback.answer("Корзина пуста", show_alert=True)
        await state.clear()
        return
    
    cart = user_carts[user_id]
    
    total_price = cart.get_total_price()
    final_price = calculate_final_price(total_price, bonus_used)
    
    user = await get_user(user_id)
    total_spent = user.total_spent if user and user.total_spent else 0.0
    loyalty_tier = get_loyalty_tier(total_spent)
    
    # Создаем заказ
    order = await create_order(
        user_id=user_id,
        items_json=cart.to_dict(),
        total_price=final_price,
        bonus_used=bonus_used,
        customer_name=data.get("customer_name"),
        customer_phone=data.get("customer_phone"),
        delivery_type="pickup",
        delivery_address=None,
        delivery_time=data.get("pickup_time"),
        payment_method=data.get("payment_method")
    )
    
    # Списываем бонусы, если использованы
    if bonus_used > 0:
        await subtract_bonus_from_user(user_id, bonus_used)
    
    # Обработка оплаты
    payment_method = data.get("payment_method", "cash")
    
    # Помечаем заказ как новый
    await update_order_status(order.id, "new")
    
    # Уведомляем администраторов о новом заказе
    await notify_admins_new_order(callback.bot, order)
    
    # Формируем сообщение
    text = f"✅ *Заказ #{order.id} принят!*\n\n"
    text += f"Сумма: {int(final_price)}₽\n"
    if bonus_used > 0:
        text += f"Бонусов списано: {int(bonus_used)}₽\n"
    text += f"Оплата: {'💳 Онлайн' if payment_method == 'online' else '💵 Наличными'}\n\n"
    text += "Статус: Готовится 🔥\n"
    
    delivery_time_text = data.get('pickup_time', '20 минут')
    if delivery_time_text == "ASAP":
        text += "Время готовности: Как можно быстрее (~20 мин)"
    else:
        text += f"Время готовности: ~{delivery_time_text}"
    
    # Начисляем бонусы
    bonus_amount = calculate_bonus_amount(final_price, total_spent)
    text += f"\nНачислено: {int(bonus_amount)}⭐ ({loyalty_tier['emoji']} {loyalty_tier['name']} — {int(loyalty_tier['percent'] * 100)}% кешбэк)"
    
    await callback.message.edit_text(text, reply_markup=get_order_tracking_keyboard(order.id), parse_mode="Markdown")
    
    await add_bonus_to_user(user_id, bonus_amount)
    await increment_user_total_spent(user_id, final_price)
    
    # Очищаем корзину
    cart.clear()
    user_carts[user_id] = cart
    
    await state.clear()
    await callback.answer()


@router.callback_query(F.data.startswith("cancel_order:"))
async def cancel_order(callback: CallbackQuery):
    """Отменить заказ"""
    order_id = int(callback.data.split(":")[1])
    
    await update_order_status(order_id, "cancelled")
    
    text = f"❌ Заказ #{order_id} отменен"
    await callback.message.edit_text(text, parse_mode="Markdown")
    await callback.answer("Заказ отменен")


@router.message(F.text == "📦 Мои заказы")
async def show_my_orders(message: Message):
    """Показать заказы пользователя"""
    orders = await get_user_orders(message.from_user.id, limit=10)
    
    if not orders:
        await message.answer("У вас пока нет заказов", parse_mode="Markdown")
        return
    
    text = "📦 *Ваши заказы:*\n\n"
    
    for order in orders:
        status_emoji = {
            "new": "🆕",
            "preparing": "🔥",
            "ready": "🎉",
            "completed": "✅",
            "cancelled": "❌"
        }.get(order.status, "📦")
        
        text += f"{status_emoji} *Заказ #{order.id}*\n"
        text += f"Сумма: {int(order.total_price)}₽\n"
        text += f"Статус: {order.status}\n"
        text += f"Дата: {order.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
    
    await message.answer(text, parse_mode="Markdown")

