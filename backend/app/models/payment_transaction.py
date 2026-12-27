from sqlalchemy import String, Text, ForeignKey, Numeric, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at
import uuid


class PaymentTransaction(Base):
    __tablename__ = "payment_transactions"

    id: Mapped[uuidpk]
    payment_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("payments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    tx_hash: Mapped[str | None] = mapped_column(String(256), nullable=True, index=True)
    tx_id: Mapped[str | None] = mapped_column(String(256), nullable=True, index=True)  # уникальный ID транзакции провайдера
    amount: Mapped[float | None] = mapped_column(Numeric(16, 8), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(16), nullable=True)
    network: Mapped[str | None] = mapped_column(String(32), nullable=True)
    from_address: Mapped[str | None] = mapped_column(String(512), nullable=True)
    to_address: Mapped[str | None] = mapped_column(String(512), nullable=True)
    confirmations: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(32), default="pending", index=True)
    raw_payload: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON тело webhook
    processed: Mapped[bool] = mapped_column(Boolean, default=False)
    processed_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[created_at]

    payment = relationship("Payment", back_populates="transactions")

    def __repr__(self):  # pragma: no cover
        return f"<PaymentTransaction id={self.id} status={self.status}>"
