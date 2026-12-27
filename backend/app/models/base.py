import uuid
from datetime import datetime
from typing import Annotated
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, declared_attr, mapped_column

from app.core.database import Base

# Типы для повторного использования
intpk = Annotated[int, mapped_column(primary_key=True)]
uuidpk = Annotated[uuid.UUID, mapped_column(primary_key=True, default=uuid.uuid4)]
created_at = Annotated[
    datetime, mapped_column(DateTime(timezone=True), server_default=func.now())
]
updated_at = Annotated[
    datetime,
    mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    ),
]
deleted_at = Annotated[datetime | None, mapped_column(DateTime(timezone=True), default=None)]
