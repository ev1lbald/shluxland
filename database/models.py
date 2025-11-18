from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    telegram_id = Column(Integer, primary_key=True)
    username = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    bonus_balance = Column(Float, default=0.0)
    total_spent = Column(Float, default=0.0)
    referral_code = Column(String(10), unique=True, nullable=False)
    referred_by = Column(Integer, ForeignKey("users.telegram_id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)

    orders = relationship("Order", back_populates="user")


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String(50), nullable=False)  # Шаурма, Не шаурма, Добавки
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    weight_size = Column(String(50), nullable=True)  # "300г" или "5/7/9 шт"
    price = Column(String(100), nullable=False)  # "369" или "199/269/349"
    is_available = Column(Boolean, default=True)
    image_url = Column(String(500), nullable=True)
    is_hit = Column(Boolean, default=False)
    is_new = Column(Boolean, default=False)
    is_vegan = Column(Boolean, default=False)


class Addon(Base):
    __tablename__ = "addons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    weight = Column(String(50), nullable=True)
    price = Column(Float, nullable=False)  # 0 для бесплатных


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.telegram_id"), nullable=False)
    items_json = Column(JSON, nullable=False)  # Список товаров с добавками
    total_price = Column(Float, nullable=False)
    bonus_used = Column(Float, default=0.0)
    status = Column(String(20), default="new")  # new, preparing, ready, completed, cancelled
    created_at = Column(DateTime, default=datetime.utcnow)
    ready_at = Column(DateTime, nullable=True)
    payment_status = Column(String(20), default="pending")  # pending, paid, failed
    payment_method = Column(String(20), nullable=True)  # online, cash
    customer_name = Column(String(255), nullable=True)
    customer_phone = Column(String(20), nullable=True)
    delivery_type = Column(String(20), nullable=True)  # pickup, delivery
    delivery_address = Column(Text, nullable=True)
    delivery_time = Column(String(50), nullable=True)  # ASAP или конкретное время

    user = relationship("User", back_populates="orders")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    menu_item_id = Column(Integer, ForeignKey("menu_items.id"), nullable=True)
    menu_item_name = Column(String(255), nullable=False)
    quantity = Column(Integer, default=1)
    price = Column(Float, nullable=False)
    addons_json = Column(JSON, nullable=True)  # Список добавок

    order = relationship("Order")

