from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.deps import get_db_session, get_current_admin
from app.models.user import User
from app.schemas.user import UserOut, UserUpdate, UserWithStats
from app.models.order import Order
from sqlalchemy import select, func
from uuid import UUID

router = APIRouter()


@router.get("", response_model=list[UserOut])
async def list_users(session=Depends(get_db_session), q: str | None = Query(None),
                     admin=Depends(get_current_admin)):
    stmt = select(User)
    if q:
        stmt = stmt.where(User.username.ilike(f"%{q}%") | User.telegram_id.ilike(f"%{q}%"))
    result = await session.execute(stmt.order_by(User.created_at.desc()))
    return result.scalars().all()


@router.get("/{user_id}", response_model=UserWithStats)
async def get_user(user_id: UUID, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    orders_count = await session.execute(select(func.count()).select_from(Order).where(Order.user_id == user_id))
    out = UserWithStats.model_validate(user)
    out.orders_count = orders_count.scalar_one()
    return out


@router.patch("/{user_id}/block")
async def block_user(user_id: UUID, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(404, "Пользователь не найден")
    user.is_blocked = not user.is_blocked
    await session.flush()
    return {"is_blocked": user.is_blocked}
