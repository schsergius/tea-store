from aiogram.fsm.state import State, StatesGroup


class BotStates(StatesGroup):
    start = State()
    choosing_city = State()
    choosing_store = State()
    viewing_catalog = State()
    viewing_category = State()
    viewing_product = State()
    choosing_quantity = State()
    viewing_cart = State()
    checkout = State()
    choosing_currency = State()
    viewing_orders = State()
    viewing_order_detail = State()

