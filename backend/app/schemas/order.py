from pydantic import BaseModel
from typing import Optional, List
import uuid
from datetime import datetime


class OrderItemBase(BaseModel):
    variant_id: uuid.UUID
    quantity: int = 1


class OrderItemOut(OrderItemBase):
    id: uuid.UUID
    order_id: uuid.UUID
    product_name: str
    variant_name: str
    weight_grams: int
    unit_price: float
    total_price: float

    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    store_id: uuid.UUID
    currency: str = "USDT"
    customer_note: Optional[str] = None


class OrderCreate(OrderBase):
    items: List[OrderItemBase]


class OrderUpdate(BaseModel):
    status: Optional[str] = None
    payment_status: Optional[str] = None
    customer_note: Optional[str] = None


class OrderOut(OrderBase):
    id: uuid.UUID
    order_number: str
    user_id: uuid.UUID
    city_id: Optional[uuid.UUID] = None
    status: str
    payment_status: str
    subtotal: float
    total: float
    pickup_code: Optional[str] = None
    reserved_until: Optional[str] = None
    paid_at: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemOut] = []

    class Config:
        from_attributes = True


class OrderStatusTransition(BaseModel):
    to_status: str
    comment: Optional[str] = None
