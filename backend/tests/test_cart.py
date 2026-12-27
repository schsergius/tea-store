import pytest
from app.services.cart_service import CartService
import uuid


@pytest.mark.asyncio
async def test_add_to_cart_limits_stock(session, store, variant, inventory):
    user_id = uuid.uuid4()
    svc = CartService(session)
    await svc.add_item(user_id, variant.id, 5, store.id)
    try:
        await svc.add_item(user_id, variant.id, 6, store.id)
        assert False, "Должна быть ошибка остатка"
    except ValueError:
        pass


@pytest.mark.asyncio
async def test_change_quantity(session, store, variant, inventory):
    user_id = uuid.uuid4()
    svc = CartService(session)
    await svc.add_item(user_id, variant.id, 3, store.id)
    await svc.set_quantity(user_id, variant.id, 1, store.id)
    result = await svc.get_cart(user_id)
    assert result is not None


@pytest.mark.asyncio
async def test_remove_and_clear(session, store, variant, inventory):
    user_id = uuid.uuid4()
    svc = CartService(session)
    await svc.add_item(user_id, variant.id, 2, store.id)
    await svc.remove_item(user_id, variant.id)
    await svc.clear(user_id)
    cart = await svc.get_cart(user_id)
    assert cart is None
