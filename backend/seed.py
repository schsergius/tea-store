"""Наполнение тестовыми данными. Запуск: python -m app.seed"""
import asyncio
import uuid
from decimal import Decimal
from app.core.database import AsyncSessionLocal, engine
from app.models.base import Base
from app.models.city import City
from app.models.store import Store
from app.models.category import Category
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.inventory import Inventory
from app.models.admin import Admin
from app.models.admin_role import AdminRole
from app.core.security import get_password_hash
from app.core.config import settings

CATEGORIES = [
    "Чёрный чай", "Зелёный чай", "Белый чай", "Улун", "Пуэр",
    "Травяные сборы", "Фруктовые чаи", "Подарочные наборы", "Чайная посуда",
]
PRODUCTS = [
    ("Чай Улун Tie Guan Yin", "Улун", "Тайвань", "Легкая ферментация, цветочный аромат", "80°C, 2–3 мин", 450),
    ("Пуэр Шу вальная", "Пуэр", "Китай", "Постферментированный, насыщенный вкус", "95°C, 3–5 мин", 520),
    ("Чай Чёрный Assam", "Чёрный чай", "Индия", "Крепкий, насыщенный", "95°C, 3–4 мин", 320),
    ("Зелёный чай Sencha", "Зелёный чай", "Япония", "Травяной, свежий", "75°C, 1–2 мин", 380),
    ("Белый чай Bai Mudan", "Белый чай", "Китай", "Нежный, сладкий", "80°C, 2–3 мин", 600),
    ("Травяной сбор Мята", "Травяные сборы", "Россия", "Освежающий", "95°C, 5 мин", 280),
    ("Фруктовый чай Клубника", "Фруктовые чаи", "Германия", "Ягодный, сладкий", "95°C, 5–7 мин", 340),
    ("Подарочный набор Премиум", "Подарочные наборы", "—", "Разные сорта в коробке", "—", 1500),
    ("Чайник керамический", "Чайная посуда", "Китай", "450 мл", "—", 900),
    ("Чай Чёрный Darjeeling", "Чёрный чай", "Индия", "Мускатный аромат", "90°C, 3 мин", 410),
    ("Улун Dong Ding", "Улун", "Тайвань", "Жареный орех", "85°C, 2 мин", 470),
    ("Пуэр Шу блин", "Пуэр", "Китай", "Земляной", "95°C, 4 мин", 560),
    ("Зелёный чай Лун Цзин", "Зелёный чай", "Китай", "Жареный, сладкий", "75°C, 2 мин", 430),
    ("Белый чай Серебряные иглы", "Белый чай", "Китай", "Мелкие почки", "75°C, 3 мин", 750),
    ("Травяной сбор Ромашка", "Травяные сборы", "Египет", "Успокаивающий", "95°C, 7 мин", 260),
    ("Фруктовый чай Манго", "Фруктовые чаи", "Таиланд", "Тропический", "90°C, 6 мин", 360),
    ("Подарочный набор Старт", "Подарочные наборы", "—", "4 сорта по 50 г", "—", 800),
    ("Гайвань 150 мл", "Чайная посуда", "Китай", "Фарфор", "—", 550),
    ("Чай Чёрный Früchte", "Чёрный чай", "Шри-Ланка", "Крепкий", "95°C, 3 мин", 300),
    ("Чай Чёрный Earl Grey", "Чёрный чай", "Англия", "Бергамот", "95°C, 3 мин", 330),
]

VARIANTS = [(50, "г"), (100, "г"), (250, "г"), (500, "г")]


async def main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        # города
        cities = []
        for name, slug in [("Москва", "moscow"), ("Санкт-Петербург", "spb"), ("Казань", "kazan")]:
            c = City(name=name, slug=slug, is_active=True, sort_order=len(cities))
            session.add(c)
            cities.append(c)
        await session.flush()

        # магазины
        stores = []
        store_data = [
            (cities[0].id, "Чайная лавка Москва", "Москва, ул. Примерная, 10", "+7 495 000-00-01", "ежедневно 10:00–20:00", "Главный магазин в Москве"),
            (cities[0].id, "Чай на Тверской", "Москва, Тверская ул., 25", "+7 495 000-00-02", "пн–пн 09:00–21:00", "Магазин в центре"),
            (cities[1].id, "Чайная лавка SPb", "Санкт-Петербург, Невский пр., 50", "+7 812 000-00-01", "ежедневно 10:00–20:00", "Магазин в Питере"),
            (cities[2].id, "Чай Казань", "Казань, ул. Баумана, 15", "+7 843 000-00-01", "ежедневно 10:00–19:00", "Магазин в Казани"),
        ]
        for cid, name, addr, phone, wh, desc in store_data:
            s = Store(city_id=cid, name=name, slug=name.lower().replace(" ", "-"), address=addr, phone=phone,
                      working_hours=wh, description=desc, is_active=True)
            session.add(s)
            stores.append(s)
        await session.flush()

        # категории
        cat_objs = []
        for i, name in enumerate(CATEGORIES):
            c = Category(name=name, slug=name.lower().replace(" ", "-"), is_active=True, sort_order=i)
            session.add(c)
            cat_objs.append(c)
        await session.flush()

        # товары и фасовки
        for i, (name, cat_name, country, composition, brewing, base_price) in enumerate(PRODUCTS):
            cat = next(c for c in cat_objs if c.name == cat_name)
            p = Product(category_id=cat.id, name=name, slug=name.lower().replace(" ", "-"), description=f"Описание {name}",
                        composition=composition, country_of_origin=country, brewing_recommendation=brewing,
                        is_active=True, is_featured=(i < 5), sort_order=i)
            session.add(p)
            await session.flush()
            for w, unit in VARIANTS:
                price = round(base_price * (w / 100.0), 2)
                v = ProductVariant(product_id=p.id, name=f"{w} {unit}", weight_grams=w, unit=unit,
                                   price=price, sku=f"{p.slug}-{w}g", is_active=True)
                session.add(v)
                await session.flush()
                # остатки: разные в разных магазинах
                for s in stores:
                    qty = (i * 3 + w // 50) % 12  # 0..11
                    session.add(Inventory(store_id=s.id, variant_id=v.id, quantity=qty, reserved_quantity=0, min_stock_alert=3))
        await session.flush()

        # роль и админ
        role = await session.execute(__import__('app.models.admin_role', fromlist=['AdminRole']).AdminRole.__table__.select().where(__import__('app.models.admin_role', fromlist=['AdminRole']).AdminRole.name == "super_admin"))
        from sqlalchemy import select as sel
        role = (await session.execute(sel(AdminRole).where(AdminRole.name == "super_admin"))).scalar_one_or_none()
        if not role:
            role = AdminRole(name="super_admin", description="Полный доступ", is_system=True)
            session.add(role)
            await session.flush()
        admin = Admin(
            email=settings.SUPERADMIN_EMAIL,
            username=settings.SUPERADMIN_USERNAME,
            hashed_password=get_password_hash(settings.SUPERADMIN_PASSWORD),
            is_superuser=True,
            role_id=role.id,
        )
        session.add(admin)
        await session.flush()
        print("Seed完成: города, магазины, категории, товары, админ созданы.")
        print(f"Admin: {settings.SUPERADMIN_USERNAME} / {settings.SUPERADMIN_PASSWORD}")


if __name__ == "__main__":
    asyncio.run(main())
