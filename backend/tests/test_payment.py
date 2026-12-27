import pytest
import uuid
from app.services.payment_service import PaymentService
from app.models.payment import Payment
from app.models.order import Order
from app.models.user import User
from app.models.store import Store
from app.models.city import City


@pytest.mark.asyncio
async def test_create_and_confirm_payment(session, store):
    city = City(name="М", slug="m", is_active=True)
    session.add(city)
    await session.flush()
    user = User(telegram_id="123", username="u")
    session.add(user)
    await session.flush()
    order = Order(user_id=user.id, store_id=store.id, order_number="ORD-001", total=100, currency="USDT",
                  status="pending_payment", payment_status="unpaid")
    session.add(order)
    await session.flush()
    svc = PaymentService(session)
    pay = await svc.create_payment(order.id, "manual", "USDT", "TON", None, None, 100, "inv-1")
    assert pay.status == "created"
    pay2 = await svc.confirm_payment(pay, "tx-abc")
    assert pay2.status == "confirmed"
    assert pay2.transaction_hash == "tx-abc"


@pytest.mark.asyncio
async def test_payment_idempotency(session, store):
    order = Order(user_id=uuid.uuid4(), store_id=store.id, order_number="ORD-002", total=50, currency="USDT",
                  status="pending_payment", payment_status="unpaid")
    session.add(order)
    await session.flush()
    svc = PaymentService(session)
    p1 = await svc.create_payment(order.id, "manual", "USDT", "TON", None, None, 50, "inv-same")
    p2 = await svc.create_payment(order.id, "manual", "USDT", "TON", None, None, 50, "inv-same")
    assert p1.id == p2.id
