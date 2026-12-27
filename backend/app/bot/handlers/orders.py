from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from app.bot.states import BotStates
from app.bot.keyboards import orders_keyboard, back_to_main
from app.core.database import AsyncSessionLocal
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.user import User
from sqlalchemy import select

router = Router()


@router.callback_query(F.data == "orders")
async def cb_orders(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_id = data.get("user_id")
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Order).where(Order.user_id == user_id).order_by(Order.created_at.desc()))
        orders = result.scalars().all()
    if not orders:
        await callback.message.edit_text("У вас пока нет заказов.", reply_markup=back_to_main())
    else:
        await callback.message.edit_text("Ваши заказы:", reply_markup=orders_keyboard(orders))
    await callback.answer()


@router.callback_query(F.data.startswith("order:"))
async def cb_order_detail(callback: CallbackQuery, state: FSMContext):
    order_id = callback.data.split(":", 1)[1]
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Order).where(Order.id == order_id))
        order = result.scalar_one_or_none()
        if not order:
            await callback.answer("Заказ не найден", show_alert=True)
            return
        result2 = await session.execute(select(OrderItem).where(OrderItem.order_id == order.id))
        items = result2.scalars().all()
    lines = [f"{i.product_name} — {i.variant_name} — {i.quantity} шт. — {i.total_price}" for i in items]
    text = (
        f"Заказ #{order.order_number}\n"
        f"Статус: {order.status}\n"
        f"Оплата: {order.payment_status}\n"
        f"Сумма: {order.total} {order.currency}\n\n"
        + "\n".join(lines)
    )
    await callback.message.edit_text(text, reply_markup=back_to_main())
    await callback.answer()
