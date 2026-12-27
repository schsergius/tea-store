from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime


class PaymentBase(BaseModel):
    provider: str
    pay_currency: Optional[str] = None
    pay_network: Optional[str] = None


class PaymentCreate(PaymentBase):
    order_id: uuid.UUID


class PaymentOut(PaymentBase):
    id: uuid.UUID
    order_id: uuid.UUID
    provider_payment_id: Optional[str] = None
    invoice_url: Optional[str] = None
    pay_address: Optional[str] = None
    pay_amount: Optional[float] = None
    status: str
    transaction_hash: Optional[str] = None
    confirmed_at: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PaymentTransactionOut(BaseModel):
    id: uuid.UUID
    tx_hash: Optional[str] = None
    tx_id: Optional[str] = None
    amount: Optional[float] = None
    currency: Optional[str] = None
    network: Optional[str] = None
    from_address: Optional[str] = None
    to_address: Optional[str] = None
    confirmations: int
    status: str
    processed: bool
    created_at: datetime

    class Config:
        from_attributes = True


class WebhookPayload(BaseModel):
    provider: str
    payload: dict
