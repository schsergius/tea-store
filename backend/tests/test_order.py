import pytest
import uuid
from app.services.order_service import OrderService
from app.services.inventory_service import InventoryService


@pytest.mark.asyncio
async def test_create_order_reserves(session, store, variant, inventory):
    from app.services.cart_service import CartService
    user_id = uuid.uuid4()
    cart_svc = CartService(session)
    await cart_svc.add_item(user_id, variant.id, 2, store.id)
    svc_inv = InventoryService(session)
    svc_order = OrderService(session, svc_inv)
    order = await svc_order.create_order_from_cart(user_id, store.id)
    assert order.status == "pending_payment"
    assert order.total == 200
    from app.models.inventory import Inventory
    inv = await session.get(Inventory, inventory.id)
    assert inv.reserved_quantity == 2


@pytest.mark.asyncio
async def test_cancel_releases_reserve(session, store, variant, inventory):
    from app.services.cart_service import CartService
    user_id = uuid.uuid4()
    cart_svc = CartService(session)
    await cart_svc.add_item(user_id, variant.id, 2, store.id)
    svc_inv = InventoryService(session)
    svc_order = OrderService(session, svc_inv)
    order = await svc_order.create_order_from_cart(user_id, store.id)
    await svc_order.cancel_order_and_release(order, "тест")
    assert order.status == "cancelled"
    from app.models.inventory import Inventory
    inv = await session.get(Inventory, inventory.id)
    assert inv.reserved_quantity == 0
