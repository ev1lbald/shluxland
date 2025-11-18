from database.crud import async_session_maker
from database.models import MenuItem, Addon
from sqlalchemy import select


async def init_menu_data():
    """Заполнение меню начальными данными"""
    async with async_session_maker() as session:
        # Проверяем, есть ли уже данные
        result = await session.execute(select(MenuItem))
        if result.scalars().first():
            print("Меню уже заполнено, пропускаем инициализацию")
            return

        # Шаурма
        shawarma_items = [
            {
                "name": "Итальянская с креветками",
                "category": "Шаурма",
                "description": "Сырный лаваш, креветки, салат Айсберг, свежие помидоры, сыр Пармезан, белый соус, соус «Цезарь».",
                "weight_size": "300г",
                "price": "369",
                "is_new": True,
                "is_hit": False,
                "is_vegan": False
            },
            {
                "name": "Французская",
                "category": "Шаурма",
                "description": "Тандырный лаваш, курица, салат Айсберг, жареные грибы (шампиньоны), сыр Чеддер, соус Бешамель",
                "weight_size": "350г",
                "price": "309",
                "is_new": False,
                "is_hit": True,
                "is_vegan": False
            },
            {
                "name": "Питерская",
                "category": "Шаурма",
                "description": "Сырный лаваш, курица, салат Айсберг, сыр Чеддер, соленые огурцы, сухой жареный лук, сырный и белый соус.",
                "weight_size": "350г",
                "price": "299",
                "is_new": False,
                "is_hit": False,
                "is_vegan": False
            },
            {
                "name": "Арабская",
                "category": "Шаурма",
                "description": "Тандырный лаваш, курица, салат Айсберг, соленые огурцы, свежие помидоры, жареный картофель фри, петрушка, белый и красный соус.",
                "weight_size": "350г",
                "price": "279",
                "is_new": False,
                "is_hit": False,
                "is_vegan": False
            },
            {
                "name": "Индийская",
                "category": "Шаурма",
                "description": "Сырный лаваш, курица, салат Айсберг, свежие помидоры, сладкий перец, сухой жареный лук, кинза, белый соус, соус Карри.",
                "weight_size": "340г",
                "price": "269",
                "is_new": False,
                "is_hit": False,
                "is_vegan": False
            },
            {
                "name": "Итальянская",
                "category": "Шаурма",
                "description": "Сырный лаваш, курица, салат Айсберг, свежие помидоры, сыр Пармезан, белый соус, соус «Цезарь».",
                "weight_size": "340г",
                "price": "299",
                "is_new": False,
                "is_hit": False,
                "is_vegan": False
            },
            {
                "name": "Мексиканская",
                "category": "Шаурма",
                "description": "Сырный лаваш, курица, острый соус, сыр Чеддер, фасоль, свежие огурцы, перец Халапеньо, кинза, белый и красный соус.",
                "weight_size": "390г",
                "price": "319",
                "is_new": False,
                "is_hit": True,
                "is_vegan": False
            },
            {
                "name": "Японская",
                "category": "Шаурма",
                "description": "Сырный лаваш, курица, салат Айсберг, маринованная морковь, свежие огурцы, сладкий ананас, белый соус, соус Терияки.",
                "weight_size": "350г",
                "price": "279",
                "is_new": False,
                "is_hit": False,
                "is_vegan": False
            },
            {
                "name": "Московская",
                "category": "Шаурма",
                "description": "Тандырный лаваш, курица, салат Айсберг, свежие помидоры, свежие и соленые огурцы, белый и красный соус.",
                "weight_size": "360г",
                "price": "259",
                "is_new": False,
                "is_hit": False,
                "is_vegan": False
            },
            {
                "name": "Белорусская",
                "category": "Шаурма",
                "description": "Тандырный лаваш, жареный картофель, капуста, болгарский перец, маринованная морковь, свежие огурцы и помидоры, белый и красный соус.",
                "weight_size": "300г",
                "price": "199",
                "is_new": False,
                "is_hit": False,
                "is_vegan": True
            }
        ]

        for item_data in shawarma_items:
            item = MenuItem(**item_data)
            session.add(item)

        # Не шаурма
        not_shawarma = MenuItem(
            category="Не шаурма",
            name="Креветки",
            description="Жареные креветки в панировке",
            weight_size="5/7/9 шт",
            price="199/269/349",
            is_new=True,
            is_hit=False,
            is_vegan=False
        )
        session.add(not_shawarma)

        # Добавки
        addons_data = [
            {"name": "Курица", "weight": "50г", "price": 69.0},
            {"name": "Креветка 1 шт", "weight": "10г", "price": 39.0},
            {"name": "Сухой жареный лук", "weight": "15г", "price": 39.0},
            {"name": "Фасоль", "weight": "30г", "price": 49.0},
            {"name": "Сыр Чеддер", "weight": "24г", "price": 69.0},
            {"name": "Сыр Пармезан", "weight": "30г", "price": 69.0},
            {"name": "Жареный картофель фри", "weight": "20г", "price": 39.0},
            {"name": "Жареные грибы (шампиньоны)", "weight": "70г", "price": 69.0},
            {"name": "Перец Халапеньо", "weight": "20г", "price": 39.0},
            {"name": "Перец болгарский сладкий", "weight": "20г", "price": 39.0},
            {"name": "Острый соус", "weight": None, "price": 0.0},  # Бесплатный
            {"name": "Красный лук", "weight": None, "price": 0.0},  # Бесплатный
        ]

        for addon_data in addons_data:
            addon = Addon(**addon_data)
            session.add(addon)

        await session.commit()
        print("Меню успешно заполнено!")

