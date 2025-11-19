from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from functools import wraps

from database.crud import (
    get_orders_by_status,
    get_order,
    update_order_status,
    get_user
)
from keyboards.admin_kb import (
    get_admin_main_menu,
    get_order_actions_keyboard
)
from utils.notifications import notify_order_status_change
from config import ADMIN_IDS
from datetime import datetime

router = Router()


def admin_only(func):
    """Декоратор для проверки прав админа"""
    @wraps(func)
    async def wrapper(callback: CallbackQuery, **kwargs):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("У вас нет доступа", show_alert=True)
            return
        # Фильтруем kwargs, оставляя только те, которые принимает функция
        import inspect
        sig = inspect.signature(func)
        filtered_kwargs = {k: v for k, v in kwargs.items() if k in sig.parameters}
        return await func(callback, **filtered_kwargs)
    return wrapper


async def format_order_card(order) -> str:
    """Форматировать карточку заказа для админа"""
    status_emoji = {
        "new": "🆕",
        "preparing": "🔥",
        "ready": "✅",
        "completed": "✅",
        "cancelled": "❌"
    }.get(order.status, "📦")
    
    payment_emoji = "💳" if order.payment_method == "online" else "💵"
    delivery_emoji = "🚗" if order.delivery_type == "delivery" else "🏃"
    
    text = f"{status_emoji} *Заказ #{order.id}*\n\n"
    
    # Информация о клиенте
    user = await get_user(order.user_id)
    text += f"*Клиент:* {order.customer_name or (user.first_name if user else None) or 'Не указано'}\n"
    if user and user.username:
        text += f"@{user.username}\n"
    text += f"*Телефон:* {order.customer_phone or 'Не указан'}\n\n"
    
    # Товары
    text += "*Товары:*\n"
    for item in order.items_json.get("items", []):
        text += f"• {item['name']}"
        if item.get('weight_size'):
            text += f" ({item['weight_size']})"
        text += f" ×{item.get('quantity', 1)}\n"
        
        if item.get('addons'):
            for addon in item['addons']:
                price_text = f" +{int(addon['price'])}₽" if addon['price'] > 0 else " (бесплатно)"
                text += f"  + {addon['name']}{price_text}\n"
    
    text += f"\n*Сумма:* {int(order.total_price)}₽ {payment_emoji}\n"
    
    if order.bonus_used > 0:
        text += f"Бонусов списано: {int(order.bonus_used)}₽\n"
    
    text += f"\n*{delivery_emoji} {order.delivery_type or 'Не указано'}*\n"
    
    if order.delivery_address:
        text += f"Адрес: {order.delivery_address}\n"
    
    text += f"*Время:* {order.delivery_time or 'Не указано'}\n"
    text += f"*Создан:* {order.created_at.strftime('%d.%m.%Y %H:%M')}"
    
    return text


@router.callback_query(F.data == "admin:main")
@admin_only
async def admin_main_menu(callback: CallbackQuery):
    """Главное меню админа"""
    new_orders = await get_orders_by_status("new")
    preparing_orders = await get_orders_by_status("preparing")
    ready_orders = await get_orders_by_status("ready")
    
    text = "🔧 *АДМИН-ПАНЕЛЬ*\n\n"
    text += "Выберите раздел:"
    
    keyboard = get_admin_main_menu(
        len(new_orders),
        len(preparing_orders),
        len(ready_orders)
    )
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:orders:"))
@admin_only
async def show_orders_list(callback: CallbackQuery):
    """Показать список заказов по статусу"""
    status = callback.data.split(":")[2]
    
    status_names = {
        "new": "🆕 НОВЫЕ ЗАКАЗЫ",
        "preparing": "🔥 В РАБОТЕ",
        "ready": "✅ ГОТОВЫЕ ЗАКАЗЫ"
    }
    
    orders = await get_orders_by_status(status)
    
    if not orders:
        text = f"{status_names.get(status, 'Заказы')}\n\n"
        text += "Нет заказов в этом статусе"
        
        keyboard = get_admin_main_menu(0, 0, 0)
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
        await callback.answer()
        return
    
    # Показываем первый заказ
    await show_order_detail(callback, orders[0].id, status)


async def show_order_detail(callback: CallbackQuery, order_id: int, back_status: str = None):
    """Показать детали заказа"""
    order = await get_order(order_id)
    
    if not order:
        await callback.answer("Заказ не найден", show_alert=True)
        return
    
    text = await format_order_card(order)
    keyboard = get_order_actions_keyboard(order.id, order.status)
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")


@router.callback_query(F.data.startswith("admin:order:accept:"))
@admin_only
async def accept_order(callback: CallbackQuery):
    """Принять заказ в работу"""
    order_id = int(callback.data.split(":")[3])
    
    await update_order_status(order_id, "preparing")
    order = await get_order(order_id)
    
    if order:
        await notify_order_status_change(
            callback.bot,
            order,
            "Ваш заказ готовится! 🔥"
        )
    
    await callback.answer("Заказ принят в работу")
    await show_order_detail(callback, order_id, "preparing")


@router.callback_query(F.data.startswith("admin:order:ready:"))
@admin_only
async def mark_order_ready(callback: CallbackQuery):
    """Отметить заказ как готовый"""
    order_id = int(callback.data.split(":")[3])
    
    await update_order_status(order_id, "ready", ready_at=datetime.utcnow())
    order = await get_order(order_id)
    
    if order:
        await notify_order_status_change(
            callback.bot,
            order,
            "Ваш заказ готов! 🎉"
        )
    
    await callback.answer("Заказ отмечен как готовый")
    await show_order_detail(callback, order_id, "ready")


@router.callback_query(F.data.startswith("admin:order:complete:"))
@admin_only
async def complete_order(callback: CallbackQuery):
    """Отметить заказ как выданный"""
    order_id = int(callback.data.split(":")[3])
    
    await update_order_status(order_id, "completed")
    
    await callback.answer("Заказ отмечен как выданный")
    await admin_main_menu(callback)


@router.callback_query(F.data.startswith("admin:order:cancel:"))
@admin_only
async def cancel_order(callback: CallbackQuery):
    """Отменить заказ"""
    order_id = int(callback.data.split(":")[3])
    
    await update_order_status(order_id, "cancelled")
    order = await get_order(order_id)
    
    if order:
        await notify_order_status_change(
            callback.bot,
            order,
            "Ваш заказ отменен"
        )
    
    await callback.answer("Заказ отменен")
    await admin_main_menu(callback)


@router.callback_query(F.data.startswith("admin:order:back:"))
@admin_only
async def back_order_to_preparing(callback: CallbackQuery):
    """Вернуть заказ в работу"""
    order_id = int(callback.data.split(":")[3])
    
    await update_order_status(order_id, "preparing")
    
    await callback.answer("Заказ возвращен в работу")
    await show_order_detail(callback, order_id, "preparing")

