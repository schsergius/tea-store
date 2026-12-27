from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime


class StoreBase(BaseModel):
    city_id: uuid.UUID
    name: str
    slug: str
    address: str
    phone: Optional[str] = None
    email: Optional[str] = None
    working_hours: str = "ежедневно 10:00–20:00"
    description: Optional[str] = None
    is_active: bool = True
    sort_order: int = 0


class StoreCreate(StoreBase):
    pass


class StoreUpdate(BaseModel):
    city_id: Optional[uuid.UUID] = None
    name: Optional[str] = None
    slug: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    working_hours: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class StoreOut(StoreBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StoreDetail(StoreOut):
    city_name: Optional[str] = None
    inventory_count: int = 0
