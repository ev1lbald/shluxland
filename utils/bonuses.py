from config import BONUS_MAX_DISCOUNT_PERCENT

LOYALTY_TIERS = [
    {"name": "ПРИЯТЕЛЬ", "percent": 0.03, "min": 0, "max": 2999.99, "emoji": "🤝"},
    {"name": "ДРУГ", "percent": 0.05, "min": 3000, "max": 4999.99, "emoji": "👫"},
    {"name": "ЛУЧШИЙ ДРУГ", "percent": 0.07, "min": 5000, "max": float("inf"), "emoji": "💛"},
]


def get_loyalty_tier(total_spent: float) -> dict:
    """Определить текущий уровень пользователя"""
    for tier in reversed(LOYALTY_TIERS):
        if total_spent >= tier["min"]:
            return tier
    return LOYALTY_TIERS[0]


def get_next_tier_info(total_spent: float):
    """Вернуть информацию о следующем уровне, если он есть"""
    for idx, tier in enumerate(LOYALTY_TIERS):
        if total_spent < tier["max"]:
            if idx == len(LOYALTY_TIERS) - 1:
                return None
            next_tier = LOYALTY_TIERS[idx + 1]
            return {
                "name": next_tier["name"],
                "emoji": next_tier["emoji"],
                "percent": int(next_tier["percent"] * 100),
                "amount_left": max(0, next_tier["min"] - total_spent)
            }
    return None


def calculate_bonus_amount(order_total: float, total_spent: float) -> float:
    """Рассчитать количество бонусов к начислению"""
    tier = get_loyalty_tier(total_spent)
    return round(order_total * tier["percent"], 2)


def calculate_max_bonus_usage(order_total: float) -> float:
    """Рассчитать максимум бонусов, которые можно потратить"""
    return round(order_total * BONUS_MAX_DISCOUNT_PERCENT, 2)


def calculate_final_price(order_total: float, bonus_used: float) -> float:
    """Рассчитать итоговую цену с учетом бонусов"""
    return max(0, round(order_total - bonus_used, 2))

