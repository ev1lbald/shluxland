import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

# Bot Token
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Admin IDs (разделенные запятыми)
ADMIN_IDS_STR = os.getenv("ADMIN_IDS", "")
ADMIN_IDS = [int(admin_id.strip()) for admin_id in ADMIN_IDS_STR.split(",") if admin_id.strip()] if ADMIN_IDS_STR else []

# Database (PostgreSQL)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/shawarma_bot"
)

# Delivery
DELIVERY_PRICE = int(os.getenv("DELIVERY_PRICE", "100"))  # Стоимость доставки

# Bonus settings
BONUS_MAX_DISCOUNT_PERCENT = float(os.getenv("BONUS_MAX_DISCOUNT_PERCENT", "0.30"))  # 30%
REFERRAL_BONUS_REFERRER = int(os.getenv("REFERRAL_BONUS_REFERRER", "100"))
REFERRAL_BONUS_NEW = int(os.getenv("REFERRAL_BONUS_NEW", "50"))

# Shop address
SHOP_ADDRESS = os.getenv("SHOP_ADDRESS", "г. Москва, ул. Примерная, д. 1")
SHOP_PHONE = os.getenv("SHOP_PHONE", "+7 (999) 123-45-67")

