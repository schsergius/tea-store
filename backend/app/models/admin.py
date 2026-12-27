from sqlalchemy import String, Boolean, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at, updated_at
import uuid


class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[uuidpk]
    email: Mapped[str] = mapped_column(String(256), unique=True, nullable=False, index=True)
    username: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(256), nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)
    store_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("stores.id", ondelete="SET NULL"), nullable=True, index=True
    )
    role_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("admin_roles.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    role = relationship("AdminRole")
    store = relationship("Store")
    permissions = relationship("AdminPermission", back_populates="admin", cascade="all, delete-orphan")

    def __repr__(self):  # pragma: no cover
        return f"<Admin id={self.id} email={self.email}>"
