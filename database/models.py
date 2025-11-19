"""
Простые модели данных для работы с JSON-хранилищем
Эти классы имитируют SQLAlchemy модели для совместимости с существующим кодом
"""
from datetime import datetime
from typing import Optional


class User:
    """Модель пользователя"""
    
    def __init__(self, data: dict):
        self.telegram_id = data.get("telegram_id")
        self.username = data.get("username")
        self.phone = data.get("phone")
        self.bonus_balance = data.get("bonus_balance", 0.0)
        self.total_spent = data.get("total_spent", 0.0)
        self.referral_code = data.get("referral_code")
        self.referred_by = data.get("referred_by")
        self.created_at = self._parse_datetime(data.get("created_at"))
        self.first_name = data.get("first_name")
        self.last_name = data.get("last_name")
    
    def _parse_datetime(self, dt_str: Optional[str]) -> Optional[datetime]:
        """Парсинг datetime из строки"""
        if not dt_str:
            return None
        try:
            if isinstance(dt_str, str):
                return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
            return dt_str
        except:
            return None


class MenuItem:
    """Модель товара меню"""
    
    def __init__(self, data: dict):
        self.id = data.get("id")
        self.category = data.get("category")
        self.name = data.get("name")
        self.description = data.get("description")
        self.weight_size = data.get("weight_size")
        self.price = data.get("price")
        self.is_available = data.get("is_available", True)
        self.image_url = data.get("image_url")
        self.is_hit = data.get("is_hit", False)
        self.is_new = data.get("is_new", False)
        self.is_vegan = data.get("is_vegan", False)


class Addon:
    """Модель добавки"""
    
    def __init__(self, data: dict):
        self.id = data.get("id")
        self.name = data.get("name")
        self.weight = data.get("weight")
        self.price = data.get("price", 0.0)


class Order:
    """Модель заказа"""
    
    def __init__(self, data: dict):
        self.id = data.get("id")
        self.user_id = data.get("user_id")
        self.items_json = data.get("items_json", {})
        self.total_price = data.get("total_price", 0.0)
        self.bonus_used = data.get("bonus_used", 0.0)
        self.status = data.get("status", "new")
        self.created_at = self._parse_datetime(data.get("created_at"))
        self.ready_at = self._parse_datetime(data.get("ready_at"))
        self.payment_status = data.get("payment_status", "pending")
        self.payment_method = data.get("payment_method")
        self.customer_name = data.get("customer_name")
        self.customer_phone = data.get("customer_phone")
        self.delivery_type = data.get("delivery_type")
        self.delivery_address = data.get("delivery_address")
        self.delivery_time = data.get("delivery_time")
    
    def _parse_datetime(self, dt_str: Optional[str]) -> Optional[datetime]:
        """Парсинг datetime из строки"""
        if not dt_str:
            return None
        try:
            if isinstance(dt_str, str):
                return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
            return dt_str
        except:
            return None


class OrderItem:
    """Модель позиции заказа (для совместимости, не используется напрямую)"""
    
    def __init__(self, data: dict):
        self.id = data.get("id")
        self.order_id = data.get("order_id")
        self.menu_item_id = data.get("menu_item_id")
        self.menu_item_name = data.get("menu_item_name")
        self.quantity = data.get("quantity", 1)
        self.price = data.get("price", 0.0)
        self.addons_json = data.get("addons_json", [])
