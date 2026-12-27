from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at
import uuid


class AdminPermission(Base):
    __tablename__ = "admin_permissions"

    id: Mapped[uuidpk]
    admin_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("admins.id", ondelete="CASCADE"), nullable=False, index=True
    )
    resource: Mapped[str] = mapped_column(String(64), nullable=False)  # orders, products, stores, cities, users, settings
    action: Mapped[str] = mapped_column(String(64), nullable=False)  # read, create, update, delete, manage
    scope_store_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("stores.id", ondelete="CASCADE"), nullable=True, index=True
    )
    granted: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[created_at]

    admin = relationship("Admin", back_populates="permissions")

    def __repr__(self):  # pragma: no cover
        return f"<AdminPermission admin={self.admin_id} {self.resource}:{self.action}>"
