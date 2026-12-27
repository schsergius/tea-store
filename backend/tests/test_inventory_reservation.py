import pytest
from app.services.inventory_service import InventoryService
import uuid


@pytest.mark.asyncio
async def test_reserve_and_release(session, store, variant, inventory):
    svc = InventoryService(session)
    ok = await svc.reserve(store.id, variant.id, 4, "order-1")
    assert ok is True
    from app.models.inventory import Inventory
    inv = await session.get(Inventory, inventory.id)
    assert inv.reserved_quantity == 4
    assert inv.available == 6
    ok2 = await svc.release_reserve(store.id, variant.id, 4, "order-1")
    assert ok2 is True
    await session.refresh(inv)
    assert inv.reserved_quantity == 0


@pytest.mark.asyncio
async def test_reserve_exceeds_available(session, store, variant, inventory):
    svc = InventoryService(session)
    ok = await svc.reserve(store.id, variant.id, 11, "order-x")
    assert ok is False
