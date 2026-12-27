from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from app.bot.states import BotStates
from app.bot.keyboards import currencies_keyboard, back_to_main, main_menu
from app.bot.messages import ORDER_PENDING_TEXT
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.models.store import Store
from app.models.order import Order
from app.models.city import City
from app.services.order_service import OrderService
from app.services.inventory_service import InventoryService
from app.services.payment_service import PaymentService
from app.payments.factory import get_adapter
from app.core.config import settings
import uuid

router = Router()


@router.callback_query(F.data == "checkout")
async def cb_checkout(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_id = data.get("user_id")
    store_id = data.get("store_id")
    if not store_id:
        await callback.answer("Сначала выберите магазин", show_alert=True)
        return
    async with AsyncSessionLocal() as session:
        svc_inv = InventoryService(session)
        svc_order = OrderService(session, svc_inv)
        try:
            order = await svc_order.create_order_from_cart(user_id, store_id, settings.DEFAULT_CURRENCY)
        except ValueError as e:
            await callback.answer(str(e), show_alert=True)
            return
        # создать платёж
        adapter = get_adapter({"provider": settings.PAYMENT_PROVIDER, "api_key": settings.NOWPAYMENTS_API_KEY, "merchant_id": settings.CRYPTOMUS_MERCHANT_ID, "callback_url": settings.NOWPAYMENTS_CALLBACK_URL})
        result = await adapter.create_invoice(str(order.id), float(order.total), settings.DEFAULT_CURRENCY, f"Order #{order.order_number}")
        svc_pay = PaymentService(session)
        await svc_pay.create_payment(
            order.id, settings.PAYMENT_PROVIDER, settings.DEFAULT_CURRENCY, "TON",
            result.invoice_url, result.pay_address, result.pay_amount, result.invoice_id,
        )
        await session.flush()
        await state.update_data(order_id=str(order.id), payment_id=str(svc_pay.session and order.id or order.id))
    currencies = [settings.DEFAULT_CURRENCY, "TON", "USDT"]
    await state.set_state(BotStates.choosing_currency)
    await callback.message.edit_text(
        ORDER_PENDING_TEXT.format(
            order_number=order.order_number,
            store_name="", store_address="",
            total=order.total, currency=order.currency,
            pay_currency=settings.DEFAULT_CURRENCY,
            invoice_url=result.invoice_url or "—",
            pay_address=result.pay_address or "—",
            pay_amount=result.pay_amount or order.total,
        ),
        reply_markup=currencies_keyboard(currencies),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("pay:"))
async def cb_pay_currency(callback: CallbackQuery, state: FSMContext):
    currency = callback.data.split(":", 1)[1]
    await callback.answer(f"Валюта {currency} выбрана (оплата через провайдера)")
    await state.set_state(BotStates.start)
    await callback.message.edit_text("Оплата создана. Ожидайте подтверждения поступления средств.", reply_markup=main_menu())
