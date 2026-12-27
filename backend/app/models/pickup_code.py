from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at
import uuid


class PickupCode(Base):
    __tablename__ = "pickup_codes"

    id: Mapped[uuidpk]
    order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True, unique=True
    )
    code: Mapped[str] = mapped_column(String(16), unique=True, nullable=False, index=True)
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)
    used_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
    expires_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[created_at]

    order = relationship("Order")

    def __repr__(self):  # pragma: no cover
        return f"<PickupCode code={self.code} used={self.is_used}>"
