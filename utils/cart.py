from typing import List, Dict, Optional
from database.models import MenuItem, Addon


def parse_price(price_str: str) -> float:
    """Парсит цену из строки (может быть несколько через /)"""
    if "/" in price_str:
        # Для товаров с несколькими размерами возвращаем минимальную цену
        prices = [float(p.strip()) for p in price_str.split("/")]
        return min(prices)
    return float(price_str.strip())


class Cart:
    """Класс для работы с корзиной"""
    
    def __init__(self, cart_data: Dict = None):
        self.items: List[Dict] = cart_data.get("items", []) if cart_data else []
    
    def add_item(self, menu_item: MenuItem, addons: List[Addon] = None, quantity: int = 1):
        """Добавить товар в корзину"""
        if addons is None:
            addons = []
        
        # Вычисляем цену товара
        base_price = parse_price(menu_item.price)
        addons_price = sum(addon.price for addon in addons)
        total_price = (base_price + addons_price) * quantity
        
        addons_data = [
            {
                "id": addon.id,
                "name": addon.name,
                "price": addon.price,
                "weight": addon.weight
            }
            for addon in addons
        ]
        
        item = {
            "menu_item_id": menu_item.id,
            "name": menu_item.name,
            "category": menu_item.category,
            "weight_size": menu_item.weight_size,
            "quantity": quantity,
            "base_price": base_price,
            "addons": addons_data,
            "price": total_price
        }
        
        self.items.append(item)
        return item
    
    def update_item_quantity(self, index: int, delta: int):
        """Изменить количество товара"""
        if 0 <= index < len(self.items):
            item = self.items[index]
            new_quantity = max(1, item["quantity"] + delta)
            item["quantity"] = new_quantity
            # Пересчитываем цену
            addons_price = sum(a["price"] for a in item["addons"])
            item["price"] = (item["base_price"] + addons_price) * new_quantity
            return True
        return False
    
    def remove_item(self, index: int):
        """Удалить товар из корзины"""
        if 0 <= index < len(self.items):
            del self.items[index]
            return True
        return False
    
    def get_total_price(self) -> float:
        """Получить общую сумму корзины"""
        return sum(item["price"] for item in self.items)
    
    def get_total_quantity(self) -> int:
        """Получить общее количество товаров"""
        return sum(item["quantity"] for item in self.items)
    
    def clear(self):
        """Очистить корзину"""
        self.items = []
    
    def to_dict(self) -> Dict:
        """Преобразовать корзину в словарь для сохранения"""
        return {"items": self.items}
    
    def format_cart_message(self) -> str:
        """Форматировать сообщение корзины"""
        if not self.items:
            return "🛒 Ваша корзина пуста"
        
        text = "🛒 *Ваша корзина:*\n\n"
        
        for i, item in enumerate(self.items, 1):
            text += f"{i}️⃣ *{item['name']}*"
            if item.get('weight_size'):
                text += f" ({item['weight_size']})"
            text += f" — {int(item['price'])}₽\n"
            
            if item.get('quantity', 1) > 1:
                text += f"   ×{item['quantity']}\n"
            
            if item.get('addons'):
                for addon in item['addons']:
                    price_text = f" +{int(addon['price'])}₽" if addon['price'] > 0 else " (бесплатно)"
                    text += f"   + {addon['name']}{price_text}\n"
            
            text += "\n"
        
        text += f"\n*Итого: {int(self.get_total_price())}₽*"
        
        return text

