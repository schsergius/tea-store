from sqlalchemy import String, Boolean, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at, updated_at
import uuid


class Store(Base):
    __tablename__ = "stores"

    id: Mapped[uuidpk]
    city_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("cities.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    slug: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    email: Mapped[str | None] = mapped_column(String(128), nullable=True)
    working_hours: Mapped[str] = mapped_column(String(256), default="ежедневно 10:00–20:00")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    city = relationship("City", back_populates="stores")
    inventory = relationship("Inventory", back_populates="store", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="store", lazy="selectin")

    __table_args__ = (Index("ix_stores_city_active", "city_id", "is_active"),)

    def __repr__(self):  # pragma: no cover
        return f"<Store id={self.id} name={self.name}>"
