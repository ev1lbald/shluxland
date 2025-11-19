from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


def get_main_menu():
    """Главное меню клиента"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="🍽️ Меню"))
    builder.add(KeyboardButton(text="🛒 Корзина"))
    builder.add(KeyboardButton(text="🎁 Бонусы"))
    builder.add(KeyboardButton(text="📞 Контакты"))
    builder.adjust(2, 2)
    return builder.as_markup(resize_keyboard=True)


def get_categories_keyboard():
    """Клавиатура категорий меню"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🌯 Шаурма и креветки", callback_data="category:Шаурма и креветки"))
    builder.add(InlineKeyboardButton(text="🥤 Напитки", callback_data="category:Напитки"))
    builder.adjust(1)
    return builder.as_markup()


def get_menu_items_list_keyboard(items: list, category: str):
    """Клавиатура со списком товаров категории"""
    builder = InlineKeyboardBuilder()
    
    for item in items:
        # Формируем название с метками и ценой
        name_parts = []
        if item.is_hit:
            name_parts.append("🔥")
        if item.is_new:
            name_parts.append("NEW")
        if item.is_vegan:
            name_parts.append("🌱")
        
        name = item.name
        if name_parts:
            name = f"{' '.join(name_parts)} {name}"
        
        # Добавляем цену к названию
        price_text = item.price
        if "/" in price_text:
            # Если несколько цен, берем первую (минимальную)
            price_text = price_text.split("/")[0].strip()
        if not price_text.endswith("₽"):
            price_text = f"{price_text}₽"
        name_with_price = f"{name} — {price_text}"
        
        builder.add(InlineKeyboardButton(
            text=name_with_price,
            callback_data=f"item_select:{item.id}"
        ))
    
    builder.add(InlineKeyboardButton(text="🔙 К категориям", callback_data="menu_categories"))
    builder.adjust(1)
    return builder.as_markup()


def get_addons_keyboard(
    menu_item_id: int,
    addons: list,
    selected_addon_ids: list = None,
    emoji_map: dict | None = None,
):
    """Клавиатура для выбора добавок"""
    if selected_addon_ids is None:
        selected_addon_ids = []
    if emoji_map is None:
        emoji_map = {}
    
    builder = InlineKeyboardBuilder()
    
    for addon in addons:
        prefix = "✅ " if addon.id in selected_addon_ids else ""
        emoji = emoji_map.get(addon.name, "")
        weight_text = f" · {addon.weight}" if addon.weight else ""
        price_text = f" +{int(addon.price)}₽" if addon.price > 0 else " · бесплатно"
        text = f"{prefix}{emoji} {addon.name}{weight_text}{price_text}".strip()
        builder.add(InlineKeyboardButton(
            text=text,
            callback_data=f"toggle_addon:{menu_item_id}:{addon.id}"
        ))
    
    builder.add(InlineKeyboardButton(
        text="✅ Готово",
        callback_data=f"addons_done:{menu_item_id}"
    ))
    builder.add(InlineKeyboardButton(
        text="❌ Отмена",
        callback_data=f"addons_cancel:{menu_item_id}"
    ))
    builder.adjust(1)
    return builder.as_markup()


def get_cart_keyboard(cart_items_count: int = 0):
    """Клавиатура корзины"""
    builder = InlineKeyboardBuilder()
    if cart_items_count > 0:
        builder.add(InlineKeyboardButton(text="💳 Оформить заказ", callback_data="checkout"))
        builder.add(InlineKeyboardButton(text="🗑️ Очистить корзину", callback_data="clear_cart"))
        builder.add(InlineKeyboardButton(text="✏️ Изменить", callback_data="edit_cart"))
    else:
        builder.add(InlineKeyboardButton(text="🍽️ Меню", callback_data="menu_categories"))
    builder.adjust(1)
    return builder.as_markup()


def get_cart_items_list_keyboard(cart_items: list):
    """Клавиатура со списком позиций корзины для выбора редактирования"""
    builder = InlineKeyboardBuilder()
    
    for i, item in enumerate(cart_items):
        # Формируем название позиции
        name = item.get('name', 'Товар')
        quantity = item.get('quantity', 1)
        price = int(item.get('price', 0))
        
        # Если есть добавки, показываем их кратко
        addons_text = ""
        if item.get('addons'):
            addons_count = len(item['addons'])
            if addons_count > 0:
                addons_text = f" (+{addons_count})"
        
        text = f"{i+1}. {name} ×{quantity}{addons_text} — {price}₽"
        builder.add(InlineKeyboardButton(
            text=text,
            callback_data=f"cart_edit_item:{i}"
        ))
    
    builder.add(InlineKeyboardButton(text="◀️ Назад в корзину", callback_data="cart"))
    builder.adjust(1)
    return builder.as_markup()


def get_cart_item_keyboard(item_index: int):
    """Клавиатура для редактирования позиции в корзине"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="➕", callback_data=f"cart_item_inc:{item_index}"))
    builder.add(InlineKeyboardButton(text="➖", callback_data=f"cart_item_dec:{item_index}"))
    builder.add(InlineKeyboardButton(text="🗑️ Удалить", callback_data=f"cart_item_del:{item_index}"))
    builder.add(InlineKeyboardButton(text="◀️ Назад к выбору позиции", callback_data="edit_cart"))
    builder.adjust(2, 1, 1)
    return builder.as_markup()


def get_pickup_time_keyboard():
    """Выбор времени самовывоза"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="⚡ Как можно быстрее (~20 мин)", callback_data="pickup_time:ASAP"))
    builder.add(InlineKeyboardButton(text="⏱ Через 30 минут", callback_data="pickup_time:30"))
    builder.add(InlineKeyboardButton(text="🕓 Через 1 час", callback_data="pickup_time:60"))
    builder.add(InlineKeyboardButton(text="⏰ На своё время", callback_data="pickup_time:custom"))
    builder.adjust(1)
    return builder.as_markup()


def get_payment_method_keyboard():
    """Выбор способа оплаты"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="💳 Картой онлайн", callback_data="payment:online"))
    builder.add(InlineKeyboardButton(text="💵 Наличными", callback_data="payment:cash"))
    builder.adjust(1)
    return builder.as_markup()


def get_bonus_usage_keyboard():
    """Применение бонусов"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="✅ Да, списать", callback_data="bonus_use:yes"))
    builder.add(InlineKeyboardButton(text="❌ Нет", callback_data="bonus_use:no"))
    builder.adjust(1)
    return builder.as_markup()


def get_share_contact_keyboard():
    """Кнопка поделиться контактом"""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="📱 Поделиться контактом", request_contact=True))
    builder.add(KeyboardButton(text="◀️ Отмена"))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)


def get_order_tracking_keyboard(order_id: int):
    """Клавиатура отслеживания заказа"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="❌ Отменить заказ", callback_data=f"cancel_order:{order_id}"))
    return builder.as_markup()

