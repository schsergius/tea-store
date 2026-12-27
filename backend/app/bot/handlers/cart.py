from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from app.bot.states import BotStates
from app.bot.keyboards import cart_keyboard, cart_item_keyboard, main_menu, back_to_main
from app.bot.messages import CART_EMPTY
from app.core.database import AsyncSessionLocal
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.product_variant import ProductVariant
from app.models.inventory import Inventory
from app.services.cart_service import CartService
from sqlalchemy import select

router = Router()


@router.callback_query(F.data == "cart")
async def cb_cart(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_id = data.get("user_id")
    store_id = data.get("store_id")
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Cart).where(Cart.user_id == user_id))
        cart = result.scalar_one_or_none()
        if not cart or not cart.items:
            await callback.message.edit_text(CART_EMPTY, reply_markup=back_to_main())
            await callback.answer()
            return
        # подгрузить варианты
        items = []
        total = 0
        for ci in cart.items:
            vr = await session.execute(select(ProductVariant).where(ProductVariant.id == ci.variant_id))
            v = vr.scalar_one()
            ir = await session.execute(select(Inventory).where(Inventory.store_id == (cart.store_id or store_id), Inventory.variant_id == ci.variant_id))
            inv = ir.scalar_one_or_none()
            avail = inv.available if inv else 0
            line = v.price * ci.quantity
            total += line
            items.append((ci, v, avail, line))
        await state.update_data(cart_id=str(cart.id), store_id=str(cart.store_id) if cart.store_id else None)
    lines = []
    for ci, v, avail, line in items:
        lines.append(f"{v.name} — {ci.quantity} шт. x {v.price} = {line} (в наличии {avail})")
    text = "\n".join(lines) + f"\n\nИтого: {total}"
    await callback.message.edit_text(text, reply_markup=cart_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("cart:inc:"))
async def cb_cart_inc(callback: CallbackQuery, state: FSMContext):
    item_id = callback.data.split(":")[2]
    data = await state.get_data()
    await _change_qty(callback, state, item_id, 1, data.get("store_id"))


@router.callback_query(F.data.startswith("cart:dec:"))
async def cb_cart_dec(callback: CallbackQuery, state: FSMContext):
    item_id = callback.data.split(":")[2]
    data = await state.get_data()
    await _change_qty(callback, state, item_id, -1, data.get("store_id"))


@router.callback_query(F.data.startswith("cart:del:"))
async def cb_cart_del(callback: CallbackQuery, state: FSMContext):
    item_id = callback.data.split(":")[2]
    data = await state.get_data()
    user_id = data.get("user_id")
    store_id = data.get("store_id")
    async with AsyncSessionLocal() as session:
        svc = CartService(session)
        await svc.remove_item(user_id, item_id)
    await cb_cart(callback, state)


async def _change_qty(callback: CallbackQuery, state: FSMContext, item_id: str, delta: int, store_id):
    data = await state.get_data()
    user_id = data.get("user_id")
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(CartItem).where(CartItem.id == item_id))
        ci = result.scalar_one_or_none()
        if not ci:
            await callback.answer("Позиция не найдена", show_alert=True)
            return
        new_qty = ci.quantity + delta
        svc = CartService(session)
        try:
            await svc.set_quantity(user_id, ci.variant_id, new_qty, store_id)
        except ValueError as e:
            await callback.answer(str(e), show_alert=True)
            return
    await cb_cart(callback, state)


@router.callback_query(F.data == "cart:clear")
async def cb_cart_clear(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_id = data.get("user_id")
    async with AsyncSessionLocal() as session:
        svc = CartService(session)
        await svc.clear(user_id)
    await callback.message.edit_text(CART_EMPTY, reply_markup=back_to_main())
    await callback.answer()
