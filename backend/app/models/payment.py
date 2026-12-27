from sqlalchemy import String, Text, ForeignKey, Numeric, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at, updated_at
import uuid


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[uuidpk]
    order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True, unique=True
    )
    provider: Mapped[str] = mapped_column(String(64), nullable=False, index=True)  # nowpayments, cryptomus, manual
    provider_payment_id: Mapped[str | None] = mapped_column(String(256), unique=True, nullable=True, index=True)
    invoice_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    pay_address: Mapped[str | None] = mapped_column(String(512), nullable=True)
    pay_amount: Mapped[float | None] = mapped_column(Numeric(16, 8), nullable=True)
    pay_currency: Mapped[str | None] = mapped_column(String(16), nullable=True)
    pay_network: Mapped[str | None] = mapped_column(String(32), nullable=True)  # TON, TRON, POLYGON
    order_id_external: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="created", index=True)  # created, waiting, confirmed, failed, expired, refunded
    confirmed_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
    transaction_hash: Mapped[str | None] = mapped_column(String(256), nullable=True, index=True)
    webhook_received_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
    webhook_signature_valid: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    order = relationship("Order", back_populates="payments")
    transactions = relationship("PaymentTransaction", back_populates="payment", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_payments_order_status", "order_id", "status"),
        Index("ix_payments_provider_id", "provider", "provider_payment_id"),
    )

    def __repr__(self):  # pragma: no cover
        return f"<Payment id={self.id} provider={self.provider} status={self.status}>"
