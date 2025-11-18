from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import selectinload
from sqlalchemy import select, func, desc
from datetime import datetime, date
from typing import List, Optional
import secrets
import string

from database.models import Base, User, MenuItem, Addon, Order, OrderItem
from config import DATABASE_URL

# Преобразуем PostgreSQL URL для async
async_db_url = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

engine = create_async_engine(async_db_url, echo=False)
async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """Создание таблиц"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_user(telegram_id: int) -> Optional[User]:
    """Получить пользователя по telegram_id"""
    async with async_session_maker() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        return result.scalar_one_or_none()


async def create_user(telegram_id: int, username: str = None, first_name: str = None, 
                     last_name: str = None) -> User:
    """Создать нового пользователя"""
    async with async_session_maker() as session:
        # Генерируем уникальный referral код
        while True:
            referral_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))
            existing = await session.execute(select(User).where(User.referral_code == referral_code))
            if existing.scalar_one_or_none() is None:
                break

        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            referral_code=referral_code
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user


async def get_or_create_user(telegram_id: int, username: str = None, 
                             first_name: str = None, last_name: str = None) -> User:
    """Получить пользователя или создать нового"""
    user = await get_user(telegram_id)
    if not user:
        user = await create_user(telegram_id, username, first_name, last_name)
    return user


async def update_user_phone(telegram_id: int, phone: str):
    """Обновить телефон пользователя"""
    async with async_session_maker() as session:
        user = await session.get(User, telegram_id)
        if user:
            user.phone = phone
            await session.commit()


async def get_menu_items(category: str = None, is_available: bool = True) -> List[MenuItem]:
    """Получить товары меню"""
    async with async_session_maker() as session:
        query = select(MenuItem)
        if category:
            query = query.where(MenuItem.category == category)
        if is_available:
            query = query.where(MenuItem.is_available == True)
        result = await session.execute(query)
        return list(result.scalars().all())


async def get_menu_item(item_id: int) -> Optional[MenuItem]:
    """Получить товар по ID"""
    async with async_session_maker() as session:
        return await session.get(MenuItem, item_id)


async def get_all_addons() -> List[Addon]:
    """Получить все добавки"""
    async with async_session_maker() as session:
        result = await session.execute(select(Addon))
        return list(result.scalars().all())


async def get_addon(addon_id: int) -> Optional[Addon]:
    """Получить добавку по ID"""
    async with async_session_maker() as session:
        return await session.get(Addon, addon_id)


async def create_order(user_id: int, items_json: dict, total_price: float, 
                      bonus_used: float = 0.0, customer_name: str = None,
                      customer_phone: str = None, delivery_type: str = None,
                      delivery_address: str = None, delivery_time: str = None,
                      payment_method: str = None) -> Order:
    """Создать заказ"""
    async with async_session_maker() as session:
        order = Order(
            user_id=user_id,
            items_json=items_json,
            total_price=total_price,
            bonus_used=bonus_used,
            customer_name=customer_name,
            customer_phone=customer_phone,
            delivery_type=delivery_type,
            delivery_address=delivery_address,
            delivery_time=delivery_time,
            payment_method=payment_method,
            status="new",
            payment_status="pending" if payment_method == "online" else "paid"
        )
        session.add(order)
        
        # Создаем OrderItem записи
        for item in items_json.get("items", []):
            order_item = OrderItem(
                order_id=order.id,
                menu_item_id=item.get("menu_item_id"),
                menu_item_name=item.get("name"),
                quantity=item.get("quantity", 1),
                price=item.get("price"),
                addons_json=item.get("addons", [])
            )
            session.add(order_item)
        
        await session.commit()
        await session.refresh(order)
        return order


async def get_order(order_id: int) -> Optional[Order]:
    """Получить заказ по ID"""
    async with async_session_maker() as session:
        return await session.get(Order, order_id)


async def get_orders_by_status(status: str) -> List[Order]:
    """Получить заказы по статусу"""
    async with async_session_maker() as session:
        result = await session.execute(
            select(Order).where(Order.status == status).order_by(Order.created_at.desc())
        )
        return list(result.scalars().all())


async def update_order_status(order_id: int, status: str, ready_at: datetime = None):
    """Обновить статус заказа"""
    async with async_session_maker() as session:
        order = await session.get(Order, order_id)
        if order:
            order.status = status
            if ready_at:
                order.ready_at = ready_at
            await session.commit()


async def get_user_orders(user_id: int, limit: int = 10) -> List[Order]:
    """Получить заказы пользователя"""
    async with async_session_maker() as session:
        result = await session.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .order_by(desc(Order.created_at))
            .limit(limit)
        )
        return list(result.scalars().all())


async def get_daily_stats(target_date: date = None) -> dict:
    """Получить статистику за день"""
    if not target_date:
        target_date = date.today()
    
    async with async_session_maker() as session:
        start_datetime = datetime.combine(target_date, datetime.min.time())
        end_datetime = datetime.combine(target_date, datetime.max.time())
        
        # Все заказы за день
        result = await session.execute(
            select(Order).where(
                Order.created_at >= start_datetime,
                Order.created_at <= end_datetime
            )
        )
        orders = list(result.scalars().all())
        
        completed_orders = [o for o in orders if o.status == "completed"]
        cancelled_orders = [o for o in orders if o.status == "cancelled"]
        
        total_revenue = sum(o.total_price for o in completed_orders)
        avg_check = total_revenue / len(completed_orders) if completed_orders else 0
        
        # Топ товаров
        all_items = []
        for order in completed_orders:
            for item in order.items_json.get("items", []):
                all_items.append(item.get("name"))
        
        from collections import Counter
        top_items = Counter(all_items).most_common(5)
        
        return {
            "total_orders": len(orders),
            "completed_orders": len(completed_orders),
            "cancelled_orders": len(cancelled_orders),
            "revenue": total_revenue,
            "avg_check": avg_check,
            "top_items": top_items
        }


async def add_bonus_to_user(telegram_id: int, amount: float):
    """Добавить бонусы пользователю"""
    async with async_session_maker() as session:
        user = await session.get(User, telegram_id)
        if user:
            user.bonus_balance += amount
            await session.commit()


async def increment_user_total_spent(telegram_id: int, amount: float):
    """Увеличить суммарные траты пользователя"""
    async with async_session_maker() as session:
        user = await session.get(User, telegram_id)
        if user:
            user.total_spent += amount
            await session.commit()


async def subtract_bonus_from_user(telegram_id: int, amount: float):
    """Списать бонусы у пользователя"""
    async with async_session_maker() as session:
        user = await session.get(User, telegram_id)
        if user:
            user.bonus_balance = max(0, user.bonus_balance - amount)
            await session.commit()


async def find_user_by_referral_code(referral_code: str) -> Optional[User]:
    """Найти пользователя по referral коду"""
    async with async_session_maker() as session:
        result = await session.execute(select(User).where(User.referral_code == referral_code))
        return result.scalar_one_or_none()


async def update_menu_item(item_id: int, **kwargs):
    """Обновить товар меню"""
    async with async_session_maker() as session:
        item = await session.get(MenuItem, item_id)
        if item:
            for key, value in kwargs.items():
                if hasattr(item, key):
                    setattr(item, key, value)
            await session.commit()


async def create_menu_item(category: str, name: str, description: str = None,
                          weight_size: str = None, price: str = None,
                          is_available: bool = True, image_url: str = None,
                          is_hit: bool = False, is_new: bool = False,
                          is_vegan: bool = False) -> MenuItem:
    """Создать товар в меню"""
    async with async_session_maker() as session:
        item = MenuItem(
            category=category,
            name=name,
            description=description,
            weight_size=weight_size,
            price=price,
            is_available=is_available,
            image_url=image_url,
            is_hit=is_hit,
            is_new=is_new,
            is_vegan=is_vegan
        )
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item


async def delete_menu_item(item_id: int):
    """Удалить товар из меню"""
    async with async_session_maker() as session:
        item = await session.get(MenuItem, item_id)
        if item:
            await session.delete(item)
            await session.commit()

