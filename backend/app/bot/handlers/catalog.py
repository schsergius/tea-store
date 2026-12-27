from aiogram import Router, F
from aiogram.types import CallbackQuery, InputMediaPhoto
from aiogram.fsm.context import FSMContext
from app.bot.states import BotStates
from app.bot.keyboards import products_keyboard, product_detail_keyboard, back_to_main, categories_keyboard
from app.core.database import AsyncSessionLocal
from app.models.category import Category
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.inventory import Inventory
from sqlalchemy import select

router = Router()


@router.callback_query(F.data.startswith("category:"))
async def cb_category(callback: CallbackQuery, state: FSMContext):
    category_id = callback.data.split(":", 1)[1]
    data = await state.get_data()
    store_id = data.get("store_id")
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Product).where(Product.category_id == category_id, Product.is_active == True))
        products = result.scalars().all()
        # фильтруем по наличию в магазине
        available = []
        for p in products:
            for v in p.variants:
                inv_result = await session.execute(select(Inventory).where(Inventory.store_id == store_id, Inventory.variant_id == v.id))
                inv = inv_result.scalar_one_or_none()
                if inv and inv.available > 0 and v.is_active:
                    available.append(p)
                    break
    await state.set_state(BotStates.viewing_category)
    await state.update_data(category_id=category_id)
    await callback.message.edit_text("Выберите товар:", reply_markup=products_keyboard(available))
    await callback.answer()


@router.callback_query(F.data.startswith("product:"))
async def cb_product(callback: CallbackQuery, state: FSMContext):
    product_id = callback.data.split(":", 1)[1]
    data = await state.get_data()
    store_id = data.get("store_id")
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Product).where(Product.id == product_id))
        product = result.scalar_one_or_none()
        result2 = await session.execute(select(ProductVariant).where(ProductVariant.product_id == product_id, ProductVariant.is_active == True))
        variants = result2.scalars().all()
        # оставить только с наличием
        av = []
        for v in variants:
            inv_result = await session.execute(select(Inventory).where(Inventory.store_id == store_id, Inventory.variant_id == v.id))
            inv = inv_result.scalar_one_or_none()
            if inv and inv.available > 0:
                av.append(v)
    if not product:
        await callback.answer("Товар не найден", show_alert=True)
        return
    text = (
        f"<b>{product.name}</b>\n\n"
        f"{product.description or ''}\n"
        f"Страна: {product.country_of_origin or '—'}\n"
        f"Состав: {product.composition or '—'}\n"
        f"Заваривание: {product.brewing_recommendation or '—'}\n\n"
        "Выберите фасовку:"
    )
    await state.set_state(BotStates.viewing_product)
    await state.update_data(product_id=product_id)
    if product.image_url:
        try:
            await callback.message.edit_media(InputMediaPhoto(media=product.image_url, caption=text), reply_markup=product_detail_keyboard(av))
        except Exception:
            await callback.message.edit_text(text, reply_markup=product_detail_keyboard(av))
    else:
        await callback.message.edit_text(text, reply_markup=product_detail_keyboard(av))
    await callback.answer()


@router.callback_query(F.data.startswith("variant:"))
async def cb_variant(callback: CallbackQuery, state: FSMContext):
    variant_id = callback.data.split(":", 1)[1]
    data = await state.get_data()
    store_id = data.get("store_id")
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(ProductVariant).where(ProductVariant.id == variant_id))
        variant = result.scalar_one_or_none()
        inv_result = await session.execute(select(Inventory).where(Inventory.store_id == store_id, Inventory.variant_id == variant_id))
        inv = inv_result.scalar_one_or_none()
        available = inv.available if inv else 0
    await state.update_data(variant_id=str(variant_id), available_qty=available)
    await state.set_state(BotStates.choosing_quantity)
    await callback.message.edit_text(
        f"{variant.name}\nЦена: {variant.price}\nВ наличии: {available}\nВведите количество:",
        reply_markup=back_to_main(),
    )
    await callback.answer()
