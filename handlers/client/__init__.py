from handlers.client.start import router as start_router
from handlers.client.menu import router as menu_router
from handlers.client.cart import router as cart_router
from handlers.client.order import router as order_router
from handlers.client.bonuses import router as bonuses_router

__all__ = ["start_router", "menu_router", "cart_router", "order_router", "bonuses_router"]

