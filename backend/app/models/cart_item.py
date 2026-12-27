from sqlalchemy import Integer, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at, updated_at
import uuid


class CartItem(Base):
    __tablename__ = "cart_items"

    id: Mapped[uuidpk]
    cart_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("carts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    variant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=False, index=True
    )
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    price_at_add: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    cart = relationship("Cart", back_populates="items")
    variant = relationship("ProductVariant", back_populates="cart_items")

    def __repr__(self):  # pragma: no cover
        return f"<CartItem id={self.id} variant={self.variant_id} qty={self.quantity}>"
