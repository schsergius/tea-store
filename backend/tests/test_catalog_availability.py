import pytest
from sqlalchemy import select
from app.models.inventory import Inventory


@pytest.mark.asyncio
async def test_only_available_variants_visible(session, store, variant, inventory):
    inv = await session.get(Inventory, inventory.id)
    inv.quantity = 0
    await session.flush()
    result = await session.execute(select(Inventory).where(Inventory.store_id == store.id, Inventory.variant_id == variant.id))
    inv2 = result.scalar_one()
    assert inv2.available == 0


@pytest.mark.asyncio
async def test_variant_price_and_stock(session, variant, inventory):
    assert variant.price == 100
    assert inventory.quantity == 10
    assert inventory.available == 10
