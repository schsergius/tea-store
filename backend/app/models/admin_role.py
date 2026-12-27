from sqlalchemy import String, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at, updated_at


class AdminRole(Base):
    __tablename__ = "admin_roles"

    id: Mapped[uuidpk]
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)  # super_admin, admin, manager, store_manager
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    admins = relationship("Admin", back_populates="role")

    def __repr__(self):  # pragma: no cover
        return f"<AdminRole name={self.name}>"
