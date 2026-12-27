from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid


class UserBase(BaseModel):
    telegram_id: Optional[str] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    language_code: str = "ru"
    is_blocked: bool = False
    selected_city_id: Optional[uuid.UUID] = None
    selected_store_id: Optional[uuid.UUID] = None
    phone: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    language_code: Optional[str] = None
    is_blocked: Optional[bool] = None
    selected_city_id: Optional[uuid.UUID] = None
    selected_store_id: Optional[uuid.UUID] = None
    phone: Optional[str] = None


class UserOut(UserBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserWithStats(UserOut):
    orders_count: int = 0
