from aiogram import Bot, Dispatcher
from app.bot.handlers import start, city, store, catalog, cart, checkout, orders, support


def setup_dispatcher(bot: Bot) -> Dispatcher:
    dp = Dispatcher()
    dp.include_router(start.router)
    dp.include_router(city.router)
    dp.include_router(store.router)
    dp.include_router(catalog.router)
    dp.include_router(cart.router)
    dp.include_router(checkout.router)
    dp.include_router(orders.router)
    dp.include_router(support.router)
    return dp
