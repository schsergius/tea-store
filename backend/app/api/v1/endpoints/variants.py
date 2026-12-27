from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_db_session, get_current_admin
from app.models.product_variant import ProductVariant
from app.schemas.product import ProductVariantOut, ProductVariantUpdate
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.patch("/{variant_id}", response_model=ProductVariantOut)
async def update_variant(variant_id: UUID, data: ProductVariantUpdate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(ProductVariant).where(ProductVariant.id == variant_id))
    v = result.scalar_one_or_none()
    if not v:
        raise HTTPException(404, "Фасовка не найдена")
    for k, vv in data.model_dump(exclude_unset=True).items():
        setattr(v, k, vv)
    await session.flush()
    await session.refresh(v)
    return v
