"""
Модуль для работы с платежами (заглушка)

В будущем здесь можно добавить интеграцию с платежными системами
"""


async def create_payment(order_id: int, amount: float, description: str = "") -> bool:
    """
    Создать платеж (заглушка)
    
    В MVP без реальной платежной системы просто возвращаем True
    В будущем здесь можно добавить интеграцию с ЮKassa, Stripe и т.д.
    
    Returns:
        bool: True если платеж успешно создан
    """
    # Заглушка - в MVP без реальной платежной системы
    # просто возвращаем True, считая что платеж "прошел"
    print(f"[PAYMENT] Создан платеж для заказа #{order_id}: {amount}₽")
    return True


async def verify_payment(payment_id: str) -> bool:
    """
    Проверить статус платежа (заглушка)
    
    В MVP всегда возвращает True
    """
    return True

