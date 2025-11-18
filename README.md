# 🌯 Telegram-бот "Шаурляндия"

Telegram-бот для шаурмечной с функционалом заказа еды, управления меню и отслеживания заказов.

## 📋 Функционал

### 👤 Клиентский бот
- 🍽️ Просмотр меню по категориям
- 🛒 Корзина с выбором добавок
- 💳 Оформление заказа (самовывоз/доставка)
- 🎁 Система бонусов (начисление и списание)
- 🔗 Реферальная программа
- 📦 Отслеживание статуса заказа

### 👨‍💼 Админский бот
- 📦 Управление заказами (новые, в работе, готовые)
- ✏️ CRUD меню (добавление, редактирование, удаление товаров)
- 🔄 Управление наличием товаров
- 📊 Статистика за день (заказы, выручка, топ товаров)
- 🔔 Уведомления клиентов об изменении статуса

## 🚀 Установка и запуск

### 1. Клонирование репозитория

```bash
git clone <repository_url>
cd SHAURLANDIA
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
source venv/bin/activate  # Для Linux/Mac
# или
venv\Scripts\activate  # Для Windows
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

Скопируйте `.env.example` в `.env` и заполните необходимые значения:

```bash
cp .env.example .env
```

Отредактируйте `.env`:

```env
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=123456789,987654321
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/shawarma_bot
SHOP_ADDRESS=г. Москва, ул. Примерная, д. 1
SHOP_PHONE=+7 (999) 123-45-67
```

### 4.1. Настройка PostgreSQL

Перед запуском бота убедитесь, что PostgreSQL установлен и запущен:

```bash
# Установка PostgreSQL (Ubuntu/Debian)
sudo apt-get install postgresql postgresql-contrib

# Создание базы данных
sudo -u postgres psql
CREATE DATABASE shawarma_bot;
CREATE USER postgres WITH PASSWORD 'postgres';
GRANT ALL PRIVILEGES ON DATABASE shawarma_bot TO postgres;
\q
```

Или используйте Docker:

```bash
docker run --name postgres-shawarma -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=shawarma_bot -p 5432:5432 -d postgres:15
```

### 5. Запуск бота

```bash
python bot.py
```

## 📁 Структура проекта

```
shawarma_bot/
├── bot.py              # Точка входа
├── config.py           # Конфигурация
├── database/
│   ├── models.py       # Модели SQLAlchemy
│   ├── crud.py         # CRUD операции
│   └── init_db.py      # Инициализация БД и меню
├── handlers/
│   ├── client/         # Клиентские хендлеры
│   └── admin/          # Админские хендлеры
├── keyboards/
│   ├── client_kb.py    # Клавиатуры для клиентов
│   └── admin_kb.py     # Клавиатуры для админов
└── utils/
    ├── cart.py         # Логика корзины
    ├── bonuses.py      # Логика бонусов
    ├── payment.py      # Интеграция платежей
    └── notifications.py # Уведомления
```

## 🔧 Технический стек

- **aiogram 3.x** - фреймворк для Telegram ботов
- **SQLAlchemy** - ORM для работы с БД
- **PostgreSQL** - база данных
- **asyncpg** - async драйвер для PostgreSQL
- **psycopg2** - PostgreSQL адаптер для SQLAlchemy

## 💰 Система бонусов

- **Начисление:**
  - 5% от суммы заказа при оплате онлайн
  - 3% при оплате наличными
  - Реферальные бонусы: +100 рефереру, +50 новичку

- **Списание:**
  - Максимум 30% от суммы текущего заказа

## 🔗 Реферальная программа

Каждый пользователь получает уникальный referral код при регистрации. Команда `/invite` показывает реферальную ссылку.

## 💳 Платежи

Интеграция с ЮKassa (заглушка для MVP). Для реальной работы необходимо:

1. Получить Shop ID и Secret Key в ЮKassa
2. Настроить вебхуки для обработки платежей
3. Реализовать обработку callback от платежной системы

## 📝 Команды бота

### Для пользователей:
- `/start` - запуск бота
- `/invite` - реферальная ссылка
- `/balance` - баланс бонусов

### Для админов:
Доступ к админ-панели автоматически через callback кнопки для пользователей из `ADMIN_IDS`.

## 🗄️ База данных

База данных PostgreSQL. Таблицы создаются автоматически при первом запуске. Используется структура:

- `users` - пользователи
- `menu_items` - товары меню
- `addons` - добавки
- `orders` - заказы
- `order_items` - позиции заказов

**Важно:** Перед запуском бота убедитесь, что PostgreSQL установлен и база данных создана (см. раздел 4.1).

## 🐳 Docker (опционально)

Для продакшена можно использовать Docker. Пример `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "bot.py"]
```

## 📝 Лицензия

MIT License

## 👨‍💻 Разработка

Проект создан согласно техническому заданию для Telegram-бота шаурмечной "Шаурляндия".

## ⚠️ Примечания

- Используется PostgreSQL в качестве базы данных
- Хранение корзины в памяти - для продакшена лучше использовать Redis
- Платежи реализованы как заглушка - требуется доработка для реальной работы
- Фото товаров можно загружать по URL или сохранять локально/S3
- Убедитесь, что PostgreSQL установлен и база данных создана перед запуском бота

# SHAVA
