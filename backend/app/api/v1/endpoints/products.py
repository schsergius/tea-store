from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.deps import get_db_session, get_current_admin
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.inventory import Inventory
from app.schemas.product import ProductOut, ProductCreate, ProductUpdate, ProductInCatalog
from app.schemas.product import ProductVariantCreate
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.get("", response_model=list[ProductInCatalog])
async def list_products(session=Depends(get_db_session), store_id: UUID | None = Query(None),
                        category_id: UUID | None = Query(None), q: str = Query(None)):
    stmt = select(Product).where(Product.is_active == True)
    if category_id:
        stmt = stmt.where(Product.category_id == category_id)
    if q:
        stmt = stmt.where(Product.name.ilike(f"%{q}%"))
    result = await session.execute(stmt.order_by(Product.sort_order))
    products = result.scalars().all()
    out = []
    for p in products:
        item = ProductInCatalog.model_validate(p)
        item.available_quantity = 0
        item.variant_available = {}
        for v in p.variants:
            if not v.is_active:
                continue
            avail = 0
            if store_id:
                ir = await session.execute(select(Inventory).where(Inventory.store_id == store_id, Inventory.variant_id == v.id))
                inv = ir.scalar_one_or_none()
                avail = inv.available if inv else 0
            item.variant_available[str(v.id)] = avail
            if store_id:
                item.available_quantity += avail
        out.append(item)
    return out


@router.post("", response_model=ProductOut)
async def create_product(data: ProductCreate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    variants_data = data.variants or []
    p = Product(**data.model_dump(exclude={"variants"}))
    session.add(p)
    await session.flush()
    for vd in variants_data:
        v = ProductVariant(**vd.model_dump(), product_id=p.id)
        session.add(v)
    await session.flush()
    await session.refresh(p)
    return p


@router.patch("/{product_id}", response_model=ProductOut)
async def update_product(product_id: UUID, data: ProductUpdate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Product).where(Product.id == product_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Товар не найден")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    await session.flush()
    await session.refresh(p)
    return p


@router.delete("/{product_id}")
async def delete_product(product_id: UUID, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Product).where(Product.id == product_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Товар не найден")
    await session.delete(p)
    await session.flush()
    return {"ok": True}
