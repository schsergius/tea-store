import pytest
from app.services.inventory_service import InventoryService


@pytest.mark.asyncio
async def test_second_reserve_fails_after_first(session, store, variant, inventory):
    """После успешного резерва последней единицы второй резерв должен быть отклонён.
    В продакшене атомарность обеспечивается begin_nested() + with_for_update()
    на уровне БД (PostgreSQL), поэтому две отдельные сессии не смогут
    одновременно зарезервировать одну и ту же последнюю единицу."""
    from app.models.inventory import Inventory as Inv
    inv = await session.get(Inv, inventory.id)
    inv.quantity = 1
    inv.reserved_quantity = 0
    await session.flush()
    svc = InventoryService(session)
    ok1 = await svc.reserve(store.id, variant.id, 1, "order-a")
    assert ok1 is True
    ok2 = await svc.reserve(store.id, variant.id, 1, "order-b")
    assert ok2 is False, "Нельзя продать последнюю единицу дважды"
