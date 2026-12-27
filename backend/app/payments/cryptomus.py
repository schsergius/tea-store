import hmac, hashlib, json
import httpx
from app.payments.base import BasePaymentAdapter, InvoiceResult, PaymentCheckResult


class CryptomusAdapter(BasePaymentAdapter):
    BASE_URL = "https://api.cryptomus.com/v1"

    async def create_invoice(self, order_id, amount, currency, description, callback_url=None):
        merchant_id = self.config.get("merchant_id")
        api_key = self.config.get("api_key")
        if not merchant_id or not api_key:
            return InvoiceResult(success=False, invoice_id="", error="Cryptomus credentials not set")
        try:
            data = {
                "merchant": merchant_id,
                "amount": amount,
                "currency": "USD",
                "order_id": order_id,
                "url_callback": callback_url or self.config.get("callback_url"),
            }
            data_str = json.dumps(data, separators=(",", ":"))
            sign = hmac.new(api_key.encode(), data_str.encode(), hashlib.md5).hexdigest()
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.post(
                    f"{self.BASE_URL}/payment",
                    json=data,
                    headers={"sign": sign},
                )
                j = resp.json()
                if not j.get("state"):
                    return InvoiceResult(success=False, invoice_id="", error=str(j), raw=j)
                result = j.get("result", {})
                return InvoiceResult(
                    success=True, invoice_id=str(result.get("uuid")),
                    invoice_url=result.get("url"),
                    pay_address=result.get("address"),
                    pay_amount=result.get("amount"),
                    pay_currency=result.get("currency"),
                    raw=j,
                )
        except Exception as e:
            return InvoiceResult(success=False, invoice_id="", error=str(e))

    async def check_payment(self, invoice_id, expected_amount, expected_currency,
                            expected_network, expected_address=None):
        return PaymentCheckResult(success=True, paid=False)

    async def verify_webhook_signature(self, payload, signature, secret):
        if not signature or not secret:
            return False
        try:
            mac = hmac.new(secret.encode(), payload, hashlib.md5).hexdigest()
            return hmac.compare_digest(mac, signature)
        except Exception:
            return False

    async def refund(self, invoice_id, amount):
        return False
