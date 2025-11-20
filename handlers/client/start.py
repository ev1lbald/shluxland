from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.crud import get_or_create_user, find_user_by_referral_code, add_bonus_to_user, get_orders_by_status, update_user_referred_by
from keyboards.client_kb import get_main_menu
from keyboards.admin_kb import get_admin_main_menu
from config import REFERRAL_BONUS_REFERRER, REFERRAL_BONUS_NEW, ADMIN_IDS

router = Router()


class ReferralStates(StatesGroup):
    waiting = State()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Обработка команды /start"""
    await state.clear()
    
    user = await get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )
    
    # Проверка реферального кода
    args = message.text.split()[1:] if len(message.text.split()) > 1 else []
    
    if args and args[0].startswith("ref_"):
        referral_code = args[0].replace("ref_", "")
        if user.referred_by is None:  # Пользователь еще не был рефералом
            referrer = await find_user_by_referral_code(referral_code)
            if referrer and referrer.telegram_id != user.telegram_id:
                await update_user_referred_by(user.telegram_id, referrer.telegram_id)
                await add_bonus_to_user(referrer.telegram_id, REFERRAL_BONUS_REFERRER)
                await add_bonus_to_user(user.telegram_id, REFERRAL_BONUS_NEW)
                
                text = "🎉 *Добро пожаловать в Шаурляндию!* 🌯\n\n"
                text += f"Вы зарегистрировались по реферальной ссылке!\n"
                text += f"Вам начислено {REFERRAL_BONUS_NEW} бонусов! 🎁"
            else:
                text = "🎉 *Добро пожаловать в Шаурляндию!* 🌯\n\n"
                text += "Давайте закажем что-нибудь вкусненькое! 🍽️"
        else:
            text = "🎉 *Добро пожаловать в Шаурляндию!* 🌯\n\n"
            text += "Давайте закажем что-нибудь вкусненькое! 🍽️"
    else:
        text = "🎉 *Добро пожаловать в Шаурляндию!* 🌯\n\n"
        text += "Давайте закажем что-нибудь вкусненькое! 🍽️"
    
    await message.answer(
        text=text,
        reply_markup=get_main_menu(),
        parse_mode="Markdown"
    )


@router.message(F.text == "🍽️ Меню")
async def show_menu(message: Message):
    """Показать категории меню"""
    from handlers.client.menu import show_categories
    await show_categories(message)


@router.message(F.text == "🛒 Корзина")
async def show_cart(message: Message):
    """Показать корзину"""
    from handlers.client.cart import show_cart_handler
    await show_cart_handler(message)


@router.message(F.text == "🎁 Бонусы")
async def show_bonuses(message: Message):
    """Показать баланс бонусов"""
    from handlers.client.bonuses import show_bonus_balance
    await show_bonus_balance(message)


@router.message(F.text == "📞 Контакты")
async def show_contacts(message: Message):
    """Показать контакты"""
    from config import SHOP_ADDRESS, SHOP_PHONE
    
    text = "📞 *Контакты*\n\n"
    text += f"📍 *Адрес:* {SHOP_ADDRESS}\n"
    text += f"☎️ *Телефон:* {SHOP_PHONE}\n\n"
    text += "🗺️ [Открыть на карте](https://yandex.ru/maps/org/shaurlyandiya/80485307718/)\n\n"
    text += "Мы работаем для вас! 🌯"
    
    await message.answer(text, parse_mode="Markdown", disable_web_page_preview=True)


@router.message(Command("invite"))
async def cmd_invite(message: Message):
    """Реферальная ссылка"""
    user = await get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )
    
    bot_username = (await message.bot.get_me()).username
    referral_link = f"https://t.me/{bot_username}?start=ref_{user.referral_code}"
    
    text = "🎁 *Реферальная программа*\n\n"
    text += f"Ваша реферальная ссылка:\n`{referral_link}`\n\n"
    text += f"При первом заказе реферала:\n"
    text += f"• Вам начисляется {REFERRAL_BONUS_REFERRER} бонусов\n"
    text += f"• Рефералу начисляется {REFERRAL_BONUS_NEW} бонусов"
    
    await message.answer(text, parse_mode="Markdown")


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Админ-панель (только для админов)"""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("У вас нет доступа к админ-панели")
        return
    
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
    
    await message.answer(text, reply_markup=keyboard, parse_mode="Markdown")

