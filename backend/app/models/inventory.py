from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at, updated_at
import uuid


class Inventory(Base):
    __tablename__ = "inventory"

    id: Mapped[uuidpk]
    store_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True
    )
    variant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=False, index=True
    )
    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reserved_quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    min_stock_alert: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    updated_at: Mapped[updated_at]

    store = relationship("Store", back_populates="inventory")
    variant = relationship("ProductVariant", back_populates="inventory")
    movements = relationship("InventoryMovement", back_populates="inventory", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("store_id", "variant_id", name="uq_inventory_store_variant"),
        Index("ix_inventory_store_variant", "store_id", "variant_id"),
    )

    @property
    def available(self) -> int:
        return max(0, self.quantity - self.reserved_quantity)

    def __repr__(self):  # pragma: no cover
        return f"<Inventory store={self.store_id} variant={self.variant_id} qty={self.quantity} res={self.reserved_quantity}>"
