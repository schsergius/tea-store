from pydantic import BaseModel
from typing import Optional, List
import uuid
from datetime import datetime


class ProductVariantBase(BaseModel):
    name: str
    weight_grams: int
    unit: str = "г"
    price: float
    sku: Optional[str] = None
    is_active: bool = True
    sort_order: int = 0


class ProductVariantCreate(ProductVariantBase):
    pass


class ProductVariantUpdate(BaseModel):
    name: Optional[str] = None
    weight_grams: Optional[int] = None
    unit: Optional[str] = None
    price: Optional[float] = None
    sku: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class ProductVariantOut(ProductVariantBase):
    id: uuid.UUID
    product_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    category_id: uuid.UUID
    name: str
    slug: str
    description: Optional[str] = None
    composition: Optional[str] = None
    country_of_origin: Optional[str] = None
    brewing_recommendation: Optional[str] = None
    image_url: Optional[str] = None
    is_active: bool = True
    is_featured: bool = False
    sort_order: int = 0


class ProductCreate(ProductBase):
    variants: List[ProductVariantCreate] = []


class ProductUpdate(BaseModel):
    category_id: Optional[uuid.UUID] = None
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    composition: Optional[str] = None
    country_of_origin: Optional[str] = None
    brewing_recommendation: Optional[str] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None
    sort_order: Optional[int] = None


class ProductOut(ProductBase):
    id: uuid.UUID
    variants: List[ProductVariantOut] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProductInCatalog(ProductOut):
    available_quantity: int = 0
    variant_available: dict = {}
