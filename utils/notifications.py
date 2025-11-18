from aiogram import Bot
from database.models import Order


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

