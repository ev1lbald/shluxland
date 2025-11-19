from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest

from database.crud import get_menu_items, get_menu_item, get_all_addons
from keyboards.client_kb import (
    get_categories_keyboard,
    get_menu_items_list_keyboard,
    get_addons_keyboard
)
from utils.cart import Cart

ADDON_EMOJI = {
    "Курица": "🍗",
    "Креветка 1 шт": "🦐",
    "Сухой жареный лук": "🧅",
    "Фасоль": "🫘",
    "Сыр Чеддер": "🧀",
    "Сыр Пармезан": "🧀",
    "Жареный картофель фри": "🍟",
    "Жареные грибы (шампиньоны)": "🍄",
    "Перец Халапеньо": "🌶️",
    "Перец болгарский сладкий": "🫑",
    "Острый соус": "🔥",
    "Красный лук": "🧅"
}

router = Router()


# Хранилище корзин пользователей (в продакшене лучше использовать Redis)
user_carts = {}
user_addon_selection = {}  # Временное хранение выбранных добавок


async def show_categories(message_or_query: Message | CallbackQuery):
    """Показать категории меню"""
    text = "🍽️ *Выберите категорию:*"
    keyboard = get_categories_keyboard()
    
    if isinstance(message_or_query, Message):
        await message_or_query.answer(text, reply_markup=keyboard, parse_mode="Markdown")
    else:
        await message_or_query.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")


@router.callback_query(F.data.startswith("category:"))
async def show_category_items(callback: CallbackQuery):
    """Показать список товаров категории"""
    category = callback.data.split(":")[1]
    
    items = await get_menu_items(category=category)
    
    if not items:
        await callback.answer("В этой категории пока нет товаров", show_alert=True)
        await show_categories(callback)
        return
    
    # Показываем список товаров
    category_emojis = {
        "Шаурма и креветки": "🌯",
        "Напитки": "🥤"
    }
    category_emoji = category_emojis.get(category, "🍽️")
    text = f"{category_emoji} *{category.upper()}*\n\n"
    text += "Выберите товар:"
    
    keyboard = get_menu_items_list_keyboard(items, category)
    
    if isinstance(callback, CallbackQuery):
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    else:
        await callback.answer(text, reply_markup=keyboard, parse_mode="Markdown")
    
    await callback.answer()


@router.callback_query(F.data == "menu_categories")
async def back_to_categories(callback: CallbackQuery):
    """Вернуться к списку категорий"""
    await show_categories(callback)


@router.callback_query(F.data.startswith("item_select:"))
async def show_item_details(callback: CallbackQuery):
    """Показать детали товара при выборе из списка"""
    item_id = int(callback.data.split(":")[1])
    
    item = await get_menu_item(item_id)
    if not item:
        await callback.answer("Товар не найден", show_alert=True)
        return
    
    # Если товар из категории "Напитки", сразу добавляем в корзину без добавок
    if item.category == "Напитки":
        user_id = callback.from_user.id
        
        # Добавляем в корзину без добавок
        if user_id not in user_carts:
            user_carts[user_id] = Cart()
        else:
            user_carts[user_id] = Cart(user_carts[user_id].to_dict())
        
        user_carts[user_id].add_item(item, [])
        
        # Возвращаемся к списку товаров категории
        items = await get_menu_items(category=item.category)
        category_emojis = {
            "Шаурма и креветки": "🌯",
            "Напитки": "🥤"
        }
        category_emoji = category_emojis.get(item.category, "🍽️")
        text = f"{category_emoji} *{item.category.upper()}*\n\n"
        text += "Выберите товар:"
        
        keyboard = get_menu_items_list_keyboard(items, item.category)
        try:
            await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
        except TelegramBadRequest:
            # Сообщение уже содержит тот же текст, просто показываем уведомление
            pass
        await callback.answer("✅ Добавлено в корзину! 🛒")
        return
    
    # Для остальных категорий показываем выбор добавок
    # Формируем текст с описанием
    text = ""
    
    # Метки
    if item.is_hit:
        text += "🔥 "
    if item.is_new:
        text += "[NEW] "
    if item.is_vegan:
        text += "🌱 "
    
    text += f"*{item.name.upper()}*\n\n"
    
    if item.description:
        text += f"{item.description}\n\n"
    
    if item.weight_size:
        text += f"*{item.weight_size}*"
    
    price_text = item.price.replace("/", "₽ / ").rstrip("/ ")
    if not price_text.endswith("₽"):
        price_text += "₽"
    
    text += f" | *{price_text}*\n\n"
    text += "Выберите добавки (можно несколько) и нажмите ✅ Готово. Если без добавок — сразу нажмите ✅ Готово."
    
    # Получаем все добавки
    addons = await get_all_addons()
    
    # Инициализируем выбор добавок
    user_addon_selection[callback.from_user.id] = {
        "menu_item_id": item_id,
        "selected_addon_ids": []
    }
    
    keyboard = get_addons_keyboard(item.id, addons, [], ADDON_EMOJI)
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("toggle_addon:"))
async def toggle_addon(callback: CallbackQuery):
    """Переключить добавку"""
    parts = callback.data.split(":")
    item_id = int(parts[1])
    addon_id = int(parts[2])
    
    user_id = callback.from_user.id
    
    if user_id not in user_addon_selection:
        await callback.answer("Ошибка, начните заново", show_alert=True)
        return
    
    selected_ids = user_addon_selection[user_id]["selected_addon_ids"]
    
    if addon_id in selected_ids:
        selected_ids.remove(addon_id)
    else:
        selected_ids.append(addon_id)
    
    # Обновляем клавиатуру
    addons = await get_all_addons()
    item = await get_menu_item(item_id)
    
    text = f"Добавить к *{item.name}*?\n\n"
    text += "Выберите добавки (можно несколько):"
    
    keyboard = get_addons_keyboard(item_id, addons, selected_ids, ADDON_EMOJI)
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("addons_done:"))
async def add_to_cart_done(callback: CallbackQuery):
    """Завершение добавления в корзину"""
    item_id = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    
    if user_id not in user_addon_selection:
        await callback.answer("Ошибка", show_alert=True)
        return
    
    selected_ids = user_addon_selection[user_id]["selected_addon_ids"]
    
    # Получаем товар и добавки
    item = await get_menu_item(item_id)
    addons = await get_all_addons()
    selected_addons = [a for a in addons if a.id in selected_ids]
    
    # Добавляем в корзину
    if user_id not in user_carts:
        user_carts[user_id] = Cart()
    else:
        user_carts[user_id] = Cart(user_carts[user_id].to_dict())
    
    user_carts[user_id].add_item(item, selected_addons)
    
    # Очищаем выбор добавок
    del user_addon_selection[user_id]
    
    # Возвращаемся к списку товаров категории
    items = await get_menu_items(category=item.category)
    category_emojis = {
        "Шаурма и креветки": "🌯",
        "Напитки": "🥤"
    }
    category_emoji = category_emojis.get(item.category, "🍽️")
    text = f"{category_emoji} *{item.category.upper()}*\n\n"
    text += "Выберите товар:"
    
    keyboard = get_menu_items_list_keyboard(items, item.category)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer("✅ Добавлено в корзину! 🛒")


@router.callback_query(F.data.startswith("addons_cancel:"))
async def add_to_cart_cancel(callback: CallbackQuery):
    """Отмена добавления в корзину"""
    item_id = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    
    if user_id in user_addon_selection:
        del user_addon_selection[user_id]
    
    item = await get_menu_item(item_id)
    if not item:
        await callback.answer("Товар не найден", show_alert=True)
        return
    
    # Возвращаемся к списку товаров категории
    items = await get_menu_items(category=item.category)
    category_emojis = {
        "Шаурма и креветки": "🌯",
        "Напитки": "🥤"
    }
    category_emoji = category_emojis.get(item.category, "🍽️")
    text = f"{category_emoji} *{item.category.upper()}*\n\n"
    text += "Выберите товар:"
    
    keyboard = get_menu_items_list_keyboard(items, item.category)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("item_info:"))
async def show_item_info(callback: CallbackQuery):
    """Показать подробную информацию о товаре"""
    item_id = int(callback.data.split(":")[1])
    item = await get_menu_item(item_id)
    
    if not item:
        await callback.answer("Товар не найден", show_alert=True)
        return
    
    text = f"ℹ️ *{item.name}*\n\n"
    
    if item.description:
        text += f"*Описание:*\n{item.description}\n\n"
    
    if item.weight_size:
        text += f"*Вес/размер:* {item.weight_size}\n"
    
    text += f"*Цена:* {item.price}₽\n\n"
    
    if item.is_hit:
        text += "🔥 Хит продаж\n"
    if item.is_new:
        text += "🆕 Новинка\n"
    if item.is_vegan:
        text += "🌱 Вегетарианское\n"
    
    await callback.answer(text, show_alert=True)

