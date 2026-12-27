from sqlalchemy import String, Text, Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at
import uuid


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[uuidpk]
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(String(64), default="info", index=True)  # order_status, low_stock, payment, info
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    send_telegram: Mapped[bool] = mapped_column(Boolean, default=True)
    telegram_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    reference_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    reference_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    created_at: Mapped[created_at]

    user = relationship("User")

    def __repr__(self):  # pragma: no cover
        return f"<Notification id={self.id} type={self.type}>"
