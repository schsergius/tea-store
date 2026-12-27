import pytest
from sqlalchemy import select
from app.models.city import City
from app.models.store import Store


@pytest.mark.asyncio
async def test_city_is_active_filter(session, city):
    city.is_active = False
    await session.flush()
    result = await session.execute(select(City).where(City.is_active == True))
    cities = result.scalars().all()
    assert city not in cities


@pytest.mark.asyncio
async def test_store_belongs_to_city(session, city, store):
    result = await session.execute(select(Store).where(Store.city_id == city.id, Store.is_active == True))
    stores = result.scalars().all()
    assert store in stores
