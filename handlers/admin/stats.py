from aiogram import Router, F
from aiogram.types import CallbackQuery
from datetime import date
from functools import wraps
import inspect

from database.crud import get_daily_stats
from keyboards.admin_kb import get_admin_main_menu
from config import ADMIN_IDS

router = Router()


def admin_only(func):
    """Декоратор для проверки прав админа"""
    @wraps(func)
    async def wrapper(callback: CallbackQuery, **kwargs):
        if callback.from_user.id not in ADMIN_IDS:
            await callback.answer("У вас нет доступа", show_alert=True)
            return
        # Фильтруем kwargs, оставляя только те, которые принимает функция
        sig = inspect.signature(func)
        filtered_kwargs = {k: v for k, v in kwargs.items() if k in sig.parameters}
        return await func(callback, **filtered_kwargs)
    return wrapper


@router.callback_query(F.data == "admin:stats:today")
@admin_only
async def show_daily_stats(callback: CallbackQuery):
    """Показать статистику за день"""
    stats = await get_daily_stats()
    
    text = f"📊 *СТАТИСТИКА ЗА {date.today().strftime('%d.%m.%Y')}*\n\n"
    text += f"*Заказов:* {stats['total_orders']}\n"
    text += f"*Выручка:* {int(stats['revenue'])}₽\n"
    text += f"*Средний чек:* {int(stats['avg_check'])}₽\n"
    text += f"*Отмен:* {stats['cancelled_orders']}\n\n"
    
    if stats['top_items']:
        text += "*Топ товаров:*\n"
        for i, (item_name, count) in enumerate(stats['top_items'], 1):
            text += f"{i}. {item_name} — {count} шт\n"
    
    keyboard = get_admin_main_menu(0, 0, 0)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()

