import json
import os
import secrets
import string
from datetime import datetime, date
from typing import List, Optional, Dict
from threading import RLock


class JSONDB:
    """JSON-хранилище для замены базы данных"""
    
    def __init__(self, path: str = "data.json"):
        self.path = path
        self.lock = RLock()  # Используем RLock для реентерабельных блокировок
        if not os.path.exists(path):
            self._write({
                "users": {},
                "menu_items": [],
                "addons": [],
                "orders": {},
                "next_order_id": 1,
                "next_menu_item_id": 1,
                "next_addon_id": 1
            })

    def _read(self) -> dict:
        """Прочитать данные из JSON файла"""
        with self.lock:
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Миграция старой структуры в новую
                    return self._migrate_data(data)
            except (FileNotFoundError, json.JSONDecodeError):
                # Если файл поврежден, создаем новый
                default_data = {
                    "users": {},
                    "menu_items": [],
                    "addons": [],
                    "orders": {},
                    "next_order_id": 1,
                    "next_menu_item_id": 1,
                    "next_addon_id": 1
                }
                self._write(default_data)
                return default_data

    def _migrate_data(self, data: dict) -> dict:
        """Миграция данных из старой структуры в новую"""
        # Проверяем, нужна ли миграция
        if "menu_items" in data and "addons" in data:
            # Уже новая структура
            return data
        
        # Миграция старой структуры
        # Вычисляем next_menu_item_id из существующих данных
        next_menu_item_id = 1
        if "menu_items" in data and data["menu_items"]:
            max_id = max((item.get("id", 0) for item in data["menu_items"]), default=0)
            next_menu_item_id = max_id + 1
        elif "menu" in data and data["menu"]:
            max_id = max((item.get("id", 0) for item in data["menu"]), default=0)
            next_menu_item_id = max_id + 1
        
        # Вычисляем next_addon_id из существующих данных
        next_addon_id = 1
        if "addons" in data and data["addons"]:
            max_id = max((addon.get("id", 0) for addon in data["addons"]), default=0)
            next_addon_id = max_id + 1
        
        migrated = {
            "users": {},
            "menu_items": [],
            "addons": [],
            "orders": {},
            "next_order_id": data.get("next_order_id", 1),
            "next_menu_item_id": data.get("next_menu_item_id", next_menu_item_id),
            "next_addon_id": data.get("next_addon_id", next_addon_id)
        }
        
        # Миграция пользователей
        if "users" in data:
            for user_id, user_data in data["users"].items():
                # Преобразуем старую структуру пользователя в новую
                if isinstance(user_data, dict):
                    migrated_user = {
                        "telegram_id": int(user_id) if user_id.isdigit() else user_data.get("id", user_id),
                        "username": user_data.get("username"),
                        "phone": user_data.get("phone"),
                        "bonus_balance": user_data.get("balance", user_data.get("bonus_balance", 0.0)),
                        "total_spent": user_data.get("total_spent", 0.0),
                        "referral_code": user_data.get("referral_code", ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))),
                        "referred_by": user_data.get("referred_by"),
                        "created_at": user_data.get("created_at", datetime.utcnow().isoformat()),
                        "first_name": user_data.get("first_name"),
                        "last_name": user_data.get("last_name")
                    }
                    migrated["users"][str(migrated_user["telegram_id"])] = migrated_user
        
        # Миграция меню
        if "menu" in data:
            # Старая структура с menu
            for idx, item in enumerate(data["menu"], 1):
                # Преобразуем старые категории в новые
                old_category = item.get("category", "Шаурма")
                if old_category in ["Шаурма", "Не шаурма"]:
                    new_category = "Шаурма и креветки"
                else:
                    new_category = old_category
                
                migrated_item = {
                    "id": item.get("id", idx),
                    "category": new_category,
                    "name": item.get("name", ""),
                    "description": item.get("description"),
                    "weight_size": item.get("weight_size"),
                    "price": str(item.get("price", "0")),
                    "is_available": item.get("is_available", True),
                    "image_url": item.get("image_url"),
                    "is_hit": item.get("is_hit", False),
                    "is_new": item.get("is_new", False),
                    "is_vegan": item.get("is_vegan", False)
                }
                migrated["menu_items"].append(migrated_item)
                # Обновляем next_menu_item_id если нужно
                migrated["next_menu_item_id"] = max(migrated["next_menu_item_id"], migrated_item["id"] + 1)
        elif "menu_items" in data:
            # Уже есть menu_items, мигрируем категории
            for item in data["menu_items"]:
                # Преобразуем старые категории в новые
                old_category = item.get("category", "Шаурма")
                if old_category in ["Шаурма", "Не шаурма"]:
                    item["category"] = "Шаурма и креветки"
            migrated["menu_items"] = data["menu_items"]
            # next_menu_item_id уже вычислен выше
        
        # Миграция добавок
        if "addons" in data:
            migrated["addons"] = data["addons"]
            # next_addon_id уже вычислен выше
        
        # Миграция заказов
        if "orders" in data:
            migrated["orders"] = data["orders"]
        
        # Сохраняем мигрированные данные (используем _write для консистентности)
        # RLock позволяет повторно захватить блокировку в том же потоке
        self._write(migrated)
        return migrated

    def _write(self, data: dict):
        """Записать данные в JSON файл"""
        with self.lock:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)

    # ========== USER OPERATIONS ==========
    
    def get_user(self, telegram_id: int) -> Optional[dict]:
        """Получить пользователя по telegram_id"""
        data = self._read()
        return data["users"].get(str(telegram_id))

    def create_user(self, telegram_id: int, username: str = None, 
                   first_name: str = None, last_name: str = None) -> dict:
        """Создать нового пользователя"""
        data = self._read()
        
        # Генерируем уникальный referral код
        while True:
            referral_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))
            # Проверяем уникальность
            is_unique = True
            for user_data in data["users"].values():
                if user_data.get("referral_code") == referral_code:
                    is_unique = False
                    break
            if is_unique:
                break
        
        user = {
            "telegram_id": telegram_id,
            "username": username,
            "phone": None,
            "bonus_balance": 0.0,
            "total_spent": 0.0,
            "referral_code": referral_code,
            "referred_by": None,
            "created_at": datetime.utcnow().isoformat(),
            "first_name": first_name,
            "last_name": last_name
        }
        
        data["users"][str(telegram_id)] = user
        self._write(data)
        return user

    def get_or_create_user(self, telegram_id: int, username: str = None,
                          first_name: str = None, last_name: str = None) -> dict:
        """Получить пользователя или создать нового"""
        user = self.get_user(telegram_id)
        if not user:
            user = self.create_user(telegram_id, username, first_name, last_name)
        return user

    def update_user_phone(self, telegram_id: int, phone: str):
        """Обновить телефон пользователя"""
        data = self._read()
        if str(telegram_id) in data["users"]:
            data["users"][str(telegram_id)]["phone"] = phone
            self._write(data)

    def find_user_by_referral_code(self, referral_code: str) -> Optional[dict]:
        """Найти пользователя по referral коду"""
        data = self._read()
        for user_data in data["users"].values():
            if user_data.get("referral_code") == referral_code:
                return user_data
        return None

    def add_bonus_to_user(self, telegram_id: int, amount: float):
        """Добавить бонусы пользователю"""
        data = self._read()
        if str(telegram_id) in data["users"]:
            data["users"][str(telegram_id)]["bonus_balance"] += amount
            self._write(data)

    def subtract_bonus_from_user(self, telegram_id: int, amount: float):
        """Списать бонусы у пользователя"""
        data = self._read()
        if str(telegram_id) in data["users"]:
            data["users"][str(telegram_id)]["bonus_balance"] = max(0, 
                data["users"][str(telegram_id)]["bonus_balance"] - amount)
            self._write(data)

    def increment_user_total_spent(self, telegram_id: int, amount: float):
        """Увеличить суммарные траты пользователя"""
        data = self._read()
        if str(telegram_id) in data["users"]:
            data["users"][str(telegram_id)]["total_spent"] += amount
            self._write(data)

    def update_user_referred_by(self, telegram_id: int, referred_by: int):
        """Обновить referred_by пользователя"""
        data = self._read()
        if str(telegram_id) in data["users"]:
            data["users"][str(telegram_id)]["referred_by"] = referred_by
            self._write(data)

    # ========== MENU ITEM OPERATIONS ==========
    
    def get_menu_items(self, category: str = None, is_available: bool = True) -> List[dict]:
        """Получить товары меню"""
        data = self._read()
        items = data["menu_items"]
        
        if category:
            items = [item for item in items if item.get("category") == category]
        if is_available is not None:
            items = [item for item in items if item.get("is_available", True) == is_available]
        
        return items

    def get_menu_item(self, item_id: int) -> Optional[dict]:
        """Получить товар по ID"""
        data = self._read()
        for item in data["menu_items"]:
            if item.get("id") == item_id:
                return item
        return None

    def create_menu_item(self, category: str, name: str, description: str = None,
                        weight_size: str = None, price: str = None,
                        is_available: bool = True, image_url: str = None,
                        is_hit: bool = False, is_new: bool = False,
                        is_vegan: bool = False) -> dict:
        """Создать товар в меню"""
        data = self._read()
        item_id = data["next_menu_item_id"]
        data["next_menu_item_id"] += 1
        
        item = {
            "id": item_id,
            "category": category,
            "name": name,
            "description": description,
            "weight_size": weight_size,
            "price": price,
            "is_available": is_available,
            "image_url": image_url,
            "is_hit": is_hit,
            "is_new": is_new,
            "is_vegan": is_vegan
        }
        
        data["menu_items"].append(item)
        self._write(data)
        return item

    def update_menu_item(self, item_id: int, **kwargs):
        """Обновить товар меню"""
        data = self._read()
        for item in data["menu_items"]:
            if item.get("id") == item_id:
                for key, value in kwargs.items():
                    if key in item:
                        item[key] = value
                self._write(data)
                return
        raise ValueError(f"Menu item with id {item_id} not found")

    def delete_menu_item(self, item_id: int):
        """Удалить товар из меню"""
        data = self._read()
        data["menu_items"] = [item for item in data["menu_items"] if item.get("id") != item_id]
        self._write(data)

    # ========== ADDON OPERATIONS ==========
    
    def get_all_addons(self) -> List[dict]:
        """Получить все добавки"""
        data = self._read()
        return data["addons"]

    def get_addon(self, addon_id: int) -> Optional[dict]:
        """Получить добавку по ID"""
        data = self._read()
        for addon in data["addons"]:
            if addon.get("id") == addon_id:
                return addon
        return None

    # ========== ORDER OPERATIONS ==========
    
    def create_order(self, user_id: int, items_json: dict, total_price: float,
                    bonus_used: float = 0.0, customer_name: str = None,
                    customer_phone: str = None, delivery_type: str = None,
                    delivery_address: str = None, delivery_time: str = None,
                    payment_method: str = None) -> dict:
        """Создать заказ"""
        data = self._read()
        order_id = data["next_order_id"]
        data["next_order_id"] += 1
        
        order = {
            "id": order_id,
            "user_id": user_id,
            "items_json": items_json,
            "total_price": total_price,
            "bonus_used": bonus_used,
            "status": "new",
            "created_at": datetime.utcnow().isoformat(),
            "ready_at": None,
            "payment_status": "pending" if payment_method == "online" else "paid",
            "payment_method": payment_method,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "delivery_type": delivery_type,
            "delivery_address": delivery_address,
            "delivery_time": delivery_time
        }
        
        data["orders"][str(order_id)] = order
        self._write(data)
        return order

    def get_order(self, order_id: int) -> Optional[dict]:
        """Получить заказ по ID"""
        data = self._read()
        return data["orders"].get(str(order_id))

    def get_orders_by_status(self, status: str) -> List[dict]:
        """Получить заказы по статусу"""
        data = self._read()
        orders = []
        for order in data["orders"].values():
            if order.get("status") == status:
                orders.append(order)
        
        # Сортируем по дате создания (новые первые)
        orders.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return orders

    def update_order_status(self, order_id: int, status: str, ready_at: datetime = None):
        """Обновить статус заказа"""
        data = self._read()
        order_key = str(order_id)
        if order_key in data["orders"]:
            data["orders"][order_key]["status"] = status
            if ready_at:
                data["orders"][order_key]["ready_at"] = ready_at.isoformat()
            self._write(data)

    def get_user_orders(self, user_id: int, limit: int = 10) -> List[dict]:
        """Получить заказы пользователя"""
        data = self._read()
        orders = []
        for order in data["orders"].values():
            if order.get("user_id") == user_id:
                orders.append(order)
        
        # Сортируем по дате создания (новые первые)
        orders.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return orders[:limit]

    def get_daily_stats(self, target_date: date = None) -> dict:
        """Получить статистику за день"""
        if not target_date:
            target_date = date.today()
        
        data = self._read()
        start_datetime = datetime.combine(target_date, datetime.min.time())
        end_datetime = datetime.combine(target_date, datetime.max.time())
        
        orders = []
        for order in data["orders"].values():
            created_at_str = order.get("created_at")
            if created_at_str:
                try:
                    created_at = datetime.fromisoformat(created_at_str.replace('Z', '+00:00'))
                    if start_datetime <= created_at <= end_datetime:
                        orders.append(order)
                except:
                    pass
        
        completed_orders = [o for o in orders if o.get("status") == "completed"]
        cancelled_orders = [o for o in orders if o.get("status") == "cancelled"]
        
        total_revenue = sum(o.get("total_price", 0) for o in completed_orders)
        avg_check = total_revenue / len(completed_orders) if completed_orders else 0
        
        # Топ товаров
        from collections import Counter
        all_items = []
        for order in completed_orders:
            items_json = order.get("items_json", {})
            for item in items_json.get("items", []):
                all_items.append(item.get("name"))
        
        top_items = Counter(all_items).most_common(5)
        
        return {
            "total_orders": len(orders),
            "completed_orders": len(completed_orders),
            "cancelled_orders": len(cancelled_orders),
            "revenue": total_revenue,
            "avg_check": avg_check,
            "top_items": top_items
        }


# Глобальный экземпляр базы данных
_db_instance = None

def get_db() -> JSONDB:
    """Получить экземпляр базы данных"""
    global _db_instance
    if _db_instance is None:
        _db_instance = JSONDB("data.json")
    return _db_instance
