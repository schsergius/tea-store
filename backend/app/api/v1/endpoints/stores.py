from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.deps import get_db_session, get_current_admin
from app.models.store import Store
from app.schemas.store import StoreOut, StoreCreate, StoreUpdate
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.get("", response_model=list[StoreOut])
async def list_stores(session=Depends(get_db_session), city_id: UUID | None = Query(None)):
    stmt = select(Store)
    if city_id:
        stmt = stmt.where(Store.city_id == city_id)
    result = await session.execute(stmt.order_by(Store.sort_order))
    return result.scalars().all()


@router.post("", response_model=StoreOut)
async def create_store(data: StoreCreate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    store = Store(**data.model_dump())
    session.add(store)
    await session.flush()
    await session.refresh(store)
    return store


@router.get("/{store_id}", response_model=StoreOut)
async def get_store(store_id: UUID, session=Depends(get_db_session)):
    result = await session.execute(select(Store).where(Store.id == store_id))
    store = result.scalar_one_or_none()
    if not store:
        raise HTTPException(404, "Магазин не найден")
    return store


@router.patch("/{store_id}", response_model=StoreOut)
async def update_store(store_id: UUID, data: StoreUpdate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Store).where(Store.id == store_id))
    store = result.scalar_one_or_none()
    if not store:
        raise HTTPException(404, "Магазин не найден")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(store, k, v)
    await session.flush()
    await session.refresh(store)
    return store


@router.delete("/{store_id}")
async def delete_store(store_id: UUID, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Store).where(Store.id == store_id))
    store = result.scalar_one_or_none()
    if not store:
        raise HTTPException(404, "Магазин не найден")
    await session.delete(store)
    await session.flush()
    return {"ok": True}
