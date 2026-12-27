ORDER_SUCCESS_TEXT = (
    "\u2705 Ваш заказ успешно оплачен!\n\n"
    "Номер заказа: *#{order_number}*\n"
    "Магазин: *{store_name}*\n"
    "Город: *{city_name}*\n"
    "Адрес: *{store_address}*\n"
    "Время работы: *{working_hours}*\n\n"
    "Состав заказа:\n{items}\n\n"
    "Сумма заказа: *{total} {currency}*\n"
    "Статус: *Оплачен*\n\n"
    "Покажите номер заказа сотруднику магазина при получении."
)

ORDER_PENDING_TEXT = (
    "\U0001F4B1 Ожидание оплаты\n\n"
    "Заказ: *#{order_number}*\n"
    "Магазин: *{store_name}*\n"
    "Адрес: *{store_address}*\n\n"
    "Сумма: *{total} {currency}*\n"
    "Способ оплаты: *{pay_currency}*\n\n"
    "Оплатите по ссылке: {invoice_url}\n\n"
    "Адрес для оплаты: `{pay_address}`\n"
    "Сумма к оплате: *{pay_amount} {pay_currency}*\n\n"
    "После зачисления вы получите номер заказа и адрес магазина."
)

CART_EMPTY = "Ваша корзина пуста."
CATALOG_EMPTY = "В этом магазине пока нет доступных товаров."
