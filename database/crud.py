"""
CRUD операции для работы с JSON-хранилищем
Совместимый интерфейс с оригинальным database/crud.py
"""
from datetime import datetime, date
from typing import List, Optional
import secrets
import string

from storage.json_db import get_db
from database.models import User, MenuItem, Addon, Order, OrderItem


# ========== USER OPERATIONS ==========

async def get_user(telegram_id: int) -> Optional[User]:
    """Получить пользователя по telegram_id"""
    db = get_db()
    user_data = db.get_user(telegram_id)
    return User(user_data) if user_data else None


async def create_user(telegram_id: int, username: str = None, first_name: str = None,
                     last_name: str = None) -> User:
    """Создать нового пользователя"""
    db = get_db()
    user_data = db.create_user(telegram_id, username, first_name, last_name)
    return User(user_data)


async def get_or_create_user(telegram_id: int, username: str = None,
                             first_name: str = None, last_name: str = None) -> User:
    """Получить пользователя или создать нового"""
    db = get_db()
    user_data = db.get_or_create_user(telegram_id, username, first_name, last_name)
    return User(user_data)


async def update_user_phone(telegram_id: int, phone: str):
    """Обновить телефон пользователя"""
    db = get_db()
    db.update_user_phone(telegram_id, phone)


async def find_user_by_referral_code(referral_code: str) -> Optional[User]:
    """Найти пользователя по referral коду"""
    db = get_db()
    user_data = db.find_user_by_referral_code(referral_code)
    return User(user_data) if user_data else None


async def add_bonus_to_user(telegram_id: int, amount: float):
    """Добавить бонусы пользователю"""
    db = get_db()
    db.add_bonus_to_user(telegram_id, amount)


async def subtract_bonus_from_user(telegram_id: int, amount: float):
    """Списать бонусы у пользователя"""
    db = get_db()
    db.subtract_bonus_from_user(telegram_id, amount)


async def increment_user_total_spent(telegram_id: int, amount: float):
    """Увеличить суммарные траты пользователя"""
    db = get_db()
    db.increment_user_total_spent(telegram_id, amount)


async def update_user_referred_by(telegram_id: int, referred_by: int):
    """Обновить referred_by пользователя"""
    db = get_db()
    db.update_user_referred_by(telegram_id, referred_by)


# ========== MENU ITEM OPERATIONS ==========

async def get_menu_items(category: str = None, is_available: bool = True) -> List[MenuItem]:
    """Получить товары меню"""
    db = get_db()
    items_data = db.get_menu_items(category, is_available)
    return [MenuItem(item) for item in items_data]


async def get_menu_item(item_id: int) -> Optional[MenuItem]:
    """Получить товар по ID"""
    db = get_db()
    item_data = db.get_menu_item(item_id)
    return MenuItem(item_data) if item_data else None


async def create_menu_item(category: str, name: str, description: str = None,
                          weight_size: str = None, price: str = None,
                          is_available: bool = True, image_url: str = None,
                          is_hit: bool = False, is_new: bool = False,
                          is_vegan: bool = False) -> MenuItem:
    """Создать товар в меню"""
    db = get_db()
    item_data = db.create_menu_item(
        category, name, description, weight_size, price,
        is_available, image_url, is_hit, is_new, is_vegan
    )
    return MenuItem(item_data)


async def update_menu_item(item_id: int, **kwargs):
    """Обновить товар меню"""
    db = get_db()
    db.update_menu_item(item_id, **kwargs)


async def delete_menu_item(item_id: int):
    """Удалить товар из меню"""
    db = get_db()
    db.delete_menu_item(item_id)


# ========== ADDON OPERATIONS ==========

async def get_all_addons() -> List[Addon]:
    """Получить все добавки"""
    db = get_db()
    addons_data = db.get_all_addons()
    return [Addon(addon) for addon in addons_data]


async def get_addon(addon_id: int) -> Optional[Addon]:
    """Получить добавку по ID"""
    db = get_db()
    addon_data = db.get_addon(addon_id)
    return Addon(addon_data) if addon_data else None


# ========== ORDER OPERATIONS ==========

async def create_order(user_id: int, items_json: dict, total_price: float,
                      bonus_used: float = 0.0, customer_name: str = None,
                      customer_phone: str = None, delivery_type: str = None,
                      delivery_address: str = None, delivery_time: str = None,
                      payment_method: str = None) -> Order:
    """Создать заказ"""
    db = get_db()
    order_data = db.create_order(
        user_id, items_json, total_price, bonus_used,
        customer_name, customer_phone, delivery_type,
        delivery_address, delivery_time, payment_method
    )
    return Order(order_data)


async def get_order(order_id: int) -> Optional[Order]:
    """Получить заказ по ID"""
    db = get_db()
    order_data = db.get_order(order_id)
    return Order(order_data) if order_data else None


async def get_orders_by_status(status: str) -> List[Order]:
    """Получить заказы по статусу"""
    db = get_db()
    orders_data = db.get_orders_by_status(status)
    return [Order(order) for order in orders_data]


async def update_order_status(order_id: int, status: str, ready_at: datetime = None):
    """Обновить статус заказа"""
    db = get_db()
    db.update_order_status(order_id, status, ready_at)


async def get_user_orders(user_id: int, limit: int = 10) -> List[Order]:
    """Получить заказы пользователя"""
    db = get_db()
    orders_data = db.get_user_orders(user_id, limit)
    return [Order(order) for order in orders_data]


async def get_daily_stats(target_date: date = None) -> dict:
    """Получить статистику за день"""
    db = get_db()
    return db.get_daily_stats(target_date)


# ========== INIT DB (заглушка для совместимости) ==========

async def init_db():
    """Инициализация базы данных (заглушка, JSON создается автоматически)"""
    db = get_db()
    # Просто проверяем, что файл существует
    db._read()
