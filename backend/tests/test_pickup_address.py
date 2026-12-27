import pytest
from app.models.order import Order
from app.models.user import User
from app.models.store import Store
from app.models.city import City


@pytest.mark.asyncio
async def test_pickup_address_from_store(session, store, city):
    user = User(telegram_id="2", username="u", selected_city_id=city.id, selected_store_id=store.id)
    session.add(user)
    await session.flush()
    order = Order(user_id=user.id, store_id=store.id, city_id=city.id, order_number="ORD-P", total=50, currency="USDT",
                  status="paid", payment_status="paid")
    session.add(order)
    await session.flush()
    assert order.store_id == store.id
    assert store.address == "ул. Тестовая, 1"
