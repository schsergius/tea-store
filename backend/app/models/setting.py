from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, uuidpk, created_at, updated_at


class Setting(Base):
    __tablename__ = "settings"

    id: Mapped[uuidpk]
    key: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    value: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[updated_at]

    def __repr__(self):  # pragma: no cover
        return f"<Setting key={self.key}>"
