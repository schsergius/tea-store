from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime


class CityBase(BaseModel):
    name: str
    slug: str
    is_active: bool = True
    sort_order: int = 0
    description: Optional[str] = None


class CityCreate(CityBase):
    pass


class CityUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None
    description: Optional[str] = None


class CityOut(CityBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CityWithStores(CityOut):
    stores: list = []
