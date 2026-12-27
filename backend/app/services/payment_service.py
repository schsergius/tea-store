from app.models.payment import Payment
from app.models.payment_transaction import PaymentTransaction
from app.core.database import AsyncSessionLocal
from sqlalchemy import select
import uuid
from datetime import datetime, timezone


class PaymentService:
    def __init__(self, session: AsyncSessionLocal):
        self.session = session

    async def create_payment(self, order_id: uuid.UUID, provider: str, pay_currency: str, pay_network: str,
                             invoice_url: str | None, pay_address: str | None, pay_amount: float | None,
                             provider_payment_id: str | None = None):
        result = await self.session.execute(select(Payment).where(Payment.order_id == order_id))
        existing = result.scalar_one_or_none()
        if existing:
            return existing
        payment = Payment(
            order_id=order_id,
            provider=provider,
            provider_payment_id=provider_payment_id,
            invoice_url=invoice_url,
            pay_address=pay_address,
            pay_amount=pay_amount,
            pay_currency=pay_currency,
            pay_network=pay_network,
            status="created",
        )
        self.session.add(payment)
        await self.session.flush()
        await self.session.refresh(payment)
        return payment

    async def record_transaction(self, payment: Payment, tx_hash: str | None, tx_id: str | None,
                                 amount: float | None, currency: str | None, network: str | None,
                                 from_address: str | None, to_address: str | None, confirmations: int,
                                 status: str, raw_payload: str | None = None):
        if tx_id:
            result = await self.session.execute(select(PaymentTransaction).where(PaymentTransaction.tx_id == tx_id))
            if result.scalar_one_or_none():
                return None
        tx = PaymentTransaction(
            payment_id=payment.id,
            tx_hash=tx_hash,
            tx_id=tx_id,
            amount=amount,
            currency=currency,
            network=network,
            from_address=from_address,
            to_address=to_address,
            confirmations=confirmations,
            status=status,
            raw_payload=raw_payload,
            processed=False,
        )
        self.session.add(tx)
        await self.session.flush()
        await self.session.refresh(tx)
        return tx

    async def mark_processed(self, tx: PaymentTransaction):
        tx.processed = True
        tx.processed_at = datetime.now(timezone.utc).isoformat()
        await self.session.flush()
        return tx

    async def confirm_payment(self, payment: Payment, tx_hash: str | None = None):
        payment.status = "confirmed"
        payment.confirmed_at = datetime.now(timezone.utc).isoformat()
        if tx_hash:
            payment.transaction_hash = tx_hash
        await self.session.flush()
        await self.session.refresh(payment)
        return payment
