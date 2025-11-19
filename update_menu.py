"""
Скрипт для обновления меню в базе данных
"""
import asyncio
from database.init_db import init_menu_data


async def main():
    """Обновить меню"""
    print("Обновление меню...")
    await init_menu_data(force_update=True)
    print("Меню успешно обновлено!")


if __name__ == "__main__":
    asyncio.run(main())

