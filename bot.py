import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN, DATABASE_URL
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
    
    # Инициализация базы данных
    logger.info("Инициализация базы данных...")
    logger.info(f"Подключение к БД: {DATABASE_URL.split('@')[0] if '@' in DATABASE_URL else DATABASE_URL}@...")
    try:
        await init_db()
        await init_menu_data()
        logger.info("База данных инициализирована")
    except Exception as e:
        error_msg = str(e)
        if "Connect call failed" in error_msg or "Connection refused" in error_msg or "[Errno 61]" in error_msg:
            logger.error("=" * 60)
            logger.error("ОШИБКА: Не удалось подключиться к PostgreSQL!")
            logger.error("=" * 60)
            logger.error("Убедитесь, что PostgreSQL запущен и доступен.")
            logger.error("")
            logger.error("Проверьте:")
            logger.error("1. PostgreSQL установлен и запущен")
            logger.error("2. DATABASE_URL в .env файле корректен")
            logger.error("3. База данных создана")
            logger.error("")
            logger.error("Быстрый запуск через Docker:")
            logger.error("docker run --name postgres-shawarma -e POSTGRES_PASSWORD=postgres")
            logger.error("  -e POSTGRES_DB=shawarma_bot -p 5432:5432 -d postgres:15")
            logger.error("=" * 60)
        else:
            logger.error(f"Ошибка при инициализации базы данных: {e}")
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

