from abc import ABC, abstractmethod
from typing import Optional
from dataclasses import dataclass


@dataclass
class InvoiceResult:
    success: bool
    invoice_id: str
    invoice_url: str | None = None
    pay_address: str | None = None
    pay_amount: float | None = None
    pay_currency: str | None = None
    pay_network: str | None = None
    error: str | None = None
    raw: dict | None = None


@dataclass
class PaymentCheckResult:
    success: bool
    paid: bool
    amount: float | None = None
    currency: str | None = None
    network: str | None = None
    tx_hash: str | None = None
    tx_id: str | None = None
    confirmations: int = 0
    from_address: str | None = None
    to_address: str | None = None
    error: str | None = None
    raw: dict | None = None


class BasePaymentAdapter(ABC):
    def __init__(self, config: dict):
        self.config = config

    @abstractmethod
    async def create_invoice(self, order_id: str, amount: float, currency: str, description: str,
                             callback_url: str | None = None) -> InvoiceResult:
        ...

    @abstractmethod
    async def check_payment(self, invoice_id: str, expected_amount: float,
                            expected_currency: str, expected_network: str,
                            expected_address: str | None = None) -> PaymentCheckResult:
        ...

    @abstractmethod
    async def verify_webhook_signature(self, payload: bytes, signature: str | None,
                                       secret: str | None) -> bool:
        ...

    @abstractmethod
    async def refund(self, invoice_id: str, amount: float) -> bool:
        ...


class ManualAdapter(BasePaymentAdapter):
    """Заглушка для разработки без реального провайдера. Не использовать в production!"""
    async def create_invoice(self, order_id, amount, currency, description, callback_url=None):
        return InvoiceResult(
            success=True, invoice_id=f"manual-{order_id}",
            invoice_url=f"http://localhost:8000/api/v1/payments/manual/pay/{order_id}",
            pay_address="develop-only-do-not-use",
            pay_amount=amount, pay_currency=currency, pay_network="TEST",
        )

    async def check_payment(self, invoice_id, expected_amount, expected_currency,
                            expected_network, expected_address=None):
        return PaymentCheckResult(success=True, paid=False)

    async def verify_webhook_signature(self, payload, signature, secret):
        return True

    async def refund(self, invoice_id, amount):
        return True
