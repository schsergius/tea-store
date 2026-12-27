from sqlalchemy import String, Boolean, Numeric, ForeignKey, Integer, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at, updated_at
import uuid


class ProductVariant(Base):
    __tablename__ = "product_variants"

    id: Mapped[uuidpk]
    product_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(128), nullable=False)  # например "100 г"
    weight_grams: Mapped[int] = mapped_column(Integer, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), default="г")
    price: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    sku: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    product = relationship("Product", back_populates="variants")
    inventory = relationship("Inventory", back_populates="variant", cascade="all, delete-orphan")
    cart_items = relationship("CartItem", back_populates="variant", cascade="all, delete-orphan")
    order_items = relationship("OrderItem", back_populates="variant")

    __table_args__ = (Index("ix_variants_product_active", "product_id", "is_active"),)

    def __repr__(self):  # pragma: no cover
        return f"<Variant id={self.id} product_id={self.product_id} name={self.name}>"
