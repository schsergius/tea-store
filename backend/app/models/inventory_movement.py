from sqlalchemy import String, Text, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at
import uuid


class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    id: Mapped[uuidpk]
    inventory_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("inventory.id", ondelete="CASCADE"), nullable=False, index=True
    )
    movement_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)  # in, out, reserve, release, adjust, move
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity_before: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity_after: Mapped[int] = mapped_column(Integer, nullable=False)
    reserved_before: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    reserved_after: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    reason: Mapped[str | None] = mapped_column(String(256), nullable=True)
    reference_type: Mapped[str | None] = mapped_column(String(64), nullable=True)  # order, adjustment, transfer
    reference_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    created_by_admin_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("admins.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[created_at]

    inventory = relationship("Inventory", back_populates="movements")
    admin = relationship("Admin")

    def __repr__(self):  # pragma: no cover
        return f"<InventoryMovement id={self.id} type={self.movement_type} qty={self.quantity}>"
