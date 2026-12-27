from fastapi import APIRouter, Depends, HTTPException, Request, Header
from app.api.deps import get_db_session
from app.models.payment import Payment
from app.models.payment_transaction import PaymentTransaction
from app.models.order import Order
from app.services.payment_service import PaymentService
from app.services.order_service import OrderService
from app.services.inventory_service import InventoryService
from app.core.config import settings
import hmac, hashlib, json

router = APIRouter()


@router.post("/telegram")
async def telegram_webhook(request: Request, x_telegram_bot_api_secret_token: str | None = Header(None)):
    if settings.WEBHOOK_SECRET and x_telegram_bot_api_secret_token != settings.WEBHOOK_SECRET:
        raise HTTPException(401, "Invalid secret")
    return {"ok": True}


@router.post("/payments/{provider}")
async def payment_webhook(provider: str, request: Request, session=Depends(get_db_session),
                          x_signature: str | None = Header(None)):
    body = await request.body()
    # проверка подписи
    secret = settings.NOWPAYMENTS_IPN_SECRET_KEY if provider == "nowpayments" else settings.WEBHOOK_SECRET
    if secret and x_signature:
        mac = hmac.new(secret.encode(), body, hashlib.sha512).hexdigest()
        if not hmac.compare_digest(mac, x_signature or ""):
            raise HTTPException(401, "Invalid signature")
    try:
        payload = json.loads(body)
    except Exception:
        raise HTTPException(400, "Invalid JSON")
    order_id = payload.get("order_id") or payload.get("order_id_external")
    status = payload.get("status")
    tx_id = payload.get("payment_id") or payload.get("tx_id")
    if not order_id:
        raise HTTPException(400, "No order id")
    result = await session.execute(select(Payment).where(Payment.provider_payment_id == tx_id) if tx_id else select(Payment).where(Payment.order_id == order_id))
    payment = result.scalar_one_or_none()
    if not payment:
        raise HTTPException(404, "Payment not found")
    svc_pay = PaymentService(session)
    # идемпотентность
    tx = await svc_pay.record_transaction(payment, payload.get("tx_hash"), tx_id,
                                          payload.get("amount"), payload.get("currency"), payload.get("network"),
                                          payload.get("from_address"), payload.get("to_address"),
                                          payload.get("confirmations", 0), status, raw_payload=body)
    if status in ("confirmed", "finished", "paid") and payment.status != "confirmed":
        await svc_pay.confirm_payment(payment, payload.get("tx_hash"))
        order = await session.get(Order, payment.order_id)
        svc_inv = InventoryService(session)
        svc_order = OrderService(session, svc_inv)
        await svc_order.transition_status(order, "paid", comment="Оплата подтверждена")
    await session.flush()
    return {"ok": True}
