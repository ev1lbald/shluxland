from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from handlers.client.menu import user_carts
from keyboards.client_kb import (
    get_cart_keyboard,
    get_cart_item_keyboard,
    get_cart_items_list_keyboard,
    get_main_menu
)
from utils.cart import Cart
from handlers.client.order import CheckoutStates

router = Router()


async def show_cart_handler(message_or_query: Message | CallbackQuery):
    """Показать корзину"""
    user_id = message_or_query.from_user.id
    
    if user_id not in user_carts:
        user_carts[user_id] = Cart()
    
    cart = user_carts[user_id]
    
    if not cart.items:
        text = "🛒 *Ваша корзина пуста*\n\n"
        text += "Перейдите в меню, чтобы добавить товары 🍽️"
        
        keyboard = get_cart_keyboard(0)
        
        if isinstance(message_or_query, Message):
            await message_or_query.answer(text, reply_markup=keyboard, parse_mode="Markdown")
        else:
            await message_or_query.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
        return
    
    text = cart.format_cart_message()
    text += "\n\nБонусов к списанию: 0₽"
    
    keyboard = get_cart_keyboard(len(cart.items))
    
    if isinstance(message_or_query, Message):
        await message_or_query.answer(text, reply_markup=keyboard, parse_mode="Markdown")
    else:
        await message_or_query.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")


@router.callback_query(F.data == "cart")
async def show_cart_callback(callback: CallbackQuery):
    """Показать корзину (callback)"""
    await show_cart_handler(callback)


@router.callback_query(F.data == "checkout")
async def start_checkout(callback: CallbackQuery, state: FSMContext):
    """Начать оформление заказа"""
    user_id = callback.from_user.id
    
    if user_id not in user_carts or not user_carts[user_id].items:
        await callback.answer("Корзина пуста", show_alert=True)
        return
    
    await state.set_state(CheckoutStates.waiting_name)
    
    text = "💳 *Оформление заказа*\n\n"
    text += "Введите ваше имя:"
    
    await callback.message.edit_text(text, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data == "clear_cart")
async def clear_cart(callback: CallbackQuery):
    """Очистить корзину"""
    user_id = callback.from_user.id
    
    if user_id in user_carts:
        user_carts[user_id].clear()
    
    await callback.answer("Корзина очищена", show_alert=True)
    await show_cart_handler(callback)


@router.callback_query(F.data == "edit_cart")
async def edit_cart(callback: CallbackQuery):
    """Редактировать корзину - показать список позиций"""
    user_id = callback.from_user.id
    
    if user_id not in user_carts or not user_carts[user_id].items:
        await callback.answer("Корзина пуста", show_alert=True)
        return
    
    cart = user_carts[user_id]
    
    text = "✏️ *Выберите позицию для редактирования:*\n\n"
    
    for i, item in enumerate(cart.items, 1):
        name = item.get('name', 'Товар')
        quantity = item.get('quantity', 1)
        price = int(item.get('price', 0))
        
        # Показываем добавки, если есть
        addons_info = ""
        if item.get('addons'):
            addons_names = [addon.get('name', '') for addon in item['addons']]
            if addons_names:
                addons_info = f"\n   Добавки: {', '.join(addons_names[:3])}"
                if len(addons_names) > 3:
                    addons_info += f" и еще {len(addons_names) - 3}"
        
        text += f"{i}. {name} ×{quantity} — {price}₽{addons_info}\n"
    
    keyboard = get_cart_items_list_keyboard(cart.items)
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


def format_cart_item_text(item: dict) -> str:
    """Форматировать текст для отображения позиции корзины"""
    text = f"✏️ *Редактирование позиции*\n\n"
    text += f"*{item.get('name', 'Товар')}*\n"
    
    if item.get('weight_size'):
        text += f"Размер: {item['weight_size']}\n"
    
    text += f"Количество: {item.get('quantity', 1)}\n"
    
    if item.get('addons'):
        text += f"\n*Добавки:*\n"
        for addon in item['addons']:
            price_text = f" +{int(addon.get('price', 0))}₽" if addon.get('price', 0) > 0 else " (бесплатно)"
            text += f"• {addon.get('name', '')}{price_text}\n"
    
    text += f"\n*Цена:* {int(item.get('price', 0))}₽"
    return text


@router.callback_query(F.data.startswith("cart_edit_item:"))
async def edit_cart_item(callback: CallbackQuery):
    """Показать детали позиции для редактирования"""
    item_index = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    
    if user_id not in user_carts or not user_carts[user_id].items:
        await callback.answer("Корзина пуста", show_alert=True)
        return
    
    cart = user_carts[user_id]
    
    if item_index < 0 or item_index >= len(cart.items):
        await callback.answer("Позиция не найдена", show_alert=True)
        return
    
    item = cart.items[item_index]
    text = format_cart_item_text(item)
    keyboard = get_cart_item_keyboard(item_index)
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data.startswith("cart_item_inc:"))
async def cart_item_increase(callback: CallbackQuery):
    """Увеличить количество товара"""
    index = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    
    if user_id not in user_carts:
        await callback.answer("Корзина пуста", show_alert=True)
        return
    
    cart = Cart(user_carts[user_id].to_dict())
    if cart.update_item_quantity(index, 1):
        user_carts[user_id] = cart
        # Обновляем отображение позиции
        item = cart.items[index]
        text = format_cart_item_text(item)
        keyboard = get_cart_item_keyboard(index)
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
        await callback.answer("Количество увеличено")
    else:
        await callback.answer("Ошибка", show_alert=True)


@router.callback_query(F.data.startswith("cart_item_dec:"))
async def cart_item_decrease(callback: CallbackQuery):
    """Уменьшить количество товара"""
    index = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    
    if user_id not in user_carts:
        await callback.answer("Корзина пуста", show_alert=True)
        return
    
    cart = Cart(user_carts[user_id].to_dict())
    if cart.update_item_quantity(index, -1):
        user_carts[user_id] = cart
        # Обновляем отображение позиции
        item = cart.items[index]
        text = format_cart_item_text(item)
        keyboard = get_cart_item_keyboard(index)
        await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
        await callback.answer("Количество уменьшено")
    else:
        await callback.answer("Ошибка", show_alert=True)


@router.callback_query(F.data.startswith("cart_item_del:"))
async def cart_item_delete(callback: CallbackQuery):
    """Удалить позицию из корзины"""
    index = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    
    if user_id not in user_carts:
        await callback.answer("Корзина пуста", show_alert=True)
        return
    
    cart = Cart(user_carts[user_id].to_dict())
    if cart.remove_item(index):
        user_carts[user_id] = cart
        
        # Если корзина пуста, возвращаемся в корзину
        if not cart.items:
            await show_cart_handler(callback)
        else:
            # Иначе возвращаемся к списку позиций
            await edit_cart(callback)
        
        await callback.answer("Товар удален")
    else:
        await callback.answer("Ошибка", show_alert=True)

