from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="Каталог", callback_data="catalog")
    kb.button(text="Корзина", callback_data="cart")
    kb.button(text="Мои заказы", callback_data="orders")
    kb.button(text="Выбрать город", callback_data="choose_city")
    kb.button(text="Информация о магазине", callback_data="store_info")
    kb.button(text="Поддержка", callback_data="support")
    kb.adjust(2, 2, 2)
    return kb.as_markup()


def cities_keyboard(cities):
    kb = InlineKeyboardBuilder()
    for c in cities:
        kb.button(text=c.name, callback_data=f"city:{c.id}")
    kb.button(text="Назад", callback_data="back:main")
    kb.adjust(1)
    return kb.as_markup()


def stores_keyboard(stores):
    kb = InlineKeyboardBuilder()
    for s in stores:
        kb.button(text=s.name, callback_data=f"store:{s.id}")
    kb.button(text="Назад", callback_data="back:city")
    kb.adjust(1)
    return kb.as_markup()


def categories_keyboard(categories):
    kb = InlineKeyboardBuilder()
    for c in categories:
        kb.button(text=c.name, callback_data=f"category:{c.id}")
    kb.button(text="Назад", callback_data="back:store")
    kb.adjust(1)
    return kb.as_markup()


def products_keyboard(products):
    kb = InlineKeyboardBuilder()
    for p in products:
        kb.button(text=p.name, callback_data=f"product:{p.id}")
    kb.button(text="Назад", callback_data="back:categories")
    kb.adjust(1)
    return kb.as_markup()


def product_detail_keyboard(variants):
    kb = InlineKeyboardBuilder()
    for v in variants:
        kb.button(text=f"{v.name} — {v.price}", callback_data=f"variant:{v.id}")
    kb.button(text="Корзина", callback_data="cart")
    kb.button(text="Назад", callback_data="back:category")
    kb.adjust(1)
    return kb.as_markup()


def cart_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="Оформить заказ", callback_data="checkout")
    kb.button(text="Очистить корзину", callback_data="cart:clear")
    kb.button(text="Назад", callback_data="back:main")
    kb.adjust(1)
    return kb.as_markup()


def cart_item_keyboard(item_id, quantity):
    kb = InlineKeyboardBuilder()
    kb.button(text="+", callback_data=f"cart:inc:{item_id}")
    kb.button(text=str(quantity), callback_data="noop")
    kb.button(text="-", callback_data=f"cart:dec:{item_id}")
    kb.button(text="Удалить", callback_data=f"cart:del:{item_id}")
    kb.adjust(4)
    return kb.as_markup()


def currencies_keyboard(currencies):
    kb = InlineKeyboardBuilder()
    for c in currencies:
        kb.button(text=c, callback_data=f"pay:{c}")
    kb.button(text="Назад", callback_data="back:cart")
    kb.adjust(1)
    return kb.as_markup()


def orders_keyboard(orders):
    kb = InlineKeyboardBuilder()
    for o in orders:
        kb.button(text=f"#{o.order_number} — {o.status}", callback_data=f"order:{o.id}")
    kb.button(text="Назад", callback_data="back:main")
    kb.adjust(1)
    return kb.as_markup()


def back_to_main():
    kb = InlineKeyboardBuilder()
    kb.button(text="Главное меню", callback_data="back:main")
    return kb.as_markup()


def admin_confirm_keyboard(order_id):
    kb = InlineKeyboardBuilder()
    kb.button(text="Выдано", callback_data=f"admin:order:ready:{order_id}")
    kb.button(text="Отменить", callback_data=f"admin:order:cancel:{order_id}")
    return kb.as_markup()
