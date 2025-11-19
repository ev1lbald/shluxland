from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.models import Order


def get_admin_main_menu(new_orders_count: int = 0, preparing_count: int = 0, ready_count: int = 0):
    """Главное меню админа"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text=f"📦 Новые заказы ({new_orders_count})",
        callback_data="admin:orders:new"
    ))
    builder.add(InlineKeyboardButton(
        text=f"🔥 В работе ({preparing_count})",
        callback_data="admin:orders:preparing"
    ))
    builder.add(InlineKeyboardButton(
        text=f"✅ Готовые ({ready_count})",
        callback_data="admin:orders:ready"
    ))
    builder.add(InlineKeyboardButton(text="📊 Статистика за день", callback_data="admin:stats:today"))
    builder.add(InlineKeyboardButton(text="📝 Управление меню", callback_data="admin:menu"))
    builder.adjust(1)
    return builder.as_markup()


def get_order_actions_keyboard(order_id: int, status: str):
    """Действия с заказом для админа"""
    builder = InlineKeyboardBuilder()
    
    if status == "new":
        builder.add(InlineKeyboardButton(text="✅ Принять в работу", callback_data=f"admin:order:accept:{order_id}"))
        builder.add(InlineKeyboardButton(text="❌ Отменить", callback_data=f"admin:order:cancel:{order_id}"))
    elif status == "preparing":
        builder.add(InlineKeyboardButton(text="✅ Готово", callback_data=f"admin:order:ready:{order_id}"))
    elif status == "ready":
        builder.add(InlineKeyboardButton(text="✅ Выдан", callback_data=f"admin:order:complete:{order_id}"))
        builder.add(InlineKeyboardButton(text="🔄 Вернуть в работу", callback_data=f"admin:order:back:{order_id}"))
    
    builder.add(InlineKeyboardButton(text="◀️ Назад", callback_data="admin:main"))
    builder.adjust(1)
    return builder.as_markup()


def get_menu_management_keyboard():
    """Управление меню"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="➕ Добавить товар", callback_data="admin:menu:add"))
    builder.add(InlineKeyboardButton(text="✏️ Редактировать товар", callback_data="admin:menu:edit"))
    builder.add(InlineKeyboardButton(text="🗑️ Удалить товар", callback_data="admin:menu:delete"))
    builder.add(InlineKeyboardButton(text="🔄 Изменить наличие", callback_data="admin:menu:availability"))
    builder.add(InlineKeyboardButton(text="💰 Изменить цену", callback_data="admin:menu:price"))
    builder.add(InlineKeyboardButton(text="◀️ Назад", callback_data="admin:main"))
    builder.adjust(1)
    return builder.as_markup()


def get_menu_items_list_keyboard(items: list, action: str, page: int = 0, per_page: int = 10):
    """Список товаров для редактирования"""
    builder = InlineKeyboardBuilder()
    
    start = page * per_page
    end = start + per_page
    page_items = items[start:end]
    
    for item in page_items:
        availability = "✅" if item.is_available else "❌"
        text = f"{availability} {item.name} ({item.price}₽)"
        builder.add(InlineKeyboardButton(
            text=text,
            callback_data=f"admin:menu:{action}:{item.id}"
        ))
    
    # Навигация по страницам
    if page > 0:
        builder.add(InlineKeyboardButton(text="◀️ Предыдущая", callback_data=f"admin:menu:{action}:page:{page-1}"))
    if end < len(items):
        builder.add(InlineKeyboardButton(text="Следующая ▶️", callback_data=f"admin:menu:{action}:page:{page+1}"))
    
    builder.add(InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu"))
    builder.adjust(1)
    return builder.as_markup()


def get_menu_item_edit_keyboard(item_id: int):
    """Редактирование конкретного товара"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="✏️ Название", callback_data=f"admin:menu:edit_field:{item_id}:name"))
    builder.add(InlineKeyboardButton(text="📝 Описание", callback_data=f"admin:menu:edit_field:{item_id}:description"))
    builder.add(InlineKeyboardButton(text="💰 Цена", callback_data=f"admin:menu:edit_field:{item_id}:price"))
    builder.add(InlineKeyboardButton(text="⚖️ Вес", callback_data=f"admin:menu:edit_field:{item_id}:weight"))
    builder.add(InlineKeyboardButton(text="📷 Фото", callback_data=f"admin:menu:edit_field:{item_id}:image"))
    builder.add(InlineKeyboardButton(text="🏷️ Метки (NEW/HIT/VEGAN)", callback_data=f"admin:menu:edit_field:{item_id}:tags"))
    builder.add(InlineKeyboardButton(text="◀️ Назад", callback_data="admin:menu:edit"))
    builder.adjust(2, 2, 2, 1)
    return builder.as_markup()


def get_category_choice_keyboard():
    """Выбор категории для нового товара"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🌯 Шаурма и креветки", callback_data="admin:menu:category:Шаурма и креветки"))
    builder.add(InlineKeyboardButton(text="🥤 Напитки", callback_data="admin:menu:category:Напитки"))
    builder.add(InlineKeyboardButton(text="➕ Добавки", callback_data="admin:menu:category:Добавки"))
    builder.adjust(1)
    return builder.as_markup()


def get_admin_back_keyboard():
    """Кнопка назад для админа"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="◀️ Назад в админ-панель", callback_data="admin:main"))
    return builder.as_markup()

