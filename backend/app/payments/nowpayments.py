import hmac, hashlib
import httpx
from app.payments.base import BasePaymentAdapter, InvoiceResult, PaymentCheckResult


class NowPaymentsAdapter(BasePaymentAdapter):
    BASE_URL = "https://api.nowpayments.io/v1"

    async def create_invoice(self, order_id, amount, currency, description, callback_url=None):
        api_key = self.config.get("api_key")
        if not api_key:
            return InvoiceResult(success=False, invoice_id="", error="NOWPayments API key not set")
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.post(
                    f"{self.BASE_URL}/payment",
                    json={
                        "price_amount": amount,
                        "price_currency": "usdt",
                        "pay_currency": currency.lower(),
                        "order_id": order_id,
                        "order_description": description,
                        "ipn_callback_url": callback_url or self.config.get("callback_url"),
                    },
                    headers={"x-api-key": api_key},
                )
                data = resp.json()
                if resp.status_code != 200:
                    return InvoiceResult(success=False, invoice_id="", error=str(data), raw=data)
                return InvoiceResult(
                    success=True, invoice_id=str(data.get("payment_id")),
                    invoice_url=data.get("invoice_url"),
                    pay_address=data.get("pay_address"),
                    pay_amount=data.get("pay_amount"),
                    pay_currency=data.get("pay_currency"),
                    raw=data,
                )
        except Exception as e:
            return InvoiceResult(success=False, invoice_id="", error=str(e))

    async def check_payment(self, invoice_id, expected_amount, expected_currency,
                            expected_network, expected_address=None):
        api_key = self.config.get("api_key")
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.get(
                    f"{self.BASE_URL}/payment/{invoice_id}",
                    headers={"x-api-key": api_key},
                )
                data = resp.json()
                if resp.status_code != 200:
                    return PaymentCheckResult(success=False, error=str(data), raw=data)
                payment_status = data.get("payment_status")
                paid = payment_status == "finished"
                return PaymentCheckResult(
                    success=True, paid=paid,
                    amount=data.get("pay_amount"), currency=data.get("pay_currency"),
                    tx_hash=data.get("transaction_id"), tx_id=data.get("payment_id"),
                    confirmations=data.get("confirmations", 0),
                    raw=data,
                )
        except Exception as e:
            return PaymentCheckResult(success=False, error=str(e))

    async def verify_webhook_signature(self, payload, signature, secret):
        if not signature or not secret:
            return False
        try:
            mac = hmac.new(secret.encode(), payload, hashlib.sha512).hexdigest()
            return hmac.compare_digest(mac, signature)
        except Exception:
            return False

    async def refund(self, invoice_id, amount):
        return False
