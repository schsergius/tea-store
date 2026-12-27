from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_db_session, get_current_admin
from app.models.payment import Payment
from app.schemas.payment import PaymentOut, PaymentCreate
from app.services.payment_service import PaymentService
from app.payments.factory import get_adapter
from app.core.config import settings
from app.models.order import Order
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.post("", response_model=PaymentOut)
async def create_payment(data: PaymentCreate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    svc = PaymentService(session)
    order = await session.get(Order, data.order_id)
    if not order:
        raise HTTPException(404, "Заказ не найден")
    adapter = get_adapter({
        "provider": settings.PAYMENT_PROVIDER,
        "api_key": settings.NOWPAYMENTS_API_KEY,
        "merchant_id": settings.CRYPTOMUS_MERCHANT_ID,
        "callback_url": settings.NOWPAYMENTS_CALLBACK_URL,
    })
    result = await adapter.create_invoice(str(order.id), float(order.total), settings.DEFAULT_CURRENCY, f"Order #{order.order_number}")
    payment = await svc.create_payment(order.id, settings.PAYMENT_PROVIDER, settings.DEFAULT_CURRENCY, "TON",
                                       result.invoice_url, result.pay_address, result.pay_amount, result.invoice_id)
    await session.flush()
    await session.refresh(payment)
    return payment


@router.get("", response_model=list[PaymentOut])
async def list_payments(session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Payment).order_by(Payment.created_at.desc()))
    return result.scalars().all()


@router.get("/{payment_id}", response_model=PaymentOut)
async def get_payment(payment_id: UUID, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Payment).where(Payment.id == payment_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Платёж не найден")
    return p
