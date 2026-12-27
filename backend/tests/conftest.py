import asyncio
import os

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"

import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.models.base import Base
# registers all tables with metadata before create_all
import app.models.user  # noqa: F401
import app.models.city  # noqa: F401
import app.models.store  # noqa: F401
import app.models.category  # noqa: F401
import app.models.product  # noqa: F401
import app.models.product_variant  # noqa: F401
import app.models.inventory  # noqa: F401
import app.models.inventory_movement  # noqa: F401
import app.models.cart  # noqa: F401
import app.models.cart_item  # noqa: F401
import app.models.order  # noqa: F401
import app.models.order_item  # noqa: F401
import app.models.payment  # noqa: F401
import app.models.payment_transaction  # noqa: F401
import app.models.order_status_history  # noqa: F401
import app.models.admin  # noqa: F401
import app.models.admin_role  # noqa: F401
import app.models.admin_permission  # noqa: F401
import app.models.pickup_code  # noqa: F401
import app.models.notification  # noqa: F401
import app.models.setting  # noqa: F401

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="function")
async def session():
    engine = create_async_engine(TEST_DB_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as s:
        yield s
    await engine.dispose()


@pytest.fixture
async def city(session):
    from app.models.city import City
    c = City(name="Москва", slug="moscow", is_active=True, sort_order=1)
    session.add(c)
    await session.flush()
    return c


@pytest.fixture
async def store(session, city):
    from app.models.store import Store
    s = Store(city_id=city.id, name="Тестовый магазин", slug="test-store", address="ул. Тестовая, 1",
              phone="+7 000 000-00-00", working_hours="10:00-20:00", is_active=True)
    session.add(s)
    await session.flush()
    return s


@pytest.fixture
async def category(session):
    from app.models.category import Category
    c = Category(name="Чёрный чай", slug="black-tea", is_active=True, sort_order=1)
    session.add(c)
    await session.flush()
    return c


@pytest.fixture
async def product(session, category):
    from app.models.product import Product
    p = Product(category_id=category.id, name="Тестовый чай", slug="test-tea", description="desc",
                country_of_origin="Китай", is_active=True)
    session.add(p)
    await session.flush()
    return p


@pytest.fixture
async def variant(session, product):
    from app.models.product_variant import ProductVariant
    v = ProductVariant(product_id=product.id, name="100 г", weight_grams=100, unit="г", price=100, sku="TEA-100", is_active=True)
    session.add(v)
    await session.flush()
    return v


@pytest.fixture
async def inventory(session, store, variant):
    from app.models.inventory import Inventory
    inv = Inventory(store_id=store.id, variant_id=variant.id, quantity=10, reserved_quantity=0, min_stock_alert=3)
    session.add(inv)
    await session.flush()
    return inv
