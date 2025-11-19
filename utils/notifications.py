from aiogram import Bot
from database.models import Order
from config import ADMIN_IDS


async def notify_order_status_change(bot: Bot, order: Order, status_text: str):
    """Уведомить клиента об изменении статуса заказа"""
    status_emojis = {
        "preparing": "🔥",
        "ready": "🎉",
        "completed": "✅",
        "cancelled": "❌"
    }
    
    emoji = status_emojis.get(order.status, "📦")
    
    text = f"{emoji} *Заказ #{order.id}*\n\n"
    text += f"{status_text}\n\n"
    
    if order.status == "ready":
        text += "Можете забирать!"
    elif order.status == "preparing":
        text += "Ваш заказ готовится!"
    
    try:
        await bot.send_message(
            chat_id=order.user_id,
            text=text,
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Ошибка отправки уведомления: {e}")


async def notify_admins_new_order(bot: Bot, order: Order):
    """Уведомить всех администраторов о новом заказе"""
    if not ADMIN_IDS:
        return
    
    payment_emoji = "💳" if order.payment_method == "online" else "💵"
    delivery_emoji = "🚗" if order.delivery_type == "delivery" else "🏃"
    
    text = "🆕 *НОВЫЙ ЗАКАЗ!*\n\n"
    text += f"*Заказ #{order.id}*\n\n"
    
    # Информация о клиенте
    from database.crud import get_user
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
    if order.created_at:
        text += f"*Создан:* {order.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
    else:
        text += "*Создан:* Только что\n\n"
    text += "Используйте /admin для управления заказами"
    
    # Отправляем уведомление всем администраторам
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                chat_id=admin_id,
                text=text,
                parse_mode="Markdown"
            )
        except Exception as e:
            print(f"Ошибка отправки уведомления администратору {admin_id}: {e}")

