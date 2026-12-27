from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at
import uuid


class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"

    id: Mapped[uuidpk]
    order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True
    )
    from_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    to_status: Mapped[str] = mapped_column(String(32), nullable=False)
    changed_by_admin_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("admins.id", ondelete="SET NULL"), nullable=True
    )
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[created_at]

    order = relationship("Order", back_populates="status_history")
    admin = relationship("Admin")

    def __repr__(self):  # pragma: no cover
        return f"<OrderStatusHistory order={self.order_id} to={self.to_status}>"
