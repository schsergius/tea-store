import pytest
import uuid
from app.services.payment_service import PaymentService
from app.models.payment import Payment
from app.models.order import Order
from app.models.user import User
from app.models.store import Store
from app.models.city import City


@pytest.mark.asyncio
async def test_webhook_idempotent_tx(session, store):
    city = City(name="М", slug="m", is_active=True)
    session.add(city)
    await session.flush()
    user = User(telegram_id="1", username="u")
    session.add(user)
    await session.flush()
    order = Order(user_id=user.id, store_id=store.id, order_number="ORD-W", total=50, currency="USDT",
                  status="pending_payment", payment_status="unpaid")
    session.add(order)
    await session.flush()
    svc = PaymentService(session)
    pay = await svc.create_payment(order.id, "manual", "USDT", "TON", None, None, 50, "inv-w")
    tx1 = await svc.record_transaction(pay, "hash-1", "tx-unique", 50, "USDT", "TON", None, None, 1, "pending")
    tx2 = await svc.record_transaction(pay, "hash-1", "tx-unique", 50, "USDT", "TON", None, None, 1, "pending")
    assert tx2 is None, "Повторный webhook с тем же tx_id должен быть проигнорирован"
