import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import init_db
from database.init_db import init_menu_data
from handlers.client import (
    start_router,
    menu_router,
    cart_router,
    order_router,
    bonuses_router
)
from handlers.admin import (
    orders_router,
    menu_edit_router,
    stats_router
)

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Главная функция запуска бота"""
    
    # Проверка токена
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN не установлен! Проверьте файл .env")
        return
    
    # Инициализация бота и диспетчера
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    
    # Регистрация роутеров
    dp.include_router(start_router)
    dp.include_router(menu_router)
    dp.include_router(cart_router)
    dp.include_router(order_router)
    dp.include_router(bonuses_router)
    
    # Админские роутеры
    dp.include_router(orders_router)
    dp.include_router(menu_edit_router)
    dp.include_router(stats_router)
    
    # Инициализация JSON-хранилища
    logger.info("Инициализация JSON-хранилища...")
    try:
        await init_db()
        await init_menu_data()
        logger.info("JSON-хранилище инициализировано")
    except Exception as e:
        logger.error(f"Ошибка при инициализации хранилища: {e}")
        return
    
    # Запуск бота
    logger.info("Бот запущен!")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")

