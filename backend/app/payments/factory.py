from app.core.config import settings
from app.payments.base import ManualAdapter


def get_adapter(config: dict | None = None):
    cfg = config or {}
    provider = cfg.get("provider") or settings.PAYMENT_PROVIDER or "manual"
    if provider == "nowpayments":
        from app.payments.nowpayments import NowPaymentsAdapter
        return NowPaymentsAdapter(cfg)
    if provider == "cryptomus":
        from app.payments.cryptomus import CryptomusAdapter
        return CryptomusAdapter(cfg)
    return ManualAdapter(cfg)
