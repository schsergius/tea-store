from sqlalchemy import String, Text, ForeignKey, Integer, Numeric, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at, updated_at
import uuid


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[uuidpk]
    order_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=False, index=True
    )
    store_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("stores.id", ondelete="SET NULL"), nullable=False, index=True
    )
    city_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("cities.id", ondelete="SET NULL"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(32), default="pending_payment", index=True)
    payment_status: Mapped[str] = mapped_column(String(32), default="unpaid", index=True)
    currency: Mapped[str] = mapped_column(String(16), default="USDT")
    subtotal: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    total: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    pickup_code: Mapped[str | None] = mapped_column(String(16), unique=True, nullable=True, index=True)
    customer_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    reserved_until: Mapped[str | None] = mapped_column(String(64), nullable=True)  # ISO datetime
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]
    paid_at: Mapped[str | None] = mapped_column(String(64), nullable=True)

    user = relationship("User", back_populates="orders")
    store = relationship("Store", back_populates="orders")
    city = relationship("City")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="order", cascade="all, delete-orphan")
    status_history = relationship("OrderStatusHistory", back_populates="order", cascade="all, delete-orphan", order_by="OrderStatusHistory.created_at")

    __table_args__ = (
        Index("ix_orders_user_status", "user_id", "status"),
        Index("ix_orders_store_status", "store_id", "status"),
        Index("ix_orders_number", "order_number"),
    )

    def __repr__(self):  # pragma: no cover
        return f"<Order number={self.order_number} status={self.status}>"
