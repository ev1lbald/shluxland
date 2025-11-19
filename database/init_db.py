"""
Инициализация меню начальными данными для JSON-хранилища
"""
from storage.json_db import get_db


async def init_menu_data(force_update: bool = False):
    """Заполнение меню начальными данными"""
    db = get_db()
    
    # Проверяем, есть ли уже данные
    existing_items = db.get_menu_items(is_available=None)
    if existing_items and not force_update:
        print("Меню уже заполнено, пропускаем инициализацию")
        print("Для обновления меню используйте init_menu_data(force_update=True)")
        return
    
    # Если нужно обновить, удаляем старые данные
    if force_update and existing_items:
        print("Обновление меню...")
        data = db._read()
        data["menu_items"] = []
        data["addons"] = []
        data["next_menu_item_id"] = 1
        data["next_addon_id"] = 1
        db._write(data)

    # Шаурма и креветки
    shawarma_items = [
        {
            "name": "Итальянская с креветками",
            "category": "Шаурма и креветки",
            "description": "Сырный лаваш, креветки, салат Айсберг, свежие помидоры, сыр Пармезан, белый соус, соус «Цезарь».",
            "weight_size": "300г",
            "price": "369",
            "is_new": True,
            "is_hit": False,
            "is_vegan": False
        },
        {
            "name": "Французская",
            "category": "Шаурма и креветки",
            "description": "Тандырный лаваш, курица, салат Айсберг, жареные грибы (шампиньоны), сыр Чеддер, соус Бешамель",
            "weight_size": "350г",
            "price": "309",
            "is_new": False,
            "is_hit": True,
            "is_vegan": False
        },
        {
            "name": "Питерская",
            "category": "Шаурма и креветки",
            "description": "Сырный лаваш, курица, салат Айсберг, сыр Чеддер, соленые огурцы, сухой жареный лук, сырный и белый соус.",
            "weight_size": "350г",
            "price": "299",
            "is_new": False,
            "is_hit": False,
            "is_vegan": False
        },
        {
            "name": "Арабская",
            "category": "Шаурма и креветки",
            "description": "Тандырный лаваш, курица, салат Айсберг, соленые огурцы, свежие помидоры, жареный картофель фри, петрушка, белый и красный соус.",
            "weight_size": "350г",
            "price": "279",
            "is_new": False,
            "is_hit": False,
            "is_vegan": False
        },
        {
            "name": "Индийская",
            "category": "Шаурма и креветки",
            "description": "Сырный лаваш, курица, салат Айсберг, свежие помидоры, сладкий перец, сухой жареный лук, кинза, белый соус, соус Карри.",
            "weight_size": "340г",
            "price": "269",
            "is_new": False,
            "is_hit": False,
            "is_vegan": False
        },
        {
            "name": "Итальянская",
            "category": "Шаурма и креветки",
            "description": "Сырный лаваш, курица, салат Айсберг, свежие помидоры, сыр Пармезан, белый соус, соус «Цезарь».",
            "weight_size": "340г",
            "price": "299",
            "is_new": False,
            "is_hit": False,
            "is_vegan": False
        },
        {
            "name": "Мексиканская",
            "category": "Шаурма и креветки",
            "description": "Сырный лаваш, курица, острый соус, сыр Чеддер, фасоль, свежие огурцы, перец Халапеньо, кинза, белый и красный соус.",
            "weight_size": "390г",
            "price": "319",
            "is_new": False,
            "is_hit": True,
            "is_vegan": False
        },
        {
            "name": "Японская",
            "category": "Шаурма и креветки",
            "description": "Сырный лаваш, курица, салат Айсберг, маринованная морковь, свежие огурцы, сладкий ананас, белый соус, соус Терияки.",
            "weight_size": "350г",
            "price": "279",
            "is_new": False,
            "is_hit": False,
            "is_vegan": False
        },
        {
            "name": "Московская",
            "category": "Шаурма и креветки",
            "description": "Тандырный лаваш, курица, салат Айсберг, свежие помидоры, свежие и соленые огурцы, белый и красный соус.",
            "weight_size": "360г",
            "price": "259",
            "is_new": False,
            "is_hit": False,
            "is_vegan": False
        },
        {
            "name": "Белорусская",
            "category": "Шаурма и креветки",
            "description": "Тандырный лаваш, жареный картофель, капуста, болгарский перец, маринованная морковь, свежие огурцы и помидоры, белый и красный соус.",
            "weight_size": "300г",
            "price": "199",
            "is_new": False,
            "is_hit": False,
            "is_vegan": True
        }
    ]

    for item_data in shawarma_items:
        db.create_menu_item(**item_data)

    # Креветки (в категории "Шаурма и креветки")
    db.create_menu_item(
        category="Шаурма и креветки",
        name="Креветки",
        description="Жареные креветки в панировке",
        weight_size="5/7/9 шт",
        price="199/269/349",
        is_new=True,
        is_hit=False,
        is_vegan=False
    )

    # Напитки
    drinks_items = [
        {
            "name": "Кола",
            "category": "Напитки",
            "description": "Coca-Cola",
            "weight_size": "0.5л",
            "price": "120",
            "is_new": False,
            "is_hit": False,
            "is_vegan": True
        },
        {
            "name": "Пепси",
            "category": "Напитки",
            "description": "Pepsi",
            "weight_size": "0.5л",
            "price": "120",
            "is_new": False,
            "is_hit": False,
            "is_vegan": True
        },
        {
            "name": "Спрайт",
            "category": "Напитки",
            "description": "Sprite",
            "weight_size": "0.5л",
            "price": "120",
            "is_new": False,
            "is_hit": False,
            "is_vegan": True
        },
        {
            "name": "Фанта",
            "category": "Напитки",
            "description": "Fanta",
            "weight_size": "0.5л",
            "price": "120",
            "is_new": False,
            "is_hit": False,
            "is_vegan": True
        },
        {
            "name": "Вода",
            "category": "Напитки",
            "description": "Вода негазированная",
            "weight_size": "0.5л",
            "price": "80",
            "is_new": False,
            "is_hit": False,
            "is_vegan": True
        },
        {
            "name": "Сок",
            "category": "Напитки",
            "description": "Сок апельсиновый",
            "weight_size": "0.5л",
            "price": "150",
            "is_new": False,
            "is_hit": False,
            "is_vegan": True
        }
    ]

    for item_data in drinks_items:
        db.create_menu_item(**item_data)

    # Добавки (согласно изображению меню)
    addons_data = [
        {"name": "Острый соус", "weight": "50г", "price": 69.0},
        {"name": "Красный лук", "weight": "50г", "price": 69.0},
        {"name": "Курица", "weight": "10г", "price": 39.0},
        {"name": "Креветка 1 шт", "weight": "15г", "price": 39.0},
        {"name": "Сухой жареный лук", "weight": "30г", "price": 49.0},
        {"name": "Фасоль", "weight": "24г", "price": 69.0},
        {"name": "Сыр Чеддер", "weight": "30г", "price": 69.0},
        {"name": "Сыр Пармезан", "weight": "20г", "price": 39.0},
        {"name": "Жареный картофель фри", "weight": "70г", "price": 69.0},
        {"name": "Жареные грибы (шампиньоны)", "weight": "20г", "price": 39.0},
        {"name": "Перец Халапеньо", "weight": "20г", "price": 39.0},
        {"name": "Перец болгарский сладкий", "weight": "20г", "price": 39.0},
    ]

    data = db._read()
    for addon_data in addons_data:
        addon_id = data["next_addon_id"]
        data["next_addon_id"] += 1
        addon = {"id": addon_id, **addon_data}
        data["addons"].append(addon)
    db._write(data)
    
    print("Меню успешно заполнено!")
