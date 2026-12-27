from pydantic import BaseModel
from typing import Optional, List
import uuid
from datetime import datetime


class CartItemBase(BaseModel):
    variant_id: uuid.UUID
    quantity: int = 1


class CartItemCreate(CartItemBase):
    pass


class CartItemUpdate(BaseModel):
    quantity: int


class CartItemOut(CartItemBase):
    id: uuid.UUID
    cart_id: uuid.UUID
    price_at_add: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CartItemDetail(CartItemOut):
    variant_name: Optional[str] = None
    product_name: Optional[str] = None
    weight_grams: Optional[int] = None
    unit: Optional[str] = None
    current_price: Optional[float] = None
    available_quantity: Optional[int] = None
    line_total: Optional[float] = None


class CartOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    store_id: Optional[uuid.UUID] = None
    is_active: bool
    items: List[CartItemDetail] = []
    total: float = 0
    item_count: int = 0
    updated_at: datetime

    class Config:
        from_attributes = True


class AddToCart(BaseModel):
    variant_id: uuid.UUID
    quantity: int = 1
