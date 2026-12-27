from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_db_session, get_current_admin
from app.models.setting import Setting
from app.schemas.settings import SettingOut, SettingUpdate
from sqlalchemy import select
from uuid import UUID

router = APIRouter()


@router.get("", response_model=list[SettingOut])
async def list_settings(session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Setting))
    return result.scalars().all()


@router.patch("/{setting_id}", response_model=SettingOut)
async def update_setting(setting_id: UUID, data: SettingUpdate, session=Depends(get_db_session), admin=Depends(get_current_admin)):
    result = await session.execute(select(Setting).where(Setting.id == setting_id))
    s = result.scalar_one_or_none()
    if not s:
        raise HTTPException(404, "Настройка не найдена")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(s, k, v)
    await session.flush()
    await session.refresh(s)
    return s
