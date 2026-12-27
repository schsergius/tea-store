from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.deps import get_db_session, get_current_admin
from app.models.category import Category
from app.schemas.category import CategoryOut, CategoryCreate, CategoryUpdate
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.get("", response_model=list[CategoryOut])
async def list_categories(session=Depends(get_db_session)):
    result = await session.execute(select(Category).where(Category.is_active == True).order_by(Category.sort_order))
    return result.scalars().all()


@router.post("", response_model=CategoryOut)
async def create_category(data: CategoryCreate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    cat = Category(**data.model_dump())
    session.add(cat)
    await session.flush()
    await session.refresh(cat)
    return cat


@router.patch("/{cat_id}", response_model=CategoryOut)
async def update_category(cat_id: UUID, data: CategoryUpdate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Category).where(Category.id == cat_id))
    cat = result.scalar_one_or_none()
    if not cat:
        raise HTTPException(404, "Категория не найдена")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(cat, k, v)
    await session.flush()
    await session.refresh(cat)
    return cat


@router.delete("/{cat_id}")
async def delete_category(cat_id: UUID, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Category).where(Category.id == cat_id))
    cat = result.scalar_one_or_none()
    if not cat:
        raise HTTPException(404, "Категория не найдена")
    await session.delete(cat)
    await session.flush()
    return {"ok": True}
