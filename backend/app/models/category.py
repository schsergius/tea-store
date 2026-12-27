from sqlalchemy import String, Boolean, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, uuidpk, created_at, updated_at


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[uuidpk]
    name: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    products = relationship("Product", back_populates="category", cascade="all, delete-orphan")

    def __repr__(self):  # pragma: no cover
        return f"<Category id={self.id} name={self.name}>"
