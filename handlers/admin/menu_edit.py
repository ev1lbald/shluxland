from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from functools import wraps
import inspect

from database.crud import (
    get_menu_items,
    get_menu_item,
    update_menu_item,
    create_menu_item,
    delete_menu_item
)
from keyboards.admin_kb import (
    get_menu_management_keyboard,
    get_menu_items_list_keyboard,
    get_menu_item_edit_keyboard,
    get_category_choice_keyboard,
    get_admin_back_keyboard
)
from config import ADMIN_IDS

router = Router()


def admin_only(func):
    """Декоратор для проверки прав админа"""
    @wraps(func)
    async def wrapper(callback_or_message: CallbackQuery | Message, **kwargs):
        user_id = callback_or_message.from_user.id if isinstance(callback_or_message, CallbackQuery) else callback_or_message.from_user.id
        if user_id not in ADMIN_IDS:
            if isinstance(callback_or_message, CallbackQuery):
                await callback_or_message.answer("У вас нет доступа", show_alert=True)
            return
        # Фильтруем kwargs, оставляя только те, которые принимает функция
        sig = inspect.signature(func)
        filtered_kwargs = {k: v for k, v in kwargs.items() if k in sig.parameters}
        return await func(callback_or_message, **filtered_kwargs)
    return wrapper


class MenuEditStates(StatesGroup):
    waiting_name = State()
    waiting_category = State()
    waiting_description = State()
    waiting_weight = State()
    waiting_price = State()
    waiting_image = State()
    waiting_tags = State()
    editing_field = State()


@router.callback_query(F.data == "admin:menu")
@admin_only
async def menu_management(callback: CallbackQuery):
    """Управление меню"""
    text = "📝 *УПРАВЛЕНИЕ МЕНЮ*\n\n"
    text += "Выберите действие:"
    
    keyboard = get_menu_management_keyboard()
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data == "admin:menu:availability")
@admin_only
async def toggle_availability(callback: CallbackQuery):
    """Переключатель наличия товаров"""
    items = await get_menu_items(is_available=None)
    
    if not items:
        await callback.answer("Нет товаров в меню", show_alert=True)
        return
    
    text = "🔄 *Изменение наличия*\n\n"
    text += "Выберите товар:"
    
    keyboard = get_menu_items_list_keyboard(items, "toggle_availability")
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:menu:toggle_availability:page:"))
@admin_only
async def toggle_availability_page(callback: CallbackQuery):
    """Обработка пагинации для изменения наличия"""
    page = int(callback.data.split(":")[4])
    
    items = await get_menu_items(is_available=None)
    
    if not items:
        await callback.answer("Нет товаров в меню", show_alert=True)
        return
    
    text = "🔄 *Изменение наличия*\n\n"
    text += "Выберите товар:"
    
    keyboard = get_menu_items_list_keyboard(items, "toggle_availability", page=page)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:menu:toggle_availability:"))
@admin_only
async def toggle_item_availability(callback: CallbackQuery):
    """Переключить наличие конкретного товара"""
    parts = callback.data.split(":")
    # Проверяем, не является ли это пагинацией
    if len(parts) > 4 and parts[3] == "page":
        return  # Это обработает другой обработчик
    
    item_id = int(parts[3])
    
    item = await get_menu_item(item_id)
    if item:
        await update_menu_item(item_id, is_available=not item.is_available)
        await callback.answer("Наличие изменено")
        
        items = await get_menu_items(is_available=None)
        # Сохраняем текущую страницу (если была)
        keyboard = get_menu_items_list_keyboard(items, "toggle_availability")
        await callback.message.edit_reply_markup(reply_markup=keyboard)
    else:
        await callback.answer("Товар не найден", show_alert=True)


@router.callback_query(F.data == "admin:menu:edit")
@admin_only
async def edit_menu_item_list(callback: CallbackQuery):
    """Список товаров для редактирования"""
    items = await get_menu_items(is_available=None)
    
    if not items:
        await callback.answer("Нет товаров в меню", show_alert=True)
        return
    
    text = "✏️ *Редактирование товаров*\n\n"
    text += "Выберите товар:"
    
    keyboard = get_menu_items_list_keyboard(items, "edit")
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:menu:edit:page:"))
@admin_only
async def edit_menu_page(callback: CallbackQuery):
    """Обработка пагинации для редактирования"""
    page = int(callback.data.split(":")[4])
    
    items = await get_menu_items(is_available=None)
    
    if not items:
        await callback.answer("Нет товаров в меню", show_alert=True)
        return
    
    text = "✏️ *Редактирование товаров*\n\n"
    text += "Выберите товар:"
    
    keyboard = get_menu_items_list_keyboard(items, "edit", page=page)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:menu:edit:"))
@admin_only
async def edit_menu_item(callback: CallbackQuery):
    """Редактирование конкретного товара"""
    parts = callback.data.split(":")
    # Проверяем, не является ли это пагинацией
    if len(parts) > 4 and parts[3] == "page":
        return  # Это обработает другой обработчик
    
    item_id = int(parts[3])
    
    item = await get_menu_item(item_id)
    if not item:
        await callback.answer("Товар не найден", show_alert=True)
        return
    
    text = f"✏️ *Редактирование:* {item.name}\n\n"
    text += f"Категория: {item.category}\n"
    text += f"Цена: {item.price}₽\n"
    text += f"Наличие: {'✅' if item.is_available else '❌'}\n\n"
    text += "Выберите, что изменить:"
    
    keyboard = get_menu_item_edit_keyboard(item_id)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:menu:edit_field:"))
@admin_only
async def edit_menu_field(callback: CallbackQuery, state: FSMContext):
    """Выбор поля для редактирования"""
    parts = callback.data.split(":")
    item_id = int(parts[3])
    field = parts[4]
    
    await state.update_data(editing_item_id=item_id, editing_field=field)
    await state.set_state(MenuEditStates.editing_field)
    
    field_names = {
        "name": "название",
        "description": "описание",
        "price": "цену",
        "weight": "вес/размер",
        "image": "URL изображения",
        "tags": "метки (NEW/HIT/VEGAN)"
    }
    
    text = f"Введите новое {field_names.get(field, 'значение')}:"
    
    if field == "tags":
        text += "\n\nВведите через пробел: NEW (новинка), HIT (хит), VEGAN (веган)"
    
    await callback.message.edit_text(text, reply_markup=get_admin_back_keyboard(), parse_mode="Markdown")
    await callback.answer()


@router.message(MenuEditStates.editing_field)
@admin_only
async def process_field_edit(message: Message, state: FSMContext):
    """Обработка редактирования поля"""
    data = await state.get_data()
    item_id = data.get("editing_item_id")
    field = data.get("editing_field")
    
    value = message.text
    
    if field == "price":
        # Проверка цены
        try:
            float(value.replace("/", "").split()[0])
        except:
            await message.answer("Введите корректную цену:")
            return
    
    if field == "tags":
        # Обработка меток
        tags = value.upper().split()
        update_data = {
            "is_new": "NEW" in tags,
            "is_hit": "HIT" in tags,
            "is_vegan": "VEGAN" in tags
        }
    elif field == "weight":
        # Маппинг weight на weight_size
        update_data = {"weight_size": value}
    elif field == "image":
        # Маппинг image на image_url
        update_data = {"image_url": value}
    else:
        update_data = {field: value}
    
    await update_menu_item(item_id, **update_data)
    
    await message.answer("✅ Изменения сохранены!")
    
    item = await get_menu_item(item_id)
    text = f"✏️ *Редактирование:* {item.name}\n\n"
    text += f"Категория: {item.category}\n"
    text += f"Цена: {item.price}₽\n"
    text += f"Наличие: {'✅' if item.is_available else '❌'}\n\n"
    text += "Выберите, что изменить:"
    
    keyboard = get_menu_item_edit_keyboard(item_id)
    await message.answer(text, reply_markup=keyboard, parse_mode="Markdown")
    
    await state.clear()


@router.callback_query(F.data == "admin:menu:add")
@admin_only
async def add_menu_item_start(callback: CallbackQuery, state: FSMContext):
    """Начать добавление товара"""
    await state.set_state(MenuEditStates.waiting_category)
    
    text = "➕ *Добавление товара*\n\n"
    text += "Выберите категорию:"
    
    keyboard = get_category_choice_keyboard()
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:menu:category:"), MenuEditStates.waiting_category)
@admin_only
async def process_category(callback: CallbackQuery, state: FSMContext):
    """Обработка категории"""
    category = callback.data.split(":")[3]
    await state.update_data(category=category)
    await state.set_state(MenuEditStates.waiting_name)
    
    text = "✅ Категория выбрана\n\n"
    text += "Введите название товара:"
    
    await callback.message.edit_text(text, reply_markup=get_admin_back_keyboard(), parse_mode="Markdown")
    await callback.answer()


@router.message(MenuEditStates.waiting_name)
@admin_only
async def process_name(message: Message, state: FSMContext):
    """Обработка названия"""
    await state.update_data(name=message.text)
    await state.set_state(MenuEditStates.waiting_description)
    
    text = "✅ Название сохранено\n\n"
    text += "Введите описание (или /skip для пропуска):"
    
    await message.answer(text, reply_markup=get_admin_back_keyboard(), parse_mode="Markdown")


@router.message(MenuEditStates.waiting_description)
@admin_only
async def process_description(message: Message, state: FSMContext):
    """Обработка описания"""
    description = None if message.text == "/skip" else message.text
    await state.update_data(description=description)
    await state.set_state(MenuEditStates.waiting_weight)
    
    text = "✅ Описание сохранено\n\n"
    text += "Введите вес/размер (например: 300г или 5/7/9 шт, или /skip):"
    
    await message.answer(text, reply_markup=get_admin_back_keyboard(), parse_mode="Markdown")


@router.message(MenuEditStates.waiting_weight)
@admin_only
async def process_weight(message: Message, state: FSMContext):
    """Обработка веса"""
    weight = None if message.text == "/skip" else message.text
    await state.update_data(weight_size=weight)
    await state.set_state(MenuEditStates.waiting_price)
    
    text = "✅ Вес сохранен\n\n"
    text += "Введите цену (например: 369 или 199/269/349):"
    
    await message.answer(text, reply_markup=get_admin_back_keyboard(), parse_mode="Markdown")


@router.message(MenuEditStates.waiting_price)
@admin_only
async def process_price(message: Message, state: FSMContext):
    """Обработка цены"""
    price = message.text
    await state.update_data(price=price)
    
    data = await state.get_data()
    
    # Создаем товар
    item = await create_menu_item(
        category=data["category"],
        name=data["name"],
        description=data.get("description"),
        weight_size=data.get("weight_size"),
        price=price
    )
    
    await message.answer(f"✅ Товар '{item.name}' успешно добавлен!")
    
    await state.clear()
    
    text = "📝 *УПРАВЛЕНИЕ МЕНЮ*\n\n"
    text += "Выберите действие:"
    
    keyboard = get_menu_management_keyboard()
    await message.answer(text, reply_markup=keyboard, parse_mode="Markdown")


@router.callback_query(F.data == "admin:menu:delete")
@admin_only
async def delete_menu_item_list(callback: CallbackQuery):
    """Список товаров для удаления"""
    items = await get_menu_items(is_available=None)
    
    if not items:
        await callback.answer("Нет товаров в меню", show_alert=True)
        return
    
    text = "🗑️ *Удаление товаров*\n\n"
    text += "Выберите товар для удаления:"
    
    keyboard = get_menu_items_list_keyboard(items, "delete")
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:menu:delete:page:"))
@admin_only
async def delete_menu_page(callback: CallbackQuery):
    """Обработка пагинации для удаления"""
    page = int(callback.data.split(":")[4])
    
    items = await get_menu_items(is_available=None)
    
    if not items:
        await callback.answer("Нет товаров в меню", show_alert=True)
        return
    
    text = "🗑️ *Удаление товаров*\n\n"
    text += "Выберите товар для удаления:"
    
    keyboard = get_menu_items_list_keyboard(items, "delete", page=page)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("admin:menu:delete:"))
@admin_only
async def delete_menu_item_handler(callback: CallbackQuery):
    """Удаление товара"""
    parts = callback.data.split(":")
    # Проверяем, не является ли это пагинацией
    if len(parts) > 4 and parts[3] == "page":
        return  # Это обработает другой обработчик
    
    item_id = int(parts[3])
    
    item = await get_menu_item(item_id)
    if item:
        await delete_menu_item(item_id)
        await callback.answer(f"Товар '{item.name}' удален")
        
        items = await get_menu_items(is_available=None)
        if items:
            keyboard = get_menu_items_list_keyboard(items, "delete")
            await callback.message.edit_reply_markup(reply_markup=keyboard)
        else:
            await callback.message.edit_text("Нет товаров для удаления", parse_mode="Markdown")
    else:
        await callback.answer("Товар не найден", show_alert=True)

