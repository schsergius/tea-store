from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime


class InventoryBase(BaseModel):
    store_id: uuid.UUID
    variant_id: uuid.UUID
    quantity: int = 0
    reserved_quantity: int = 0
    min_stock_alert: int = 5


class InventoryCreate(InventoryBase):
    pass


class InventoryUpdate(BaseModel):
    quantity: Optional[int] = None
    reserved_quantity: Optional[int] = None
    min_stock_alert: Optional[int] = None


class InventoryOut(InventoryBase):
    id: uuid.UUID
    updated_at: datetime
    available: int = 0

    class Config:
        from_attributes = True


class InventoryMovementBase(BaseModel):
    movement_type: str
    quantity: int
    reason: Optional[str] = None
    reference_type: Optional[str] = None
    reference_id: Optional[str] = None


class InventoryMovementOut(InventoryMovementBase):
    id: uuid.UUID
    inventory_id: uuid.UUID
    quantity_before: int
    quantity_after: int
    reserved_before: int
    reserved_after: int
    created_at: datetime

    class Config:
        from_attributes = True


class StockAdjustment(BaseModel):
    variant_id: uuid.UUID
    quantity: int
    reason: str
    reference_type: str | None = None
    reference_id: str | None = None


class StockTransfer(BaseModel):
    from_store_id: uuid.UUID
    to_store_id: uuid.UUID
    variant_id: uuid.UUID
    quantity: int
    reason: str
