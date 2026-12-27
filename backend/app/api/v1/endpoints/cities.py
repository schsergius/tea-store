from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.deps import get_db_session, get_current_admin
from app.models.city import City
from app.schemas.city import CityOut, CityCreate, CityUpdate
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.get("", response_model=list[CityOut])
async def list_cities(session=Depends(get_db_session), q: str = Query(None)):
    stmt = select(City)
    if q:
        stmt = stmt.where(City.name.ilike(f"%{q}%"))
    result = await session.execute(stmt.order_by(City.sort_order))
    return result.scalars().all()


@router.post("", response_model=CityOut)
async def create_city(data: CityCreate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    city = City(**data.model_dump())
    session.add(city)
    await session.flush()
    await session.refresh(city)
    return city


@router.get("/{city_id}", response_model=CityOut)
async def get_city(city_id: UUID, session=Depends(get_db_session)):
    result = await session.execute(select(City).where(City.id == city_id))
    city = result.scalar_one_or_none()
    if not city:
        raise HTTPException(404, "Город не найден")
    return city


@router.patch("/{city_id}", response_model=CityOut)
async def update_city(city_id: UUID, data: CityUpdate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(City).where(City.id == city_id))
    city = result.scalar_one_or_none()
    if not city:
        raise HTTPException(404, "Город не найден")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(city, k, v)
    await session.flush()
    await session.refresh(city)
    return city


@router.delete("/{city_id}")
async def delete_city(city_id: UUID, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(City).where(City.id == city_id))
    city = result.scalar_one_or_none()
    if not city:
        raise HTTPException(404, "Город не найден")
    await session.delete(city)
    await session.flush()
    return {"ok": True}
