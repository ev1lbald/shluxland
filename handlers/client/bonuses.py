from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from database.crud import get_user
from keyboards.client_kb import get_main_menu
from utils.bonuses import get_loyalty_tier, get_next_tier_info, LOYALTY_TIERS

router = Router()


async def show_bonus_balance(message: Message):
    """Показать баланс бонусов"""
    user = await get_user(message.from_user.id)
    
    if not user:
        await message.answer("Ошибка получения данных пользователя")
        return
    
    total_spent = user.total_spent or 0
    tier = get_loyalty_tier(total_spent)
    next_tier = get_next_tier_info(total_spent)
    
    text = "🎁 *Программа лояльности*\n\n"
    text += f"*Ваш баланс:* {int(user.bonus_balance)} ⭐ (1 ⭐ = 1 ₽)\n"
    text += f"*Текущий уровень:* {tier['emoji']} {tier['name']} — {int(tier['percent'] * 100)}% кешбэк\n"
    text += f"*Сумма покупок:* {int(total_spent)} ₽\n"
    if next_tier:
        text += f"До уровня {next_tier['emoji']} {next_tier['name']} осталось {int(next_tier['amount_left'])} ₽\n"
    text += "\n*Уровни программы:*\n"
    for lvl in LOYALTY_TIERS:
        max_label = "∞" if lvl["max"] == float("inf") else f"{int(lvl['max'])} ₽"
        text += f"{lvl['emoji']} {lvl['name']} — {int(lvl['percent'] * 100)}% · от {int(lvl['min'])} ₽ до {max_label}\n"
    text += "\n• Предъявляйте QR-код при оплате\n"
    text += "• Чем больше сумма покупок, тем выше уровень и кешбэк\n"
    text += "• ⭐ начисляются автоматически и тратятся по курсу 1 ⭐ = 1 ₽\n"
    
    await message.answer(text, reply_markup=get_main_menu(), parse_mode="Markdown")


@router.message(Command("balance"))
async def cmd_balance(message: Message):
    """Команда /balance"""
    await show_bonus_balance(message)

