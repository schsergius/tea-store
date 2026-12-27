from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime


class SettingBase(BaseModel):
    key: str
    value: Optional[str] = None
    description: Optional[str] = None
    is_public: bool = False


class SettingUpdate(BaseModel):
    value: Optional[str] = None
    description: Optional[str] = None
    is_public: Optional[bool] = None


class SettingOut(SettingBase):
    id: uuid.UUID
    updated_at: datetime

    class Config:
        from_attributes = True


class StatsOut(BaseModel):
    total_orders: int
    paid_orders: int
    revenue: float
    total_products: int
    low_stock_products: int
    total_stores: int
    recent_orders: list = []
    sales_by_day: list = []
